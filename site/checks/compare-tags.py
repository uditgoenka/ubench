from playwright.sync_api import sync_playwright
missing = 0
def js(pg, s): return pg.evaluate(s)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for rm in ["no-preference", "reduce"]:
        pg = b.new_page(viewport={"width": 375, "height": 812}, reduced_motion=rm)
        pg.goto("http://localhost:3123/", wait_until="networkidle")
        has = js(pg, "()=>!!document.querySelector('.cmp-chip-before')&&!!document.querySelector('.cmp-chip-after')")
        if not has:
            missing += 3; pg.close(); continue
        if rm == "reduce":
            a = js(pg, "()=>document.querySelector('.cmp-tags li').computedStyleMap().get('animation-name').toString()")
            missing += 0 if a == "none" else 1
            pg.close(); continue
        r = pg.locator(".cmp-range input[type=range]")
        r.evaluate("e=>{const s=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;s.call(e,'0');e.dispatchEvent(new Event('input',{bubbles:true}))}"); pg.wait_for_timeout(300)
        o0 = js(pg, "()=>document.querySelector('.cmp-chip-before').computedStyleMap().get('opacity').toString()")
        r.evaluate("e=>{const s=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;s.call(e,'100');e.dispatchEvent(new Event('input',{bubbles:true}))}"); pg.wait_for_timeout(300)
        o1 = js(pg, "()=>document.querySelector('.cmp-chip-after').computedStyleMap().get('opacity').toString()")
        missing += (o0 != "0") + (o1 != "0")
        d = js(pg, "()=>[...document.querySelectorAll('.cmp-tags li')].map(l=>{const m=l.computedStyleMap();return m.get('animation-name').toString()+' '+m.get('animation-delay').toString()})")
        missing += 0 if d and all(x.startswith("cmp-in") for x in d) and len(set(d)) == len(d) else 1
        pg.close()
    b.close()
print(f"missing: {missing}")
