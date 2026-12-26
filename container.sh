#!/bin/sh
set -eu
docker build -t canary-gate:ci .
docker run --read-only --rm -i canary-gate:ci < canary.json
rc=0
docker run --read-only --rm -i canary-gate:ci < regression.json || rc=$?
test "$rc" -eq 1
docker save -o gate.tar canary-gate:ci
