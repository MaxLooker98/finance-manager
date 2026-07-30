"""
Chart rendering for pension growth scenarios.

Kept deliberately separate from `pension_growth.py`: this module's
only job is to turn the plain projection data into a picture. When
Phase 4 moves to a web frontend, this whole file gets replaced by a
JS charting library (e.g. Chart.js/Recharts) reading the exact same
`projection_to_dicts()` output over an API — nothing in the
calculation logic needs to change.
"""

from typing import Dict, List

import matplotlib
matplotlib.use("Agg")  # no display needed, just save to file
import matplotlib.pyplot as plt

from finance_manager.pension_growth import YearlyProjection


def plot_growth_comparison(
    scenarios: Dict[str, List[YearlyProjection]],
    output_path: str,
    title: str = "Pension Growth Comparison",
) -> str:
    """Plot end-of-year balance for each scenario on one chart, saved as a PNG.

    Returns the output_path for convenience.
    """
    fig, ax = plt.subplots(figsize=(9, 5.5))

    for label, records in scenarios.items():
        years = [r.year for r in records]
        balances = [r.end_balance for r in records]
        ax.plot(years, balances, marker="o", label=label)

    ax.set_xlabel("Year")
    ax.set_ylabel("Pension balance (£)")
    ax.set_title(title)
    ax.yaxis.set_major_formatter(lambda x, _: f"£{x:,.0f}")
    ax.legend()
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)

    return output_path
