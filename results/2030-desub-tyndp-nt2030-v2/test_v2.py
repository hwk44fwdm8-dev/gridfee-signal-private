import gzip
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest


def test_piece_uses_both_border_flags(tmp_path, monkeypatch):
    for key in ["GRID", "WORK", "CONVERTER"]:
        monkeypatch.setenv(key, str(tmp_path))
    spec = importlib.util.spec_from_file_location(
        "pipeline_v2", Path(__file__).with_name("pipeline.py")
    )
    pipeline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    monkeypatch.setattr(pipeline.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0))
    monkeypatch.setattr(pipeline, "validate_piece", lambda *a: None)
    pipeline.piece(0)
    command = json.loads((tmp_path / "piece00.command.json").read_text())
    assert command[command.index("--borders-by-tso") + 1] == "--borders-by-voltage"
    assert "--capacity-factors" not in command


def test_voltage_annotation_keeps_dc_empty(tmp_path):
    directory = tmp_path / "data/networks/desub"
    directory.mkdir(parents=True)
    pd.DataFrame(
        {"line_id": ["ac", "dc"], "connected": [True, True], "voltage_kv": [380, 0]}
    ).to_csv(directory / "branches.csv", index=False)
    path = tmp_path / "lines.csv"
    pd.DataFrame({"line_id": ["ac", "dc"]}).to_csv(path, index=False)
    subprocess.run(
        [sys.executable, str(Path(__file__).with_name("add_voltage.py")), str(path)],
        cwd=tmp_path,
        check=True,
    )
    frame = pd.read_csv(path).set_index("line_id")
    assert frame.loc["ac", "voltage_kv"] == 380
    assert pd.isna(frame.loc["dc", "voltage_kv"])


def verifier():
    spec = importlib.util.spec_from_file_location(
        "verify_v2", Path(__file__).with_name("verify_outputs.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_archive_verification_all_storage_forms(tmp_path):
    payload = b"hour,bus\n2030-01-01,2.0\n"
    zipped = gzip.compress(payload)
    (tmp_path / "plain.csv").write_bytes(payload)
    (tmp_path / "compressed.csv.gz").write_bytes(zipped)
    parts = tmp_path / "split.csv.gz.parts"
    parts.mkdir()
    (parts / "part000").write_bytes(zipped[:10])
    (parts / "part001").write_bytes(zipped[10:])
    manifest = {
        name: {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}
        for name in ["plain.csv", "compressed.csv", "split.csv"]
    }
    (tmp_path / "OUTPUT-MANIFEST.json").write_text(json.dumps(manifest))
    verifier().verify(tmp_path)
    (tmp_path / "plain.csv").write_bytes(payload.replace(b"2.0", b"3.0"))
    with pytest.raises(AssertionError, match="plain.csv"):
        verifier().verify(tmp_path)


def test_empty_manifest_rejected(tmp_path):
    (tmp_path / "OUTPUT-MANIFEST.json").write_text("{}")
    with pytest.raises(ValueError, match="no CSV"):
        verifier().verify(tmp_path)
