import pytest

from finance_manager.plan_contribution import (
    resolve_sacrificed_plan,
    resolve_non_sacrificed_plan,
    resolve_isa_plan,
)
from finance_manager.pension import compare_with_sacrifice, solve_sacrifice_for_target_take_home
from finance_manager.salary import calculate_take_home_pay_with_pension
from finance_manager.isa import calculate_isa_contribution_for_target_take_home


# --- sacrificed ---------------------------------------------------------

def test_resolve_sacrificed_plan_matches_pension_module():
    gross_income = 60_000
    target_take_home = calculate_take_home_pay_with_pension(gross_income).take_home_pay - 5_000

    plan = resolve_sacrificed_plan(gross_income, target_take_home)

    sacrifice_amount = solve_sacrifice_for_target_take_home(gross_income, target_take_home)
    comparison = compare_with_sacrifice(gross_income, sacrifice_amount)

    assert plan.self_contribution == pytest.approx(comparison.sacrifice_amount)
    assert plan.employer_contribution == pytest.approx(comparison.employer_pension_contribution)
    assert plan.tax_paid == pytest.approx(comparison.after.income_tax)
    assert plan.tax_avoided == pytest.approx(comparison.tax_saved + comparison.ni_saved)
    assert plan.student_loan_saved == pytest.approx(comparison.student_loan_saved)
    assert plan.take_home_pay == pytest.approx(comparison.after.take_home_pay)
    assert plan.annual_contribution == pytest.approx(comparison.after_total_pension_contribution)
    assert plan.leverage_ratio == pytest.approx(
        comparison.after_total_pension_contribution / comparison.take_home_reduction
    )
    assert plan.leverage_ratio > 1  # sacrifice should always beat 1:1


def test_resolve_sacrificed_plan_honours_employer_rate_and_student_loan():
    gross_income = 60_000
    target_take_home = calculate_take_home_pay_with_pension(gross_income).take_home_pay - 5_000

    plan = resolve_sacrificed_plan(
        gross_income, target_take_home, student_loan_plan="plan_2", employer_rate=0.06
    )

    sacrifice_amount = solve_sacrifice_for_target_take_home(
        gross_income, target_take_home, student_loan_plan="plan_2"
    )
    comparison = compare_with_sacrifice(
        gross_income, sacrifice_amount, student_loan_plan="plan_2", employer_rate=0.06
    )

    assert plan.employer_contribution == pytest.approx(60_000 * 0.06)
    assert plan.employer_contribution == pytest.approx(comparison.employer_pension_contribution)
    assert plan.take_home_pay == pytest.approx(comparison.after.take_home_pay)
    assert plan.student_loan_saved == pytest.approx(comparison.student_loan_saved)
    assert plan.student_loan_saved > 0  # sacrifice reduces the earnings basis student loan is assessed on


def test_resolve_sacrificed_plan_zero_reduction_gives_none_ratio():
    gross_income = 40_000
    from finance_manager.salary import calculate_take_home_pay

    # target == opt-out ceiling -> sacrifice ~ 0 -> take_home_reduction ~ 0
    opted_out_take_home = calculate_take_home_pay(gross_income).take_home_pay

    plan = resolve_sacrificed_plan(gross_income, opted_out_take_home)
    assert plan.leverage_ratio is None


# --- non_sacrificed ------------------------------------------------------

def test_resolve_non_sacrificed_plan_is_baseline_only():
    gross_income = 45_000
    plan = resolve_non_sacrificed_plan(gross_income)
    baseline = calculate_take_home_pay_with_pension(gross_income)

    assert plan.self_contribution == pytest.approx(baseline.employee_pension_contribution)
    assert plan.employer_contribution == pytest.approx(baseline.employer_pension_contribution)
    assert plan.tax_paid == pytest.approx(baseline.income_tax)
    assert plan.tax_avoided == 0.0
    assert plan.student_loan_saved == 0.0
    assert plan.take_home_pay == pytest.approx(baseline.take_home_pay)
    assert plan.leverage_ratio is None


def test_resolve_non_sacrificed_plan_extra_voluntary_reduces_take_home():
    gross_income = 45_000
    extra = 2_000
    baseline = calculate_take_home_pay_with_pension(gross_income)

    plan = resolve_non_sacrificed_plan(gross_income, extra_voluntary_contribution=extra)

    assert plan.self_contribution == pytest.approx(baseline.employee_pension_contribution + extra)
    assert plan.take_home_pay == pytest.approx(baseline.take_home_pay - extra)
    assert plan.annual_contribution == pytest.approx(plan.self_contribution + plan.employer_contribution)


def test_resolve_non_sacrificed_plan_employer_rate_overrides_statutory():
    gross_income = 45_000
    plan = resolve_non_sacrificed_plan(gross_income, employer_rate=0.05)
    assert plan.employer_contribution == pytest.approx(gross_income * 0.05)


# --- isa -------------------------------------------------------------

def test_resolve_isa_plan_matches_isa_module():
    gross_income = 55_000
    baseline_take_home = calculate_take_home_pay_with_pension(gross_income).take_home_pay
    target_take_home = baseline_take_home - 4_000

    plan = resolve_isa_plan(gross_income, target_take_home)
    isa_result = calculate_isa_contribution_for_target_take_home(gross_income, target_take_home)

    assert plan.self_contribution == pytest.approx(isa_result.isa_contribution)
    assert plan.employer_contribution == 0.0
    assert plan.take_home_pay == pytest.approx(target_take_home)
    assert plan.tax_avoided == 0.0
    assert plan.student_loan_saved == 0.0
    assert plan.leverage_ratio == pytest.approx(1.0)
    assert plan.annual_contribution == pytest.approx(isa_result.isa_contribution)


def test_resolve_isa_plan_unattainable_target_raises():
    gross_income = 30_000
    baseline_take_home = calculate_take_home_pay_with_pension(gross_income).take_home_pay
    with pytest.raises(ValueError):
        resolve_isa_plan(gross_income, baseline_take_home + 1_000)
