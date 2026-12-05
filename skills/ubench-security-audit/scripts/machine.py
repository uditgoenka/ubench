#!/usr/bin/env python3
"""State table checker. Reads '## Machine: Name' sections from a markdown file,
finds holes in each table, and can write a TLA+ starter model from one."""

import re
import sys
import tempfile
from pathlib import Path


def parse(text):
    machines, cur = [], None
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"^#+\s*Machine:\s*(\w+)", s)
        if m:
            cur = {"name": m.group(1), "start": "", "end": [], "stored": None, "moves": []}
            machines.append(cur)
            continue
        if cur is None:
            continue

        m = re.match(r"^(start|end|stored):\s*(.*)$", s)
        if m:
            vals = [v.strip() for v in m.group(2).split(",") if v.strip()]
            if m.group(1) == "start":
                cur["start"] = vals[0] if vals else ""
            else:
                cur[m.group(1)] = vals
            continue
        c = [x.strip() for x in s.strip("|").split("|")]
        if s.startswith("|") and len(c) == 4 and c[0].lower() != "from" and not set(c[0]) <= set("-: "):
            cur["moves"].append(tuple(c))
    return machines


def reach(start, moves):
    seen, todo = {start}, [start]
    while todo:
        here = todo.pop()
        for f, _, _, t in moves:
            if f == here and t not in seen:
                seen.add(t)
                todo.append(t)
    return seen


def check(m):
    out, moves, end = [], m["moves"], set(m["end"])
    if not moves:
        return ["no moves in the table"]
    states = {m["start"]} | {f for f, _, _, _ in moves} | {t for _, _, _, t in moves}
    if not m["start"]:
        out.append("no 'start:' line")
    if not end:
        out.append("no 'end:' line (write 'end: none' only for a machine that never finishes)")

    end.discard("none")
    out += [f"end state '{s}' is not in the table" for s in sorted(end - states)]
    if m["start"]:
        out += [
            f"state '{s}' cannot be reached from start" for s in sorted(states - reach(m["start"], moves))
        ]
    for s in sorted(states):
        exits = [mv for mv in moves if mv[0] == s]
        if s in end and exits:
            out.append(f"end state '{s}' has a move out")
        if s not in end and not exits:
            out.append(f"state '{s}' has no move out and is not an end state")
        if end and s not in end and exits and not (reach(s, moves) & end):
            out.append(f"state '{s}' can never reach an end state")

    keys = [mv[:3] for mv in moves]
    out += [
        f"two rows for the same trigger: {' / '.join(k)}"
        for k in sorted({k for k in keys if keys.count(k) > 1})
    ]
    if m["stored"] is None:
        out.append("no 'stored:' line. List every value really stored today, or 'stored: none yet'")
    elif m["stored"] != ["none yet"]:
        out += [f"stored value '{s}' has no row in the table" for s in sorted(set(m["stored"]) - states)]
    return out


def tla(m):
    moves = m["moves"]
    states = sorted({m["start"]} | {f for f, _, _, _ in moves} | {t for _, _, _, t in moves})
    acts = [
        f'Move{i} == state = "{f}" /\\ state\' = "{t}"  \\* {e}' + (f" [{g}]" if g else "")
        for i, (f, e, g, t) in enumerate(moves, 1)
    ]

    body = (
        "\n".join(
            [
                f"---- MODULE {m['name']} ----",
                "\\* Starter only. Add the data each guard reads and a second actor before you trust a pass.",
                "VARIABLE state",
                "States == {" + ", ".join(f'"{s}"' for s in states) + "}",
                f'Init == state = "{m["start"]}"',
                *acts,
                "Next == " + " \\/ ".join(f"Move{i}" for i in range(1, len(moves) + 1)),
                "Spec == Init /\\ [][Next]_state",
                "TypeOK == state \\in States",
                "====",
            ]
        )
        + "\n"
    )
    return body, "SPECIFICATION Spec\nINVARIANT TypeOK\nCHECK_DEADLOCK FALSE\n"


def run_check(path):
    machines = parse(Path(path).read_text())
    total = 0 if machines else 1
    if not machines:
        print("PROBLEM no '## Machine: Name' section found")
    for m in machines:
        found = check(m)
        total += len(found)
        print(f"{m['name']}: {len(m['moves'])} moves, {len(found)} problem(s)")
        for f in found:
            print(f"  PROBLEM {f}")
    rows = [mv for m in machines for mv in m["moves"]]
    guessed = sum(mv[2].lower().startswith("inferred") for mv in rows)
    if guessed:
        print(f"inferred rows: {guessed} of {len(rows)} (not read from code: confirm each with a test)")
    print(f"machine problems: {total}")
    return 1 if total else 0


GOOD = """## Machine: Order
start: draft
end: paid, cancelled
stored: draft, sent, paid
| from | event | guard | to |
|---|---|---|---|
| draft | send | has items | sent |
| sent | pay | | paid |
| sent | cancel | | cancelled |
"""


def self_test():
    good = parse(GOOD)[0]
    assert check(good) == [], check(good)
    bad = parse(
        GOOD.replace("| sent | pay | | paid |", "| sent | pay | | held |\n| lost | x | | paid |").replace(
            "stored: draft, sent, paid", "stored: draft, old_value"
        )
    )[0]
    found = " ".join(check(bad))
    for want in ("'lost' cannot be reached", "'held' has no move out", "'old_value' has no row"):
        assert want in found, (want, found)
    model, cfg = tla(good)
    assert 'Init == state = "draft"' in model and "SPECIFICATION Spec" in cfg
    with tempfile.TemporaryDirectory() as d:
        Path(d, "m.md").write_text(GOOD)
        assert run_check(Path(d, "m.md")) == 0
        Path(d, "m.md").write_text("# nothing\n")
        assert run_check(Path(d, "m.md")) == 1
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) == 2 and a[0] == "check":
        sys.exit(run_check(a[1]))
    elif len(a) == 4 and a[0] == "tla":
        hit = [m for m in parse(Path(a[1]).read_text()) if m["name"] == a[2]]
        if not hit:
            sys.exit(f"no machine named {a[2]}")
        model, cfg = tla(hit[0])
        Path(a[3]).mkdir(parents=True, exist_ok=True)
        Path(a[3], a[2] + ".tla").write_text(model)
        Path(a[3], "fixed.cfg").write_text(cfg)
        print(f"wrote {a[3]}/{a[2]}.tla and fixed.cfg")
    else:
        sys.exit("usage: machine.py check FILE.md | machine.py tla FILE.md NAME OUTDIR")
