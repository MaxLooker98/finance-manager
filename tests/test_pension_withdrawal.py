import pytest

from finance_manager.pension_withdrawal import (
    calculate_pension_withdrawal,
    calculate_pension_withdrawal_series,
    estimate_retirement_income,
    LUMP_SUM_ALLOWANCE,
)


def test_quarter_of_pot_is_tax_free():
    result = calculate_pension_withdrawal(200_000, withdrawal_years=1)
    assert result.tax_free_lump_sum == pytest.approx(50_000)
    assert result.taxable_amount == pytest.approx(150_000)


def test_tax_free_amount_capped_at_lump_sum_allowance():
    result = calculate_pension_withdrawal(1_200_000, withdrawal_years=1)
    assert result.tax_free_lump_sum == pytest.approx(LUMP_SUM_ALLOWANCE)
    assert result.taxable_amount == pytest.approx(1_200_000 - LUMP_SUM_ALLOWANCE)


def test_no_tax_on_zero_pot():
    result = calculate_pension_withdrawal(0, withdrawal_years=1)
    assert result.total_tax == 0.0
    assert result.net_amount == 0.0


def test_spreading_over_more_years_never_increases_tax():
    pot = 300_000
    one_year = calculate_pension_withdrawal(pot, withdrawal_years=1)
    twenty_years = calculate_pension_withdrawal(pot, withdrawal_years=20)

    assert twenty_years.total_tax <= one_year.total_tax
    assert twenty_years.net_amount >= one_year.net_amount


def test_small_pot_spread_thinly_enough_pays_no_tax():
    # taxable portion per year falls under the personal allowance
    result = calculate_pension_withdrawal(100_000, withdrawal_years=15)
    assert result.total_tax == pytest.approx(0.0, abs=0.01)
    assert result.net_amount == pytest.approx(100_000, abs=0.01)


def test_negative_pot_raises():
    with pytest.raises(ValueError):
        calculate_pension_withdrawal(-1)


def test_zero_withdrawal_years_raises():
    with pytest.raises(ValueError):
        calculate_pension_withdrawal(100_000, withdrawal_years=0)


def test_withdrawal_series_matches_individual_calls():
    pots = [100_000, 150_000, 200_000]
    series = calculate_pension_withdrawal_series(pots, withdrawal_years=10)

    assert len(series) == 3
    for pot, result in zip(pots, series):
        individual = calculate_pension_withdrawal(pot, withdrawal_years=10)
        assert result.net_amount == pytest.approx(individual.net_amount)


def test_retirement_income_isa_is_tax_free():
    result = estimate_retirement_income(400_000, withdrawal_years=20, is_isa=True)
    assert result.is_tax_free is True
    assert result.total_tax == 0.0
    assert result.tax_free_lump_sum == 0.0
    assert result.net_amount == pytest.approx(400_000)
    assert result.annual_income == pytest.approx(400_000 / 20)
    assert result.effective_withdrawal_tax_rate == 0.0


def test_retirement_income_pension_matches_withdrawal_calc():
    pot = 400_000
    years = 20
    result = estimate_retirement_income(pot, withdrawal_years=years, is_isa=False)
    withdrawal = calculate_pension_withdrawal(pot, withdrawal_years=years)

    assert result.is_tax_free is False
    assert result.net_amount == pytest.approx(withdrawal.net_amount)
    assert result.tax_free_lump_sum == pytest.approx(withdrawal.tax_free_lump_sum)
    assert result.total_tax == pytest.approx(withdrawal.total_tax)
    assert result.effective_withdrawal_tax_rate == pytest.approx(withdrawal.effective_withdrawal_tax_rate)
    assert result.annual_income == pytest.approx(withdrawal.net_amount / years)


def test_retirement_income_zero_withdrawal_years_raises():
    with pytest.raises(ValueError):
        estimate_retirement_income(100_000, withdrawal_years=0)
