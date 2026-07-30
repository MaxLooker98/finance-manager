"""
Income tax calculations for England, Wales, and Northern Ireland.

Rates and thresholds are for the 2026/27 tax year (6 April 2026 to
5 April 2027). These are frozen from 2025/26 and are due to stay
frozen until 2031, but they are kept as named constants here so a
future tax year only requires updating this one place.

Scottish taxpayers use different bands and are NOT covered by this
module.
"""

from dataclasses import dataclass

# --- 2026/27 constants -----------------------------------------------------

PERSONAL_ALLOWANCE = 12_570.0
TAPER_THRESHOLD = 100_000.0     # allowance starts shrinking above this
TAPER_LIMIT = 125_140.0         # allowance is fully gone at this income

BASIC_RATE = 0.20
HIGHER_RATE = 0.40
ADDITIONAL_RATE = 0.45

BASIC_BAND_WIDTH = 37_700.0     # width of the 20% band, on TAXABLE income
ADDITIONAL_RATE_THRESHOLD = 125_140.0  # 45% applies above this TAXABLE income


@dataclass
class IncomeTaxResult:
    gross_income: float
    personal_allowance: float
    taxable_income: float
    tax_at_basic_rate: float
    tax_at_higher_rate: float
    tax_at_additional_rate: float

    @property
    def total_tax(self) -> float:
        return (
            self.tax_at_basic_rate
            + self.tax_at_higher_rate
            + self.tax_at_additional_rate
        )


def personal_allowance(gross_income: float) -> float:
    """Return the Personal Allowance available at a given gross income.

    The allowance is reduced by £1 for every £2 of income over
    £100,000, reaching £0 at £125,140.
    """
    if gross_income <= TAPER_THRESHOLD:
        return PERSONAL_ALLOWANCE

    reduction = (gross_income - TAPER_THRESHOLD) / 2
    return max(0.0, PERSONAL_ALLOWANCE - reduction)


def calculate_income_tax(gross_income: float) -> IncomeTaxResult:
    """Calculate income tax on a gross annual salary.

    Tax is applied to TAXABLE income (gross income minus the Personal
    Allowance), in three marginal bands: 20% / 40% / 45%.
    """
    if gross_income < 0:
        raise ValueError("gross_income cannot be negative")

    allowance = personal_allowance(gross_income)
    taxable_income = max(0.0, gross_income - allowance)

    basic_portion = min(taxable_income, BASIC_BAND_WIDTH)
    tax_at_basic_rate = basic_portion * BASIC_RATE

    higher_portion = 0.0
    if taxable_income > BASIC_BAND_WIDTH:
        higher_portion = min(taxable_income, ADDITIONAL_RATE_THRESHOLD) - BASIC_BAND_WIDTH
    tax_at_higher_rate = higher_portion * HIGHER_RATE

    additional_portion = 0.0
    if taxable_income > ADDITIONAL_RATE_THRESHOLD:
        additional_portion = taxable_income - ADDITIONAL_RATE_THRESHOLD
    tax_at_additional_rate = additional_portion * ADDITIONAL_RATE

    return IncomeTaxResult(
        gross_income=gross_income,
        personal_allowance=allowance,
        taxable_income=taxable_income,
        tax_at_basic_rate=tax_at_basic_rate,
        tax_at_higher_rate=tax_at_higher_rate,
        tax_at_additional_rate=tax_at_additional_rate,
    )
