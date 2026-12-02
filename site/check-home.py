#!/usr/bin/env python3
"""Counts what the site still lacks from the redesign, plus every problem check.py finds.
Prints 'checks run: N' and 'home problems: N'."""

import inspect
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared" / "scripts"))
import scan
import ui

PORT = 3997


def local(path):
    return f"http://127.0.0.1:{PORT}{path}"


PAGES = ("/", "/slop", "/skills", "/docs", "/guide", "/benchmark")
ORDER = ["hero", "proof-strip", "catches", "try", "in-action", "start", "why", "benchmark", "install"]
problems, ran = [], 0


def need(ok, text):
    global ran
    ran += 1
    if not ok:
        problems.append(text)


def count(html, pattern, want, what):
    n = len(re.findall(pattern, html))
    need(n >= want, f"{what}: {n}, want {want}")


def real_rules():
    """Every rule id the scanners can print, read from their own source."""
    rule = r'"([a-z0-9]+/[a-z0-9-]+)"'
    ui_code = "".join(inspect.getsource(f) for f in (ui.tag_finding, ui.react_blocks, ui.scan_text, ui.run))
    scan_code = inspect.getsource(scan.scan_text) + inspect.getsource(scan.env_leak)

    ids = {row[1] for row in ui.LINE_ROWS} | {row[0] for row in ui.TEXT_ROWS}
    ids |= set(re.findall(rule, ui_code)) | set(re.findall(rule, scan_code))
    ids |= {f"{row[0]}/{row[1]}" for row in scan.RULES}
    return ids | set(re.findall(r'"([a-z]+_[a-z]+)"', inspect.getsource(scan.shape)))


def fetch(path):
    try:
        # Fixed local host and port; the path comes from PAGES in this file.
        with urllib.request.urlopen(local(path), timeout=10) as r:  # nosemgrep
            return r.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001 - a page that does not load is counted as a problem below
        return ""


def missing(path):
    """Reads a page that should not exist: its status and its HTML."""
    try:
        # Fixed local host and port; the path comes from PAGES in this file.
        with urllib.request.urlopen(local(path), timeout=10) as r:  # nosemgrep
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001 - counted as a problem below
        return 0, ""


def not_found(status, html):
    need(status == 404, f"a missing page answers {status}, want 404")
    count(html, r"data-notfound", 1, "404 page body")
    count(html, r"data-gh-pill", 1, "404 page header")
    count(html, r"data-notfound-link", 4, "404 page links to real pages")
    need("https://60db.ai/token-factory" in html, "404 page lacks the sponsor link")
    need("npx skills add uditgoenka/ubench" in html, "404 page lacks the install command")
    sponsor_top("404", html)


def load():
    """Builds through check.py, then serves the build once and reads every page."""
    base = subprocess.run(
        [sys.executable, str(HERE / "check.py")], cwd=HERE, capture_output=True, text=True, check=False
    )
    m = re.search(r"site problems: (\d+)", base.stdout)
    need(bool(m), "check.py printed no count")
    need(bool(m) and m.group(1) == "0", "check.py: " + (m.group(0) if m else "no result"))
    need(not fetch("/robots.txt"), f"port {PORT} is already in use: stop that server first")

    cmd = [str(HERE / "node_modules" / ".bin" / "next"), "start", "-p", str(PORT)]
    srv = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            if fetch("/robots.txt"):
                break
            time.sleep(1)
        pages = {p: fetch(p) for p in PAGES}
        pages["404"] = missing("/no-such-page-here")
        links = set(re.findall(r'href="(/_next/static/[^"]+\.css)"', pages["/"]))
        return pages, fetch("/sitemap.xml"), "".join(fetch(h) for h in links)
    finally:
        srv.terminate()
        srv.wait(timeout=20)


def every_page(path, html):
    need(bool(html), f"{path} did not load")
    count(html, r"data-active-nav", 1, f"{path} active nav dot")
    count(html, r'aria-current="page"', 1, f"{path} current page link")
    count(html, r"data-gh-pill", 1, f"{path} GitHub pill")
    count(html, r'href="/slop"', 1, f"{path} link to /slop")
    count(html, r'href="/benchmark"', 1, f"{path} link to /benchmark")


def sponsor_top(path, html):
    tickets = [m.start() for m in re.finditer(r"<section[^>]*data-sponsor", html)]
    at = tickets[0] if tickets else -1
    need(len(tickets) == 1, f"{path} sponsor tickets: {len(tickets)}, want 1")
    h2 = html.find("<h2")
    need(at >= 0 and (h2 < 0 or at < h2), f"{path} sponsor is not under the hero")
    need(at >= 0 and "<source" in html[at : at + 1500], f"{path} sponsor has no phone layout")


def home(html):
    pos = [html.find(f"data-{name}=") for name in ORDER]
    for name, at in zip(ORDER, pos):
        need(at >= 0, f"home has no section data-{name}")
    found = [p for p in pos if p >= 0]
    need(found == sorted(found), "home sections are out of order")

    mini = html.find("data-hero-sponsor")
    need(bool(re.search(r"<a[^>]*data-hero-sponsor", html)), "home hero has no sponsor ticket")
    need(
        html.find("data-hero=") < mini < html.find("data-proof-strip="),
        "home sponsor ticket is not inside the hero",
    )
    count(html, r"data-compare", 1, "before and after slider")
    count(html, r'type="range"', 1, "slider range input")
    count(html, r"data-skill-pill", 4, "skill pills under the slider")
    count(html, r"data-agent=", 8, "agent icons in the hero")
    count(html, r"data-proof-card", 5, "proof cards in the strip")
    count(html, r"data-catch=", 6, "labelled catches")
    count(html, r"data-checks-toggle", 1, "checks on and off switch")
    count(html, r"data-phase=", 18, "phase chips in the try section")
    count(html, r"data-start-card", 4, "start cards")
    count(html, r"data-why-row", 6, "why rows")
    count(html, r"data-bench-stat", 4, "benchmark numbers on home")
    count(html, r"data-install-step", 3, "install steps")
    count(html, r'role="tab"', 4, "install tabs")


def slop(html, sitemap):
    for mark in (
        '<html lang="en"',
        'name="description"',
        'property="og:title"',
        "application/ld+json",
        "<h1",
    ):
        need(mark in html, f"/slop lacks {mark}")
    need('rel="canonical" href="https://ubench.dev/slop"' in html, "/slop canonical link")
    need("<loc>https://ubench.dev/slop</loc>" in sitemap, "/slop is not in the sitemap")

    count(html, r"data-slop-menu", 1, "/slop side menu")
    count(html, r"data-menu-count=", 7, "/slop menu counts")
    count(html, r"data-detector", 1, "/slop detector demo")
    count(html, r"data-example=", 6, "/slop examples")
    count(html, r"data-guard=", 6, "/slop process cards")
    count(html, r"data-run=", 4, "/slop run commands")

    real, shown = real_rules(), set(re.findall(r'data-rule="([^"]+)"', html))
    need(len(real) > 70, f"only {len(real)} rules read from the scanners")
    need(not real - shown, f"/slop lacks {len(real - shown)} rules, such as {sorted(real - shown)[:3]}")
    need(not shown - real, f"/slop shows rules no scanner has: {sorted(shown - real)[:3]}")


def benchmark(html, sitemap):
    for mark in ('name="description"', 'property="og:title"', "application/ld+json", "<h1"):
        need(mark in html, f"/benchmark lacks {mark}")
    need('rel="canonical" href="https://ubench.dev/benchmark"' in html, "/benchmark canonical link")
    need("<loc>https://ubench.dev/benchmark</loc>" in sitemap, "/benchmark is not in the sitemap")

    count(html, r"data-bench-stat", 6, "/benchmark numbers")
    count(html, r"data-bench-chart", 5, "/benchmark charts")
    count(html, r"data-bench-day=", 11, "/benchmark timeline days")
    count(html, r"data-bench-scrub", 1, "/benchmark day slider")
    count(html, r"data-bench-mode=", 2, "/benchmark count and share switch")
    count(html, r"data-bench-proof=", 2, "/benchmark proof bars")
    count(html, r"data-bench-why=", 6, "/benchmark reasons")
    count(html, r"data-bench-layer=", 3, "/benchmark layers")
    count(html, r"data-bench-method", 1, "/benchmark method block")
    count(html, r"data-bench-limit", 3, "/benchmark limits")


def main():
    pages, sitemap, css = load()
    not_found(*pages.pop("404"))
    for path, html in pages.items():
        every_page(path, html)
        sponsor_top(path, html)
    home(pages["/"])
    slop(pages["/slop"], sitemap)
    benchmark(pages["/benchmark"], sitemap)

    count(pages["/skills"], r"data-skill-card=", 4, "/skills cards")
    count(pages["/skills"], r"data-phase=", 18, "/skills phases")
    count(pages["/docs"], r"data-doc-menu", 1, "/docs side menu")
    count(pages["/docs"], r"data-script=", 9, "/docs script cards")
    count(pages["/guide"], r"data-guide-step=", 4, "/guide steps")
    need("satoshi" in css.lower(), "the Satoshi font is not in the CSS")

    for p in problems:
        print(p)
    print(f"checks run: {ran}")
    print(f"home problems: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
