#!/bin/sh
# Builds the site, serves it, and counts agent-discovery items that are missing from the served output.
cd "$(dirname "$0")"
PORT=3998
npm run build >/tmp/ubench-check-build.log 2>&1 || { echo "missing: 99"; exit 0; }
npx next start -p $PORT >/tmp/ubench-check-serve.log 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null' EXIT
i=0; until curl -s -o /dev/null http://localhost:$PORT/ || [ $i -ge 60 ]; do sleep 1; i=$((i+1)); done
python3 - "$PORT" <<'PY'
import hashlib, json, sys, urllib.request
base = "http://localhost:" + sys.argv[1]
def get(path, accept="*/*"):
    req = urllib.request.Request(base + path, headers={"Accept": accept})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
miss = []
st, body = get("/.well-known/ard.json")
try:
    entries = json.loads(body)["entries"] if st == 200 else []
except Exception:
    entries = []
ok = bool(entries) and all(
    e.get("identifier", "").startswith("urn:air:ubench.dev:") and e.get("displayName") and e.get("type")
    and (("url" in e) != ("data" in e)) and e.get("trustManifest", {}).get("identity", "").startswith("https://ubench.dev")
    for e in entries)
if not ok: miss.append("ard")
st, body = get("/.well-known/agent-skills/index.json")
try:
    idx = json.loads(body) if st == 200 else {}
except Exception:
    idx = {}
skills = idx.get("skills", [])
good = idx.get("$schema") == "https://schemas.agentskills.io/discovery/0.2.0/schema.json" and len(skills) == 4
for s in skills:
    path = s.get("url", "").replace("https://ubench.dev", "")
    st2, raw = get(path)
    if s.get("type") != "skill-md" or st2 != 200 or s.get("digest") != "sha256:" + hashlib.sha256(raw).hexdigest():
        good = False
if not good: miss.append("skills-index")
try:
    plugin = json.load(open("../.claude-plugin/plugin.json"))
except Exception:
    plugin = {}
if plugin.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json": miss.append("plugin-schema")
st, home = get("/", "text/html")
h = home.decode("utf-8", "replace")
if not ("document.modelContext" in h and "search_docs" in h and "get_page_markdown" in h and "execute" in h): miss.append("webmcp")
if 'name="keywords"' not in h or '"keywords"' not in h: miss.append("keywords")
st, docs = get("/docs", "text/html")
st3, docsmd = get("/docs.md")
if b"Free. No account. No keys." not in docs or b"Free. No account. No keys." not in docsmd: miss.append("free-line")
st, _ = get("/.well-known/ard.json", "text/markdown")
if st == 404: miss.append("md-404-on-new-paths")
print("gaps:", ",".join(miss) or "none")
print("missing:", len(miss))
PY
