"""
Command-line interface for Phase 1: input a gross salary, see the
take-home pay breakdown.

Run with:
    python -m finance_manager.main
"""

from finance_manager.salary import calculate_take_home_pay


def format_currency(amount: float) -> str:
    return f"£{amount:,.2f}"


def run_take_home_calculator() -> None:
    print("=== UK Take-Home Pay Calculator (2026/27 tax year) ===")
    print("(England / Wales / Northern Ireland rates)\n")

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

        result = calculate_take_home_pay(gross_income)

        print()
        print(f"Gross salary:        {format_currency(result.gross_income)}")
        print(f"Income tax:          -{format_currency(result.income_tax)}")
        print(f"National Insurance:  -{format_currency(result.national_insurance)}")
        print("-" * 40)
        print(f"Take-home pay:       {format_currency(result.take_home_pay)}")
        print(f"Effective tax rate:  {result.effective_tax_rate:.1%}")
        print()


if __name__ == "__main__":
    run_take_home_calculator()
