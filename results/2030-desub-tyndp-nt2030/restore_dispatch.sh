#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${1:?usage: restore_dispatch.sh OUTPUT.csv.gz}
cat "$HERE"/dispatch_mw.csv.gz.parts/part* > "$OUT"
gzip -t "$OUT"
