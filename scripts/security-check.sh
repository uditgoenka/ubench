#!/bin/sh
# Prints one number: static analysis hits, plus 1 when the dependency scan is not clean.
cd "$(dirname "$0")/.." || exit 2
count='import json,sys; print(len(json.load(sys.stdin)["results"]))'
hits=$(semgrep --config auto --json -q . 2>/dev/null | python3 -c "$count")
osv-scanner --recursive . >/dev/null 2>&1
deps=$?
[ "$deps" -eq 0 ] || deps=1
echo "security problems: $((hits + deps))"
