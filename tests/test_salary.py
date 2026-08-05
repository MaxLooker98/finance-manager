import pytest

from finance_manager.salary import calculate_take_home_pay, calculate_take_home_pay_with_pension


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


def test_with_pension_ni_matches_plain_calculation():
    # NI shouldn't be affected by the auto-enrolment employee contribution
    # (only salary sacrifice affects NI) — both should charge the same NI.
    plain = calculate_take_home_pay(40_000)
    with_pension = calculate_take_home_pay_with_pension(40_000)
    assert with_pension.national_insurance == pytest.approx(plain.national_insurance)


def test_with_pension_reduces_tax_and_take_home():
    plain = calculate_take_home_pay(40_000)
    with_pension = calculate_take_home_pay_with_pension(40_000)

    # taxable income is reduced by the employee contribution -> less tax
    assert with_pension.income_tax < plain.income_tax
    # but take-home is still lower overall, since the contribution itself
    # comes out of your pay
    assert with_pension.take_home_pay < plain.take_home_pay


def test_with_pension_employer_contribution_is_not_deducted_from_pay():
    result = calculate_take_home_pay_with_pension(40_000)
    # employer contribution should show up in total_pension_contribution
    # but should NOT reduce take_home_pay directly
    assert result.total_pension_contribution == pytest.approx(
        result.employee_pension_contribution + result.employer_pension_contribution
    )
    take_home_without_employer_share = (
        result.gross_income
        - result.income_tax
        - result.national_insurance
        - result.employee_pension_contribution
    )
    assert result.take_home_pay == pytest.approx(take_home_without_employer_share)


def test_with_pension_below_qualifying_earnings_has_no_contribution():
    # below the lower qualifying earnings limit, no auto-enrolment applies
    result = calculate_take_home_pay_with_pension(5_000)
    assert result.employee_pension_contribution == 0.0
    assert result.employer_pension_contribution == 0.0


def test_employer_rate_override_changes_only_employer_contribution():
    default = calculate_take_home_pay_with_pension(60_000)
    custom = calculate_take_home_pay_with_pension(60_000, employer_rate=0.06)

    assert custom.employer_pension_contribution == pytest.approx(60_000 * 0.06)
    assert custom.employer_pension_contribution != pytest.approx(default.employer_pension_contribution)
    # employee-side figures are untouched by the employer's rate
    assert custom.employee_pension_contribution == pytest.approx(default.employee_pension_contribution)
    assert custom.income_tax == pytest.approx(default.income_tax)
    assert custom.national_insurance == pytest.approx(default.national_insurance)
    assert custom.take_home_pay == pytest.approx(default.take_home_pay)


def test_employer_rate_omitted_keeps_statutory_three_percent():
    result = calculate_take_home_pay_with_pension(60_000, employer_rate=None)
    from finance_manager.auto_enrolment import calculate_auto_enrolment

    expected = calculate_auto_enrolment(60_000).employer_contribution
    assert result.employer_pension_contribution == pytest.approx(expected)

