"""
Combines income tax and National Insurance into a single take-home
pay summary. This is the module later phases (pension salary
sacrifice, growth projections) will build on top of.
"""

from dataclasses import dataclass

from finance_manager.tax import calculate_income_tax
from finance_manager.ni import calculate_ni


@dataclass
class TakeHomeResult:
    gross_income: float
    income_tax: float
    national_insurance: float

    @property
    def take_home_pay(self) -> float:
        return self.gross_income - self.income_tax - self.national_insurance

    @property
    def effective_tax_rate(self) -> float:
        """Total deductions (tax + NI) as a fraction of gross income."""
        if self.gross_income == 0:
            return 0.0
        return (self.income_tax + self.national_insurance) / self.gross_income


def calculate_take_home_pay(gross_income: float) -> TakeHomeResult:
    """Calculate take-home pay for a given gross annual salary."""
    tax_result = calculate_income_tax(gross_income)
    ni_result = calculate_ni(gross_income)

    return TakeHomeResult(
        gross_income=gross_income,
        income_tax=tax_result.total_tax,
        national_insurance=ni_result.total_ni,
    )
