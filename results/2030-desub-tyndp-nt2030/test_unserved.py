import importlib.util
from pathlib import Path

import pandas as pd
import pytest


def helper():
    spec = importlib.util.spec_from_file_location(
        "unserved", Path(__file__).with_name("unserved.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_quintiles_conserve_energy_and_hours():
    values = pd.Series(range(20), dtype=float)
    shed = pd.Series([0, 3] * 10, dtype=float)
    frame = helper().bucket(values, shed)
    assert frame.unserved_MWh.sum() == 30
    assert frame.hours_unserved.sum() == 10
    assert frame.hours.sum() == 20


def test_constant_and_empty_buckets():
    module = helper()
    values = pd.Series([2.0, 2.0])
    assert module.bucket(values, values).unserved_MWh.sum() == 4
    assert module.bucket(values.iloc[:0], values.iloc[:0]).empty


def test_mismatched_bucket_timestamps():
    with pytest.raises(ValueError, match="timestamps"):
        helper().bucket(pd.Series([1.0]), pd.Series([1.0], index=[1]))
