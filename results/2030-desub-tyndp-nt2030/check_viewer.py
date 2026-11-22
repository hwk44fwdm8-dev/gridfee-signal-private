"""Run with public-main src on PYTHONPATH and its viewer dependencies installed."""

import sys
from pathlib import Path

from gridfee.viewer import _load

for directory in map(Path, sys.argv[2:]):
    tables, network = _load(directory, Path(sys.argv[1]))
    print(
        f"PUBLIC MAIN VIEWER: PASS {directory}: "
        f"{len(tables.flows_mw)} solved hours; {len(tables.signal)} signal hours; "
        f"{len(network.zones)} modeled buses"
    )
