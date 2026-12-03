from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto("http://localhost:3123/", wait_until="networkidle")
    seen = []
    for i in range(pg.locator("[data-skill-pill]").count()):
        pg.locator("[data-skill-pill]").nth(i).click(); pg.wait_for_timeout(300)
        seen.append(tuple(pg.evaluate("()=>[...document.querySelectorAll('.cmp-mark')].map(m=>m.textContent)")))
    b.close()
print(f"missing: {len(seen) - len(set(s for s in seen if s))}")
