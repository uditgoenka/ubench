from playwright.sync_api import expect, sync_playwright
SET = "e=>{const s=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;s.call(e,'80');e.dispatchEvent(new Event('input',{bubbles:true}))}"
JS = """()=>{const w=innerWidth,s=document.querySelector('.cmp-seam').getBoundingClientRect().left;
const bad=[...document.querySelectorAll('.cmp-mark b')].filter(b=>{const r=b.getBoundingClientRect();
return r.width===0||r.left<0||r.right>s+2}).length;
return bad+(document.documentElement.scrollWidth>w?1:0)}"""
missing = 0
with sync_playwright() as p:
    for kind in (p.chromium, p.firefox, p.webkit):
        b = kind.launch()
        for w, h, touch in ((360, 740, True), (390, 844, True), (768, 1024, True), (1024, 768, False), (1280, 800, False), (1366, 768, False), (1440, 900, False), (1920, 1080, False)):
            pg = b.new_page(viewport={"width": w, "height": h}, has_touch=touch)
            pg.goto("http://localhost:3123/", wait_until="networkidle")
            for i in range(4):
                pg.locator("[data-skill-pill]").nth(i).click(); pg.locator(".cmp-range input[type=range]").evaluate(SET); pg.wait_for_timeout(400)
                n = pg.evaluate(JS)
                for m in pg.locator(".cmp-mark:has(b)").all():
                    try: expect(m).to_have_css("opacity", "1", timeout=1)
                    except AssertionError: n += 1
                if n: print(kind.name, w, i, n)
                missing += n
            pg.close()
        b.close()
print(f"missing: {missing}")
