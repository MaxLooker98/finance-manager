"""
Command-line interface for Phase 2: pension salary sacrifice planner.

You enter your current gross salary and a target take-home pay; this
works out the £ sacrifice amount needed, and compares before/after
tax, NI, and take-home pay.

Run with:
    python -m finance_manager.main
"""

from finance_manager.pension import (
    solve_sacrifice_for_target_take_home,
    compare_with_sacrifice,
)


def format_currency(amount: float) -> str:
    return f"£{amount:,.2f}"


def _read_float(prompt: str) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            return float(raw.replace(",", "").replace("£", ""))
        except ValueError:
            print("Please enter a number, e.g. 45000\n")


def run_pension_planner() -> None:
    print("=== Pension Salary Sacrifice Planner ===\n")

    gross_income = _read_float("Enter your current gross annual salary: ")
    target_take_home = _read_float("Enter your desired (target) take-home pay: ")

    try:
        sacrifice = solve_sacrifice_for_target_take_home(gross_income, target_take_home)
    except ValueError as e:
        print(f"\n{e}\n")
        return

    comparison = compare_with_sacrifice(gross_income, sacrifice)

    print()
    print(f"Required pension sacrifice:  {format_currency(sacrifice)} per year")
    print(f"New reduced gross salary:    {format_currency(comparison.reduced_gross_income)}")
    print()
    print(f"{'':25}{'Before':>15}{'After':>15}")
    print(f"{'Gross salary':25}{format_currency(comparison.original_gross_income):>15}"
          f"{format_currency(comparison.reduced_gross_income):>15}")
    print(f"{'Income tax':25}{format_currency(comparison.before.income_tax):>15}"
          f"{format_currency(comparison.after.income_tax):>15}")
    print(f"{'National Insurance':25}{format_currency(comparison.before.national_insurance):>15}"
          f"{format_currency(comparison.after.national_insurance):>15}")
    print(f"{'Take-home pay':25}{format_currency(comparison.before.take_home_pay):>15}"
          f"{format_currency(comparison.after.take_home_pay):>15}")
    print()
    print(f"Tax saved by sacrificing:   {format_currency(comparison.tax_saved)}")
    print(f"NI saved by sacrificing:    {format_currency(comparison.ni_saved)}")
    print(f"Take-home reduced by:       {format_currency(comparison.take_home_reduction)}")
    print(f"Going into your pension:    {format_currency(sacrifice)}")
    print()


if __name__ == "__main__":
    run_pension_planner()
