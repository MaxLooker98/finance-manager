"""
Tests for the FastAPI backend. Requires fastapi + httpx (installed as
part of backend/requirements.txt) to run — see README for setup.
"""

import pytest
from fastapi.testclient import TestClient

from backend.app import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_take_home_endpoint():
    response = client.post("/api/take-home", json={"gross_income": 45000})
    assert response.status_code == 200
    data = response.json()
    assert data["gross_income"] == 45000
    assert data["take_home_pay"] < 45000
    assert data["income_tax"] > 0
    # auto-enrolment pension fields should now be present
    assert data["employee_pension_contribution"] > 0
    assert data["employer_pension_contribution"] > 0
    assert data["total_pension_contribution"] == pytest.approx(
        data["employee_pension_contribution"] + data["employer_pension_contribution"]
    )


def test_take_home_rejects_negative_income():
    response = client.post("/api/take-home", json={"gross_income": -1})
    assert response.status_code == 400


def test_pension_sacrifice_endpoint():
    response = client.post(
        "/api/pension-sacrifice",
        json={"gross_income": 60000, "target_take_home": 40000},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["sacrifice_amount"] > 0
    assert data["after_take_home"] == pytest.approx(40000, abs=1)
    # employer contribution should be identical before and after
    assert data["employer_pension_contribution"] > 0
    assert data["after_total_pension_contribution"] == pytest.approx(
        data["sacrifice_amount"] + data["employer_pension_contribution"]
    )


def test_pension_sacrifice_rejects_unachievable_target():
    response = client.post(
        "/api/pension-sacrifice",
        json={"gross_income": 30000, "target_take_home": 999999},
    )
    assert response.status_code == 400


def test_pension_sacrifice_with_employer_rate():
    response = client.post(
        "/api/pension-sacrifice",
        json={"gross_income": 60000, "target_take_home": 40000, "employer_rate": 0.06},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["employer_pension_contribution"] == pytest.approx(60000 * 0.06)
    assert data["employer_ni_saved"] > 0
    assert data["employer_contribution_if_ni_matched"] == pytest.approx(
        data["employer_pension_contribution"] + data["employer_ni_saved"]
    )


def test_pension_sacrifice_rejects_non_positive_employer_rate():
    response = client.post(
        "/api/pension-sacrifice",
        json={"gross_income": 60000, "target_take_home": 40000, "employer_rate": 0},
    )
    assert response.status_code == 400


def test_pension_growth_endpoint():
    response = client.post(
        "/api/pension-growth",
        json={
            "starting_balance": 0,
            "contributions": {"low": 2000, "high": 8000},
            "growth_rate_pct": 5,
            "years": 10,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert set(data.keys()) == {"low", "high"}
    assert len(data["low"]) == 10
    assert data["high"][-1]["end_balance"] > data["low"][-1]["end_balance"]


def test_pension_growth_non_sacrificed_adds_statutory_baseline():
    # same contributions, but non_sacrificed mode should add the baseline,
    # so the resulting balances should be strictly larger
    sacrificed = client.post(
        "/api/pension-growth",
        json={
            "starting_balance": 0,
            "contributions": {"scenario": 2000},
            "growth_rate_pct": 5,
            "years": 10,
            "plan_type": "sacrificed",
        },
    ).json()

    non_sacrificed = client.post(
        "/api/pension-growth",
        json={
            "starting_balance": 0,
            "contributions": {"scenario": 2000},
            "growth_rate_pct": 5,
            "years": 10,
            "plan_type": "non_sacrificed",
            "gross_income": 40000,
        },
    ).json()

    assert non_sacrificed["scenario"][-1]["end_balance"] > sacrificed["scenario"][-1]["end_balance"]


def test_pension_growth_non_sacrificed_requires_gross_income():
    response = client.post(
        "/api/pension-growth",
        json={
            "starting_balance": 0,
            "contributions": {"scenario": 2000},
            "growth_rate_pct": 5,
            "years": 10,
            "plan_type": "non_sacrificed",
        },
    )
    assert response.status_code == 400


def test_take_home_without_student_loan():
    response = client.post("/api/take-home", json={"gross_income": 45000})
    assert response.status_code == 200
    assert response.json()["student_loan_repayment"] == 0.0


def test_take_home_with_student_loan():
    response = client.post(
        "/api/take-home", json={"gross_income": 45000, "student_loan_plan": "plan_2"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["student_loan_repayment"] > 0
    # tax and NI should be unaffected by the student loan
    without = client.post("/api/take-home", json={"gross_income": 45000}).json()
    assert data["income_tax"] == pytest.approx(without["income_tax"])
    assert data["take_home_pay"] < without["take_home_pay"]


def test_pension_sacrifice_with_student_loan():
    response = client.post(
        "/api/pension-sacrifice",
        json={
            "gross_income": 60000,
            "target_take_home": 40000,
            "student_loan_plan": "plan_2",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["before_student_loan_repayment"] > 0
    assert data["after_student_loan_repayment"] < data["before_student_loan_repayment"]
    assert data["student_loan_saved"] > 0
    assert data["after_take_home"] == pytest.approx(40000, abs=1)


def test_pension_growth_isa_plan_type():
    response = client.post(
        "/api/pension-growth",
        json={
            "starting_balance": 0,
            "contributions": {"My ISA": 0},  # value ignored, gets replaced server-side
            "growth_rate_pct": 5,
            "years": 10,
            "plan_type": "isa",
            "gross_income": 60000,
            "target_take_home": 40000,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "My ISA" in data
    assert len(data["My ISA"]) == 10
    assert data["My ISA"][-1]["end_balance"] > 0


def test_pension_growth_isa_requires_target_take_home():
    response = client.post(
        "/api/pension-growth",
        json={
            "starting_balance": 0,
            "contributions": {"My ISA": 0},
            "growth_rate_pct": 5,
            "years": 10,
            "plan_type": "isa",
            "gross_income": 60000,
        },
    )
    assert response.status_code == 400


def test_pension_withdrawal_series():
    response = client.post(
        "/api/pension-withdrawal-series",
        json={"pot_values": [100000, 200000, 300000], "withdrawal_years": 1},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    # tax-free portion should be 25% for pots below the Lump Sum Allowance
    assert data[0]["tax_free_lump_sum"] == pytest.approx(25000)
    assert data[1]["tax_free_lump_sum"] == pytest.approx(50000)
    # net should always be less than or equal to the pot (never more)
    for point in data:
        assert point["net_amount"] <= point["pension_pot"]


def test_pension_withdrawal_series_rejects_negative_pots():
    response = client.post(
        "/api/pension-withdrawal-series",
        json={"pot_values": [100000, -5], "withdrawal_years": 1},
    )
    assert response.status_code == 400
