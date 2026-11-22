"""Two-run method on the small network of test_backcast, with hand-checkable numbers."""

from __future__ import annotations

import pandas as pd
import pytest
from typer.testing import CliRunner

from gridfee.backcast import BackcastError, run_backcast
from gridfee.cli import app
from gridfee.signal import NEGATIVE, NEUTRAL, POSITIVE
from gridfee.two_run import RedispatchCosts, read_minimum_load, run_two_run_backcast

from .test_backcast import HOURS, NETWORK, _fuel_inputs, _inputs, _write_network, _write_tables


def _two_run(**kwargs):
    return run_two_run_backcast(NETWORK, _inputs(residual_cost=40.0), None, 1000.0, **kwargs)


def test_market_run_ignores_the_line_and_the_grid_run_moves_what_overloads_it():
    """h1: 250 MW of wind in N for 200 MW of load; the 100 MW line takes 100 of N's surplus."""
    result = _two_run()

    # Market: wind covers all load at a price of 0, 150 MW of it would flow over N-S.
    assert result.market_dispatch_mw.loc[HOURS[1], "wind_onshore:N"] == pytest.approx(200.0)
    assert result.market_price.round(6).tolist() == [40.0, 0.0, 40.0, 40.0]
    # Grid: 50 MW of wind down, 50 MW in S up; nothing moves in the other hours.
    moved = result.redispatch_mw.loc[HOURS[1]]
    assert moved["wind_onshore:N"] == pytest.approx(-50.0)
    assert moved["residual:S"] == pytest.approx(50.0)
    assert result.redispatch_mw.drop(index=HOURS[1]).abs().to_numpy().max() == 0.0
    assert result.opf.flows_mw["N-S"].abs().max() <= 100.0 + 1e-6
    assert result.opf.dispatch_mw.loc[HOURS[1], "wind_onshore:N"] == pytest.approx(150.0)
    hourly = result.hourly()
    assert hourly.loc[HOURS[1]].tolist() == pytest.approx([50.0, 50.0, 0.0, 50 * 41.0 + 50 * 1.0])
    raised, lowered = result.by_zone()
    assert raised.loc[HOURS[1], "S"] == pytest.approx(50.0)
    assert lowered.loc[HOURS[1], "N"] == pytest.approx(50.0)
    assert raised.sum().sum() == pytest.approx(50.0)


def test_fee_signal_comes_from_the_grid_run():
    """The line is worth what one MW more of it saves: 41 up in S and 1 down in N."""
    result = _two_run()

    assert abs(result.opf.shadow_prices.loc[HOURS[1], "N-S"]) == pytest.approx(42.0)
    assert result.signal.signal.loc[HOURS[1]].tolist() == pytest.approx([31.5, -10.5])
    labels = result.signal.classification
    assert labels.loc[HOURS[1]].to_dict() == {"N": POSITIVE, "S": NEGATIVE}
    assert (labels.drop(index=HOURS[1]) == NEUTRAL).all().all()


def test_curtailment_cost_and_markup_set_the_cost_of_moving():
    result = _two_run(costs=RedispatchCosts(markup=2.0, curtailment_cost=70.0))

    assert result.redispatch_mw.loc[HOURS[1], "wind_onshore:N"] == pytest.approx(-50.0)
    assert result.redispatch_cost_eur[HOURS[1]] == pytest.approx(50 * 42.0 + 50 * 72.0)
    assert abs(result.opf.shadow_prices.loc[HOURS[1], "N-S"]) == pytest.approx(114.0)
    with pytest.raises(BackcastError, match="markup"):
        RedispatchCosts(markup=0.0)
    with pytest.raises(BackcastError, match="curtailment"):
        RedispatchCosts(curtailment_cost=-1.0)


def test_cheaper_plant_behind_the_line_is_lowered_for_a_dearer_one():
    """h0 of test_fuel_costs_put_a_price_on_the_full_line: lignite (30) in N, gas (90) in S."""
    inputs = _fuel_inputs(generation_costs={"lignite": 30.0, "gas": 90.0})
    result = run_two_run_backcast(NETWORK, inputs, HOURS[[0]], 1000.0)
    single = run_backcast(NETWORK, inputs, HOURS[[0]], 1000.0)

    moved = result.redispatch_mw.loc[HOURS[0]]
    assert set(moved[moved < 0].index.str.split(":").str[0]) == {"lignite"}
    assert set(moved[moved > 0].index.str.split(":").str[0]) == {"gas"}
    assert moved.sum() == pytest.approx(0.0, abs=1e-6)
    # The grid run ends at the single run's dispatch; its line price holds two markups more.
    after = result.opf.dispatch_mw.loc[HOURS[0]]
    assert after.tolist() == pytest.approx(single.opf.dispatch_mw.loc[HOURS[0], after.index])
    assert abs(result.opf.shadow_prices.loc[HOURS[0], "N-S"]) == pytest.approx(62.0)
    volume = result.hourly().loc[HOURS[0]]
    assert volume["cost_eur"] == pytest.approx(volume["raised_mwh"] * 62.0)


def _lignite_run(**costs):
    """h0: the market run has 80 MW of lignite (30) in N; 40 MW of it must go to gas (90) in S."""
    inputs = _fuel_inputs(generation_costs={"lignite": 30.0, "gas": 90.0})
    return run_two_run_backcast(NETWORK, inputs, HOURS[[0]], 1000.0, costs=RedispatchCosts(**costs))


def test_lignite_is_lowered_down_to_its_minimum_load_and_wind_after_it():
    half = _lignite_run(minimum_load={"lignite": 0.5}).redispatch_mw.loc[HOURS[0]]
    assert half[half != 0].to_dict() == pytest.approx({"lignite:N": -40.0, "gas:S": 40.0})

    # At full minimum load lignite stays; wind is curtailed at the market price (30) + 1.
    full = _lignite_run(minimum_load={"lignite": 1.0})
    moved = full.redispatch_mw.loc[HOURS[0]]
    assert moved[moved != 0].to_dict() == pytest.approx({"wind_onshore:N": -40.0, "gas:S": 40.0})
    assert full.below_minimum_mw.to_numpy().max() == 0.0
    assert full.redispatch_cost_eur[HOURS[0]] == pytest.approx(40 * 91.0 + 40 * 31.0)
    assert abs(full.opf.shadow_prices.loc[HOURS[0], "N-S"]) == pytest.approx(122.0)


def test_lowering_below_the_minimum_load_costs_the_below_minimum_cost_on_top():
    """Floor 60 MW; curtailing wind at 1000 is dearer than 20 MW of lignite below it at 100."""
    result = _lignite_run(
        curtailment_cost=1000.0, minimum_load={"lignite": 0.75}, below_minimum_cost=100.0
    )

    moved = result.redispatch_mw.loc[HOURS[0]]
    assert moved[moved != 0].to_dict() == pytest.approx({"lignite:N": -40.0, "gas:S": 40.0})
    assert result.below_minimum_mw.loc[HOURS[0], "lignite:N"] == pytest.approx(20.0)
    assert result.hourly().loc[HOURS[0], "below_minimum_mwh"] == pytest.approx(20.0)
    assert result.redispatch_cost_eur[HOURS[0]] == pytest.approx(40 * 91 - 40 * 29 + 20 * 100)
    assert abs(result.opf.shadow_prices.loc[HOURS[0], "N-S"]) == pytest.approx(91.0 + 71.0)
    assert result.opf.dispatch_mw.loc[HOURS[0], "lignite:N"] == pytest.approx(40.0)


def test_minimum_load_needs_a_cost_and_shares_between_zero_and_one(tmp_path):
    inputs = _fuel_inputs(generation_costs={"lignite": 30.0, "gas": 90.0})
    with pytest.raises(BackcastError, match="below_minimum_cost"):
        run_two_run_backcast(
            NETWORK, inputs, HOURS[[0]], None, costs=RedispatchCosts(minimum_load={"lignite": 0.5})
        )
    with pytest.raises(BackcastError, match="minimum load of lignite"):
        RedispatchCosts(minimum_load={"lignite": 1.5})
    with pytest.raises(BackcastError, match="below minimum load"):
        RedispatchCosts(below_minimum_cost=0.0)

    path = tmp_path / "minimum_load.csv"
    path.write_text("# note\ntechnology,minimum_load\nlignite,0.5\ngas,0.45\n", encoding="utf-8")
    assert read_minimum_load(path) == {"lignite": 0.5, "gas": 0.45}
    path.write_text("technology,minimum_load\nlignite,0.5\nlignite,0.4\n", encoding="utf-8")
    with pytest.raises(BackcastError, match="twice"):
        read_minimum_load(path)


def test_shipped_minimum_load_names_fuels_of_the_cost_table():
    shares = read_minimum_load("data/costs/minimum_load.csv")
    assert set(shares) == {"lignite", "hard_coal", "gas", "nuclear"}
    assert all(0 < share < 1 for share in shares.values())


def test_results_do_not_depend_on_the_chunks_or_a_subset_of_hours():
    whole = _two_run()
    chunked = _two_run(chunk_hours=3)
    subset = run_two_run_backcast(NETWORK, _inputs(residual_cost=40.0), HOURS[[1]], 1000.0)

    pd.testing.assert_frame_equal(whole.redispatch_mw, chunked.redispatch_mw)
    pd.testing.assert_frame_equal(whole.signal.signal, chunked.signal.signal, check_freq=False)
    pd.testing.assert_frame_equal(whole.redispatch_mw.loc[HOURS[[1]]], subset.redispatch_mw)


def test_cli_backcast_two_run_writes_the_redispatch_and_leaves_the_single_run_as_it_is(tmp_path):
    _write_tables(tmp_path / "raw")
    _write_network(tmp_path / "net")
    base = ["backcast", "--year", "2023", "--network", str(tmp_path / "net"), "--data"]
    base += [str(tmp_path / "raw"), "--residual-cost", "40", "--out"]

    single = CliRunner().invoke(app, base + [str(tmp_path / "single")])
    CliRunner().invoke(app, base + [str(tmp_path / "chosen"), "--method", "single"])
    two = CliRunner().invoke(app, base + [str(tmp_path / "two"), "--method", "two-run"])

    assert "validation failed" in two.output and "Two-run method" in two.output
    assert "0.1 GWh raised and 0.1 GWh lowered in 1 hours" in two.output
    signal = pd.read_csv(tmp_path / "two" / "fee_signal.csv", index_col=0)
    assert signal.iloc[1].round(6).tolist() == [31.5, -10.5]
    moved = pd.read_csv(tmp_path / "two" / "redispatch_mw.csv", index_col=0)
    assert moved.iloc[1].round(6).to_dict() == {
        "wind_onshore:N": -50.0,
        "import:X": 0.0,
        "residual:N": 0.0,
        "residual:S": 50.0,
    }
    hourly = pd.read_csv(tmp_path / "two" / "redispatch_hourly.csv", index_col=0)
    assert hourly["raised_mwh"].round(6).tolist() == [0.0, 50.0, 0.0, 0.0]
    lowered = pd.read_csv(tmp_path / "two" / "redispatch_lowered_by_zone_mw.csv", index_col=0)
    assert lowered["N"].round(6).tolist() == [0.0, 50.0, 0.0, 0.0]

    # Without the option, and with --method single, the files are those of the single run.
    assert "Two-run" not in single.output
    names = sorted(path.name for path in (tmp_path / "single").iterdir())
    assert not [name for name in names if "redispatch" in name or "market" in name]
    assert names == sorted(path.name for path in (tmp_path / "chosen").iterdir())
    for name in names:
        left = (tmp_path / "single" / name).read_text(encoding="utf-8")
        assert left == (tmp_path / "chosen" / name).read_text(encoding="utf-8"), name
    signal = pd.read_csv(tmp_path / "single" / "fee_signal.csv", index_col=0)
    assert signal.iloc[1].round(6).tolist() == [30.0, -10.0]

    # A single run into the directory of a two-run leaves none of its redispatch files.
    CliRunner().invoke(app, base + [str(tmp_path / "two")])
    assert names == sorted(path.name for path in (tmp_path / "two").iterdir())

    # A minimum load for the residual plants of S, which the market run does not run in h1.
    (tmp_path / "minimum.csv").write_text("technology,minimum_load\nresidual,0.5\n")
    floor = ["--method", "two-run", "--minimum-load", str(tmp_path / "minimum.csv")]
    kept = CliRunner().invoke(app, base + [str(tmp_path / "floor"), *floor])
    assert "Minimum load (ASSUMPTION" in kept.output and "residual 50%" in kept.output
    hourly = pd.read_csv(tmp_path / "floor" / "redispatch_hourly.csv", index_col=0)
    assert hourly["below_minimum_mwh"].tolist() == [0.0] * 4
    assert hourly["raised_mwh"].round(6).tolist() == [0.0, 50.0, 0.0, 0.0]

    bad = CliRunner().invoke(app, base + [str(tmp_path / "bad"), "--method", "three"])
    assert bad.exit_code == 1 and "--method must be one of single, two-run" in bad.output
