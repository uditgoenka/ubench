#!/usr/bin/env python3
"""Counts what keeps ubench.dev from being ready for AI agents.

Builds the Cloudflare worker and runs it locally (wrangler), unless SITE_URL
points at a running copy. Prints 'agent problems: N'."""

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "app" / "data"
SITE = "https://ubench.dev"
PAGES = {
    "/": "/index.md",
    "/skills": "/skills.md",
    "/docs": "/docs.md",
    "/guide": "/guide.md",
    "/slop": "/slop.md",
    "/benchmark": "/benchmark.md",
}
SEARCH = SITE + "/.well-known/search?q={query}"
PORT = 8799
problems = []


def want(ok, msg):
    if not ok:
        problems.append(msg)


def req(base, path, method="GET", headers=None, body=None):
    """url is always built in this file from BASE; never user input."""
    r = urllib.request.Request(base + path, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(r, timeout=20) as res:  # nosemgrep
            return res.status, dict(res.headers), res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001 - any failure is a problem to count
        return 0, {}, str(e)


def hget(h, key):
    return next((v for k, v in h.items() if k.lower() == key), "")


def is_md(h):
    return hget(h, "content-type").startswith("text/markdown")


def front(md, path, url):
    want(md.startswith("---\n"), f"{path}: no front matter")
    fm = md.split("\n---\n")[0]
    for key in (
        "title:",
        "description:",
        f"url: {url}",
        "agent:",
        "instructions:",
        f'endpoint: "{SEARCH}"',
        'method: "GET"',
        "documentation:",
    ):
        want(key in fm, f"{path}: front matter has no {key}")
    want(re.search(r"^# \S", md, re.MULTILINE), f"{path}: no top heading")


def parity(base):
    """Each .md carries the same facts as its page."""
    get = lambda p: req(base, p)[2]
    rules = json.loads((DATA / "rules.json").read_text())
    slop = get("/slop.md")
    miss = [r["id"] for r in rules if r["id"] not in slop]
    want(not miss, f"/slop.md: {len(miss)} of {len(rules)} rules missing")
    skills = get("/skills.md")
    for s in ("ubench-plan", "ubench-build", "ubench-bug-hunter", "ubench-convert"):
        want(f"## {s}" in skills, f"/skills.md: no section for {s}")
    docs = get("/docs.md")
    for s in (
        "climb.py",
        "gates.py",
        "tracker.py",
        "machine.py",
        "arch.py",
        "scan.py",
        "ui.py",
        "hook.py",
        "star.py",
        "claude plugin update ubench@ubench",
        "ubench-ignore",
    ):
        want(s in docs, f"/docs.md: missing {s}")
    guide = get("/guide.md")
    for s in ("npx skills add uditgoenka/ubench", "/ubench-build ubench-plan/01-team-invites"):
        want(s in guide, f"/guide.md: missing {s}")
    home = get("/index.md")
    for s in ("What is ubench?", "Is it free?", "/plugin marketplace add uditgoenka/ubench"):
        want(s in home, f"/index.md: missing {s}")
    bench = json.loads((DATA / "benchmark.json").read_text())
    bmd = get("/benchmark.md")
    want(bmd.count("\n|") >= len(bench["days"]), "/benchmark.md: chart numbers are not a table")
    for s in bench["stats"]:
        want(s["n"] in bmd and s["label"] in bmd, f"/benchmark.md: no stat {s['label']}")


def pages(base):
    for path, md_path in PAGES.items():
        url = SITE + ("" if path == "/" else path)
        code, h, html = req(base, path)
        want(code == 200 and hget(h, "content-type").startswith("text/html"), f"{path}: not html")
        head = html.split("</head>")[0]
        want(
            f'<link rel="alternate" type="text/markdown" href="{SITE}{md_path}"' in head,
            f"{path}: no markdown alternate link",
        )
        want('<link rel="alternate" type="application/rss+xml"' in head, f"{path}: no RSS link")
        for name in ("agent:instructions", "agent:method", "agent:documentation"):
            want(f'name="{name}"' in head, f"{path}: no {name} meta")
        want(f'name="agent:endpoint" content="{SEARCH}"' in head, f"{path}: no agent:endpoint meta")
        want("accept" in hget(h, "vary").lower(), f"{path}: html has no Vary: Accept")
        imgs = re.findall(r"<img\b[^>]*>", html)
        want(all(" alt=" in i for i in imgs), f"{path}: an image has no alt")
        foot = html.split("<footer")[-1]
        for href, label in (
            ("/llms.txt", "llms.txt"),
            (md_path, "markdown"),
            ("/sitemap.xml", "sitemap"),
            ("/rss.xml", "rss"),
        ):
            want(
                re.search(rf'<a[^>]*href="{re.escape(href)}"[^>]*aria-label="[^"]+"[^>]*>\s*<svg', foot),
                f"{path}: no {label} icon link in the footer",
            )

        code, h, md = req(base, md_path)
        want(code == 200 and is_md(h), f"{md_path}: not markdown ({code})")
        if code == 200:
            front(md, md_path, url)
            want(f'<{url}>; rel="canonical"' in hget(h, "link"), f"{md_path}: no canonical Link header")
        # Accept negotiation, both ways, twice, so a cached body cannot cross over
        for _ in range(2):
            c1, h1, b1 = req(base, path, headers={"Accept": "text/markdown"})
            want(
                c1 == 200 and is_md(h1) and b1.startswith("---"),
                f"{path}: Accept text/markdown gave no markdown",
            )
            want("accept" in hget(h1, "vary").lower(), f"{path}: markdown has no Vary: Accept")
            c2, _, b2 = req(base, path, headers={"Accept": "text/html"})
            want(c2 == 200 and "<html" in b2, f"{path}: html Accept gave no html")


def llms(base):
    code, h, txt = req(base, "/llms.txt")
    want(code == 200 and hget(h, "content-type").startswith("text/plain"), f"/llms.txt: {code}")
    want(txt.startswith("# ubench\n"), "/llms.txt: no '# ubench' title")
    want(re.search(r"^> \S", txt, re.MULTILINE), "/llms.txt: no summary line")
    for md_path in PAGES.values():
        want(f"]({SITE}{md_path})" in txt, f"/llms.txt: no link to {md_path}")
    want(f"{SITE}/llms-full.txt" in txt, "/llms.txt: no link to llms-full.txt")
    code, h, full = req(base, "/llms-full.txt")
    want(code == 200 and hget(h, "content-type").startswith("text/plain"), f"/llms-full.txt: {code}")
    for md_path in PAGES.values():
        want(
            req(base, md_path)[2].split("\n---\n", 1)[-1].strip()[:80] in full,
            f"/llms-full.txt: no body of {md_path}",
        )


def rss(base):
    code, h, x = req(base, "/rss.xml")
    want(code == 200 and "rss+xml" in hget(h, "content-type"), f"/rss.xml: {code}")
    try:
        ch = ET.fromstring(x).find("channel")
    except ET.ParseError as e:
        want(False, f"/rss.xml: bad xml {e}")
        return
    want(ch is not None and ch.findtext("title"), "/rss.xml: no channel title")
    items = ch.findall("item") if ch is not None else []
    want(len(items) >= len(PAGES), f"/rss.xml: {len(items)} items")
    for it in items:
        want(
            it.findtext("link", "").startswith(SITE) and it.findtext("pubDate"),
            "/rss.xml: item without link or date",
        )


def sitemap(base):
    _, _, x = req(base, "/sitemap.xml")
    want("<changefreq>" not in x and "<priority>" not in x, "sitemap: has changefreq or priority")
    urls = re.findall(r"<url>(.*?)</url>", x, re.DOTALL)
    want(len(urls) == len(PAGES), f"sitemap: {len(urls)} urls")
    for u in urls:
        want(re.search(r"<lastmod>\d{4}-\d\d-\d\dT[^<]+</lastmod>", u), "sitemap: url without lastmod")
    want(".md<" not in x, "sitemap: lists a .md url")


def search(base):
    code, h, md = req(base, "/.well-known/search?q=locked%20check")
    want(code == 200 and is_md(h), f"search GET: {code}")
    want(md.startswith("# Search results for: locked check"), "search GET: no results heading")
    want(re.search(rf"\({re.escape(SITE)}/[^)]*\)", md), "search GET: no source link")
    want(re.search(r"[Ss]core: \d", md), "search GET: no score")
    code, _, _ = req(base, "/.well-known/search")
    want(code == 400, f"search with no q: {code}, want 400")
    code, h, md = req(base, "/.well-known/search", "QUERY", {"Content-Type": "text/plain"}, b"hooks")
    want(code == 200 and is_md(h) and "# Search results for: hooks" in md, f"search QUERY text: {code}")
    body = json.dumps({"q": "hooks"}).encode()
    code, h, md = req(base, "/.well-known/search", "QUERY", {"Content-Type": "application/json"}, body)
    want(code == 200 and is_md(h) and "# Search results for: hooks" in md, f"search QUERY json: {code}")


def check(base):
    pages(base)
    parity(base)
    llms(base)
    rss(base)
    sitemap(base)
    search(base)


def serve():
    b = subprocess.run(
        ["npx", "opennextjs-cloudflare", "build"], cwd=HERE, capture_output=True, text=True, check=False
    )
    if b.returncode != 0:
        print(b.stdout[-3000:], b.stderr[-3000:])
        problems.append("build failed")
        return
    srv = subprocess.Popen(
        ["npx", "wrangler", "dev", "--port", str(PORT), "--local"],
        cwd=HERE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    base = f"http://localhost:{PORT}"
    try:
        for _ in range(120):
            if req(base, "/robots.txt")[0]:
                break
            time.sleep(0.5)
        check(base)
    finally:
        os.killpg(srv.pid, 15)
        srv.wait(timeout=20)


def main():
    base = os.environ.get("SITE_URL")
    if base:
        check(base.rstrip("/"))
    else:
        serve()
    for p in problems:
        print(p)
    print(f"agent problems: {len(problems)}")


if __name__ == "__main__":
    sys.exit(main())
