from dataclasses import replace

import pytest

from model import Params, simulate
from run import tipping_point


@pytest.mark.parametrize("start", [0.1, 0.5, 0.9])
def test_mass_balance(start):
    p = Params(initial_adoption=start)
    r = simulate(p)
    assert p.initial_inventory + r["inflow"] == pytest.approx(
        r["sales"] + r["expired"] + r["final_inventory"])


@pytest.mark.parametrize("start", [0.1, 0.5, 0.9])
def test_stocks_stay_in_range(start):
    p = Params(initial_adoption=start)
    for row in simulate(p)["history"]:
        assert 0 <= row["inventory"] <= p.capacity + 1e-6
        assert 0 <= row["adoption"] <= 1


def test_start_on_each_side_of_tipping_point():
    tp = tipping_point(Params())
    assert simulate(Params(initial_adoption=tp - 0.02))["final_adoption"] < 0.1
    assert simulate(Params(initial_adoption=tp + 0.02))["final_adoption"] > 0.6


def test_smaller_time_step_gives_same_answer():
    p = Params(initial_adoption=0.6)
    coarse = simulate(p, steps_per_month=20)["final_adoption"]
    fine = simulate(p, steps_per_month=80)["final_adoption"]
    assert coarse == pytest.approx(fine, abs=0.005)


def test_no_demand_means_no_sales():
    assert simulate(replace(Params(), demand=0))["sales"] == 0
