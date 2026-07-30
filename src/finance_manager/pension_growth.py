"""
Pension growth projections.

Deliberately kept free of any display/charting logic — this module
only produces plain data (dataclasses that convert cleanly to
dict/JSON). That's what lets Phase 4 swap the terminal table or
matplotlib chart for a JS charting library later, feeding it exactly
the same numbers, with zero changes to this module.

Assumption used: your annual contribution is added at the START of
each year, then the growth rate is applied to the whole balance for
that year (i.e. this year's contribution also grows this year). The
growth rate is a single chosen figure that stays fixed across every
year of the projection.
"""

from dataclasses import dataclass, asdict
from typing import Dict, List


@dataclass
class YearlyProjection:
    year: int
    start_balance: float
    contribution: float
    growth: float
    end_balance: float


def project_growth(
    starting_balance: float,
    annual_contribution: float,
    annual_growth_rate: float,
    years: int,
) -> List[YearlyProjection]:
    """Project a pension balance forward year by year.

    annual_growth_rate is a decimal, e.g. 0.05 for 5%.
    """
    if starting_balance < 0:
        raise ValueError("starting_balance cannot be negative")
    if annual_contribution < 0:
        raise ValueError("annual_contribution cannot be negative")
    if annual_growth_rate < -1:
        raise ValueError("annual_growth_rate cannot be less than -100% (-1.0)")
    if years < 0:
        raise ValueError("years cannot be negative")

    records: List[YearlyProjection] = []
    balance = starting_balance

    for year in range(1, years + 1):
        start_balance = balance
        balance_after_contribution = start_balance + annual_contribution
        growth = balance_after_contribution * annual_growth_rate
        end_balance = balance_after_contribution + growth

        records.append(
            YearlyProjection(
                year=year,
                start_balance=start_balance,
                contribution=annual_contribution,
                growth=growth,
                end_balance=end_balance,
            )
        )
        balance = end_balance

    return records


def compare_growth_scenarios(
    starting_balance: float,
    contributions: Dict[str, float],
    annual_growth_rate: float,
    years: int,
) -> Dict[str, List[YearlyProjection]]:
    """Project several contribution scenarios side by side.

    `contributions` maps a label (e.g. "£5,000 sacrifice") to an
    annual contribution amount. All scenarios share the same starting
    balance, growth rate, and time horizon — only the contribution
    differs, which is what makes them comparable.
    """
    return {
        label: project_growth(starting_balance, contribution, annual_growth_rate, years)
        for label, contribution in contributions.items()
    }


def projection_to_dicts(records: List[YearlyProjection]) -> List[dict]:
    """Convert a projection to plain dicts — JSON-ready for a future API/frontend."""
    return [asdict(r) for r in records]
