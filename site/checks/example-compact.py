# example page shows one skill part at a time, not one long wall;
# every content page shares one hero, same height, with the sponsor card;
# every control is a UI SDK part; the nav underline is the SDK indicator
import pathlib, re, urllib.request
from playwright.sync_api import sync_playwright

PAGES = ("example", "slop", "benchmark", "guide", "skills", "docs")
APP = pathlib.Path(__file__).resolve().parent.parent / "app"
RAW = [
    ("raw <button>", r"<button\b"),
    ("raw <details>", r"<details\b"),
    ("raw <summary>", r"<summary\b"),
    ("raw <input>", r"<input\b"),
    ("hand-made nav ink", r"nav-ink|data-active-nav"),
    ("button-shaped link not on Button", r"<(Link|a)\b[^>]*className=\"(cta-btn|gh-pill)\""),
]
bad = 0
for f in sorted(APP.rglob("*.tsx")):
    src = f.read_text()
    for label, pat in RAW:
        n = len(re.findall(pat, src))
        if n: print(f.relative_to(APP), label, n); bad += n

html = urllib.request.urlopen("http://localhost:3123/example").read().decode()
if html.count("data-part") < 5 or html.count("pb-body") < 44:
    print("example server html lost closed content"); bad += 1

INK = """() => {
  const ink = document.querySelector('header [data-slot="navigation-menu-indicator"][data-visible]')
  const cur = document.querySelector('header nav a[aria-current="page"]')
  if (!ink || !cur) return 'missing'
  const a = ink.getBoundingClientRect(), c = cur.getBoundingClientRect()
  return Math.abs(a.left - c.left) < 2 && Math.abs(a.width - c.width) < 2 && a.height > 0 ? 'ok' : 'off'
}"""
HERO = "() => { const h = document.querySelector('.page-hero'); const t = h && h.querySelector('h1'); return h ? [Math.round(h.getBoundingClientRect().height), Math.round(t.getBoundingClientRect().top + scrollY)] : null }"

with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        pg = b.new_page(viewport={"width": w, "height": 900})
        pg.goto("http://localhost:3123/example", wait_until="networkidle"); pg.wait_for_timeout(500)
        links = pg.locator("[data-part-link]")
        n = links.count()
        if pg.locator(".pb-nav").evaluate("e => e.computedStyleMap().get('scrollbar-width').toString()") != "none": print(w, "tab pill can flash a scrollbar"); bad += 1
        if pg.evaluate("(() => { const n = document.querySelector('.pb-nav').getBoundingClientRect(); return [...document.querySelectorAll('.pb-nav [data-part-link]')].some(a => { const r = a.getBoundingClientRect(); return r.left < n.left - 1 || r.right > n.right + 1 }) })()"): print(w, "a part tab is hidden off the pill"); bad += 1
        if n < 5 or n > 6: print(w, "part links:", n); bad += 1
        for i in range(n):
            links.nth(i).click(); pg.wait_for_timeout(300)
            h = pg.evaluate("document.documentElement.scrollHeight")
            vis = pg.locator("[data-part]:visible").count()
            if vis != 1: print(w, "part", i, "visible parts:", vis); bad += 1
            pr = pg.locator("[data-part]:visible [data-prompt]")
            if pr.count() != 1 or not pr.locator("button").count(): print(w, "part", i, "no copy prompt"); bad += 1
            if h > 9000: print(w, "part", i, "height", h); bad += 1
            if pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"): print(w, "part", i, "overflow"); bad += 1
        heroes = {}
        for path in PAGES:
            pg.goto("http://localhost:3123/" + path, wait_until="networkidle"); pg.wait_for_timeout(400)
            hero = pg.locator(".page-hero")
            if hero.count() != 1 or hero.locator("h1").count() != 1 or hero.locator("[data-hero-sponsor]").count() != 1:
                print(w, path, "no shared page hero"); bad += 1
            if pg.locator("[data-sponsor]").count(): print(w, path, "extra sponsor banner"); bad += 1
            if pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"): print(w, path, "overflow"); bad += 1
            ink = pg.evaluate(INK)
            if ink != "ok": print(w, path, "nav indicator", ink); bad += 1
            heroes[path] = pg.evaluate(HERO)
            if path in ("docs", "skills") and not pg.locator(".pb-case").count():
                print(w, path, "not in the playbook layout"); bad += 1
        shown = [v for v in heroes.values() if v]
        if shown and (max(v[0] for v in shown) - min(v[0] for v in shown) > 2 or max(v[1] for v in shown) - min(v[1] for v in shown) > 2):
            print(w, "hero not the same on every page", heroes); bad += 1
        pg.close()
    b.close()
print(f"compact problems: {bad}")
