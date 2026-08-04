"""
ISA contributions, as an alternative to pension salary sacrifice.

Unlike pension sacrifice, an ISA contribution comes out of your
ALREADY-TAXED take-home pay — there's no tax relief going in. That
makes the maths much simpler than the sacrifice solver: the
relationship between "money not spent" and "money in the ISA" is
exactly 1-for-1, no bands or thresholds involved, so no binary search
is needed — just subtraction.

The trade-off this sets up against pension sacrifice: sacrifice gets
you MORE money working for you per pound given up (thanks to tax +
NI relief), but that money is locked away and partly taxed on
withdrawal (see pension_withdrawal.py). An ISA gets you LESS money
working for you per pound given up, but growth and withdrawals are
completely tax-free, forever, and accessible any time.
"""

from dataclasses import dataclass
from typing import Optional

from finance_manager.salary import calculate_take_home_pay_with_pension

ANNUAL_ISA_ALLOWANCE = 20_000.0  # 2026/27: max you can pay into ISAs in a tax year


@dataclass
class IsaContributionResult:
    gross_income: float
    target_take_home: float
    baseline_take_home: float
    isa_contribution: float

    @property
    def exceeds_annual_isa_allowance(self) -> bool:
        return self.isa_contribution > ANNUAL_ISA_ALLOWANCE


def calculate_isa_contribution_for_target_take_home(
    gross_income: float,
    target_take_home: float,
    student_loan_plan: Optional[str] = None,
) -> IsaContributionResult:
    """How much would need to go into an ISA to bring your take-home pay
    down to a target figure?

    The baseline is the same realistic default used everywhere else
    in this app: standard auto-enrolment, no sacrifice. Since ISA
    contributions don't touch payroll at all, they don't change your
    tax, NI, pension, or student loan repayments — the ISA amount is
    simply the gap between your normal take-home and the target.
    """
    baseline_take_home = calculate_take_home_pay_with_pension(
        gross_income, student_loan_plan=student_loan_plan
    ).take_home_pay

    if target_take_home > baseline_take_home:
        raise ValueError(
            f"Target take-home (£{target_take_home:,.2f}) is higher than your "
            f"take-home under standard auto-enrolment (£{baseline_take_home:,.2f})."
        )
    if target_take_home < 0:
        raise ValueError("target_take_home cannot be negative")

    isa_contribution = baseline_take_home - target_take_home

    return IsaContributionResult(
        gross_income=gross_income,
        target_take_home=target_take_home,
        baseline_take_home=baseline_take_home,
        isa_contribution=isa_contribution,
    )
