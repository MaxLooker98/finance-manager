"""
Employer (secondary) Class 1 National Insurance, 2026/27 tax year.

This is a cost to the employer, not a deduction from your pay — ni.py
still only models the employee side for everything else in this app.
This module exists specifically so the Pension Sacrifice planner can show
what your employer saves in NI when your sacrifice reduces the gross pay
their NI bill is calculated on, and what they could pass back if they
chose to.

Unlike employee NI, there's a single flat rate above the threshold — no
reduced band above the upper earnings limit.

    Secondary Threshold: £5,000/year (NI-free below this)
    Rate: 15% on everything above it
"""

SECONDARY_THRESHOLD = 5_000.0
EMPLOYER_NI_RATE = 0.15


def calculate_employer_ni(gross_income: float) -> float:
    """Calculate employer secondary Class 1 NI on a gross annual salary."""
    if gross_income < 0:
        raise ValueError("gross_income cannot be negative")

    return max(0.0, gross_income - SECONDARY_THRESHOLD) * EMPLOYER_NI_RATE
