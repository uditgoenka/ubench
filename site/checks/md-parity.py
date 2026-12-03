import re, sys, urllib.request, html
B = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3123"
pages = {"/": "/index.md", "/skills": "/skills.md", "/docs": "/docs.md", "/guide": "/guide.md", "/example": "/example.md", "/slop": "/slop.md", "/benchmark": "/benchmark.md"}
def get(u):
    try:
        r = urllib.request.urlopen(B + u, timeout=60); return r.status, r.read().decode()
    except Exception as e:
        return getattr(e, "code", 0), ""
norm = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip().lower()
miss = 0
for p, m in pages.items():
    _, h = get(p); main = h.split("<main", 1)[-1].split("</main>", 1)[0]
    heads = [norm(x) for x in re.findall(r"<h[12][^>]*>(.*?)</h[12]>", main, re.S)]
    st, md = get(m); mdn = re.sub(r"\s+", " ", md).lower().replace("`", "")
    gone = [x for x in heads if x and x not in mdn]
    if st != 200: gone = ["(md status %s)" % st] + heads
    miss += len(gone)
    print(p, "md", st, "headings", len(heads), "missing", len(gone), gone[:6])
_, sm = get("/sitemap.xml"); _, ll = get("/llms.txt")
for p in pages:
    if p == "/": continue
    if p not in sm: miss += 1; print("sitemap missing", p)
    if pages[p] not in ll: miss += 1; print("llms.txt missing", pages[p])
_, rss = get("/rss.xml"); _, full = get("/llms-full.txt"); _, home = get("/")
_, srch = get("/.well-known/search?q=example")
for p in pages:
    if p == "/": continue
    if "ubench.dev" + p + "<" not in rss and "ubench.dev" + p + "</" not in rss: miss += 1; print("rss missing", p)
    if '"' + p.strip("/") + '"' not in home.split("get_page_markdown", 1)[-1][:900]: miss += 1; print("webmcp enum missing", p)
    if "ubench.dev" + p not in full: miss += 1; print("llms-full missing", p)
if "/example" not in srch: miss += 1; print("search: no /example hit")
st, _ = get("/example.md")
import urllib.request as U
try:
    r = U.urlopen(U.Request(B + "/example", headers={"Accept": "text/markdown"}), timeout=60)
    if "markdown" not in r.headers.get("content-type", ""): miss += 1; print("accept md: /example gives html")
except Exception as e: miss += 1; print("accept md err", e)
print("md gaps:", miss)
