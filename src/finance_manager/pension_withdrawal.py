"""
Tax on withdrawing a pension pot — the "big differentiator" against an
ISA, where withdrawals are always completely tax-free.

2026/27 rules: you can take 25% of a defined-contribution pension pot
completely tax-free (the Pension Commencement Lump Sum), capped at the
Lump Sum Allowance of £268,275. The remaining 75% is added to your
other income and taxed at your normal marginal income tax rate in the
year(s) you withdraw it — there's no separate "pension tax", it's just
income tax, reusing the exact same bands as everywhere else in this
app.

Big simplifying assumption: this treats the taxable 75% as your ONLY
income in the withdrawal year(s), with no other income, state pension,
or personal allowance already used up. That's unrealistic for most
retirees, but it's the illustrative point — showing that withdrawing a
large pot in one go can push you into higher tax bands, and spreading
withdrawals over multiple years keeps more of it in lower bands. This
is not retirement advice.
"""

from dataclasses import dataclass
from typing import List

from finance_manager.tax import calculate_income_tax

LUMP_SUM_ALLOWANCE = 268_275.0  # cap on the tax-free 25%, across all your pensions
TAX_FREE_PROPORTION = 0.25


@dataclass
class PensionWithdrawalResult:
    pension_pot: float
    tax_free_lump_sum: float
    taxable_amount: float
    withdrawal_years: int
    tax_per_year: float
    total_tax: float

    @property
    def net_amount(self) -> float:
        """What you actually walk away with, after all withdrawal tax."""
        return self.pension_pot - self.total_tax

    @property
    def effective_withdrawal_tax_rate(self) -> float:
        if self.pension_pot == 0:
            return 0.0
        return self.total_tax / self.pension_pot


def calculate_pension_withdrawal(pension_pot: float, withdrawal_years: int = 1) -> PensionWithdrawalResult:
    """Calculate the tax due on withdrawing a given pension pot.

    withdrawal_years: spreading the taxable 75% over more years keeps
    each year's taxable amount lower, which can mean less total tax
    (since less of it gets pushed into higher-rate bands). Defaults to
    1 (take it all in a single year) — the simplest, but usually the
    least tax-efficient, option.
    """
    if pension_pot < 0:
        raise ValueError("pension_pot cannot be negative")
    if withdrawal_years < 1:
        raise ValueError("withdrawal_years must be at least 1")

    tax_free_lump_sum = min(pension_pot * TAX_FREE_PROPORTION, LUMP_SUM_ALLOWANCE)
    taxable_amount = pension_pot - tax_free_lump_sum

    annual_taxable_amount = taxable_amount / withdrawal_years
    tax_per_year = calculate_income_tax(annual_taxable_amount).total_tax
    total_tax = tax_per_year * withdrawal_years

    return PensionWithdrawalResult(
        pension_pot=pension_pot,
        tax_free_lump_sum=tax_free_lump_sum,
        taxable_amount=taxable_amount,
        withdrawal_years=withdrawal_years,
        tax_per_year=tax_per_year,
        total_tax=total_tax,
    )


def calculate_pension_withdrawal_series(
    pension_pots: List[float], withdrawal_years: int = 1
) -> List[PensionWithdrawalResult]:
    """Convenience helper: apply calculate_pension_withdrawal to a whole
    series of pot values (e.g. one per year of a growth projection), so
    a chart can show "what you'd actually net if you withdrew in this
    year" alongside the raw growing balance.
    """
    return [calculate_pension_withdrawal(pot, withdrawal_years) for pot in pension_pots]


@dataclass
class RetirementIncomeResult:
    """A pot spent evenly over a fixed number of retirement years —
    "how much could this become per year in retirement?" rather than
    calculate_pension_withdrawal's one-off "what would I net if I took
    it all out over N years?" framing. Same underlying tax model."""

    final_pot: float
    withdrawal_years: int
    is_tax_free: bool
    tax_free_lump_sum: float
    total_tax: float
    net_amount: float
    annual_income: float
    effective_withdrawal_tax_rate: float


def estimate_retirement_income(
    final_pot: float, withdrawal_years: int, is_isa: bool = False
) -> RetirementIncomeResult:
    """Annual income if final_pot were drawn down evenly over withdrawal_years.

    is_isa=True skips all pension withdrawal tax (25% lump sum / marginal
    rate on the rest) since ISA withdrawals are always 100% tax-free with
    no Lump Sum Allowance cap — the whole pot becomes income, spread
    evenly across the years.

    withdrawal_years has no default here on purpose: the product-level
    default (e.g. 20 years) belongs one level up, at the call site — this
    function shouldn't silently reuse calculate_pension_withdrawal's own
    default of 1 (which exists for a different reason: illustrating the
    simplest, usually least tax-efficient, option).
    """
    if withdrawal_years < 1:
        raise ValueError("withdrawal_years must be at least 1")

    if is_isa:
        return RetirementIncomeResult(
            final_pot=final_pot,
            withdrawal_years=withdrawal_years,
            is_tax_free=True,
            tax_free_lump_sum=0.0,
            total_tax=0.0,
            net_amount=final_pot,
            annual_income=final_pot / withdrawal_years,
            effective_withdrawal_tax_rate=0.0,
        )

    withdrawal = calculate_pension_withdrawal(final_pot, withdrawal_years)
    return RetirementIncomeResult(
        final_pot=final_pot,
        withdrawal_years=withdrawal_years,
        is_tax_free=False,
        tax_free_lump_sum=withdrawal.tax_free_lump_sum,
        total_tax=withdrawal.total_tax,
        net_amount=withdrawal.net_amount,
        annual_income=withdrawal.net_amount / withdrawal_years,
        effective_withdrawal_tax_rate=withdrawal.effective_withdrawal_tax_rate,
    )
