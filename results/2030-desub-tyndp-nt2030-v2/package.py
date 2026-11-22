"""Copy completed outputs into this private result directory, retaining viewer support."""

import gzip
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

MAX_GIT_FILE_BYTES = 100_000_000
CHUNK_BYTES = 50_000_000


def split_archive(path):
    if path.stat().st_size <= MAX_GIT_FILE_BYTES:
        return
    parts = path.with_name(path.name + ".parts")
    parts.mkdir(exist_ok=True)
    for old_part in parts.glob("part[0-9][0-9][0-9]"):
        old_part.unlink()
    with path.open("rb") as source:
        number = 0
        while block := source.read(CHUNK_BYTES):
            (parts / f"part{number:03d}").write_bytes(block)
            number += 1
    path.unlink()


def main():
    work = Path(sys.argv[1])
    target = Path(__file__).parent
    manifest = {}
    for path in sorted((work / "joined").glob("*.csv")):
        manifest[path.name] = {
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        if path.stat().st_size > 50_000_000:
            with path.open("rb") as source, gzip.open(target / f"{path.name}.gz", "wb") as out:
                shutil.copyfileobj(source, out)
            if path.stem in {"fee_signal", "flows_mw", "shadow_prices", "load_shedding_mw"}:
                pd.read_csv(path, index_col=0).to_parquet(
                    target / f"{path.stem}.parquet", compression="gzip"
                )
            split_archive(target / f"{path.name}.gz")
        else:
            shutil.copy2(path, target / path.name)
    for name in ["network", "viewer-network", "shares", "hours"]:
        destination = target / name
        destination.mkdir(exist_ok=True)
        for path in sorted((work / name).glob("*.csv")):
            if not path.name.startswith("capacity_factors_"):
                shutil.copy2(path, destination / path.name)
    logs = target / "logs"
    logs.mkdir(exist_ok=True)
    for pattern in ["piece*.log", "piece*.time", "piece*.command.json", "piece*.status.json"]:
        for path in work.glob(pattern):
            shutil.copy2(path, logs / path.name)
    for path in sorted(work.glob("piece*/validation.md")):
        shutil.copy2(path, logs / f"{path.parent.name}-validation.md")
    if (work / "winter2023").exists():
        shutil.copytree(work / "winter2023", target / "winter2023", dirs_exist_ok=True)
        for suffix in ["log", "time", "command.json", "status.json"]:
            shutil.copy2(work / f"winter2023.{suffix}", logs / f"winter2023.{suffix}")
    (target / "OUTPUT-MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (target / "environment.txt").write_text(
        subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
    )
    oversized = [
        str(p) for p in target.rglob("*") if p.is_file() and p.stat().st_size > 100_000_000
    ]
    assert not oversized, oversized
    print(
        "Packaged",
        len(manifest),
        "CSV outputs; compressed files >50 MB; viewer Parquet fallbacks retained",
    )


if __name__ == "__main__":
    main()
