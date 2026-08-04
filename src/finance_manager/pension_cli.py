"""
Command-line interface for Phase 2: pension salary sacrifice planner.

You enter your current gross salary and a target take-home pay; this
works out the £ sacrifice amount needed, and compares before/after
tax, NI, and take-home pay.

"Before" here means the realistic UK default: standard auto-enrolment
(5% from you, 3% from your employer). Salary sacrifice REPLACES your
5% with whatever you choose to sacrifice instead — your employer's 3%
stays the same either way.

Run with:
    python -m finance_manager.main
"""

from finance_manager.pension import (
    solve_sacrifice_for_target_take_home,
    compare_with_sacrifice,
)
from finance_manager.student_loan import UNDERGRADUATE_PLANS


def format_currency(amount: float) -> str:
    return f"£{amount:,.2f}"


def _read_float(prompt: str) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            return float(raw.replace(",", "").replace("£", ""))
        except ValueError:
            print("Please enter a number, e.g. 45000\n")


def _ask_student_loan_plan():
    has_loan = input("Do you have a student loan? (y/n): ").strip().lower()
    if not has_loan.startswith("y"):
        return None

    print(f"Which plan? Options: {', '.join(UNDERGRADUATE_PLANS)}")
    while True:
        plan = input("Plan: ").strip().lower().replace(" ", "_")
        if plan in UNDERGRADUATE_PLANS:
            return plan
        print(f"Please enter one of: {', '.join(UNDERGRADUATE_PLANS)}")


def _ask_employer_rate():
    custom = input("Does your employer contribute more than the statutory 3%? (y/n): ").strip().lower()
    if not custom.startswith("y"):
        return None

    while True:
        raw = input("Employer contribution (% of your full gross salary): ").strip().replace("%", "")
        try:
            pct = float(raw)
        except ValueError:
            print("Please enter a number, e.g. 6\n")
            continue
        if pct <= 0:
            print("Please enter a number greater than 0.\n")
            continue
        return pct / 100


def run_pension_planner() -> None:
    print("=== Pension Salary Sacrifice Planner ===\n")

    gross_income = _read_float("Enter your current gross annual salary: ")
    target_take_home = _read_float("Enter your desired (target) take-home pay: ")
    student_loan_plan = _ask_student_loan_plan()
    employer_rate = _ask_employer_rate()

    try:
        sacrifice = solve_sacrifice_for_target_take_home(
            gross_income, target_take_home, student_loan_plan=student_loan_plan
        )
    except ValueError as e:
        print(f"\n{e}\n")
        return

    try:
        comparison = compare_with_sacrifice(
            gross_income, sacrifice, student_loan_plan=student_loan_plan, employer_rate=employer_rate
        )
    except ValueError as e:
        print(f"\n{e}\n")
        return

    print()
    print(f"Required pension sacrifice:  {format_currency(sacrifice)} per year")
    print(f"New reduced gross salary:    {format_currency(comparison.reduced_gross_income)}")
    print()
    print(f"{'':25}{'Normal':>15}{'Sacrificed':>15}")
    print(f"{'Gross salary':25}{format_currency(comparison.original_gross_income):>15}"
          f"{format_currency(comparison.reduced_gross_income):>15}")
    print(f"{'Income tax':25}{format_currency(comparison.before.income_tax):>15}"
          f"{format_currency(comparison.after.income_tax):>15}")
    print(f"{'National Insurance':25}{format_currency(comparison.before.national_insurance):>15}"
          f"{format_currency(comparison.after.national_insurance):>15}")
    if student_loan_plan:
        print(f"{'Student loan':25}{format_currency(comparison.before.student_loan_repayment):>15}"
              f"{format_currency(comparison.after.student_loan_repayment):>15}")
    print(f"{'Take-home pay':25}{format_currency(comparison.before.take_home_pay):>15}"
          f"{format_currency(comparison.after.take_home_pay):>15}")
    print()
    print(f"{'':25}{'Normal':>15}{'Sacrificed':>15}")
    print(f"{'Your contribution':25}{format_currency(comparison.before.employee_pension_contribution):>15}"
          f"{format_currency(sacrifice):>15}")
    print(f"{'Employer contribution':25}{format_currency(comparison.employer_pension_contribution):>15}"
          f"{format_currency(comparison.employer_pension_contribution):>15}")
    print(f"{'Employer NI saved':25}{format_currency(0):>15}"
          f"{format_currency(comparison.employer_ni_saved):>15}")
    print(f"{'Employer could contribute':25}{format_currency(comparison.employer_pension_contribution):>15}"
          f"{format_currency(comparison.employer_contribution_if_ni_matched):>15}")
    print(f"{'Total into pension':25}{format_currency(comparison.before_total_pension_contribution):>15}"
          f"{format_currency(comparison.after_total_pension_contribution):>15}")
    print()
    print(f"Tax saved by sacrificing:   {format_currency(comparison.tax_saved)}")
    print(f"NI saved by sacrificing:    {format_currency(comparison.ni_saved)}")
    if student_loan_plan:
        print(f"Student loan saved:         {format_currency(comparison.student_loan_saved)}")
    print(f"Take-home reduced by:       {format_currency(comparison.take_home_reduction)}")
    print()


if __name__ == "__main__":
    run_pension_planner()
