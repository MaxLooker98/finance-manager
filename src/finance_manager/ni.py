"""
Employee Class 1 National Insurance calculations, 2026/27 tax year.

Only the employee side is modelled (deducted from your pay). Employer
NI is a separate cost to your employer and isn't part of your
take-home pay, so it's out of scope here.
"""

from dataclasses import dataclass

PRIMARY_THRESHOLD = 12_570.0    # NI-free below this
UPPER_EARNINGS_LIMIT = 50_270.0

MAIN_RATE = 0.08     # PT -> UEL
ADDITIONAL_RATE = 0.02   # above UEL


@dataclass
class NIResult:
    gross_income: float
    ni_at_main_rate: float
    ni_at_additional_rate: float

    @property
    def total_ni(self) -> float:
        return self.ni_at_main_rate + self.ni_at_additional_rate


def calculate_ni(gross_income: float) -> NIResult:
    """Calculate employee National Insurance on a gross annual salary."""
    if gross_income < 0:
        raise ValueError("gross_income cannot be negative")

    main_band = max(0.0, min(gross_income, UPPER_EARNINGS_LIMIT) - PRIMARY_THRESHOLD)
    ni_at_main_rate = main_band * MAIN_RATE

    additional_band = max(0.0, gross_income - UPPER_EARNINGS_LIMIT)
    ni_at_additional_rate = additional_band * ADDITIONAL_RATE

    return NIResult(
        gross_income=gross_income,
        ni_at_main_rate=ni_at_main_rate,
        ni_at_additional_rate=ni_at_additional_rate,
    )
