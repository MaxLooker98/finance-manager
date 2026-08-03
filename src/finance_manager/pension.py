"""
Pension salary sacrifice calculations.

With salary sacrifice, you give up part of your gross salary in
exchange for an equivalent employer pension contribution. Because
it's deducted BEFORE tax and NI, your taxable income drops by the
sacrificed amount — which is what makes it more efficient than
contributing from your take-home pay.

This module answers: "I want my take-home pay to be £X — how much
do I need to sacrifice to get there?"

Auto-enrolment interaction (see auto_enrolment.py): the "before"
scenario in every comparison here is the realistic UK default — you're
auto-enrolled, contributing the statutory 5%/3% split. Choosing a
sacrifice amount REPLACES your 5% employee contribution (it becomes
the whole of your side of the deal), while your employer's 3% stays
exactly the same regardless of what you sacrifice.

Student loan interaction (see student_loan.py): repayments use the
same earnings basis as NI, so sacrificing genuinely reduces them too
— this falls out automatically from reusing calculate_take_home_pay
on the reduced gross income, no special-casing needed here.
"""

from dataclasses import dataclass
from typing import Optional

from finance_manager.salary import (
    calculate_take_home_pay,
    calculate_take_home_pay_with_pension,
    TakeHomeResult,
    TakeHomeWithPensionResult,
)
from finance_manager.auto_enrolment import calculate_auto_enrolment


@dataclass
class SacrificeComparison:
    original_gross_income: float
    sacrifice_amount: float
    before: TakeHomeWithPensionResult  # realistic baseline: standard auto-enrolment, no sacrifice
    after: TakeHomeResult              # with sacrifice, on the reduced gross income
    employer_pension_contribution: float  # 3% of qualifying earnings — same in both scenarios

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
    def student_loan_saved(self) -> float:
        return self.before.student_loan_repayment - self.after.student_loan_repayment

    @property
    def take_home_reduction(self) -> float:
        return self.before.take_home_pay - self.after.take_home_pay

    @property
    def before_total_pension_contribution(self) -> float:
        """Statutory baseline: your 5% + employer's 3%."""
        return self.before.total_pension_contribution

    @property
    def after_total_pension_contribution(self) -> float:
        """Your sacrifice (replacing the 5%) + employer's unchanged 3%."""
        return self.sacrifice_amount + self.employer_pension_contribution


def compare_with_sacrifice(
    gross_income: float,
    sacrifice_amount: float,
    student_loan_plan: Optional[str] = None,
) -> SacrificeComparison:
    """Compare take-home pay with and without a given sacrifice amount.

    "Before" reflects the realistic default (standard auto-enrolment).
    "After" reflects sacrificing instead — which replaces your 5%
    employee contribution, while the employer's 3% is carried over
    unchanged.

    student_loan_plan (optional): if given, student loan repayments
    are included in both scenarios, correctly smaller in "after" since
    sacrifice reduces the earnings they're assessed on.
    """
    if sacrifice_amount < 0:
        raise ValueError("sacrifice_amount cannot be negative")
    if sacrifice_amount > gross_income:
        raise ValueError("sacrifice_amount cannot exceed gross_income")

    before = calculate_take_home_pay_with_pension(gross_income, student_loan_plan=student_loan_plan)
    after = calculate_take_home_pay(
        gross_income - sacrifice_amount, student_loan_plan=student_loan_plan
    )
    employer_pension_contribution = calculate_auto_enrolment(gross_income).employer_contribution

    return SacrificeComparison(
        original_gross_income=gross_income,
        sacrifice_amount=sacrifice_amount,
        before=before,
        after=after,
        employer_pension_contribution=employer_pension_contribution,
    )


def solve_sacrifice_for_target_take_home(
    gross_income: float,
    target_take_home: float,
    tolerance: float = 0.01,
    student_loan_plan: Optional[str] = None,
) -> float:
    """Find the sacrifice amount (in £) needed to hit a target take-home pay.

    Take-home pay decreases monotonically as the sacrifice amount
    increases, so this uses binary search between £0 and the full
    gross income.

    The achievable ceiling is your take-home if you sacrificed £0 — which,
    within this mechanism, means opting out of the pension entirely. That's
    genuinely the highest take-home reachable this way, even though it's
    higher than the standard auto-enrolment baseline (which has your 5%
    coming out automatically).

    student_loan_plan (optional): if given, the solver accounts for
    student loan repayments (and how sacrifice reduces them) at every
    step, so the sacrifice amount found is still exactly right.

    Raises ValueError if the target isn't achievable (i.e. it's higher
    than that ceiling, or below £0).
    """
    max_take_home = calculate_take_home_pay(
        gross_income, student_loan_plan=student_loan_plan
    ).take_home_pay

    if target_take_home > max_take_home:
        raise ValueError(
            f"Target take-home (£{target_take_home:,.2f}) is higher than your "
            f"take-home if you opted out of the pension entirely (£{max_take_home:,.2f})."
        )
    if target_take_home < 0:
        raise ValueError("target_take_home cannot be negative")

    low, high = 0.0, gross_income
    while high - low > tolerance:
        mid = (low + high) / 2
        current_take_home = calculate_take_home_pay(
            gross_income - mid, student_loan_plan=student_loan_plan
        ).take_home_pay

        if current_take_home > target_take_home:
            # not sacrificing enough yet
            low = mid
        else:
            high = mid

    return round((low + high) / 2, 2)
