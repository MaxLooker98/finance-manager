import pytest

from finance_manager.student_loan import (
    calculate_student_loan_repayment,
    calculate_total_repayment,
    PLAN_THRESHOLDS,
)


def test_no_repayment_below_threshold():
    result = calculate_student_loan_repayment(20_000, "plan_2")
    assert result.repayment == 0.0


def test_no_repayment_exactly_at_threshold():
    threshold = PLAN_THRESHOLDS["plan_1"]
    result = calculate_student_loan_repayment(threshold, "plan_1")
    assert result.repayment == 0.0


def test_nine_percent_above_threshold_for_undergraduate_plans():
    for plan in ("plan_1", "plan_2", "plan_4", "plan_5"):
        threshold = PLAN_THRESHOLDS[plan]
        earnings = threshold + 10_000
        result = calculate_student_loan_repayment(earnings, plan)
        assert result.rate == 0.09
        assert result.repayment == pytest.approx(10_000 * 0.09)


def test_six_percent_above_threshold_for_postgraduate():
    threshold = PLAN_THRESHOLDS["postgraduate"]
    result = calculate_student_loan_repayment(threshold + 10_000, "postgraduate")
    assert result.rate == 0.06
    assert result.repayment == pytest.approx(10_000 * 0.06)


def test_plan_2_matches_gov_uk_monthly_worked_example():
    # gov.uk: "9% of your monthly income over £2,448 towards your Plan 2 loan"
    # -> annualised, that's 9% of (annual income - ~29,376) each year
    result = calculate_student_loan_repayment(35_000, "plan_2")
    monthly = result.repayment / 12
    assert monthly == pytest.approx(42.11, abs=0.5)


def test_invalid_plan_raises():
    with pytest.raises(ValueError):
        calculate_student_loan_repayment(30_000, "plan_3")


def test_negative_earnings_raises():
    with pytest.raises(ValueError):
        calculate_student_loan_repayment(-1, "plan_1")


def test_total_repayment_combines_undergraduate_and_postgraduate():
    only_undergrad = calculate_total_repayment(35_000, undergraduate_plan="plan_2")
    both = calculate_total_repayment(35_000, undergraduate_plan="plan_2", has_postgraduate_loan=True)
    postgrad_only = calculate_total_repayment(35_000, has_postgraduate_loan=True)

    assert both == pytest.approx(only_undergrad + postgrad_only)


def test_total_repayment_with_no_loans_is_zero():
    assert calculate_total_repayment(50_000) == 0.0


def test_total_repayment_rejects_invalid_undergraduate_plan():
    with pytest.raises(ValueError):
        calculate_total_repayment(50_000, undergraduate_plan="postgraduate")
