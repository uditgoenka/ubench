#!/usr/bin/env bash
# Builds the Cloudflare worker, serves it with wrangler dev, and loads every
# page and agent file from it. Prints "worker fails: N"; 0 means all of it serves.
set -u
cd "$(dirname "$0")/.."
port=8797
log=$(mktemp)
if ! npx opennextjs-cloudflare build >"$log" 2>&1; then
  tail -5 "$log"; rm -f "$log"; echo "worker fails: 100"; exit 0
fi
set -m
npx wrangler dev --port "$port" >"$log" 2>&1 &
pid=$!
trap 'kill -- -"$pid" 2>/dev/null; wait "$pid" 2>/dev/null; rm -f "$log"' EXIT
for _ in $(seq 90); do curl -s -o /dev/null "http://localhost:$port/" && break; sleep 1; done
fails=0
for p in / /skills /docs /guide /example /slop /benchmark /index.md /skills.md /docs.md /guide.md /example.md /slop.md /benchmark.md /llms.txt /llms-full.txt /rss.xml /sitemap.xml /robots.txt "/.well-known/search?q=example"; do
  code=$(curl -s -o /dev/null -w '%{http_code}' "http://localhost:$port$p")
  [ "$code" = 200 ] || { fails=$((fails + 1)); echo "$code $p"; }
done
grep -m1 -E "Error: " "$log"
gaps=$(python3 checks/md-parity.py "http://localhost:$port" | sed -n 's/^md gaps: //p')
echo "md gaps: ${gaps:-100}"
echo "worker fails: $((fails + ${gaps:-100}))"
