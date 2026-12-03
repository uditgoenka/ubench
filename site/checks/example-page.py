from playwright.sync_api import sync_playwright
# /example shows real taxonomy output, says how the Plan table was made, fits every width
NEED = ["shadcn-ui/taxonomy", "298a885", "react problems: 7", "ui problems: 16",
        "security problems: 0", "machine problems: 3", "toc.tsx:43",
        "written by reading the code", "checkout.session.completed"]
bad = 0
with sync_playwright() as p:
    for k in (p.chromium, p.webkit, p.firefox):
        b = k.launch()
        for w in (390, 768, 1440):
            pg = b.new_page(viewport={"width": w, "height": 900})
            r = pg.goto("http://localhost:3123/example", wait_until="networkidle")
            if not r or r.status != 200:
                print(k.name, w, "status", r and r.status); bad += 1; pg.close(); continue
            t = pg.inner_text("main")
            miss = [n for n in NEED if n not in t]
            if miss: print(k.name, w, "missing", miss)
            over = pg.evaluate("document.documentElement.scrollWidth>innerWidth")
            if over: print(k.name, w, "overflow")
            bad += len(miss) + int(over)
            pg.close()
        pg = b.new_page(); pg.goto("http://localhost:3123/", wait_until="networkidle")
        if not pg.locator('header a[href="/example"]').count(): print(k.name, "no nav link"); bad += 1
        b.close()
print(f"example problems: {bad}")
