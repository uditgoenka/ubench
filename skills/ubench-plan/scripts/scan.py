#!/usr/bin/env python3
"""Scanner. 'shape' reads code as a page and flags what is hard to read.
'security' reads a repo for known holes, leaked secrets and unsafe agent setups.
A clean scan is not a proof of safety: it only means no known pattern matched."""

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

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
    ".sh",
    ".vue",
    ".svelte",
}

SKIP = {
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    "vendor",
    "target",
    ".git",
    ".ubench",
    ".venv",
    "venv",
    ".next",
    "coverage",
}

HASH, DASH = {".py", ".rb", ".sh", ".pl", ".yml", ".yaml", ".toml", ".r"}, {".sql", ".lua", ".hs"}
KEYWORDS = {
    "if",
    "else",
    "elif",
    "for",
    "while",
    "return",
    "const",
    "let",
    "var",
    "def",
    "function",
    "class",
    "import",
    "from",
    "in",
    "not",
    "and",
    "or",
    "await",
    "async",
    "new",
    "try",
    "except",
    "catch",
    "finally",
    "throw",
    "raise",
    "with",
    "yield",
    "None",
    "True",
    "False",
    "null",
    "true",
    "false",
}
LOOKS_CODE = re.compile(
    r"^[\w.\[\]]+\s*[+\-*/]?=\s*\S|^(if|for|while|return|def"
    r"|class|import|from|const|let|var|function|await)\b.*[:;{)]$"
    r"|^[\w.]+\(.*\)\s*;?$|[;{}]$"
)

ELIDED = re.compile(
    r"(?i)(\.\.\.|…)\s*(rest|existing|remaining|same as|previous|unchanged)"
    r"|\b(rest of|remaining) (the )?(code|implementation|file|logic)\b"
)
LADDER = re.compile(
    r"^\s*(?:\}\s*)?(?:if|elif|else\s+if|elsif)\s*\(?\s*([\w.\[\]]+)\s*===?\s*(?:[\"'\d]|[A-Z_]{2,}\b)"
)
TERNARY = re.compile(r"\?\s*[^?:\s][^?:]*:[^?:]*\?\s*[^?:\s][^?:]*:|\bif\b.+\belse\b.+\bif\b.+\belse\b")
DEEP, WALL, WIDE, BLOCK = 5, 20, 110, 4
# a row of a data table: a lone bracket, or a line that opens with a text literal. It is not a step.
DATA = re.compile(r"""^(?:[\[({]+|[\])}]+,?|[\[({]*[rRfFbB]{0,2}["'].*)$""")


def comment(line, suffix):
    """The text of a comment-only line, or None when the line holds code."""
    mark = "--" if suffix in DASH else "//"
    if suffix in HASH:
        mark = "#"
    s = line.strip()
    return s[len(mark) :].strip() if s.startswith(mark) and not s.startswith("#!") else None


def words(text):
    return {w.lower() for w in re.findall(r"[A-Za-z][a-z]+|[A-Z]{2,}(?![a-z])", text)} - {
        "the",
        "an",
        "to",
        "of",
        "and",
    }


def alpha(lines):
    """Renames variables by first use, so a copied block with new names still matches.
    Calls and keywords stay."""
    seen = {}

    def swap(m):
        w, rest = m.group(0), m.string[m.end() :].lstrip()
        if w in KEYWORDS or rest.startswith("(") or m.string[: m.start()].endswith("."):
            return w
        return seen.setdefault(w, f"v{len(seen)}")

    return tuple(re.sub(r"[A-Za-z_]\w*", swap, l.strip()) for l in lines)


def shape(path):
    """One (kind, line, note) per finding. It measures layout only: no opinion on names or style."""
    suffix = path.suffix
    raw = path.read_text(errors="replace").expandtabs(4).splitlines()
    notes = [None if not l.strip() else comment(l, suffix) for l in raw]
    out, stack, deep, prev, wall, dead, ladder, starts = [], [], False, "", 0, 0, None, 0

    def close():
        if ladder and ladder[2] >= 4:
            out.append(
                (
                    "repetitive_structure",
                    ladder[3],
                    f"{ladder[2]} branches test '{ladder[0]}' against a value: use a lookup table",
                )
            )

    for n, line in enumerate(raw, 1):
        note = notes[n - 1]
        if not line.strip():
            wall, dead = 0, 0
            continue
        if not DATA.match(line.strip()):
            wall += 1
            starts = starts if wall > 1 else n
            if wall == WALL:
                out.append(("cramped_layout", starts, f"{WALL}+ lines with no blank line: group the steps"))
        width = len(line) - len(line.lstrip())
        while stack and stack[-1] >= width:
            stack.pop()

        stack.append(width)
        # ponytail: a wrapped call is told from a nested block by how the line above ends; a parser would be exact
        is_deep = len(stack) > DEEP and not prev.rstrip().endswith(("(", "[", ","))
        if is_deep and not deep:
            out.append(
                (
                    "deep_nesting",
                    n,
                    f"{len(stack) - 1} levels deep: return early or move the inner part to a helper",
                )
            )

        deep, prev = is_deep, line
        if note is not None:
            dead = dead + 1 if LOOKS_CODE.search(note) else 0
            nxt = raw[n] if n < len(raw) and notes[n] is None else ""
            if dead == 2:
                out.append(
                    ("comment_echo", n - 1, "commented-out code: delete it, git keeps the old version")
                )
            elif ELIDED.search(note):
                out.append(("comment_echo", n, "a comment stands in for code that was left out"))
            elif len(words(note)) >= 2 and words(note) <= words(nxt):
                out.append(("comment_echo", n, "the comment repeats the line below it"))
            continue

        dead = 0
        if (
            (len(line) > WIDE and "http" not in line)
            or (line.count(";") >= 3 and not re.match(r"\s*for\b", line))
            or TERNARY.search(line)
        ):
            out.append(("dense_line", n, "one line does too much: split it"))
        m = LADDER.match(line)
        if m and ladder and ladder[:2] == (m.group(1), width):
            ladder = (ladder[0], width, ladder[2] + 1, ladder[3])
        elif m:
            close()
            ladder = (m.group(1), width, 1, n)
        elif ladder and width <= ladder[1] and not re.match(r"\s*(\}|else\b)", line):
            close()
            ladder = None

    close()
    code = [(n, l) for n, l in enumerate(raw, 1) if l.strip() and notes[n - 1] is None]
    first, copies = {}, []
    for i in range(len(code) - BLOCK + 1):
        key = alpha([l for _, l in code[i : i + BLOCK]])
        if len(set(key)) < 3 or len("".join(key)) < 40:
            continue
        if key in first and i - first[key] >= BLOCK:
            copies.append(i)
        first.setdefault(key, i)

    for i in copies:
        if i - 1 in copies:
            continue

        origin = code[first[alpha([l for _, l in code[i : i + BLOCK]])]][0]
        note = f"same steps as the block at line {origin}: share one helper"
        out.append(("duplicate_block", code[i][0], note))
    return sorted(out, key=lambda f: f[1])


def shape_cmd(paths):
    files, found = [], []
    for p in map(Path, paths):
        if p.is_dir():
            files += [
                f
                for f in sorted(p.rglob("*"))
                if f.is_file() and f.suffix in CODE and not SKIP & set(f.parts)
            ]
        elif p.is_file():
            files.append(p)
        else:
            found.append(f"missing {p}")

    for f in files:
        found += [f"{kind} {f}:{n} {note}" for kind, n, note in shape(f)]
    if not files and not found:
        found.append("no files to scan (an empty scan is not a pass)")
    for f in found:
        print("PROBLEM", f)
    print(f"files: {len(files)}")
    print(f"shape problems: {len(found)}")
    return 1 if found else 0


RULES = [  # group, rule, severity, file kind, pattern, what to say. The line itself is never printed.
    (
        "code",
        "runs-data",
        "high",
        "code",
        r"(?<![.\w])eval\s*\(\s*[^)\s]|new\s+Function\s*\(",
        "runs data as code",
    ),
    (
        "code",
        "shell-string",
        "high",
        "code",
        r"shell\s*=\s*True|\bos\.system\s*\(|\bexec(Sync)?\s*\(\s*[\x60\"'][^)]*(\$\{|[\"']\s*\+)",
        "builds a shell command from a string: pass a list of arguments",
    ),
    (
        "code",
        "sql-string",
        "high",
        "code",
        (
            r"(?i)(?=.*\b(select|insert|update|delete)\b).*\.(execute"
            r"|executemany|query|raw|queryRawUnsafe|executeRawUnsafe)"
            r"\s*\(\s*(f[\"']|[\x60\"'][^)]*(\$\{|[\"']\s*\+|[\"']\s*%\s*\w))"
        ),
        "builds SQL from a string: use parameters",
    ),
    (
        "code",
        "raw-html",
        "medium",
        "code",
        r"[d]angerouslySetInnerHTML|\.innerHTML\s*=\s*[^\s\"'\x60;]|document\.write\s*\(|v-[h]tml=",
        "puts raw HTML on the page",
    ),
    (
        "code",
        "unsafe-load",
        "high",
        "code",
        r"\bpickle\.loads?\s*\(|\byaml\.load\s*\((?!.*Safe)|\bmarshal\.loads\s*\(|\bunserialize\s*\(",
        "loads data that can run code",
    ),
    (
        "code",
        "tls-off",
        "high",
        "code",
        (
            r"verify\s*=\s*False|rejectUnauthorized\s*:\s*false"
            r"|[N]ODE_TLS_REJECT_UNAUTHORIZED\W+0|InsecureSkipVerify\s*:\s*true"
        ),
        "turns certificate checks off",
    ),
    (
        "code",
        "weak-hash",
        "low",
        "code",
        r"(?i)\b(md5|sha1)\s*\(|createHash\s*\(\s*[\"'](md5|sha1)",
        "weak hash: fine for a checksum, never for a password or token",
    ),
    (
        "code",
        "unsigned-token",
        "high",
        "code",
        r"(?i)alg(orithm)?s?[\"']?\s*[:=]\s*\[?\s*[\"']none[\"']|verify_signature[\"']?\s*:\s*False",
        "accepts unsigned tokens",
    ),
    (
        "code",
        "cors-any",
        "medium",
        "code",
        (
            r"(?i)Access-Control-Allow-Origin[\"']?\s*[:,]\s*[\"']\*"
            r"|\borigin\s*:\s*[\"']\*[\"']|allow_origins\s*=\s*\[\s*[\"']\*"
        ),
        "lets every site call this API",
    ),
    (
        "code",
        "debug-on",
        "medium",
        "code",
        r"\bDEBUG\s*=\s*True\b|debug\s*=\s*True\s*\)",
        "debug mode shows internals to users",
    ),
    (
        "code",
        "cookie",
        "medium",
        "code",
        r"(?i)\b(httpOnly|secure)\s*:\s*false|SESSION_COOKIE_SECURE\s*=\s*False",
        "cookie can be read by scripts or sent over plain HTTP",
    ),
    (
        "code",
        "weak-random",
        "high",
        "code",
        (
            r"(?i)(?=.*(token|secret|passw|nonce|session"
            r"|otp)).*(Math\.random\s*\(|\brandom\.(random|randint|choice)\s*\()"
        ),
        "guessable random value used for a secret",
    ),
    ("secret", "cloud-key", "high", "any", r"\b(AKIA|ASIA)[0-9A-Z]{16}\b", "cloud access key in the file"),
    (
        "secret",
        "private-key",
        "high",
        "any",
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        "private key in the file",
    ),
    (
        "secret",
        "provider-token",
        "high",
        "any",
        (
            r"\bgh[pousr]_[A-Za-z0-9]{36,}|\bxox[baprs]-[A-Za-z0-9-]{10,}|\b[sr]k_live_[A-Za-z0-9]{16,}"
            r"|\bAIza[0-9A-Za-z_-]{35}\b|\bsk-[A-Za-z0-9_-]{20,}"
        ),
        "provider token in the file",
    ),
    (
        "secret",
        "written-secret",
        "medium",
        "any",
        r"(?i)\b\w*(password|passwd|secret|api_?key|token)\w*[\"']?\s*[:=]\s*[\"'][^\"'\s]{12,}[\"']",
        "a secret is written in the file",
    ),
    (
        "secret",
        "public-prefix",
        "high",
        "any",
        r"\b(NEXT_PUBLIC_|VITE_|REACT_APP_)\w*(SECRET|PRIVATE|PASSWORD|SERVICE_ROLE)",
        "this prefix ships the value to every browser",
    ),
    (
        "config",
        "remote-script",
        "high",
        "any",
        r"\b(curl|wget)\b[^|\n]*\|\s*(sudo\s+)?(ba|z)?sh\b",
        "runs a script straight from the network",
    ),
    (
        "config",
        "direction-marks",
        "high",
        "any",
        "[{}-{}{}-{}]".format(*tuple(map(chr, (0x202A, 0x202E, 0x2066, 0x2069)))),
        "hidden direction marks can make code read differently from how it runs",
    ),
    (
        "config",
        "container-root",
        "medium",
        "docker",
        r"^\s*USER\s+(root|0)\b|/var/run/docker\.sock",
        "container runs as root or holds the Docker socket",
    ),
    (
        "config",
        "image-unpinned",
        "low",
        "docker",
        r"^\s*(FROM|image:)\s+\S+:latest\b",
        "base image is not pinned",
    ),
    (
        "config",
        "ci-untrusted",
        "high",
        "ci",
        (
            r"[p]ull_request_target|\$\{\{\s*github\.(event\.(issue"
            r"|pull_request|comment|review)\.[\w.]*(title|body)|head_ref)"
        ),
        "workflow runs untrusted input next to repo secrets",
    ),
    (
        "config",
        "ci-wide",
        "medium",
        "ci",
        r"permissions:\s*write-all|uses:\s*[\w./-]+@(main|master)\s*$",
        "workflow has wide rights or runs an unpinned action",
    ),
    (
        "config",
        "pod-host",
        "high",
        "yaml",
        (
            r"privileged:\s*true|hostNetwork:\s*true|hostPID:\s*true"
            r"|allowPrivilegeEscalation:\s*true|runAsUser:\s*0\b"
        ),
        "container can reach the host",
    ),
    (
        "config",
        "infra-open",
        "medium",
        "tf",
        (
            r"cidr_blocks\s*=\s*\[\s*\"0\.0\.0\.0/0\"|acl\s*=\s*\"public-read"
            r"|publicly_accessible\s*=\s*true|encrypted\s*=\s*false"
        ),
        "resource is open to the internet or not encrypted",
    ),
    (
        "config",
        "web-server",
        "medium",
        "nginx",
        r"autoindex\s+on|ssl_protocols[^;]*(SSLv3|TLSv1(\.1)?(?![.\d]))|server_tokens\s+on",
        "lists folders, allows old TLS or shows the server version",
    ),
    (
        "agent",
        "no-asking",
        "high",
        "agent",
        (
            r"bypass[P]ermissions|dangerously-skip-[p]ermissions|dangerouslyDisableSandbox[\"']?\s*:\s*true"
            r"|approval_policy\s*=\s*[\"']never|danger-full-[a]ccess"
        ),
        "agent setup lets the agent act without asking",
    ),
    (
        "agent",
        "auto-approve",
        "high",
        "agent",
        r"\"(autoApprove|alwaysAllow)\"\s*:\s*\[\s*\"|enableAllProjectMcpServers\"\s*:\s*true",
        "agent setup approves tool calls without asking",
    ),
    (
        "agent",
        "open-shell",
        "medium",
        "agent",
        r"\"Bash(\(\*\)|\(:\*\))?\"",
        "agent setup allows any shell command",
    ),
    (
        "agent",
        "plain-secret",
        "high",
        "agent",
        (
            r"(?i)\"\w*(key|token|secret|password)\w*\"\s*:\s*\"(?!\$\{)[^\"$]{8,}\""
            r"|\"Authorization\"\s*:\s*\"Bearer\s+[\w.-]{16,}"
        ),
        "agent setup holds a secret in plain text: read it from the environment",
    ),
    (
        "agent",
        "plain-url",
        "medium",
        "agent",
        r"\"url\"\s*:\s*\"http://(?!localhost|127\.0\.0\.1|\[::1\])",
        "agent setup reaches a tool server over plain HTTP",
    ),
    (
        "agent",
        "injected-orders",
        "high",
        "agent",
        (
            r"(?i)ignore (all |any )?(previous|prior|above) instructions"
            r"|disregard (the|your) (system|previous)"
            r"|do not (tell|inform|mention to) the user"
        ),
        "text that tries to give the agent new orders",
    ),
    (
        "agent",
        "private-files",
        "medium",
        "agent",
        r"[i]d_rsa|\.aws/[c]redentials|/etc/[s]hadow|~/\.[s]sh/",
        "agent setup reaches for keys or credentials",
    ),
    (
        "agent",
        "hidden-text",
        "high",
        "agent",
        "[{}{}{}-{}{}-{}]".format(*tuple(map(chr, (0x200B, 0x200C, 0x2060, 0x2064, 0xE0000, 0xE007F)))),
        "invisible characters can hide orders from the reader",
    ),
    # --- from an external pentest of a live SaaS (Dec 2026) ---
    (
        "code",
        "regex-injection",
        "high",
        "code",
        r"\$reg[e]x\s*:\s*(?!.*\bcompil[e]\b)[^;\n]*\+|\$reg[e]x\s*:[^;\n]*\b(r[e]q|params|b[o]dy|query)\b",
        "user input flows into a $regex query without escaping; one unmet bracket scans every record",
    ),
    (
        "code",
        "ssrf-url",
        "high",
        "code",
        r"f[e]tch\s*\(\s*['\"]https?://(127\.|10\.|192\.168\.|169\.254\.|localhost)|\b(0\.0\.0\.0|\[::1\]|169\.254\.169\.254)\b.*\b(f[e]tch|g[e]t|request|op[e]n)\b",
        "a fetcher can reach loopback, RFC1918 or link-local (metadata) addresses; block private ranges",
    ),
    (
        "code",
        "invite-no-token",
        "high",
        "code",
        r"(invitation[s]?|invite[s]?)/.*\b(findOn[e]|find\()|@G[e]t\(\s*['\"][^'\"]*invitation[s]?",
        "an invite/consent endpoint reachable without a token leaks roles and org names",
    ),
    (
        "code",
        "no-rate-limit",
        "medium",
        "code",
        r"^\s*//\s*(rate.?limit|thr[o]ttle)|thr[o]ttle\s*[:=]\s*(false|null|0)\b|rateLi[m]it\s*\(\s*\)\s*;?\s*//\s*disabled",
        "an auth-adjacent path with rate limiting removed or absent; per-account counters with lockout",
    ),
    (
        "code",
        "unvalidated-redirect",
        "medium",
        "code",
        r"r[e]direct\((r[e]q\.query|r[e]q\.body|s[e]archParams\.get|r[e]quest\.query)",
        "a redirect target taken straight from the request; validate against an allowlist first",
    ),
    (
        "oauth",
        "open-registration",
        "high",
        "code",
        r"(auth|o[a]uth).*/r[e]gister|r[e]gisterCli[e]nt\s*\(|\bclientR[e]gistration\b",
        "OAuth client registration reached without a session; require an existing session plus redirect-host allowlist",
    ),
    (
        "oauth",
        "scope-grab",
        "high",
        "code",
        r"sco[p]e[s]?\s*[:=]\s*['\"][^'\"]*(d[e]structive|financial|a[d]min|all)[^'\"]*['\"]",
        "a client requests scopes beyond its need; ask for the least scope and justify each",
    ),
    (
        "config",
        "csp-inline",
        "medium",
        "code",
        r"script-sr[c][^;\n]*unsafe-inlin[e]|script-sr[c][^;\n]*'unsafe-[e]val'",
        "nonce-less CSP with unsafe-inline; hash or nonce every page instead",
    ),
    (
        "config",
        "cors-reflect-origin",
        "medium",
        "code",
        r"[A]ccess-Control-Allow-Origin[^;\n]*r[e]q\.(h[e]aders|g[e]t)|(?:s[e]tH[e]ader|h[e]ader)\(\s*['\"][A]ccess-Control-Allow-Origin['\"]\s*,\s*(origin|r[e]q\.h[e]aders)",
        "CORS reflecting the request origin; any web origin reads authenticated responses",
    ),
]

RULES = [(g, r, s, k, re.compile(p), m) for g, r, s, k, p, m in RULES]
NOT_SECRET = re.compile(
    r"(?i)your|xxx|example|change|placeholder|dummy|\$\{|<|process\.env|os\.environ|\*\*\*"
)
AGENT_DIRS = {".claude", ".codex", ".cursor", ".agents", ".gemini", "skills", "agents"}
AGENT_FILES = {".mcp.json", "mcp.json", "CLAUDE.md", "AGENTS.md", "SKILL.md", "GEMINI.md"}
LOCKS = {
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "Cargo.lock",
    "poetry.lock",
    "uv.lock",
    "bun.lock",
}
ENV = re.compile(r"^\.env(\.(?!example$|sample$|template$|dist$).+)?$")
RANK = {"high": 0, "medium": 1, "low": 2}


def kinds(rel):
    p, low = Path(rel), rel.lower()
    k = {"any"}
    k |= {"code"} if p.suffix in CODE else set()
    k |= {"agent"} if AGENT_DIRS & set(p.parts) or p.name in AGENT_FILES or p.suffix == ".mdc" else set()
    k |= (
        {"docker"}
        if "dockerfile" in low or "docker-compose" in low or p.name.startswith("compose.")
        else set()
    )
    k |= {"yaml"} if p.suffix in {".yml", ".yaml"} else set()
    k |= {"ci"} if ".github" in p.parts and "yaml" in k else set()
    k |= {"tf"} if p.suffix == ".tf" else set()
    k |= {"nginx"} if "nginx" in low or p.suffix == ".conf" else set()
    return k


def unpinned(text):
    """Tool servers started through a package runner with no version.
    The next publish runs on this machine."""
    try:
        todo, out = [json.loads(text)], []
    except ValueError:
        return []
    while todo:
        x = todo.pop()
        if isinstance(x, dict):
            if x.get("command") in ("npx", "bunx", "pnpx", "uvx") and isinstance(x.get("args"), list):
                pkg = next((a for a in x["args"] if isinstance(a, str) and not a.startswith("-")), None)
                out += [pkg] if pkg and not re.search(r".(@|==)\d", pkg) else []
            todo += list(x.values())
        elif isinstance(x, list):
            todo += x
    return out


def scan_text(rel, text):
    """Findings for one file as (severity, group/rule, file, line, message, key)."""
    k, out, lines = kinds(rel), [], text.splitlines()

    def add(sev, name, n, msg):
        line = lines[n - 1].strip() if lines else ""
        if not re.search(r"ubench-ignore:\s*\w", line):
            out.append(
                (sev, name, rel, n, msg, hashlib.sha256(f"{name}|{rel}|{line}".encode()).hexdigest()[:16])
            )

    for n, line in enumerate(lines, 1):
        for group, rule, sev, kind, rx, msg in RULES:
            if kind in k and rx.search(line) and not (rule == "written-secret" and NOT_SECRET.search(line)):
                add(sev, f"{group}/{rule}", n, msg)
    if "agent" in k and rel.endswith(".json"):
        for pkg in unpinned(text):
            add(
                "medium",
                "agent/unpinned-server",
                next((n for n, l in enumerate(lines, 1) if pkg in l), 1),
                "agent setup runs a tool server with no pinned version",
            )
    if Path(rel).name.lower().startswith("dockerfile") and not re.search(
        r"(?m)^\s*USER\s+(?!root|0\b)\S", text
    ):
        add("low", "config/container-root", 1, "no USER line: the container runs as root")
    return out


def env_leak(rel):
    row = ("high", "secret/env-committed", rel, 1, "an env file is committed")
    return [(*row, hashlib.sha256(rel.encode()).hexdigest()[:16])]


def security(root, flags):
    root = Path(root)
    if not root.is_dir():
        sys.exit(f"not a folder: {root}")
    git = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, check=False)
    tracked = set(git.stdout.splitlines()) if git.returncode == 0 else set()
    found, files = [], 0

    for here, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for name in sorted(names):
            f = Path(here, name)
            rel = str(f.relative_to(root))

            if ENV.match(name):  # a local env file is meant to hold secrets; a committed one is the leak
                found += env_leak(rel) if rel in tracked else []
                continue

            if (
                name in LOCKS
                or name.endswith((".min.js", ".map"))
                or f.is_symlink()
                or f.stat().st_size > 1_000_000
            ):
                continue
            data = f.read_bytes()
            if b"\0" in data[:4096]:
                continue
            files += 1
            found += scan_text(rel, data.decode("utf-8", errors="replace"))

    base = root / ".ubench" / "security-baseline.json"
    if "--write-baseline" in flags:
        base.parent.mkdir(exist_ok=True)
        base.write_text(json.dumps(sorted({f[5] for f in found}), indent=1))
        print(
            f"baseline written: {len(found)} old findings. They "
            f"still need a fix; only new ones count from now on."
        )
        return 0
    old = set(json.loads(base.read_text())) if "--baseline" in flags and base.is_file() else set()
    new = sorted((f for f in found if f[5] not in old), key=lambda f: (RANK[f[0]], f[2], f[3]))
    for sev, name, rel, n, msg, _ in new:
        print(f"PROBLEM {sev} {name} {rel}:{n} {msg}")
    if not files:
        print("PROBLEM no files scanned (an empty scan is not a pass)")
    print(f"files: {files}  in baseline: {len(found) - len(new)}")
    print(f"security problems: {len(new) + (not files)}")
    return 1 if new or not files else 0


def self_test():
    with tempfile.TemporaryDirectory() as d:
        bad = [
            "def f(a, kind):",
            "    # x = old(a)",
            "    # y = older(a)",
            "    if a:",
            "        for i in a:",
            "            if i:",
            "                while i:",
            "                    if i > 2:",
            "                        i -= 1",
        ]
        bad += [f'    {"el" if n else ""}if kind == "{c}":\n        return {n}' for n, c in enumerate("abcd")]

        for name in ("total", "other"):
            bad += [
                f"    {name} = load(a)",
                f"    {name} = trim({name})",
                f"    {name} = sort({name})",
                f"    {name} = pack({name})",
                f"    save({name})",
            ]
            bad += ["    print('gap')"] * 4

        Path(d, "bad.py").write_text("\n".join(bad) + "\n")
        got = {k for k, _, _ in shape(Path(d, "bad.py"))}
        assert got == {
            "deep_nesting",
            "comment_echo",
            "repetitive_structure",
            "duplicate_block",
            "cramped_layout",
        }, got
        Path(d, "ok.ts").write_text("function f(a?: string, b?: number) {\n  return a ? 1 : 2\n}\n")

        assert shape(Path(d, "ok.ts")) == [] and shape_cmd([str(Path(d, "gone.py"))]) == 1
        key = "AK" + "IA" + "Q" * 16
        hits = scan_text("src/app.js", f"const k = '{key}'\nrun(ev" + "al(input))\nmodel.ev" + "al()\n")
        assert [h[1] for h in hits] == ["secret/cloud-key", "code/runs-data"], hits
        assert scan_text("a.py", "run(c, shell" + "=True)  # ubench-ignore: fixed list\n") == []
        assert scan_text("README.md", "run(c, shell" + "=True)\n") == [], "prose is not code"
        assert [
            h[1] for h in scan_text(".mcp.json", '{"x": {"command": "npx", "args": ["-y", "some-server"]}}')
        ] == ["agent/unpinned-server"]
        assert scan_text(".mcp.json", '{"x": {"command": "npx", "args": ["-y", "some-server@1.2.0"]}}') == []
        assert [h[1] for h in scan_text("a.py", "x = 1  # " + chr(0x202E) + "\n")] == [
            "config/direction-marks"
        ]
        Path(d, "table.py").write_text("ROWS = [\n" + '    ("a", r"b"),\n' * 30 + "]\n")
        assert shape(Path(d, "table.py")) == [], "a data table is not a wall of steps"
        Path(d, "table.py").unlink()
        Path(d, "bad.py").unlink()
        assert security(d, []) == 0
        mine = Path(__file__).read_text()
        assert scan_text("skills/x/scripts/scan.py", mine) == [], "the rule table must not match itself"
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) >= 2 and a[0] == "shape":
        sys.exit(shape_cmd(a[1:]))
    elif len(a) >= 2 and a[0] == "security" and set(a[2:]) <= {"--baseline", "--write-baseline"}:
        sys.exit(security(a[1], a[2:]))
    else:
        sys.exit(
            "usage: scan.py shape FILE_OR_FOLDER... | scan.py security ROOT [--baseline | --write-baseline]"
        )
