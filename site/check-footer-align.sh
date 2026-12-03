#!/bin/sh
# Footer agent icons must sit inside the Project column, not a right-aligned bottom row.
cd "$(dirname "$0")"
n=0
grep -q 'foot-bottom' app/footer.tsx && n=$((n+1))
awk '/title="Project"/,/<\/Col>/' app/footer.tsx | grep -q '<AgentLinks' || n=$((n+1))
echo "misaligned: $n"
