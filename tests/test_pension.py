import pytest

from finance_manager.pension import (
    compare_with_sacrifice,
    solve_sacrifice_for_target_take_home,
)
from finance_manager.salary import calculate_take_home_pay


def test_compare_with_zero_sacrifice_matches_plain_take_home():
    comparison = compare_with_sacrifice(50_000, 0)
    plain = calculate_take_home_pay(50_000)
    assert comparison.after.take_home_pay == pytest.approx(plain.take_home_pay)
    assert comparison.tax_saved == 0
    assert comparison.ni_saved == 0


def test_compare_with_sacrifice_reduces_take_home_and_saves_tax():
    comparison = compare_with_sacrifice(60_000, 10_000)
    assert comparison.reduced_gross_income == 50_000
    assert comparison.after.take_home_pay < comparison.before.take_home_pay
    assert comparison.tax_saved > 0
    assert comparison.ni_saved > 0


def test_sacrifice_above_gross_income_raises():
    with pytest.raises(ValueError):
        compare_with_sacrifice(50_000, 60_000)


def test_solver_finds_sacrifice_that_hits_target():
    gross_income = 60_000
    current_take_home = calculate_take_home_pay(gross_income).take_home_pay
    target = current_take_home - 5_000  # want £5,000 less take-home than today

    sacrifice = solve_sacrifice_for_target_take_home(gross_income, target)
    achieved = calculate_take_home_pay(gross_income - sacrifice).take_home_pay

    assert achieved == pytest.approx(target, abs=0.5)


def test_solver_rejects_unachievable_target_too_high():
    gross_income = 40_000
    current_take_home = calculate_take_home_pay(gross_income).take_home_pay

    with pytest.raises(ValueError):
        solve_sacrifice_for_target_take_home(gross_income, current_take_home + 1_000)


def test_solver_rejects_negative_target():
    with pytest.raises(ValueError):
        solve_sacrifice_for_target_take_home(40_000, -1)
