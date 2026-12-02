#!/usr/bin/env python3
"""Counts problems with the ubench.dev site. Builds and starts it on a local port,
unless SITE_URL points at a running copy. Prints 'site problems: N'."""

import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIXEL = "973741582254446"
PAGES = {
    "/": [
        "https://60db.ai/token-factory",
        "FAQPage",
        "npx skills add uditgoenka/ubench",
        "/plugin marketplace add uditgoenka/ubench",
    ],
    "/skills": ["ubench-plan", "ubench-build", "ubench-bug-hunter", "ubench-convert"],
    "/docs": ["climb.py", "gates.py", ".ubench/active", "ubench-ignore"],
    "/guide": ["/ubench-plan", "/ubench-build", "/ubench-bug-hunter", "/ubench-convert"],
}
problems = []


def get(url):
    try:
        # url is always built in this file from BASE; never user input.
        with urllib.request.urlopen(url, timeout=20) as r:  # nosemgrep
            return r.status, r.headers.get("content-type", ""), r.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001 - any failure is a problem to count
        return 0, "", str(e)


def want(ok, msg):
    if not ok:
        problems.append(msg)


def check(base):
    for path, needles in PAGES.items():
        code, _, html = get(base + path)
        want(code == 200, f"{path}: status {code}")
        if code != 200:
            continue
        head = html.split("</head>")[0]
        want(re.search(r"<html[^>]*lang=\"en\"", html), f"{path}: no lang")
        want(re.search(r"<title>[^<]*ubench", head), f"{path}: no title with ubench")
        want('name="description"' in head, f"{path}: no description")
        canon = "https://ubench.dev" + ("" if path == "/" else path)
        want(f'rel="canonical" href="{canon}"' in head, f"{path}: canonical is not {canon}")
        for tag in ('property="og:title"', 'property="og:image"', 'name="twitter:card"'):
            want(tag in head, f"{path}: no {tag}")
        want("application/ld+json" in html, f"{path}: no JSON-LD")
        want(PIXEL in html, f"{path}: no Meta pixel")
        want(re.search(r"<h1[ >]", html), f"{path}: no h1")
        for link in ("/skills", "/docs", "/guide"):
            want(f'href="{link}"' in html, f"{path}: no link to {link}")
        for n in needles:
            want(n in html, f"{path}: missing {n}")
    code, _, xml = get(base + "/sitemap.xml")
    for path in PAGES:
        want(f"<loc>https://ubench.dev{'' if path == '/' else path}</loc>" in xml, f"sitemap: no {path}")
    code, _, txt = get(base + "/robots.txt")
    want("Sitemap: https://ubench.dev/sitemap.xml" in txt, "robots: no sitemap line")
    code, ctype, _ = get(base + "/og.png")
    want(code == 200 and ctype.startswith("image/png"), "og.png missing")
    check_curves(base)
    check_theme(base)


def check_theme(base):
    """Light is the default; a footer switch picks dark and the choice is applied before paint."""
    _, _, html = get(base + "/")
    tag = re.search(r"<html[^>]*>", html)
    want(tag and 'data-theme="dark"' not in tag.group(0), "/: dark is the default")
    foot = html.split("<footer")[-1]
    want("data-theme-switch" in foot, "/: no theme switch in the footer")
    head = html.split("</head>")[0]
    want("localStorage" in head and "data-theme" in head, "/: no saved-theme script in head")
    css = "".join(get(base + h)[2] for h in re.findall(r'href="(/_next/static/[^"]+\.css)"', html))
    want(re.search(r"\[data-theme=\"?dark\"?\]", css), "css: no dark theme block")


def check_curves(base):
    """The banner's wave lines sit behind the hero and drift slowly, except under reduced motion."""
    _, _, html = get(base + "/")
    want('src="/curves.svg"' in html, "/: no curves background")
    code, ctype, svg = get(base + "/curves.svg")
    want(code == 200 and ctype.startswith("image/svg+xml"), "curves.svg missing")
    want(svg.count("<path") >= 40, f"curves.svg: {svg.count('<path')} lines, want 40 or more")
    css = "".join(get(base + h)[2] for h in re.findall(r'href="(/_next/static/[^"]+\.css)"', html))
    want("@keyframes curves-drift" in css, "css: no curves-drift animation")
    want(
        re.search(r"prefers-reduced-motion:\s*reduce\)\s*\{[^@]*\.curves", css),
        "css: curves still move under reduced motion",
    )


def main():
    base = os.environ.get("SITE_URL")
    if base:
        check(base.rstrip("/"))
    elif not (HERE / "package.json").is_file():
        check("http://127.0.0.1:1")  # nothing built yet: every page counts as missing
    else:
        b = subprocess.run(["npm", "run", "build"], cwd=HERE, capture_output=True, text=True, check=False)
        if b.returncode != 0:
            print(b.stdout[-3000:], b.stderr[-3000:])
            problems.append("build failed")
        else:
            srv = subprocess.Popen(
                ["npx", "next", "start", "-p", "3999"],
                cwd=HERE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                for _ in range(60):
                    if get("http://localhost:3999/robots.txt")[0]:
                        break
                    time.sleep(0.5)
                check("http://localhost:3999")
            finally:
                srv.terminate()
                srv.wait(timeout=10)
    for p in problems:
        print(p)
    print(f"site problems: {len(problems)}")


if __name__ == "__main__":
    sys.exit(main())
