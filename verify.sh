#!/bin/sh
set -eu
python3 -m unittest -v
python3 gate.py < canary.json
rc=0
python3 gate.py < regression.json || rc=$?
test "$rc" -eq 1
rc=0
echo '[]' | python3 gate.py || rc=$?
test "$rc" -eq 2
