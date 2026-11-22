"""Copy private CLI outputs, deterministically gzipping CSVs, to results branch."""

import argparse
import gzip
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "sensitivity"
DEST = Path(
    "/home/ubuntu/repos/gridfee-signal-sensitivity-results/results/2023-desub-margin-gas-sensitivity"
)


def copy_output(source, destination, manifest):
    destination.mkdir(parents=True, exist_ok=True)
    for path in sorted(source.iterdir()):
        if not path.is_file():
            continue
        if path.name in ["redispatch_2023_raw.csv", "redispatch.md", "run_piece.sh"]:
            continue
        if path.name == "dispatch_mw.csv" and path.stat().st_size > 100_000_000:
            with path.open("rb") as reader:
                header = reader.readline()
                part = 0
                while True:
                    rows = [reader.readline() for _ in range(292)]
                    rows = [row for row in rows if row]
                    if not rows:
                        break
                    data = header + b"".join(rows)
                    target = destination / f"dispatch_mw.part{part:02}.csv.gz"
                    target.write_bytes(gzip.compress(data, compresslevel=6, mtime=0))
                    manifest[str(target.relative_to(DEST))] = {
                        "source": f"{path}#data-rows-{part * 292 + 1}-{part * 292 + len(rows)}",
                        "source_bytes": len(data),
                        "source_sha256": hashlib.sha256(data).hexdigest(),
                        "stored_bytes": target.stat().st_size,
                        "stored_sha256": hashlib.file_digest(
                            target.open("rb"), "sha256"
                        ).hexdigest(),
                    }
                    part += 1
            continue
        target = destination / (path.name + ".gz" if path.suffix == ".csv" else path.name)
        if not target.exists():
            if path.suffix == ".csv":
                with (
                    path.open("rb") as reader,
                    target.open("wb") as writer,
                    gzip.GzipFile(
                        filename="", mode="wb", compresslevel=6, fileobj=writer, mtime=0
                    ) as zipped,
                ):
                    shutil.copyfileobj(reader, zipped)
            else:
                shutil.copy2(path, target)
        manifest[str(target.relative_to(DEST))] = {
            "source": str(path),
            "source_bytes": path.stat().st_size,
            "source_sha256": hashlib.file_digest(path.open("rb"), "sha256").hexdigest(),
            "stored_bytes": target.stat().st_size,
            "stored_sha256": hashlib.file_digest(target.open("rb"), "sha256").hexdigest(),
        }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", nargs="+", required=True)
    args = parser.parse_args()
    DEST.mkdir(parents=True, exist_ok=True)
    manifest_path = DEST / "output_sha256.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    for name in args.runs:
        if name == "baseline":
            copy_output(ROOT / "joined", DEST / "raw/baseline_reused", manifest)
            copy_output(OUT / "baseline/piece00", DEST / "raw/baseline_replay/piece00", manifest)
        else:
            for i in range(30):
                d = OUT / name / f"piece{i:02}"
                record = json.loads((d / "execution.json").read_text())
                assert record["returncode"] == 0 or record["outputs_complete_validation_failed"], d
                copy_output(d, DEST / "raw" / name / d.name, manifest)
        manifest_path.write_text(json.dumps(manifest, indent=2))
        print(name, "packaged", flush=True)


if __name__ == "__main__":
    main()
