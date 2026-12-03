#!/bin/sh
# Prints how many Dataset JSON-LD blocks lack a license field.
grep -c 'license: "https://www.apache.org/licenses/LICENSE-2.0"' app/benchmark/page.tsx | awk '{print "missing: " (1-$1)}'
