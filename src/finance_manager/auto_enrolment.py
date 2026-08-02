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


def calculate_auto_enrolment(gross_income: float) -> AutoEnrolmentResult:
    """Calculate the statutory minimum employee + employer pension contributions."""
    qe = qualifying_earnings(gross_income)

    return AutoEnrolmentResult(
        gross_income=gross_income,
        qualifying_earnings=qe,
        employee_contribution=qe * EMPLOYEE_MIN_RATE,
        employer_contribution=qe * EMPLOYER_MIN_RATE,
    )
