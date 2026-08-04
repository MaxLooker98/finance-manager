"""
Command-line interface for Phase 3: pension growth projections,
comparable across different annual contribution amounts.

Note: this CLI runs one plan type per session (Non-Sacrificed,
Sacrificed, or ISA). To directly overlay a pension plan against an
ISA plan on the same chart, use the website's growth projector, which
supports adding several plans of different types at once.

Run with:
    python -m finance_manager.main
"""

from finance_manager.pension_growth import compare_growth_scenarios
from finance_manager.charts import plot_growth_comparison
from finance_manager.auto_enrolment import calculate_auto_enrolment
from finance_manager.isa import calculate_isa_contribution_for_target_take_home
from finance_manager.pension_withdrawal import calculate_pension_withdrawal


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


def _read_amounts(prompt_label: str) -> list:
    print(f"Enter the {prompt_label} you want to compare.")
    print("You can enter several, separated by commas, e.g. 3000, 6000, 9000")
    raw = input(f"{prompt_label.capitalize()}, £: ").strip()

    amounts = []
    for part in raw.split(","):
        part = part.strip().replace(",", "").replace("£", "")
        if part:
            amounts.append(float(part))

    return amounts


def _build_pension_contributions(is_non_sacrificed: bool) -> tuple:
    """Returns (contributions_dict, baseline_note)."""
    amounts = _read_amounts("annual contribution amount(s)")

    if not is_non_sacrificed:
        contributions = {f"{format_currency(amount)}/yr contribution": amount for amount in amounts}
        return contributions, None

    salary = _read_float("\nEnter your gross annual salary, to work out the statutory baseline: ")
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
    return contributions, baseline_note


def _build_isa_contributions() -> dict:
    gross_income = _read_float("Enter your gross annual salary: ")
    targets = _read_amounts("target take-home pay amount(s)")

    contributions = {}
    for target in targets:
        try:
            result = calculate_isa_contribution_for_target_take_home(gross_income, target)
        except ValueError as e:
            print(f"Skipping £{target:,.0f} target: {e}")
            continue
        label = f"{format_currency(result.isa_contribution)}/yr ISA (target take-home {format_currency(target)})"
        contributions[label] = result.isa_contribution
        if result.exceeds_annual_isa_allowance:
            print(
                f"Note: {format_currency(result.isa_contribution)}/yr exceeds the £20,000 "
                f"annual ISA allowance — you couldn't legally put it all in ISAs in one year."
            )

    return contributions


def run_growth_projector() -> None:
    print("=== Pension Growth Projector ===\n")

    starting_balance = _read_float("Enter your current pension/ISA balance, £ (0 if none): ")

    print("\nWhat kind of plan is this?")
    print("  n = Non-Sacrificed (auto-enrolment, we add the statutory 8% baseline)")
    print("  s = Sacrificed (you enter the exact total sacrifice amount)")
    print("  i = ISA (post-tax contribution, worked out from a target take-home pay)")
    plan_type = input("Non-Sacrificed, Sacrificed, or ISA? (n/s/i): ").strip().lower()

    is_isa = plan_type.startswith("i")
    is_non_sacrificed = plan_type.startswith("n")

    baseline_note = None
    if is_isa:
        contributions = _build_isa_contributions()
    else:
        contributions, baseline_note = _build_pension_contributions(is_non_sacrificed)

    growth_rate_pct = _read_float("\nEnter an assumed annual growth rate, % (e.g. 5): ")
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
    print(f"{'Scenario':45}{'Final balance':>18}")
    for label, records in scenarios.items():
        final = records[-1].end_balance if records else starting_balance
        print(f"{label:45}{format_currency(final):>18}")

    # Pension pots (not ISAs) are taxed on withdrawal — ISAs never are.
    if not is_isa and scenarios:
        show_withdrawal = input(
            "\nShow what you'd actually net after withdrawal tax? (y/n): "
        ).strip().lower()
        if show_withdrawal == "y":
            withdrawal_years = _read_int(
                "Spread the withdrawal over how many years (for tax purposes)?: "
            )
            print()
            print(
                f"{'Scenario':45}{'Tax-free (25%)':>16}{'Taxable':>14}"
                f"{'Tax paid':>14}{'Net received':>16}"
            )
            for label, records in scenarios.items():
                final = records[-1].end_balance if records else starting_balance
                withdrawal = calculate_pension_withdrawal(final, withdrawal_years)
                print(
                    f"{label:45}{format_currency(withdrawal.tax_free_lump_sum):>16}"
                    f"{format_currency(withdrawal.taxable_amount):>14}"
                    f"{format_currency(withdrawal.total_tax):>14}"
                    f"{format_currency(withdrawal.net_amount):>16}"
                )
            print(
                "\n(Assumes this is your only income in the withdrawal year(s) — "
                "illustrative, not retirement advice.)"
            )

    # Optional full year-by-year table for one scenario, if they want detail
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
