"""
UK student loan repayments (2026/27 thresholds).

Repayments are 9% of income above your plan's threshold for
undergraduate Plans 1, 2, 4 and 5, or 6% above the threshold for the
Postgraduate Loan. Below the threshold, nothing is repaid — the loan
just sits there.

Earnings basis: this uses the SAME earnings figure as National
Insurance, not the same as income tax. That means:
  - The auto-enrolment 5% net-pay pension contribution does NOT
    reduce the earnings student loan is calculated on (same as NI).
  - Salary sacrifice DOES reduce it, since sacrifice cuts your
    contractual gross pay before payroll ever sees it (also same as
    NI). Pass the post-sacrifice gross income in for that case.

If you hold more than one loan (e.g. an undergraduate plan plus a
Postgraduate Loan), each is calculated independently against its own
threshold and the two amounts are simply added together.
"""

from dataclasses import dataclass
from typing import Optional

PLAN_THRESHOLDS = {
    "plan_1": 26_900.0,
    "plan_2": 29_385.0,
    "plan_4": 33_795.0,
    "plan_5": 25_000.0,
    "postgraduate": 21_000.0,
}

PLAN_RATES = {
    "plan_1": 0.09,
    "plan_2": 0.09,
    "plan_4": 0.09,
    "plan_5": 0.09,
    "postgraduate": 0.06,
}

UNDERGRADUATE_PLANS = ("plan_1", "plan_2", "plan_4", "plan_5")


@dataclass
class StudentLoanResult:
    plan: str
    earnings: float
    threshold: float
    rate: float
    repayment: float


def calculate_student_loan_repayment(earnings: float, plan: str) -> StudentLoanResult:
    """Calculate the annual repayment for a single plan.

    `earnings` should already be on the correct basis for the
    scenario (post-sacrifice gross income if sacrificing, otherwise
    full gross income) — this function doesn't know about sacrifice,
    it just repays 9%/6% of whatever earnings figure you give it,
    above the threshold.
    """
    if earnings < 0:
        raise ValueError("earnings cannot be negative")
    if plan not in PLAN_THRESHOLDS:
        valid = ", ".join(sorted(PLAN_THRESHOLDS))
        raise ValueError(f"Unknown plan '{plan}'. Valid plans: {valid}")

    threshold = PLAN_THRESHOLDS[plan]
    rate = PLAN_RATES[plan]
    repayment = max(0.0, earnings - threshold) * rate

    return StudentLoanResult(
        plan=plan,
        earnings=earnings,
        threshold=threshold,
        rate=rate,
        repayment=repayment,
    )


def calculate_total_repayment(
    earnings: float,
    undergraduate_plan: Optional[str] = None,
    has_postgraduate_loan: bool = False,
) -> float:
    """Convenience helper for the common case: at most one undergraduate
    plan (1, 2, 4 or 5) plus optionally a Postgraduate Loan, both
    assessed independently against the same earnings figure and summed.
    """
    total = 0.0

    if undergraduate_plan is not None:
        if undergraduate_plan not in UNDERGRADUATE_PLANS:
            raise ValueError(
                f"undergraduate_plan must be one of {UNDERGRADUATE_PLANS}, got '{undergraduate_plan}'"
            )
        total += calculate_student_loan_repayment(earnings, undergraduate_plan).repayment

    if has_postgraduate_loan:
        total += calculate_student_loan_repayment(earnings, "postgraduate").repayment

    return total
