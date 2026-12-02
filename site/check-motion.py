#!/usr/bin/env python3
"""Motion rules for the site. Prints 'motion problems: N' and 'cases: K'."""

import pathlib
import re
import sys

APP = pathlib.Path(__file__).parent / "app"
PRESS = [
    ".btn",
    ".copy",
    ".tab",
    ".cta-btn",
    ".theme-switch",
    ".gh-pill",
    ".hello",
    ".cmp-pills button",
    ".slop-tab",
    ".slop-switch",
    ".start-card",
    ".hero-ticket",
    ".nf-place",
    ".bench-modes button",
    ".switch",
]
EASE = re.compile(r"cubic-bezier|\bease(-in|-out|-in-out)?\b|\blinear\b|var\(--ease")


def rules(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    stack, buf, out = [], "", []
    for ch in css:
        if ch == "{":
            stack.append(buf.strip())
            buf = ""
        elif ch == "}":
            if buf.strip() and stack:
                out.append((stack[:-1], stack[-1], buf.strip()))
            if stack:
                stack.pop()
            buf = ""
        else:
            buf += ch
    return out


def main():
    problems, cases = [], 0
    files = sorted(APP.rglob("*.css"))
    allrules = []
    for f in files:
        rs = rules(f.read_text())
        allrules += [(f.name,) + r for r in rs]
        moving = any("transition" in b and "none" not in b or "animation:" in b for _, _, b in rs)
        if moving and "prefers-reduced-motion" not in f.read_text():
            problems.append(f"{f.name}: motion with no reduced-motion path")
    for name, ctx, sel, body in allrules:
        cases += 1
        gated = any("hover: hover" in c for c in ctx)
        if ":hover" in sel and not gated:
            problems.append(f"{name}: hover not gated: {sel}")
        for m in re.finditer(r"transition:\s*([^;]+)", body):
            val = m.group(1).strip()
            if val == "none":
                continue
            if re.search(r"\ball\b", val):
                problems.append(f"{name}: transition all: {sel}")
            for part in re.split(r",(?![^(]*\))", val):
                if not EASE.search(part):
                    problems.append(f"{name}: no easing '{part.strip()}' in {sel}")
    for p in PRESS:
        cases += 1
        ok = any(
            re.search(re.escape(p) + r"(\[[^\]]*\])?:active", s) and "scale(0.9" in b
            for _, _, s, b in allrules
        )
        if not ok:
            problems.append(f"press: no :active scale on {p}")
    joined = "\n".join(s for _, _, s, _ in allrules)
    for need in [".faq-a[data-starting-style]", ".tab-panel[data-starting-style]"]:
        cases += 1
        if need not in joined:
            problems.append(f"state: no entrance for {need}")
    cases += 1
    if "copy-label" not in (APP / "copy-button.tsx").read_text():
        problems.append("state: copy label swaps with no bridge and changes width")
    home = (APP / "home.css").read_text()
    cases += 1
    if not re.search(r"@supports[^{]*animation-timeline", home) or "no-preference" not in home:
        problems.append("home: list groups pop in with no entrance")
    for css in sorted(APP.rglob("*.css")):
        for n, line in enumerate(css.read_text().splitlines(), 1):
            if "cubic-bezier(" in line and "--ease-out:" not in line:
                cases += 1
                problems.append(f"token: hand-typed curve, use var(--ease-out): {css.relative_to(APP)}:{n}")
    for p in problems:
        print(p)
    print(f"cases: {cases}")
    print(f"motion problems: {len(problems)}")


if __name__ == "__main__":
    sys.exit(main())
