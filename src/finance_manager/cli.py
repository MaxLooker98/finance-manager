"""
Command-line interface for Phase 1: input a gross salary, see the
take-home pay breakdown.

Includes the statutory auto-enrolment workplace pension (5% employee
+ 3% employer on qualifying earnings) by default — this is the
realistic outcome for almost every UK employee, whether or not
they've set up salary sacrifice.

Run with:
    python -m finance_manager.main
"""

from finance_manager.salary import calculate_take_home_pay_with_pension
from finance_manager.student_loan import UNDERGRADUATE_PLANS


def format_currency(amount: float) -> str:
    return f"£{amount:,.2f}"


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


def run_take_home_calculator() -> None:
    print("=== UK Take-Home Pay Calculator (2026/27 tax year) ===")
    print("(England / Wales / Northern Ireland rates, incl. auto-enrolment pension)\n")

    student_loan_plan = _ask_student_loan_plan()
    print()

    while True:
        raw = input("Enter your gross annual salary (or 'q' to quit): ").strip()
        if raw.lower() in ("q", "quit", "exit"):
            print("Goodbye!")
            break

        try:
            gross_income = float(raw.replace(",", "").replace("£", ""))
        except ValueError:
            print("Please enter a number, e.g. 45000\n")
            continue

        if gross_income < 0:
            print("Salary can't be negative.\n")
            continue

        result = calculate_take_home_pay_with_pension(
            gross_income, student_loan_plan=student_loan_plan
        )

        print()
        print(f"Gross salary:              {format_currency(result.gross_income)}")
        print(f"Income tax:                -{format_currency(result.income_tax)}")
        print(f"National Insurance:        -{format_currency(result.national_insurance)}")
        print(f"Pension (your 5%):         -{format_currency(result.employee_pension_contribution)}")
        if student_loan_plan:
            print(f"Student loan ({student_loan_plan}):    -{format_currency(result.student_loan_repayment)}")
        print("-" * 46)
        print(f"Take-home pay:             {format_currency(result.take_home_pay)}")
        print(f"Effective tax rate:        {result.effective_tax_rate:.1%}")
        print()
        print(f"Employer pension (3%, free):  {format_currency(result.employer_pension_contribution)}")
        print(f"Total going into your pension: {format_currency(result.total_pension_contribution)}")
        print()


if __name__ == "__main__":
    run_take_home_calculator()
