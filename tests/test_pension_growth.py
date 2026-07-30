import pytest

from finance_manager.pension_growth import (
    project_growth,
    compare_growth_scenarios,
    projection_to_dicts,
)


def test_single_year_no_contribution():
    # £10,000 at 5% growth, no contribution, 1 year -> £10,500
    records = project_growth(10_000, 0, 0.05, 1)
    assert len(records) == 1
    assert records[0].start_balance == 10_000
    assert records[0].growth == pytest.approx(500.0)
    assert records[0].end_balance == pytest.approx(10_500.0)


def test_contribution_grows_in_same_year():
    # £0 start, £1,000 contribution, 10% growth, 1 year
    # -> balance after contribution = 1,000, growth = 100, end = 1,100
    records = project_growth(0, 1_000, 0.10, 1)
    assert records[0].end_balance == pytest.approx(1_100.0)


def test_multi_year_compounding():
    # £1,000 start, £0 contribution, 10% growth, 3 years
    # year 1: 1,100 | year 2: 1,210 | year 3: 1,331
    records = project_growth(1_000, 0, 0.10, 3)
    assert len(records) == 3
    assert records[0].end_balance == pytest.approx(1_100.0)
    assert records[1].end_balance == pytest.approx(1_210.0)
    assert records[2].end_balance == pytest.approx(1_331.0)
    # each year's start balance should equal the previous year's end balance
    assert records[1].start_balance == pytest.approx(records[0].end_balance)


def test_zero_years_returns_empty_list():
    assert project_growth(5_000, 1_000, 0.05, 0) == []


def test_negative_inputs_raise():
    with pytest.raises(ValueError):
        project_growth(-1, 0, 0.05, 5)
    with pytest.raises(ValueError):
        project_growth(0, -1, 0.05, 5)
    with pytest.raises(ValueError):
        project_growth(0, 0, 0.05, -1)
    with pytest.raises(ValueError):
        project_growth(0, 0, -1.5, 5)


def test_compare_scenarios_higher_contribution_wins():
    scenarios = compare_growth_scenarios(
        starting_balance=0,
        contributions={"low": 2_000, "high": 8_000},
        annual_growth_rate=0.05,
        years=10,
    )
    final_low = scenarios["low"][-1].end_balance
    final_high = scenarios["high"][-1].end_balance
    assert final_high > final_low


def test_projection_to_dicts_shape():
    records = project_growth(1_000, 500, 0.05, 2)
    dicts = projection_to_dicts(records)
    assert len(dicts) == 2
    assert set(dicts[0].keys()) == {"year", "start_balance", "contribution", "growth", "end_balance"}
