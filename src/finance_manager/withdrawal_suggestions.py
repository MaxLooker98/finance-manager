"""
Static, threshold-triggered rule-of-thumb tips for the retirement-income
section of the Growth Projector. Deliberately simple and explainable
rather than "smart" — these are illustrative nudges, not financial
advice, in the same spirit as pension_withdrawal.py's own disclaimer.
"""

from typing import List

from finance_manager.pension_withdrawal import (
    RetirementIncomeResult,
    LUMP_SUM_ALLOWANCE,
    TAX_FREE_PROPORTION,
)

# Not a real tax band boundary — just a rule-of-thumb line for "this is
# getting expensive, spreading it out would probably help".
HIGH_EFFECTIVE_TAX_RATE_THRESHOLD = 0.20


def suggestions_for_plan(plan_type: str, retirement: RetirementIncomeResult) -> List[str]:
    """Short, human-readable tips for reducing tax on withdrawal of this
    plan's final pot. plan_type is currently unused directly (all the
    signal needed already lives on `retirement`) but kept in the
    signature so callers don't need to special-case ISA plans themselves
    — the is_tax_free short-circuit below does that.
    """
    if retirement.is_tax_free:
        return [
            "ISA withdrawals are always 100% tax-free, with no Lump Sum "
            "Allowance cap — you can draw as much or as little as you like "
            "each year with no income tax consequence."
        ]

    tips: List[str] = []

    uncapped_tax_free_share = retirement.final_pot * TAX_FREE_PROPORTION
    was_capped = uncapped_tax_free_share > retirement.tax_free_lump_sum
    if was_capped:
        tips.append(
            f"This pot's 25% tax-free entitlement (£{uncapped_tax_free_share:,.0f}) "
            f"would exceed the Lump Sum Allowance (£{LUMP_SUM_ALLOWANCE:,.0f}) — your "
            f"tax-free cash is capped there, so a larger share than usual of this "
            f"pot is taxed on withdrawal."
        )

    if retirement.effective_withdrawal_tax_rate > HIGH_EFFECTIVE_TAX_RATE_THRESHOLD:
        tips.append(
            f"At {retirement.withdrawal_years} years, this pot's effective "
            f"withdrawal tax rate is {retirement.effective_withdrawal_tax_rate * 100:.1f}% "
            f"— spreading the withdrawal over more years usually lowers the "
            f"marginal rate applied to each year's taxable slice."
        )

    return tips
