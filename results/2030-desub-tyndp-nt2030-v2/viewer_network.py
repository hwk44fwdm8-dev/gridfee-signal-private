"""Write the exact solved (TSO+voltage split) network for older public viewers."""

import sys
from pathlib import Path

import pandas as pd

from gridfee.backcast import split_borders_by_tso, split_borders_by_voltage
from gridfee.data import smard
from gridfee.network import load_network

work = Path(sys.argv[1])
network = split_borders_by_voltage(
    split_borders_by_tso(
        load_network(work / "network"),
        smard.read_table(work / "raw2030", "physical_flows_tso", 2030),
    )
)
out = work / "viewer-network"
out.mkdir(exist_ok=True)
pd.DataFrame([zone.model_dump() for zone in network.zones]).to_csv(out / "zones.csv", index=False)
pd.DataFrame([line.model_dump() for line in network.lines])[
    ["line_id", "from_zone", "to_zone", "susceptance_mw_per_rad", "capacity_mw"]
].to_csv(out / "lines.csv", index=False)
print("Exact solved viewer network:", len(network.zones), "buses;", len(network.lines), "lines")
