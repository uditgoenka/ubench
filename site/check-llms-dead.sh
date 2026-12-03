#!/bin/sh
# Counts dead references left in the llms.txt route.
grep -c "void body\|import { body }" "$(dirname "$0")/app/llms.txt/route.ts" | sed 's/^/dead refs: /'
