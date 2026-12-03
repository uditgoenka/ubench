#!/usr/bin/env python3
"""Counts the ora.ai agent-readiness fails ubench.dev can fix honestly:
a Markdown 404 body, RFC 8288 Link discovery headers on the home page, and
sameAs entity links in the home JSON-LD. Prints 'ax problems: N'."""

import importlib.util
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("ca", HERE / "check-agents.py")
ca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ca)
problems = []


def get(base, path, accept="text/html"):
    r = urllib.request.Request(base + path, headers={"Accept": accept})
    try:
        with urllib.request.urlopen(r, timeout=20) as res:
            return res.status, dict(res.headers), res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")


def check(base):
    s, h, b = get(base, "/no-such-page-xyz", "text/markdown")
    if s != 404:
        problems.append(f"markdown 404: status {s}")
    if "text/markdown" not in h.get("Content-Type", ""):
        problems.append("markdown 404: not text/markdown")
    if len(b) < 20 or "/llms.txt" not in b:
        problems.append("markdown 404: body lacks llms.txt link")
    s, h, b = get(base, "/no-such-page-xyz")
    if s != 404 or "text/html" not in h.get("Content-Type", ""):
        problems.append("html 404 changed for browsers")
    s, h, b = get(base, "/")
    link = h.get("Link", "")
    for need in ('rel="alternate"; type="text/markdown"', "/llms.txt", 'rel="sitemap"'):
        if need not in link:
            problems.append(f"home Link header lacks {need}")
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', b, re.S)
    same = [x for blk in lds for x in (json.loads(blk) if blk.strip().startswith("[") else [json.loads(blk)]) if x.get("sameAs")]
    if not same:
        problems.append("home JSON-LD has no sameAs")


def main():
    base = os.environ.get("SITE_URL")
    if base:
        check(base.rstrip("/"))
    else:
        ca.check = check
        ca.serve()
        problems.extend(ca.problems)
    for p in problems:
        print(p)
    print(f"ax problems: {len(problems)}")


if __name__ == "__main__":
    sys.exit(main())
