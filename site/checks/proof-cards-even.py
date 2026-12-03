from playwright.sync_api import sync_playwright
JS="""()=>{const p=[...document.querySelectorAll('.proof-card pre')].map(e=>e.getBoundingClientRect());
const t=new Set(p.map(r=>Math.round(r.top))),h=new Set(p.map(r=>Math.round(r.height)));return (t.size-1)+(h.size-1)}"""
bad=0
with sync_playwright() as p:
    for k in (p.chromium,p.webkit,p.firefox):
        b=k.launch()
        for w in (1280,1440,1920):
            pg=b.new_page(viewport={"width":w,"height":900});pg.goto("http://localhost:3123/",wait_until="networkidle")
            n=pg.evaluate(JS)
            if n: print(k.name,w,n)
            bad+=n;pg.close()
        b.close()
print(f"uneven: {bad}")
