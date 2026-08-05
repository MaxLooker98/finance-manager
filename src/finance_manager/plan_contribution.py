"""
Resolves a Pension Growth Projector "plan" (sacrificed / non_sacrificed /
isa) into the actual annual £ figure that should compound in
pension_growth.project_growth(), plus a breakdown of who paid what and
how tax-efficient it was.

This module adds NO new tax/NI/pension maths of its own — it only
composes salary.py, pension.py, and isa.py, the same way backend/app.py
already does today. Lifting that composition in here (rather than
leaving it embedded in the FastAPI layer) is what lets it be unit tested
and reused without an HTTP round trip.
"""

from dataclasses import dataclass
from typing import Optional

from finance_manager.salary import calculate_take_home_pay_with_pension
from finance_manager.pension import compare_with_sacrifice, solve_sacrifice_for_target_take_home
from finance_manager.isa import calculate_isa_contribution_for_target_take_home


@dataclass
class PlanContribution:
    plan_type: str                    # "sacrificed" | "non_sacrificed" | "isa"
    annual_contribution: float        # what compounds in project_growth()
    self_contribution: float          # money that came from you
    employer_contribution: float      # money that came from your employer
    tax_paid: float                   # income tax you pay under this plan
    tax_avoided: float                # tax + NI you saved vs. doing nothing extra
    student_loan_saved: float         # student loan repayment you saved vs. doing nothing extra
    take_home_pay: float              # what you actually keep, this plan
    leverage_ratio: Optional[float]   # (self+employer) / take-home given up; None if not meaningful


def resolve_sacrificed_plan(
    gross_income: float,
    target_take_home: float,
    student_loan_plan: Optional[str] = None,
    employer_rate: Optional[float] = None,
) -> PlanContribution:
    """Salary-sacrifice plan: you name a desired take-home pay, we solve
    for the sacrifice amount needed (exactly like the Pension Sacrifice
    Planner), then report what that costs and buys you.
    """
    sacrifice_amount = solve_sacrifice_for_target_take_home(
        gross_income, target_take_home, student_loan_plan=student_loan_plan
    )
    comparison = compare_with_sacrifice(
        gross_income,
        sacrifice_amount,
        student_loan_plan=student_loan_plan,
        employer_rate=employer_rate,
    )

    # "Tax avoided" combines income tax AND NI relief — that combination is
    # exactly what pension.py's own docstring calls out as what makes
    # sacrifice more efficient than an ISA. Deliberately excludes
    # student_loan_saved: a smaller loan repayment is reduced debt, not
    # tax efficiency, and mixing it in would overstate this figure.
    tax_avoided = comparison.tax_saved + comparison.ni_saved
    take_home_reduction = comparison.take_home_reduction
    leverage_ratio = (
        comparison.after_total_pension_contribution / take_home_reduction
        if take_home_reduction > 0
        else None  # guards the £0-sacrifice edge case (target == max take-home)
    )

    return PlanContribution(
        plan_type="sacrificed",
        annual_contribution=comparison.after_total_pension_contribution,
        self_contribution=comparison.sacrifice_amount,
        employer_contribution=comparison.employer_pension_contribution,
        tax_paid=comparison.after.income_tax,
        tax_avoided=tax_avoided,
        student_loan_saved=comparison.student_loan_saved,
        take_home_pay=comparison.after.take_home_pay,
        leverage_ratio=leverage_ratio,
    )


def resolve_non_sacrificed_plan(
    gross_income: float,
    extra_voluntary_contribution: float = 0.0,
    student_loan_plan: Optional[str] = None,
    employer_rate: Optional[float] = None,
) -> PlanContribution:
    """Statutory auto-enrolment baseline (5% you / 3% employer, or a
    custom employer_rate), plus an optional extra voluntary contribution
    on top. This IS the reference baseline other plans are compared
    against, so it has no tax avoided and no leverage ratio of its own.
    """
    baseline = calculate_take_home_pay_with_pension(
        gross_income, student_loan_plan=student_loan_plan, employer_rate=employer_rate
    )
    self_contribution = baseline.employee_pension_contribution + extra_voluntary_contribution

    # Documented simplification: the extra voluntary amount is assumed to
    # come out of already-taxed take-home pay, 1-for-1, with no further
    # tax relief modelled on it (unlike the statutory 5%, which IS pre-tax
    # via the net-pay arrangement). Modelling relief on it too would just
    # re-derive salary-sacrifice-style relief for what's meant to be a
    # plain "baseline + top-up" plan — the "sacrificed" plan type already
    # covers the tax-relieved case.
    take_home_pay = baseline.take_home_pay - extra_voluntary_contribution

    return PlanContribution(
        plan_type="non_sacrificed",
        annual_contribution=self_contribution + baseline.employer_pension_contribution,
        self_contribution=self_contribution,
        employer_contribution=baseline.employer_pension_contribution,
        tax_paid=baseline.income_tax,
        tax_avoided=0.0,          # this IS the reference baseline
        student_loan_saved=0.0,   # ditto — nothing to compare against
        take_home_pay=take_home_pay,
        leverage_ratio=None,   # no baseline to compare itself against
    )


def resolve_isa_plan(
    gross_income: float,
    target_take_home: float,
    student_loan_plan: Optional[str] = None,
) -> PlanContribution:
    """ISA plan: contribution is the gap between your normal (statutory
    auto-enrolment) take-home and the target — no tax relief involved,
    so every £1 given up is exactly £1 invested.

    employer_rate is deliberately not accepted here: baseline_take_home
    never subtracts employer_pension_contribution, so an employer rate
    literally cannot change the isa_contribution or take-home figures.
    """
    isa_result = calculate_isa_contribution_for_target_take_home(
        gross_income, target_take_home, student_loan_plan=student_loan_plan
    )
    tax_paid = calculate_take_home_pay_with_pension(
        gross_income, student_loan_plan=student_loan_plan
    ).income_tax

    return PlanContribution(
        plan_type="isa",
        annual_contribution=isa_result.isa_contribution,
        self_contribution=isa_result.isa_contribution,
        employer_contribution=0.0,
        tax_paid=tax_paid,
        tax_avoided=0.0,
        student_loan_saved=0.0,   # ISA contributions never touch payroll
        take_home_pay=isa_result.target_take_home,
        leverage_ratio=1.0,   # £1 in per £1 given up, no relief
    )
