import hashlib
import json
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
REPO = Path("/home/ubuntu/repos/gridfee-signal-private")
OUT = ROOT / "sensitivity"
OUT.mkdir(exist_ok=True)
hours = pd.date_range("2023-01-01", "2024-01-01", freq="h", inclusive="left", tz="Europe/Berlin")
for i in range(30):
    block = hours[i * 292 : (i + 1) * 292]
    block = block[
        ~block.isin(pd.date_range("2023-06-17 20:00", periods=4, freq="h", tz="Europe/Berlin"))
    ]
    (OUT / "hours").mkdir(exist_ok=True)
    pd.Series(block, name="hour").to_csv(OUT / "hours" / f"{i:02}.csv", index=False)
lines = pd.read_csv(ROOT / "network/lines.csv")
branches = pd.read_csv(REPO / "data/networks/desub/branches.csv", comment="#").set_index("line_id")
kind = lines.line_id.map(branches.kind)
assert kind.notna().all()
for margin in [0.7, 0.85, 1.0]:
    d = OUT / f"network_{margin:.2f}"
    d.mkdir(exist_ok=True)
    shutil.copy(ROOT / "network/zones.csv", d / "zones.csv")
    copy = lines.copy()
    copy.loc[kind != "dc_link", "capacity_mw"] *= margin / 0.7
    copy.to_csv(d / "lines.csv", index=False)
    print(margin, kind.value_counts().to_dict())
manifest = {}
for p in [
    *(ROOT / "network").glob("*.csv"),
    *(ROOT / "shares").glob("*.csv"),
    *(ROOT / "data/raw").glob("*.csv"),
    REPO / "data/costs/generation_costs_2023.csv",
    REPO / "data/costs/fuel_prices_2023.csv",
]:
    manifest[str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
(OUT / "input_sha256.json").write_text(json.dumps(manifest, indent=2))
