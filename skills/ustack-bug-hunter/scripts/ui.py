#!/usr/bin/env python3
"""Source checks for screens: react health and generated-looking UI, each as a score out of 100."""

import re
import sys
import tempfile
from pathlib import Path

SKIP = {"node_modules", ".git", "dist", "build", ".next", "out", "coverage", "vendor", ".turbo", ".cache"}
JSX = {".tsx", ".jsx"}
JS = JSX | {".ts", ".js", ".mjs"}
MARKUP = JSX | {".html", ".vue", ".svelte", ".astro"}
STYLE = {".css", ".scss"}
COST = {"high": 10, "medium": 4, "low": 1}
IGNORE = re.compile(r"ustack-ignore:\s*\w")
CALM = re.compile(r"prefers-reduced-motion|motion-reduce|motion-safe|useReducedMotion")
MOVES = re.compile(r"@keyframes|\banimation:|\banimate-\w+|scroll-behavior:\s*smooth")
CODE_MARKS = re.compile(r"[=;(){}]|^\s*(import|export|const|let|var|return)\b|^\s*(//|/\*|\*)")
EFFECT = re.compile(r"\buse(?:Layout)?Effect\(")
TAG = re.compile(r"<(img|iframe|a|div|span|html)\b")

LINE_ROWS = [  # mode, rule, severity, file kinds, pattern, what to say
    (
        "react",
        "state/async-effect",
        "high",
        "js",
        r"\buse(Layout)?Effect\(\s*async\b",
        "the effect callback is async, so its cleanup is lost: call an async function inside it",
    ),
    (
        "react",
        "state/index-key",
        "medium",
        "jsx",
        r"\bkey=\{\s*(i|idx|index)\s*\}",
        "the list key is the position: rows keep the wrong state after a reorder",
    ),
    (
        "react",
        "state/random-key",
        "high",
        "jsx",
        r"\bkey=\{[^}]*(Math\.random|Date\.now|randomUUID)\(",
        "the list key changes on every render: every row is rebuilt",
    ),
    (
        "react",
        "state/eager-start",
        "low",
        "js",
        r"\buseState\(\s*(new [A-Z]\w*\(|JSON\.parse\(|localStorage\.)",
        "the start value is computed on every render: pass a function",
    ),
    (
        "react",
        "render/leaked-count",
        "medium",
        "jsx",
        r"\{\s*[\w.?]+\.length\s*&&",
        "a count of 0 renders as the text 0: compare with > 0",
    ),
    (
        "react",
        "legacy/lifecycle",
        "medium",
        "js",
        r"^\s*(componentWillMount|componentWillReceiveProps|componentWillUpdate)\s*\(",
        "a removed lifecycle method",
    ),
    (
        "react",
        "legacy/root-call",
        "medium",
        "js",
        r"\bReactDOM\.(render|hydrate)\(|\bfindDOMNode\(",
        "a removed root or DOM call",
    ),
    (
        "react",
        "safety/raw-html",
        "high",
        "jsx",
        r"dangerouslySet" + "InnerHTML",
        "raw HTML is set: prove the value is cleaned, or render text",
    ),
    (
        "react",
        "safety/key-in-storage",
        "high",
        "js",
        r"(?i)(local|session)Storage\.setItem\([^)]*(token|jwt|secret|password)",
        "a login secret is kept where any script can read it",
    ),
    (
        "react",
        "size/whole-library",
        "medium",
        "js",
        r"import\s+(_|\*\s+as\s+\w+|moment)\s+from\s+[\"'](lodash|moment)[\"']",
        "the whole library is imported: import the one function",
    ),
    (
        "react",
        "speed/deep-copy",
        "low",
        "js",
        r"JSON\.parse\(\s*JSON\.stringify\(",
        "a copy through text: use structuredClone",
    ),
    (
        "react",
        "speed/blocking-write",
        "medium",
        "js",
        r"\bdocument\.wri" + r"te\(",
        "a blocking write to the page",
    ),
    (
        "react",
        "a11y/tab-order",
        "medium",
        "markup",
        r"tabIndex=\{\s*[1-9]|tabindex=[\"'][1-9]",
        "a positive tab index breaks the keyboard order",
    ),
    (
        "react",
        "a11y/zoom-off",
        "high",
        "markup",
        r"user-scalable\s*=\s*(no|0)\b|maximum-scale\s*=\s*1(\.0)?\b",
        "zoom is switched off",
    ),
    (
        "slop",
        "look/gradient-text",
        "medium",
        "markup+style",
        r"\bbg-clip-text\b|background-clip:\s*text",
        "gradient text: carry emphasis with weight or size",
    ),
    (
        "slop",
        "look/default-gradient",
        "medium",
        "markup",
        r"\bfrom-(purple|violet|indigo|fuchsia)-\d+\b.*\bto-(blue|pink|indigo|purple|cyan|violet)-\d+",
        "the default purple gradient: use the design system's colours",
    ),
    (
        "slop",
        "look/stacking-war",
        "low",
        "markup+style",
        r"\bz-\[?9{3,}\b|z-index:\s*9{3,}",
        "a huge z-index: use the layer scale",
    ),
    (
        "slop",
        "look/side-bar",
        "low",
        "markup",
        r"\bborder-l-[248]\b.*\brounded|\brounded.*\bborder-l-[248]\b",
        "a bar down one side of a rounded box: use a full border, a tint or a label",
    ),
    (
        "slop",
        "look/attention-loop",
        "low",
        "markup",
        r"\banimate-(bounce|ping)\b",
        "an endless attention loop with no reason",
    ),
    (
        "slop",
        "type/tiny-text",
        "medium",
        "markup+style",
        r"\btext-\[(\d|1[01])px\]|font-size:\s*(\d|1[01])px",
        "text under 12px",
    ),
    (
        "slop",
        "type/justified",
        "low",
        "markup+style",
        r"\btext-justify\b|text-align:\s*justify",
        "justified text leaves rivers of space",
    ),
    (
        "slop",
        "motion/animate-everything",
        "medium",
        "markup+style",
        r"\btransition-all\b|\btransition(-property)?:\s*all\b",
        "every property is animated: name the ones that change",
    ),
    (
        "slop",
        "motion/layout-animation",
        "medium",
        "markup+style",
        (
            r"\btransition-\[(width|height|top|left|margin|padding)"
            r"|\btransition(-property)?:\s*(width|height|top|left|margin|padding)\b"
        ),
        "a layout property is animated: animate transform or opacity",
    ),
    (
        "slop",
        "theme/raw-colour",
        "medium",
        "markup",
        r"\b(bg|text|border|ring|fill|stroke|from|to|via|shadow)-\[#[0-9a-fA-F]{3,8}\]",
        "a colour outside the design tokens",
    ),
    (
        "slop",
        "a11y/focus-hidden",
        "high",
        "markup",
        r"^(?!.*\bfocus(-visible|-within)?:).*\boutline-none\b",
        "the focus outline is removed and nothing replaces it",
    ),
    (
        "slop",
        "fit/fixed-width",
        "medium",
        "markup+style",
        r"\b(min-)?w-\[\d{4,}px\]|(?<![-\w])(min-)?width:\s*\d{4,}px",
        "a fixed width wider than a phone or tablet",
    ),
    (
        "slop",
        "words/placeholder",
        "high",
        "markup",
        r"(?i)lorem ipsum|\[(company|your|product) name\]|\bjohn doe\b|\bjane doe\b",
        "placeholder text is left in the screen",
    ),
]
KINDS = {"jsx": JSX, "js": JS, "markup": MARKUP, "style": STYLE, "markup+style": MARKUP | STYLE}
LINE_RULES = [(m, r, s, KINDS[k], re.compile(p), t) for m, r, s, k, p, t in LINE_ROWS]
TEXT_ROWS = [  # checked on visible words only, never on code
    (
        "words/stock-claim",
        "medium",
        (
            r"(?i)\b(seamless(ly)?|effortless(ly)?|cutting-edge|game-chang\w+|world-class"
            r"|best-in-class|next-generation|supercharge|unleash|state-of-the-art|unparalleled)\b"
        ),
        "a claim that fits any product: say the fact it stands for",
    ),
    (
        "words/stock-line",
        "medium",
        (
            r"(?i)in today's fast-paced|say goodbye to|join thousands of|trusted by teams worldwide"
            r"|look no further|at your fingertips|in just a few clicks|ready to transform|unlock the power"
        ),
        "a stock line: write what this product does",
    ),
    ("look/emoji-icon", "low", "[\U0001f300-\U0001faff\u2600-\u27bf]", "an emoji stands in for an icon"),
]
TEXT_RULES = [(r, s, re.compile(p), t) for r, s, p, t in TEXT_ROWS]
PAIRS = [  # what an effect starts, what must stop it
    (r"\.addEventListener\(", r"\.removeEventListener\(", "a listener"),
    (r"\bsetInterval\(", r"\bclearInterval\(", "a timer"),
    (r"\bnew \w*Observer\(", r"\.disconnect\(", "an observer"),
    (r"\brequestAnimationFrame\(", r"\bcancelAnimationFrame\(", "a frame loop"),
]


def balanced(text, start, opener, closer):
    """End index of the bracket group that opens at start - 1, quotes skipped."""
    depth, i, quote = 1, start, ""
    while i < len(text) and depth:
        c = text[i]
        if quote:
            quote = "" if c == quote and text[i - 1] != "\\" else quote
        elif c in "\"'" + chr(96):
            quote = c
        elif c == opener:
            depth += 1
        elif c == closer:
            depth -= 1
        i += 1
    return i


def tag_end(text, start):
    """End index of a tag that opens at start: a > inside braces or quotes does not close it."""
    depth, i, quote = 0, start, ""
    while i < len(text):
        c = text[i]
        if quote:
            quote = "" if c == quote else quote
        elif c in "\"'":
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c == ">" and depth <= 0 and text[i - 1] != "=":
            return i + 1
        i += 1
    return i


def tag_finding(name, tag):
    has = lambda rx: re.search(rx, tag)
    if "{..." in tag:
        return None
    if name == "img" and not has(r"\balt="):
        return ("a11y/image-no-text", "high", "an image with no alt text")
    if name == "iframe" and not has(r"\btitle="):
        return ("a11y/frame-no-title", "medium", "a frame with no title")
    if name in ("div", "span") and has(r"\bonClick=") and not has(r"\brole=|\bonKey(Down|Up|Press)="):
        return (
            "a11y/click-no-keys",
            "high",
            "a click on a plain box: use a button, or add a role and key handling",
        )
    if name == "a" and has(r"target=[\"']_blank[\"']") and not has(r"\brel="):
        return ("safety/new-tab-opener", "medium", "a new tab with no rel: add noopener")
    if name == "a" and has(r"\bonClick=") and not has(r"\bhref="):
        return ("a11y/link-no-target", "medium", "a link with no href: use a button")
    if name == "html" and not has(r"\blang="):
        return ("a11y/page-no-language", "medium", "the page does not name its language")
    return None


def react_blocks(text):
    """Findings that need more than one line: tags and effects, as (rule, severity, line, message)."""
    out, line = [], lambda i: text.count("\n", 0, i) + 1
    for m in TAG.finditer(text):
        start = text.rfind("\n", 0, m.start()) + 1
        if re.match(r"\s*(//|\*|/\*)", text[start : m.start()]):
            continue  # a tag named in a comment is not a tag
        got = tag_finding(m.group(1), text[m.start() : tag_end(text, m.end())])
        if got:
            out.append((got[0], got[1], line(m.start()), got[2]))
    for m in EFFECT.finditer(text):
        body = text[m.end() : balanced(text, m.end(), "(", ")")]
        for start, stop, what in PAIRS:
            if re.search(start, body) and not re.search(stop, body):
                out.append(
                    (
                        "state/effect-no-cleanup",
                        "high",
                        line(m.start()),
                        f"the effect starts {what} and never stops it",
                    )
                )
    return out


def visible(line):
    """The words a user reads on this line, or '' when the line is code."""
    rest = re.sub(r"<[^>]*>|\{[^{}]*\}", " ", line)
    return "" if CODE_MARKS.search(rest) else rest


def scan_text(mode, rel, text):
    """Findings for one file as (severity, rule, file, line, message), plus the count ignored."""
    ext, lines, raw = Path(rel).suffix, text.splitlines(), []
    for n, ln in enumerate(lines, 1):
        raw += [(s, r, n, t) for m, r, s, k, rx, t in LINE_RULES if m == mode and ext in k and rx.search(ln)]
        if mode == "slop" and ext in MARKUP and visible(ln).strip():
            raw += [(s, r, n, t) for r, s, rx, t in TEXT_RULES if rx.search(visible(ln))]
    if mode == "react" and ext in MARKUP | JS:
        raw += [(s, r, n, t) for r, s, n, t in react_blocks(text)]
    if mode == "slop":
        bare = (
            re.search(r"outline:\s*(none|0)\b", text)
            if ext in STYLE and "focus-visible" not in text
            else None
        )
        if bare:
            raw.append(
                (
                    "high",
                    "a11y/focus-hidden",
                    text.count("\n", 0, bare.start()) + 1,
                    "the focus outline is removed and nothing replaces it",
                )
            )
        if len(re.findall(r"\bbackdrop-blur", text)) >= 4:
            raw.append(("low", "look/glass-everywhere", 1, "blur on four or more surfaces in one file"))

    note = lambda l: re.match(r"\s*(//|/\*|\*|#|<!--|\{/\*)", l)
    above = lambda n: n > 1 and note(lines[n - 2]) and IGNORE.search(lines[n - 2])
    quiet = lambda n: IGNORE.search(lines[n - 1]) or above(n)
    data = lambda r, n: r == "safety/raw-html" and "ld+json" in "".join(lines[max(n - 4, 0) : n])
    raw = [f for f in raw if not data(f[1], f[2])]  # structured data for search engines is not page HTML
    kept = [(s, r, rel, n, t) for s, r, n, t in raw if not quiet(n)]
    return kept, len(raw) - len(kept)


def files(root, exts):
    return sorted(
        p for p in Path(root).rglob("*") if p.suffix in exts and p.is_file() and not SKIP & set(p.parts)
    )


def uses_react(root):
    return any(
        re.search(r'"(react|preact|next)"\s*:', p.read_text(errors="replace"))
        for p in Path(root).rglob("package.json")
        if not SKIP & set(p.parts)
    )


def run(mode, root):
    todo = files(root, JS | MARKUP if mode == "react" else MARKUP | STYLE)
    if not todo or (mode == "react" and not uses_react(root)):
        print(f"{mode}: nothing to score here")
        return 0
    found, ignored, texts = [], 0, {}
    for p in todo:
        rel = str(p.relative_to(root))
        texts[rel] = p.read_text(errors="replace")
        got, skipped = scan_text(mode, rel, texts[rel])
        found, ignored = found + got, ignored + skipped

    moving = [r for r, t in texts.items() if MOVES.search(t)]
    if mode == "slop" and moving and not any(CALM.search(t) for t in texts.values()):
        found.append(
            ("medium", "motion/no-calm-mode", moving[0], 1, "motion with no reduced-motion rule anywhere")
        )
    for sev, rule, rel, n, msg in sorted(found, key=lambda f: (-COST[f[0]], f[2], f[3])):
        print(f"{sev:6} {rule:26} {rel}:{n}  {msg}")

    name = "react" if mode == "react" else "ui"
    print(f"files: {len(todo)}, ignored with a reason: {ignored}")
    print(f"{name} problems: {len(found)}")
    print(f"{name} score: {max(0, 100 - sum(COST[f[0]] for f in found))}/100")
    return 1 if found else 0


def self_test():
    rules = lambda mode, rel, text: [f[1] for f in scan_text(mode, rel, text)[0]]
    bad = "useEffect(() => {\n  window.addEventListener('x', f)\n}, [])\nconst a = <img src={s} />\n"
    assert rules("react", "a.tsx", bad) == ["a11y/image-no-text", "state/effect-no-cleanup"]
    good = bad.replace("}, [])", "  return () => window.removeEventListener('x', f)\n}, [])")
    good = good.replace("<img src={s} />", '<img src={s} alt="" onLoad={() => go(1 > 0)} />')
    assert rules("react", "a.tsx", good) == []

    assert rules("react", "a.tsx", "<div onClick={go}>x</div>\n") == ["a11y/click-no-keys"]
    assert scan_text("react", "a.tsx", "{/* ustack-ignore: decorative */}\n<img src={s} />\n") == ([], 1)
    assert rules("slop", "a.tsx", "<p>\n  A seamless way to work\n</p>\n") == ["words/stock-claim"]
    assert rules("slop", "a.tsx", "const seamless = join(a, b)\n") == [], "code is not copy"
    assert rules("slop", "a.css", "a { outline: none }\n") == ["a11y/focus-hidden"]
    assert rules("slop", "a.css", "a { outline: none }\na:focus-visible { outline: 2px solid }\n") == []
    assert rules("slop", "a.tsx", '<a className="outline-none focus-visible:ring-2">x</a>\n') == []

    with tempfile.TemporaryDirectory() as d:
        Path(d, "a.tsx").write_text(bad)
        assert run("react", d) == 0, "no package file names react, so there is nothing to score"
        Path(d, "package.json").write_text('{"dependencies": {"react": "19.0.0"}}')
        assert run("react", d) == 1
        Path(d, "a.tsx").write_text(good)
        assert run("react", d) == 0 and run("slop", d) == 0
    print("self-test ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif len(a) == 2 and a[0] in ("react", "slop"):
        sys.exit(run(a[0], a[1]))
    else:
        sys.exit("usage: ui.py react ROOT | ui.py slop ROOT")
