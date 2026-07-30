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


def test_pension_sacrifice_rejects_unachievable_target():
    response = client.post(
        "/api/pension-sacrifice",
        json={"gross_income": 30000, "target_take_home": 999999},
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
