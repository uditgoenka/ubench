#!/bin/sh
# Prints one number: static analysis hits, plus 1 when the dependency scan is not clean,
# plus 1 when the stop hook does not ask for a yes before a ledger it did not write runs.
cd "$(dirname "$0")/.." || exit 2
count='import json,sys; print(len(json.load(sys.stdin)["results"]))'
if command -v semgrep >/dev/null 2>&1; then
	hits=$(semgrep --config auto --json -q . 2>/dev/null | python3 -c "$count")
else
	# a missing scanner is a problem, never a clean scan
	hits=1
fi
case "$hits" in ''|*[!0-9]*) hits=1 ;; esac  # empty or non-numeric: the scan itself failed
osv-scanner --recursive . >/dev/null 2>&1
deps=$?
[ "$deps" -eq 0 ] || deps=1
asks=1
python3 scripts/hook-asks.py >/dev/null 2>&1 && asks=0
echo "security problems: $((hits + deps + asks))"
