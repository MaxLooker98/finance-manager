"""
FastAPI backend for Finance Manager.

This file does NOT reimplement any calculations — it imports the
same `finance_manager` package used by the CLI in earlier phases,
and just exposes each function as an HTTP endpoint. If you find a bug
in the maths, fix it in `src/finance_manager/`, not here.

Run with (from the repo root, with your venv active):
    uvicorn backend.app:app --reload --port 8000

Then visit http://localhost:8000/docs for an interactive API explorer
that FastAPI generates automatically — useful for testing endpoints
without the frontend at all.
"""

from typing import Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from finance_manager.salary import calculate_take_home_pay
from finance_manager.pension import (
    compare_with_sacrifice,
    solve_sacrifice_for_target_take_home,
)
from finance_manager.pension_growth import compare_growth_scenarios, projection_to_dicts

app = FastAPI(title="Finance Manager API")

# Allow the React dev server (running on a different port) to call this API.
# Vite's default dev server port is 5173.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    """Simple endpoint to confirm the API is up and reachable."""
    return {"status": "ok"}


# --- Take-home pay ----------------------------------------------------------

class TakeHomeRequest(BaseModel):
    gross_income: float


class TakeHomeResponse(BaseModel):
    gross_income: float
    income_tax: float
    national_insurance: float
    take_home_pay: float
    effective_tax_rate: float


@app.post("/api/take-home", response_model=TakeHomeResponse)
def take_home(payload: TakeHomeRequest) -> TakeHomeResponse:
    if payload.gross_income < 0:
        raise HTTPException(status_code=400, detail="gross_income cannot be negative")

    result = calculate_take_home_pay(payload.gross_income)
    return TakeHomeResponse(
        gross_income=result.gross_income,
        income_tax=result.income_tax,
        national_insurance=result.national_insurance,
        take_home_pay=result.take_home_pay,
        effective_tax_rate=result.effective_tax_rate,
    )


# --- Pension salary sacrifice ------------------------------------------------

class SacrificeRequest(BaseModel):
    gross_income: float
    target_take_home: float


class SacrificeResponse(BaseModel):
    sacrifice_amount: float
    reduced_gross_income: float
    before_income_tax: float
    after_income_tax: float
    before_national_insurance: float
    after_national_insurance: float
    before_take_home: float
    after_take_home: float
    tax_saved: float
    ni_saved: float


@app.post("/api/pension-sacrifice", response_model=SacrificeResponse)
def pension_sacrifice(payload: SacrificeRequest) -> SacrificeResponse:
    try:
        sacrifice = solve_sacrifice_for_target_take_home(
            payload.gross_income, payload.target_take_home
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    comparison = compare_with_sacrifice(payload.gross_income, sacrifice)

    return SacrificeResponse(
        sacrifice_amount=sacrifice,
        reduced_gross_income=comparison.reduced_gross_income,
        before_income_tax=comparison.before.income_tax,
        after_income_tax=comparison.after.income_tax,
        before_national_insurance=comparison.before.national_insurance,
        after_national_insurance=comparison.after.national_insurance,
        before_take_home=comparison.before.take_home_pay,
        after_take_home=comparison.after.take_home_pay,
        tax_saved=comparison.tax_saved,
        ni_saved=comparison.ni_saved,
    )


# --- Pension growth projections ----------------------------------------------

class GrowthRequest(BaseModel):
    starting_balance: float
    contributions: Dict[str, float]   # e.g. {"£5,000/yr": 5000}
    growth_rate_pct: float            # e.g. 5 for 5%
    years: int


@app.post("/api/pension-growth")
def pension_growth(payload: GrowthRequest) -> Dict[str, list]:
    if payload.years < 0:
        raise HTTPException(status_code=400, detail="years cannot be negative")

    scenarios = compare_growth_scenarios(
        starting_balance=payload.starting_balance,
        contributions=payload.contributions,
        annual_growth_rate=payload.growth_rate_pct / 100,
        years=payload.years,
    )
    return {label: projection_to_dicts(records) for label, records in scenarios.items()}
