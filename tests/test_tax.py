import pytest

from finance_manager.tax import calculate_income_tax, personal_allowance


def test_personal_allowance_full_below_100k():
    assert personal_allowance(50_000) == 12_570.0


def test_personal_allowance_tapers_above_100k():
    # £110,000 -> £10,000 over threshold -> allowance reduced by £5,000
    assert personal_allowance(110_000) == 7_570.0


def test_personal_allowance_zero_at_125140():
    assert personal_allowance(125_140) == 0.0


def test_no_tax_below_personal_allowance():
    result = calculate_income_tax(10_000)
    assert result.total_tax == 0.0


def test_basic_rate_only():
    # £30,000 gross: taxable = 30,000 - 12,570 = 17,430, all in the 20% band
    result = calculate_income_tax(30_000)
    assert result.taxable_income == pytest.approx(17_430.0)
    assert result.tax_at_basic_rate == pytest.approx(17_430.0 * 0.20)
    assert result.tax_at_higher_rate == 0.0
    assert result.total_tax == pytest.approx(3_486.0)


def test_higher_rate_band():
    # £60,000 gross: taxable = 47,430
    # basic band: 37,700 @ 20% = 7,540
    # higher band: 47,430 - 37,700 = 9,730 @ 40% = 3,892
    result = calculate_income_tax(60_000)
    assert result.tax_at_basic_rate == pytest.approx(7_540.0)
    assert result.tax_at_higher_rate == pytest.approx(3_892.0)
    assert result.total_tax == pytest.approx(11_432.0)


def test_additional_rate_band():
    result = calculate_income_tax(200_000)
    # allowance is fully tapered away, so taxable == gross
    assert result.personal_allowance == 0.0
    assert result.taxable_income == 200_000.0
    assert result.tax_at_additional_rate > 0


def test_negative_income_raises():
    with pytest.raises(ValueError):
        calculate_income_tax(-1)
