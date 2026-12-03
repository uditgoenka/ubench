# example page shows one skill part at a time, not one long wall;
# every content page shares one hero with the sponsor card
from playwright.sync_api import sync_playwright
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        pg = b.new_page(viewport={"width": w, "height": 900})
        pg.goto("http://localhost:3123/example", wait_until="networkidle"); pg.wait_for_timeout(500)
        links = pg.locator("[data-part-link]")
        n = links.count()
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
        for path in ("example", "slop", "benchmark", "guide", "skills", "docs"):
            pg.goto("http://localhost:3123/" + path, wait_until="networkidle"); pg.wait_for_timeout(300)
            hero = pg.locator(".page-hero")
            if hero.count() != 1 or hero.locator("h1").count() != 1 or hero.locator("[data-hero-sponsor]").count() != 1:
                print(w, path, "no shared page hero"); bad += 1
            if pg.locator("[data-sponsor]").count(): print(w, path, "extra sponsor banner"); bad += 1
            if pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"): print(w, path, "overflow"); bad += 1
        pg.close()
    b.close()
print(f"compact problems: {bad}")
