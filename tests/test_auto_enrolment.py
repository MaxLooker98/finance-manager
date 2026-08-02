import pytest

from finance_manager.auto_enrolment import calculate_auto_enrolment, qualifying_earnings


def test_no_qualifying_earnings_below_lower_limit():
    assert qualifying_earnings(5_000) == 0.0
    assert qualifying_earnings(6_240) == 0.0


def test_qualifying_earnings_within_band():
    # £30,000 salary -> qualifying earnings = 30,000 - 6,240 = 23,760
    assert qualifying_earnings(30_000) == pytest.approx(23_760.0)


def test_qualifying_earnings_capped_at_upper_limit():
    # anything above £50,270 doesn't add more qualifying earnings
    assert qualifying_earnings(50_270) == pytest.approx(50_270.0 - 6_240.0)
    assert qualifying_earnings(100_000) == pytest.approx(50_270.0 - 6_240.0)


def test_auto_enrolment_contribution_split():
    result = calculate_auto_enrolment(30_000)
    qe = 30_000 - 6_240
    assert result.employee_contribution == pytest.approx(qe * 0.05)
    assert result.employer_contribution == pytest.approx(qe * 0.03)
    assert result.total_contribution == pytest.approx(qe * 0.08)


def test_contribution_percentage_shrinks_above_band_as_share_of_salary():
    lower_earner = calculate_auto_enrolment(40_000)
    higher_earner = calculate_auto_enrolment(150_000)

    lower_pct_of_salary = lower_earner.total_contribution / 40_000
    higher_pct_of_salary = higher_earner.total_contribution / 150_000

    assert higher_pct_of_salary < lower_pct_of_salary


def test_negative_income_raises():
    with pytest.raises(ValueError):
        calculate_auto_enrolment(-1)
