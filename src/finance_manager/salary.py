"""
Combines income tax, National Insurance, and (optionally) student
loan repayments into a single take-home pay summary. This is the
module later phases (pension salary sacrifice, growth projections)
build on top of.
"""

from dataclasses import dataclass
from typing import Optional

from finance_manager.tax import calculate_income_tax
from finance_manager.ni import calculate_ni
from finance_manager.auto_enrolment import calculate_auto_enrolment
from finance_manager.student_loan import calculate_student_loan_repayment


@dataclass
class TakeHomeResult:
    gross_income: float
    income_tax: float
    national_insurance: float
    student_loan_repayment: float = 0.0

    @property
    def take_home_pay(self) -> float:
        return (
            self.gross_income
            - self.income_tax
            - self.national_insurance
            - self.student_loan_repayment
        )

    @property
    def effective_tax_rate(self) -> float:
        """Total deductions (tax + NI) as a fraction of gross income. Does
        NOT include student loan repayments — kept consistent with how
        this was defined before student loans existed."""
        if self.gross_income == 0:
            return 0.0
        return (self.income_tax + self.national_insurance) / self.gross_income


def calculate_take_home_pay(
    gross_income: float, student_loan_plan: Optional[str] = None
) -> TakeHomeResult:
    """Calculate take-home pay for a given gross annual salary, with NO
    pension contribution deducted.

    Kept deliberately pension-free: this is reused as the building
    block for the "after sacrifice" calculation in pension.py, where
    the sacrificed amount already IS the pension deduction — adding
    a second, separate deduction here would double-count it.

    student_loan_plan (optional): one of "plan_1", "plan_2", "plan_4",
    "plan_5". Student loan repayments use the SAME earnings basis as
    NI — so when this is called with a post-sacrifice gross income,
    the repayment is correctly calculated on the reduced figure.
    """
    tax_result = calculate_income_tax(gross_income)
    ni_result = calculate_ni(gross_income)

    student_loan_repayment = 0.0
    if student_loan_plan is not None:
        student_loan_repayment = calculate_student_loan_repayment(
            gross_income, student_loan_plan
        ).repayment

    return TakeHomeResult(
        gross_income=gross_income,
        income_tax=tax_result.total_tax,
        national_insurance=ni_result.total_ni,
        student_loan_repayment=student_loan_repayment,
    )


@dataclass
class TakeHomeWithPensionResult:
    gross_income: float
    income_tax: float
    national_insurance: float
    employee_pension_contribution: float
    employer_pension_contribution: float
    student_loan_repayment: float = 0.0

    @property
    def take_home_pay(self) -> float:
        return (
            self.gross_income
            - self.income_tax
            - self.national_insurance
            - self.employee_pension_contribution
            - self.student_loan_repayment
        )

    @property
    def total_pension_contribution(self) -> float:
        return self.employee_pension_contribution + self.employer_pension_contribution

    @property
    def effective_tax_rate(self) -> float:
        """Income tax + NI only, as a fraction of gross income (excludes
        pension and student loan)."""
        if self.gross_income == 0:
            return 0.0
        return (self.income_tax + self.national_insurance) / self.gross_income


def calculate_take_home_pay_with_pension(
    gross_income: float,
    student_loan_plan: Optional[str] = None,
    employer_rate: Optional[float] = None,
) -> TakeHomeWithPensionResult:
    """Calculate take-home pay for the realistic default UK scenario: you're
    auto-enrolled into a workplace pension and haven't opted out or set up
    salary sacrifice.

    Assumes a "net pay arrangement": your 5% employee contribution is
    deducted from gross pay BEFORE income tax is calculated (so it
    reduces your tax bill), but AFTER National Insurance is worked out
    (NI is unaffected — this is what distinguishes it from salary
    sacrifice, which reduces both). Your employer's 3% is separate and
    doesn't come out of your salary at all.

    Student loan repayments (if student_loan_plan is given) are, like
    NI, calculated on the FULL gross income — the net-pay pension
    deduction doesn't reduce the earnings they're assessed on.

    employer_rate (optional): if your employer actually contributes more
    than the statutory 3%, pass their real rate (as a % of your full gross
    salary, e.g. 0.06 for 6%) here — see calculate_auto_enrolment(). Only
    changes employer_pension_contribution; your own tax/NI/take-home are
    unaffected since they only ever depend on the employee contribution.
    """
    auto_enrolment = calculate_auto_enrolment(gross_income, employer_rate=employer_rate)

    taxable_gross = gross_income - auto_enrolment.employee_contribution
    tax_result = calculate_income_tax(taxable_gross)
    ni_result = calculate_ni(gross_income)  # NI is based on the FULL gross income

    student_loan_repayment = 0.0
    if student_loan_plan is not None:
        student_loan_repayment = calculate_student_loan_repayment(
            gross_income, student_loan_plan
        ).repayment

    return TakeHomeWithPensionResult(
        gross_income=gross_income,
        income_tax=tax_result.total_tax,
        national_insurance=ni_result.total_ni,
        employee_pension_contribution=auto_enrolment.employee_contribution,
        employer_pension_contribution=auto_enrolment.employer_contribution,
        student_loan_repayment=student_loan_repayment,
    )
