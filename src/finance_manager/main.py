"""
Main entry point — presents a menu to choose between the available
tools.

Run with:
    python -m finance_manager.main
"""

from finance_manager.cli import run_take_home_calculator
from finance_manager.pension_cli import run_pension_planner
from finance_manager.pension_growth_cli import run_growth_projector


def run() -> None:
    while True:
        print("=== Finance Manager ===")
        print("1. Take-home pay calculator")
        print("2. Pension salary sacrifice planner")
        print("3. Pension growth projector")
        print("q. Quit")
        choice = input("\nChoose an option: ").strip().lower()

        if choice == "1":
            run_take_home_calculator()
        elif choice == "2":
            run_pension_planner()
        elif choice == "3":
            run_growth_projector()
        elif choice in ("q", "quit", "exit"):
            print("Goodbye!")
            break
        else:
            print("Please enter 1, 2, 3, or q.\n")


if __name__ == "__main__":
    run()
