"""
Command-line interface for Phase 3: pension growth projections,
comparable across different annual contribution amounts.

Run with:
    python -m finance_manager.main
"""

from finance_manager.pension_growth import compare_growth_scenarios
from finance_manager.charts import plot_growth_comparison
from finance_manager.auto_enrolment import calculate_auto_enrolment


def format_currency(amount: float) -> str:
    return f"£{amount:,.2f}"


def _read_float(prompt: str) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            return float(raw.replace(",", "").replace("£", "").replace("%", ""))
        except ValueError:
            print("Please enter a number, e.g. 5000 or 5 (for 5%)\n")


def _read_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("Please enter a whole number, e.g. 20\n")


def _read_contribution_amounts() -> list:
    print("Enter the annual contribution amount(s) you want to compare.")
    print("You can enter several, separated by commas, e.g. 3000, 6000, 9000")
    raw = input("Annual contribution(s), £: ").strip()

    amounts = []
    for part in raw.split(","):
        part = part.strip().replace(",", "").replace("£", "")
        if part:
            amounts.append(float(part))

    return amounts


def run_growth_projector() -> None:
    print("=== Pension Growth Projector ===\n")

    starting_balance = _read_float("Enter your current pension balance, £ (0 if none): ")

    print("\nAre these contributions for a Non-Sacrificed plan (auto-enrolment,")
    print("we'll add the statutory 8% baseline on top for you) or a Sacrificed")
    print("plan (you're entering the exact total sacrifice amount yourself)?")
    plan_type = input("Non-Sacrificed or Sacrificed? (n/s): ").strip().lower()
    is_non_sacrificed = plan_type.startswith("n")

    amounts = _read_contribution_amounts()

    baseline_note = None
    if is_non_sacrificed:
        salary = _read_float(
            "\nEnter your gross annual salary, to work out the statutory baseline: "
        )
        auto_enrolment = calculate_auto_enrolment(salary)
        baseline = auto_enrolment.total_contribution
        baseline_note = (
            f"Statutory baseline added to every scenario: "
            f"{format_currency(baseline)}/yr "
            f"(your 5% + employer's 3% on qualifying earnings)"
        )
        # label shows the TRUE total (extra + baseline), not just what was typed
        contributions = {
            f"{format_currency(amount + baseline)}/yr "
            f"({format_currency(amount)} extra + {format_currency(baseline)} baseline)": amount + baseline
            for amount in amounts
        }
    else:
        contributions = {f"{format_currency(amount)}/yr contribution": amount for amount in amounts}

    growth_rate_pct = _read_float("Enter an assumed annual growth rate, % (e.g. 5): ")
    years = _read_int("Project forward how many years?: ")

    growth_rate = growth_rate_pct / 100

    scenarios = compare_growth_scenarios(
        starting_balance=starting_balance,
        contributions=contributions,
        annual_growth_rate=growth_rate,
        years=years,
    )

    print()
    print(f"Starting balance: {format_currency(starting_balance)}")
    if baseline_note:
        print(baseline_note)
    print(f"Growth rate:      {growth_rate_pct:.1f}% per year (fixed)")
    print(f"Time horizon:     {years} years\n")

    # Summary: final balance per scenario
    print(f"{'Scenario':30}{'Final balance':>18}")
    for label, records in scenarios.items():
        final = records[-1].end_balance if records else starting_balance
        print(f"{label:30}{format_currency(final):>18}")

    # Optional full year-by-year table for the first scenario, if they want detail
    show_detail = input("\nShow year-by-year detail for one scenario? (y/n): ").strip().lower()
    if show_detail == "y":
        print("\nAvailable scenarios:")
        labels = list(scenarios.keys())
        for i, label in enumerate(labels, start=1):
            print(f"  {i}. {label}")
        choice = _read_int("Pick a scenario number: ")
        if 1 <= choice <= len(labels):
            label = labels[choice - 1]
            print(f"\n{label}")
            print(f"{'Year':>5}{'Start':>15}{'Contribution':>15}{'Growth':>15}{'End':>15}")
            for r in scenarios[label]:
                print(
                    f"{r.year:>5}{format_currency(r.start_balance):>15}"
                    f"{format_currency(r.contribution):>15}{format_currency(r.growth):>15}"
                    f"{format_currency(r.end_balance):>15}"
                )

    save_chart = input("\nSave a comparison chart as an image? (y/n): ").strip().lower()
    if save_chart == "y":
        path = plot_growth_comparison(scenarios, "pension_growth_comparison.png")
        print(f"Chart saved to: {path}")

    print()


if __name__ == "__main__":
    run_growth_projector()
