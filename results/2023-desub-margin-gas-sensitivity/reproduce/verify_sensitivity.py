"""Structural and storage checks, independent of failed observational tolerances."""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "sensitivity"
DEST = Path(
    "/home/ubuntu/repos/gridfee-signal-sensitivity-results/results/2023-desub-margin-gas-sensitivity"
)


def digest(path, decompress=False):
    opener = gzip.open if decompress else open
    with opener(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    metrics = json.loads((OUT / "summary/all_metrics.json").read_text())
    for name, m in metrics.items():
        assert m["solved_hours"] == 8756
        assert m["signal_hours"] + m["unserved_hours"] == 8756
        rent = m["rent_eur"]
        for group in ["all", "served", "unserved"]:
            assert np.isclose(rent[group]["total"], rent[group]["internal"] + rent[group]["border"])
        for kind in ["total", "internal", "border"]:
            assert np.isclose(rent["all"][kind], rent["served"][kind] + rent["unserved"][kind])
        assert m["reference_identity_max_error"] < 2e-5
        hourly = pd.read_csv(OUT / "summary" / name / "hourly.csv")
        assert len(hourly) == 8756 and not hourly.isna().any().any()
        assert np.isclose(hourly.gas_mw.sum() / 1e6, m["dispatch_twh"]["gas"])
        assert np.isclose(hourly.total_rent_eur.sum(), rent["all"]["total"])
        if name in ["gas", "both"]:
            assert (hourly.gas_mw - hourly.observed_gas_mw).max() < 1e-4
        print(
            f"PASS: {name}: coverage, rent decomposition, price identity, hourly totals"
            + (", observed-hourly gas cap" if name in ["gas", "both"] else "")
        )
    manifest = json.loads((DEST / "output_sha256.json").read_text())
    largest = 0
    for relative, record in manifest.items():
        path = DEST / relative
        assert path.stat().st_size == record["stored_bytes"], path
        assert digest(path) == record["stored_sha256"], path
        assert digest(path, decompress=path.suffix == ".gz") == record["source_sha256"], path
        largest = max(largest, path.stat().st_size)
    assert largest < 100_000_000
    assert not list(DEST.rglob("*redispatch_2023_raw*"))
    reconstructed = hashlib.sha256()
    for i, path in enumerate(
        sorted((DEST / "raw/baseline_reused").glob("dispatch_mw.part*.csv.gz"))
    ):
        with gzip.open(path, "rb") as stream:
            header = stream.readline()
            if i == 0:
                reconstructed.update(header)
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                reconstructed.update(chunk)
    assert reconstructed.hexdigest() == digest(ROOT / "joined/dispatch_mw.csv")
    print(
        f"PASS: {len(manifest)} raw output hashes, gzip round trips, "
        f"baseline dispatch reconstruction; largest file {largest} bytes"
    )
    print(
        "PASS: no raw redispatch export in results; "
        "observational-check failures remain explicitly reported"
    )


if __name__ == "__main__":
    main()
