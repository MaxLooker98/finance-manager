import pytest

from finance_manager.isa import (
    calculate_isa_contribution_for_target_take_home,
    ANNUAL_ISA_ALLOWANCE,
)
from finance_manager.salary import calculate_take_home_pay_with_pension


def test_isa_contribution_is_baseline_minus_target():
    baseline = calculate_take_home_pay_with_pension(60_000).take_home_pay
    result = calculate_isa_contribution_for_target_take_home(60_000, 40_000)
    assert result.isa_contribution == pytest.approx(baseline - 40_000)


def test_isa_contribution_flags_exceeding_annual_allowance():
    result = calculate_isa_contribution_for_target_take_home(60_000, 10_000)
    assert result.isa_contribution > ANNUAL_ISA_ALLOWANCE
    assert result.exceeds_annual_isa_allowance is True


def test_isa_contribution_within_allowance_not_flagged():
    result = calculate_isa_contribution_for_target_take_home(60_000, 42_000)
    assert result.isa_contribution < ANNUAL_ISA_ALLOWANCE
    assert result.exceeds_annual_isa_allowance is False


def test_isa_rejects_unachievable_target():
    with pytest.raises(ValueError):
        calculate_isa_contribution_for_target_take_home(30_000, 999_999)


def test_isa_rejects_negative_target():
    with pytest.raises(ValueError):
        calculate_isa_contribution_for_target_take_home(30_000, -1)


def test_isa_contribution_matches_pension_take_home_reduction():
    # for the SAME target take-home, the ISA route and the sacrifice route
    # both give up the exact same amount of spending power — the whole
    # point of comparing them fairly
    from finance_manager.pension import solve_sacrifice_for_target_take_home, compare_with_sacrifice

    gross_income = 60_000
    target = 40_000

    isa_result = calculate_isa_contribution_for_target_take_home(gross_income, target)
    sacrifice = solve_sacrifice_for_target_take_home(gross_income, target)
    comparison = compare_with_sacrifice(gross_income, sacrifice)

    assert isa_result.isa_contribution == pytest.approx(comparison.take_home_reduction, abs=0.5)
