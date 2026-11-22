#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
GRID_COMMIT=${1:?usage: run.sh GRID_COMMIT [prepare|first|remaining|join|winter|all]}
MODE=${2:-all}
PRIVATE_REPO=${PRIVATE_REPO:-$HOME/repos/gridfee-signal-private}
PUBLIC_REPO=${PUBLIC_REPO:-$HOME/repos/gridfee-signal}
CONVERTER=${CONVERTER:-$HOME/repos/gridfee-signal-tyndp-converter}
GRID=${GRID:-$HOME/repos/gridfee-signal-private-2030-v2}
WORK=${WORK:-$HOME/work/desub2030/run-v2-$GRID_COMMIT}
export GRID WORK CONVERTER
if [[ ! -d "$GRID" ]]; then git -C "$PRIVATE_REPO" worktree add --detach "$GRID" "$GRID_COMMIT"; fi
if [[ "$(git -C "$GRID" rev-parse HEAD)" != "$(git -C "$PRIVATE_REPO" rev-parse "$GRID_COMMIT")" ]]; then
  test -z "$(git -C "$GRID" status --porcelain)"
  git -C "$GRID" switch --detach "$GRID_COMMIT"
fi
if [[ ! -d "$CONVERTER" ]]; then git -C "$PUBLIC_REPO" worktree add --detach "$CONVERTER" c5a9b63; fi
test "$(git -C "$CONVERTER" rev-parse --short=7 HEAD)" = c5a9b63
if [[ ! -x "$GRID/.venv/bin/python" ]]; then
  python3 -m venv "$GRID/.venv"
  "$GRID/.venv/bin/pip" install -e "$GRID[dev]" openpyxl
fi
if ! "$GRID/.venv/bin/python" -c 'import openpyxl' 2>/dev/null; then "$GRID/.venv/bin/pip" install openpyxl; fi
exec "$GRID/.venv/bin/python" "$HERE/pipeline.py" "$MODE"
