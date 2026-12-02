#!/usr/bin/env python3
"""Boundary checker. Reads a '## Layers' table from a markdown file and fails
when code in one layer imports a layer it is not allowed to use."""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

IMPORT = re.compile(
    r"""^\s*(?:from|import)\s+([\w.]+)|(?:from|import|require\(|use)\s*['"]([^'"]+)['"]""", re.MULTILINE
)
CODE = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".mjs",
    ".cjs",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".rb",
    ".php",
    ".cs",
}
SKIP = {"node_modules", "dist", "build", "__pycache__", "vendor", "target"}


def parse(text):
    layers, on = [], False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("#"):
            on = bool(re.match(r"#+\s*Layers\b", s))
            continue
        c = [x.strip() for x in s.strip("|").split("|")]
        if (
            on
            and s.startswith("|")
            and len(c) == 3
            and c[0].lower() != "layer"
            and not set(c[0]) <= set("-: ")
        ):
            uses = {u.strip() for u in c[2].split(",") if u.strip() and u.strip() != "nothing"}
            layers.append({"name": c[0], "path": c[1].strip(chr(96) + " /"), "uses": uses})
    return layers


def imports(path, root):
    out = []
    for dotted, quoted in IMPORT.findall(path.read_text(errors="replace")):
        if quoted.startswith("."):
            out.append(os.path.relpath(os.path.normpath(path.parent / quoted), root))
        elif dotted.startswith("."):
            up = len(dotted) - len(dotted.lstrip("."))
            base = path.parents[up - 1] if up <= len(path.parents) else root
            out.append(os.path.relpath(base / dotted.lstrip(".").replace(".", "/"), root))
        else:
            out.append(quoted or dotted.replace(".", "/"))
    return out


def hits(target, layer):
    # ponytail: an alias import matches on the last two path parts; add a resolver if aliases collide
    tail = "/".join(layer["path"].split("/")[-2:])
    t = "/" + target.replace("\\", "/") + "/"
    return ("/" + layer["path"] + "/") in t or ("/" + tail + "/") in t


def crossings(f, root, l, layers):
    """Every import in one file that reaches a layer this layer may not use."""
    return [
        f"{f.relative_to(root)}: layer '{l['name']}' imports layer '{other['name']}' ({target})"
        for target in imports(f, root)
        for other in layers
        if other["name"] != l["name"] and other["name"] not in l["uses"] and hits(target, other)
    ]


def check(layers, root):
    out, scanned = [], 0
    names = {l["name"] for l in layers}
    for l in layers:
        out += [f"layer '{l['name']}' may use unknown layer '{u}'" for u in sorted(l["uses"] - names)]
        d = root / l["path"]
        if not d.is_dir():
            out.append(f"layer '{l['name']}': folder {l['path']} does not exist")
            continue

        for f in sorted(d.rglob("*")):
            if f.suffix not in CODE or SKIP & set(f.parts) or not f.is_file():
                continue
            scanned += 1
            out += crossings(f, root, l, layers)
    if layers and not scanned:
        out.append("no source files found in any layer (an empty scan is not a pass)")
    return sorted(set(out)), scanned


def table_only(layers):
    names = {l["name"]: l["uses"] for l in layers}
    out = [
        f"layer '{n}' may use unknown layer '{u}'"
        for n, uses in names.items()
        for u in sorted(uses - set(names))
    ]

    def reach(n, seen):
        return any(u == seen[0] or (u in names and u not in seen and reach(u, seen + [u])) for u in names[n])

    out += [f"layer '{n}' is in a dependency cycle" for n in names if reach(n, [n])]
    return sorted(out), 0


def run_check(md, root, plan=False):
    layers = parse(Path(md).read_text())
    if not layers:
        found, scanned = ["no '## Layers' table found"], 0
    else:
        found, scanned = table_only(layers) if plan else check(layers, Path(root).resolve())
    for f in found:
        print("PROBLEM", f)
    print(f"layers: {len(layers)}  files: {scanned}")
    print(f"boundary problems: {len(found)}")
    return 1 if found else 0


MANIFESTS = {
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
    "Cargo.toml",
    "go.mod",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "Gemfile",
    "composer.json",
    "pubspec.yaml",
    "Package.swift",
    "mix.exs",
    "deno.json",
    "bun.lockb",
}
NOT_PRODUCT = SKIP | {".git", ".ubench", "ubench-plan", "ubench-bug-hunter"}


def product(path):
    p = Path(path)
    return not NOT_PRODUCT & set(p.parts) and (
        p.name in MANIFESTS or p.suffix in CODE or p.suffix in {".csproj", ".sln"}
    )


def fresh(root):
    """Says 'project: new' only when nothing was ever built here: no manifest and no source
    file, now or in git history. Any doubt reads as existing, so a default never lands on real work."""
    root = Path(root).resolve()
    now = sorted(
        str(f.relative_to(root)) for f in root.rglob("*") if f.is_file() and product(f.relative_to(root))
    )
    log = subprocess.run(
        ["git", "-C", str(root), "log", "--all", "--name-only", "--pretty=format:"],
        capture_output=True,
        text=True,
        check=False,
    )

    past = (
        sorted({f for f in log.stdout.splitlines() if f.strip() and product(f)})
        if log.returncode == 0
        else []
    )
    why = (
        (f"found {now[0]}" if now else f"git history holds {past[0]}")
        if now or past
        else "no manifest and no source file, now or in history"
    )
    print(f"project: {'existing' if now or past else 'new'}  ({why})")
    return 0


TABLE = """## Layers
| layer | path | may use |
|---|---|---|
| domain | src/domain | nothing |
| app | src/app | domain |
| infra | src/infra | domain, app |
"""


def self_test():
    with tempfile.TemporaryDirectory() as d:
        root = Path(d).resolve()
        for p in ("src/domain", "src/app", "src/infra"):
            (root / p).mkdir(parents=True)

        (root / "src/domain/order.py").write_text("import json\n")
        (root / "src/app/pay.ts").write_text("import { Order } from '../domain/order'\n")
        (root / "src/infra/db.py").write_text("from src.domain.order import Order\n")
        (root / "arch.md").write_text(TABLE)
        assert run_check(root / "arch.md", root) == 0
        (root / "src/domain/order.py").write_text("from src.infra.db import save\n")
        (root / "src/app/pay.ts").write_text("const db = require('../infra/db')\n")
        found, _ = check(parse(TABLE), root)
        assert len(found) == 2 and "'domain' imports layer 'infra'" in found[0] + found[1], found
        (root / "arch.md").write_text("# no table\n")
        assert run_check(root / "arch.md", root) == 1

        assert check(parse(TABLE.replace("src/app", "src/gone")), root)[0]
        assert table_only(parse(TABLE)) == ([], 0)
        assert len(table_only(parse(TABLE.replace("| nothing |", "| infra |")))[0]) == 3
        assert (
            product("src/a.ts")
            and product("package.json")
            and not product("README.md")
            and not product("node_modules/x/a.js")
        )
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) == 2 and a[0] == "fresh":
        sys.exit(fresh(a[1]))
    elif len(a) == 3 and a[0] == "check" and a[2] == "--plan":
        sys.exit(run_check(a[1], ".", plan=True))
    elif len(a) in (2, 3) and a[0] == "check":
        sys.exit(run_check(a[1], a[2] if len(a) == 3 else "."))
    else:
        sys.exit(
            "usage: arch.py check ARCHITECTURE.md [ROOT] | arch.py "
            "check ARCHITECTURE.md --plan | arch.py fresh ROOT"
        )
