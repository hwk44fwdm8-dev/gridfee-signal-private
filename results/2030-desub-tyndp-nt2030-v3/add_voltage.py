import sys

import pandas as pd

lines = pd.read_csv(sys.argv[1], dtype={"line_id": str})
branches = pd.read_csv("data/networks/desub/branches.csv", comment="#", dtype={"line_id": str})
kv = branches[branches["connected"]].set_index("line_id")["voltage_kv"]
assert kv.index.is_unique and set(lines["line_id"]) <= set(kv.index)
lines["voltage_kv"] = lines["line_id"].map(kv).where(lambda v: v > 0)
lines.to_csv(sys.argv[1], index=False)
