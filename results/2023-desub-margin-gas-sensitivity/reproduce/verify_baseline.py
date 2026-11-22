import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
output = {}
for name in [
    "fee_signal",
    "flows_mw",
    "shadow_prices",
    "nodal_prices",
    "load_shedding_mw",
    "dispatch_mw",
]:
    original = pd.read_csv(ROOT / "joined" / f"{name}.csv", index_col=0)
    original.index = pd.to_datetime(original.index, utc=True)
    replay = pd.read_csv(ROOT / "sensitivity/baseline/piece00" / f"{name}.csv", index_col=0)
    replay.index = pd.to_datetime(replay.index, utc=True)
    original = original.loc[replay.index, replay.columns]
    difference = np.abs((original - replay).to_numpy())
    output[name] = {
        "rows": len(replay),
        "columns": len(replay.columns),
        "maximum_absolute_difference": float(difference.max()),
        "mean_absolute_difference": float(difference.mean()),
    }
    assert difference.max() < 1e-8, name
(ROOT / "sensitivity/baseline_reproduction.json").write_text(json.dumps(output, indent=2))
print(
    "PASS: 292-hour baseline replay matches attached results "
    "(all six tables; maximum difference <1e-8)."
)
print(json.dumps(output, indent=2))
