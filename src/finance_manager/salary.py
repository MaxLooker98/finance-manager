"""
Combines income tax and National Insurance into a single take-home
pay summary. This is the module later phases (pension salary
sacrifice, growth projections) will build on top of.
"""

from dataclasses import dataclass

from finance_manager.tax import calculate_income_tax
from finance_manager.ni import calculate_ni
from finance_manager.auto_enrolment import calculate_auto_enrolment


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
    """Calculate take-home pay for a given gross annual salary, with NO
    pension contribution deducted.

    Kept deliberately pension-free: this is reused as the building
    block for the "after sacrifice" calculation in pension.py, where
    the sacrificed amount already IS the pension deduction — adding
    a second, separate deduction here would double-count it.
    """
    tax_result = calculate_income_tax(gross_income)
    ni_result = calculate_ni(gross_income)

    return TakeHomeResult(
        gross_income=gross_income,
        income_tax=tax_result.total_tax,
        national_insurance=ni_result.total_ni,
    )


@dataclass
class TakeHomeWithPensionResult:
    gross_income: float
    income_tax: float
    national_insurance: float
    employee_pension_contribution: float
    employer_pension_contribution: float

    @property
    def take_home_pay(self) -> float:
        return (
            self.gross_income
            - self.income_tax
            - self.national_insurance
            - self.employee_pension_contribution
        )

    @property
    def total_pension_contribution(self) -> float:
        return self.employee_pension_contribution + self.employer_pension_contribution

    @property
    def effective_tax_rate(self) -> float:
        """Income tax + NI only, as a fraction of gross income (excludes pension)."""
        if self.gross_income == 0:
            return 0.0
        return (self.income_tax + self.national_insurance) / self.gross_income


def calculate_take_home_pay_with_pension(gross_income: float) -> TakeHomeWithPensionResult:
    """Calculate take-home pay for the realistic default UK scenario: you're
    auto-enrolled into a workplace pension and haven't opted out or set up
    salary sacrifice.

    Assumes a "net pay arrangement": your 5% employee contribution is
    deducted from gross pay BEFORE income tax is calculated (so it
    reduces your tax bill), but AFTER National Insurance is worked out
    (NI is unaffected — this is what distinguishes it from salary
    sacrifice, which reduces both). Your employer's 3% is separate and
    doesn't come out of your salary at all.
    """
    auto_enrolment = calculate_auto_enrolment(gross_income)

    taxable_gross = gross_income - auto_enrolment.employee_contribution
    tax_result = calculate_income_tax(taxable_gross)
    ni_result = calculate_ni(gross_income)  # NI is based on the FULL gross income

    return TakeHomeWithPensionResult(
        gross_income=gross_income,
        income_tax=tax_result.total_tax,
        national_insurance=ni_result.total_ni,
        employee_pension_contribution=auto_enrolment.employee_contribution,
        employer_pension_contribution=auto_enrolment.employer_contribution,
    )

