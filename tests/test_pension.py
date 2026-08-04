import pytest

from finance_manager.pension import (
    compare_with_sacrifice,
    solve_sacrifice_for_target_take_home,
)
from finance_manager.salary import calculate_take_home_pay_with_pension
from finance_manager.auto_enrolment import calculate_auto_enrolment


def test_before_reflects_standard_auto_enrolment_baseline():
    comparison = compare_with_sacrifice(60_000, 8_000)
    baseline = calculate_take_home_pay_with_pension(60_000)
    assert comparison.before.take_home_pay == pytest.approx(baseline.take_home_pay)
    assert comparison.before.employee_pension_contribution == pytest.approx(
        baseline.employee_pension_contribution
    )


def test_employer_contribution_unchanged_by_sacrifice():
    small_sacrifice = compare_with_sacrifice(60_000, 1_000)
    large_sacrifice = compare_with_sacrifice(60_000, 15_000)
    expected_employer = calculate_auto_enrolment(60_000).employer_contribution

    assert small_sacrifice.employer_pension_contribution == pytest.approx(expected_employer)
    assert large_sacrifice.employer_pension_contribution == pytest.approx(expected_employer)


def test_sacrifice_above_statutory_minimum_increases_total_pension_contribution():
    comparison = compare_with_sacrifice(60_000, 8_000)
    # employee is sacrificing more than their statutory 5% would have been
    assert comparison.sacrifice_amount > comparison.before.employee_pension_contribution
    assert comparison.after_total_pension_contribution > comparison.before_total_pension_contribution


def test_compare_with_sacrifice_reduces_take_home():
    comparison = compare_with_sacrifice(60_000, 10_000)
    assert comparison.reduced_gross_income == 50_000
    assert comparison.after.take_home_pay < comparison.before.take_home_pay


def test_sacrifice_above_gross_income_raises():
    with pytest.raises(ValueError):
        compare_with_sacrifice(50_000, 60_000)


def test_solver_finds_sacrifice_that_hits_target():
    gross_income = 60_000
    baseline_take_home = calculate_take_home_pay_with_pension(gross_income).take_home_pay
    target = baseline_take_home - 5_000  # want £5,000 less take-home than the AE baseline

    sacrifice = solve_sacrifice_for_target_take_home(gross_income, target)
    from finance_manager.salary import calculate_take_home_pay
    achieved = calculate_take_home_pay(gross_income - sacrifice).take_home_pay

    assert achieved == pytest.approx(target, abs=0.5)


def test_solver_ceiling_is_pension_free_opt_out_figure():
    from finance_manager.salary import calculate_take_home_pay

    gross_income = 40_000
    opted_out_take_home = calculate_take_home_pay(gross_income).take_home_pay
    baseline_take_home = calculate_take_home_pay_with_pension(gross_income).take_home_pay

    # opting out (sacrifice=0) gives MORE take-home than the standard
    # auto-enrolment baseline, since no pension money leaves your pay at all
    assert opted_out_take_home > baseline_take_home

    # a target just above the opt-out figure should be rejected...
    with pytest.raises(ValueError):
        solve_sacrifice_for_target_take_home(gross_income, opted_out_take_home + 100)

    # ...but the opt-out figure itself should be achievable at sacrifice ≈ 0
    sacrifice = solve_sacrifice_for_target_take_home(gross_income, opted_out_take_home)
    assert sacrifice == pytest.approx(0.0, abs=0.5)

    # For the SAME take-home cost, salary sacrifice actually requires
    # sacrificing a LARGER gross £ amount than the statutory 5% net-pay
    # contribution — because sacrifice gets relief on both tax AND NI
    # (roughly 28% combined), while net-pay only gets tax relief (20%).
    # Each pound of sacrifice "costs" you less take-home, so more raw
    # pounds land in your pension for the same hit to your pocket —
    # which is exactly why sacrifice is considered more efficient.
    from finance_manager.auto_enrolment import calculate_auto_enrolment
    ae = calculate_auto_enrolment(gross_income)
    sacrifice_to_match_baseline = solve_sacrifice_for_target_take_home(gross_income, baseline_take_home)
    assert sacrifice_to_match_baseline > ae.employee_contribution


def test_solver_rejects_negative_target():
    with pytest.raises(ValueError):
        solve_sacrifice_for_target_take_home(40_000, -1)


def test_employer_rate_override_applies_to_full_salary():
    comparison = compare_with_sacrifice(60_000, 8_000, employer_rate=0.06)
    assert comparison.employer_pension_contribution == pytest.approx(60_000 * 0.06)


def test_employer_ni_saved_grows_with_sacrifice_size():
    from finance_manager.employer_ni import calculate_employer_ni

    small_sacrifice = compare_with_sacrifice(60_000, 1_000)
    large_sacrifice = compare_with_sacrifice(60_000, 15_000)

    assert small_sacrifice.employer_ni_saved == pytest.approx(
        calculate_employer_ni(60_000) - calculate_employer_ni(59_000)
    )
    assert large_sacrifice.employer_ni_saved == pytest.approx(
        calculate_employer_ni(60_000) - calculate_employer_ni(45_000)
    )
    assert large_sacrifice.employer_ni_saved > small_sacrifice.employer_ni_saved


def test_employer_ni_saved_independent_of_employer_rate():
    default_rate = compare_with_sacrifice(60_000, 8_000)
    higher_rate = compare_with_sacrifice(60_000, 8_000, employer_rate=0.10)

    assert default_rate.employer_ni_saved == pytest.approx(higher_rate.employer_ni_saved)
    # but the contribution itself does differ
    assert higher_rate.employer_pension_contribution > default_rate.employer_pension_contribution


def test_employer_contribution_if_ni_matched_equals_contribution_plus_saved():
    comparison = compare_with_sacrifice(60_000, 8_000, employer_rate=0.06)
    assert comparison.employer_contribution_if_ni_matched == pytest.approx(
        comparison.employer_pension_contribution + comparison.employer_ni_saved
    )
