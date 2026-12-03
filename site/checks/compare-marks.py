from playwright.sync_api import sync_playwright
missing = 0
SET = "e=>{const s=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;s.call(e,'%s');e.dispatchEvent(new Event('input',{bubbles:true}))}"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.goto("http://localhost:3123/", wait_until="networkidle")
    n = pg.evaluate("()=>document.querySelectorAll('.cmp-mark').length")
    if n < 3:
        missing += 4
    else:
        r = pg.locator(".cmp-range input[type=range]")
        r.evaluate(SET % "80"); pg.wait_for_timeout(500)
        hi = pg.evaluate("()=>[...document.querySelectorAll('.cmp-mark')].map(m=>+m.computedStyleMap().get('opacity').toString())")
        seam = pg.evaluate("()=>document.querySelector('.cmp-seam').getBoundingClientRect().left")
        ends = pg.evaluate("()=>[...document.querySelectorAll('.cmp-mark')].map(m=>m.getBoundingClientRect().right)")
        lefts = pg.evaluate("()=>[...document.querySelectorAll('.cmp-mark b')].map(b=>b.getBoundingClientRect().left)")
        stage = pg.evaluate("()=>document.querySelector('.cmp-stage').getBoundingClientRect().left")
        r.evaluate(SET % "20"); pg.wait_for_timeout(500)
        lo = pg.evaluate("()=>[...document.querySelectorAll('.cmp-mark')].map(m=>+m.computedStyleMap().get('opacity').toString())")
        missing += (min(hi) < 1) + (max(lo) > 0) + (not all(abs(e - seam) < 4 for e in ends)) + (not all(0 <= l < stage for l in lefts))
        tags = pg.evaluate("()=>{const t=document.querySelector('.cmp-tags li').getBoundingClientRect(),s=document.querySelector('.cmp-stage').getBoundingClientRect();return t.right>s.left+s.width/2}")
        missing += 0 if tags else 1
    b.close()
print(f"missing: {missing}")
