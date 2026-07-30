import pytest

from finance_manager.salary import calculate_take_home_pay


def test_take_home_pay_basic_case():
    result = calculate_take_home_pay(30_000)
    assert result.take_home_pay == pytest.approx(
        30_000 - result.income_tax - result.national_insurance
    )
    assert result.take_home_pay < 30_000


def test_effective_tax_rate_zero_income():
    result = calculate_take_home_pay(0)
    assert result.effective_tax_rate == 0.0
    assert result.take_home_pay == 0.0


def test_higher_earner_pays_more_effective_rate_than_basic_earner():
    low = calculate_take_home_pay(25_000)
    high = calculate_take_home_pay(90_000)
    assert high.effective_tax_rate > low.effective_tax_rate
