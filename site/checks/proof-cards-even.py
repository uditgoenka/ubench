from playwright.sync_api import sync_playwright
# per row: code boxes share top and height; no command line wraps
JS="""()=>{const p=[...document.querySelectorAll('.proof-card pre')];const rows={};
p.forEach(e=>{const r=e.getBoundingClientRect(),k=Math.round(e.closest('li').getBoundingClientRect().top);(rows[k]=rows[k]||[]).push(r)});
let bad=0;Object.values(rows).forEach(rs=>{bad+=new Set(rs.map(r=>Math.round(r.top))).size-1+new Set(rs.map(r=>Math.round(r.height))).size-1});
p.forEach(e=>e.querySelectorAll('span').forEach(s=>{const g=document.createRange();g.selectNodeContents(s);if(new Set([...g.getClientRects()].map(r=>Math.round(r.top))).size>1)bad++}));
return bad+(document.documentElement.scrollWidth>innerWidth?1:0)}"""
bad=0
with sync_playwright() as p:
    for k in (p.chromium,p.webkit,p.firefox):
        b=k.launch()
        for w in (390,768,1024,1280,1440,1920):
            pg=b.new_page(viewport={"width":w,"height":900});pg.goto("http://localhost:3123/",wait_until="networkidle")
            n=pg.evaluate(JS)
            if n: print(k.name,w,n)
            bad+=n;pg.close()
        b.close()
print(f"uneven: {bad}")
