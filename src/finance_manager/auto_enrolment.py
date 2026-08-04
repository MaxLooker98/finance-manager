"""
Workplace pension auto-enrolment: statutory minimum contributions.

By law, UK employees earning above £10,000/year are automatically
enrolled into a workplace pension, unless they opt out. The minimum
contribution is 8% of "qualifying earnings" — NOT your whole salary,
only the slice between a lower and upper limit — split 5% from you,
3% from your employer. 2026/27 figures (frozen from 2025/26):

    Qualifying earnings band: £6,240 (lower) to £50,270 (upper)
    Employee minimum:  5% of qualifying earnings
    Employer minimum:  3% of qualifying earnings
    Total minimum:     8% of qualifying earnings

Because the band is capped at £50,270, the total £ contribution stops
growing above that salary — which is why it shrinks as a % of your
whole salary the more you earn above the band.
"""

from dataclasses import dataclass
from typing import Optional

LOWER_QUALIFYING_EARNINGS = 6_240.0
UPPER_QUALIFYING_EARNINGS = 50_270.0

EMPLOYEE_MIN_RATE = 0.05
EMPLOYER_MIN_RATE = 0.03


@dataclass
class AutoEnrolmentResult:
    gross_income: float
    qualifying_earnings: float
    employee_contribution: float
    employer_contribution: float

    @property
    def total_contribution(self) -> float:
        return self.employee_contribution + self.employer_contribution


def qualifying_earnings(gross_income: float) -> float:
    """The slice of salary the 8% minimum is actually calculated on."""
    if gross_income < 0:
        raise ValueError("gross_income cannot be negative")

    upper_capped = min(gross_income, UPPER_QUALIFYING_EARNINGS)
    return max(0.0, upper_capped - LOWER_QUALIFYING_EARNINGS)


def calculate_auto_enrolment(
    gross_income: float, employer_rate: Optional[float] = None
) -> AutoEnrolmentResult:
    """Calculate the statutory minimum employee + employer pension contributions.

    employer_rate (optional): overrides the statutory 3% employer minimum
    with an actual employer contribution rate, expressed as a % of your
    FULL gross salary — not just qualifying earnings, since real "employer
    matches X%" offers are usually quoted this way. Must be greater than 0.
    Note this is a simplification: because it's on a different base to the
    qualifying-earnings band, no floor at the statutory 3% is enforced here
    (a low % of full salary can still legitimately exceed 3% of the band).
    When omitted, the statutory 3%-of-qualifying-earnings minimum applies
    exactly as before.
    """
    qe = qualifying_earnings(gross_income)
    if employer_rate is not None and employer_rate <= 0:
        raise ValueError("employer_rate must be greater than 0")

    employer_contribution = (
        gross_income * employer_rate
        if employer_rate is not None
        else qe * EMPLOYER_MIN_RATE
    )

    return AutoEnrolmentResult(
        gross_income=gross_income,
        qualifying_earnings=qe,
        employee_contribution=qe * EMPLOYEE_MIN_RATE,
        employer_contribution=employer_contribution,
    )
