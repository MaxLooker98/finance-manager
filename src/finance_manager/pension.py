"""
Pension salary sacrifice calculations.

With salary sacrifice, you give up part of your gross salary in
exchange for an equivalent employer pension contribution. Because
it's deducted BEFORE tax and NI, your taxable income drops by the
sacrificed amount — which is what makes it more efficient than
contributing from your take-home pay.

This module answers: "I want my take-home pay to be £X — how much
do I need to sacrifice to get there?"
"""

from dataclasses import dataclass

from finance_manager.salary import calculate_take_home_pay, TakeHomeResult


@dataclass
class SacrificeResult:
    original_gross_income: float
    sacrifice_amount: float

    @property
    def reduced_gross_income(self) -> float:
        return self.original_gross_income - self.sacrifice_amount


@dataclass
class SacrificeComparison:
    original_gross_income: float
    sacrifice_amount: float
    before: TakeHomeResult   # no sacrifice
    after: TakeHomeResult    # with sacrifice, on the reduced gross income

    @property
    def reduced_gross_income(self) -> float:
        return self.original_gross_income - self.sacrifice_amount

    @property
    def tax_saved(self) -> float:
        return self.before.income_tax - self.after.income_tax

    @property
    def ni_saved(self) -> float:
        return self.before.national_insurance - self.after.national_insurance

    @property
    def take_home_reduction(self) -> float:
        return self.before.take_home_pay - self.after.take_home_pay


def compare_with_sacrifice(gross_income: float, sacrifice_amount: float) -> SacrificeComparison:
    """Compare take-home pay with and without a given sacrifice amount."""
    if sacrifice_amount < 0:
        raise ValueError("sacrifice_amount cannot be negative")
    if sacrifice_amount > gross_income:
        raise ValueError("sacrifice_amount cannot exceed gross_income")

    before = calculate_take_home_pay(gross_income)
    after = calculate_take_home_pay(gross_income - sacrifice_amount)

    return SacrificeComparison(
        original_gross_income=gross_income,
        sacrifice_amount=sacrifice_amount,
        before=before,
        after=after,
    )


def solve_sacrifice_for_target_take_home(
    gross_income: float,
    target_take_home: float,
    tolerance: float = 0.01,
) -> float:
    """Find the sacrifice amount (in £) needed to hit a target take-home pay.

    Take-home pay decreases monotonically as the sacrifice amount
    increases, so this uses binary search between £0 and the full
    gross income.

    Raises ValueError if the target isn't achievable (i.e. it's
    higher than today's take-home pay with no sacrifice, or below
    £0).
    """
    max_take_home = calculate_take_home_pay(gross_income).take_home_pay

    if target_take_home > max_take_home:
        raise ValueError(
            f"Target take-home (£{target_take_home:,.2f}) is higher than your "
            f"current take-home with no sacrifice (£{max_take_home:,.2f})."
        )
    if target_take_home < 0:
        raise ValueError("target_take_home cannot be negative")

    low, high = 0.0, gross_income
    while high - low > tolerance:
        mid = (low + high) / 2
        current_take_home = calculate_take_home_pay(gross_income - mid).take_home_pay

        if current_take_home > target_take_home:
            # not sacrificing enough yet
            low = mid
        else:
            high = mid

    return round((low + high) / 2, 2)
