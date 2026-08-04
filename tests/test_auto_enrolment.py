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


def test_employer_rate_override_uses_full_salary_not_qualifying_earnings():
    # 6% of the full £60,000 salary, NOT 6% of qualifying earnings
    result = calculate_auto_enrolment(60_000, employer_rate=0.06)
    assert result.employer_contribution == pytest.approx(60_000 * 0.06)
    # employee side is untouched by the employer_rate override
    # (qualifying earnings band is capped at £50,270)
    qe = 50_270 - 6_240
    assert result.employee_contribution == pytest.approx(qe * 0.05)


def test_employer_rate_override_rejects_non_positive():
    with pytest.raises(ValueError):
        calculate_auto_enrolment(60_000, employer_rate=0)
    with pytest.raises(ValueError):
        calculate_auto_enrolment(60_000, employer_rate=-0.03)
