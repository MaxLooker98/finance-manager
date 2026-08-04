import pytest

from finance_manager.employer_ni import calculate_employer_ni, SECONDARY_THRESHOLD, EMPLOYER_NI_RATE


def test_zero_below_secondary_threshold():
    assert calculate_employer_ni(4_000) == 0.0
    assert calculate_employer_ni(SECONDARY_THRESHOLD) == 0.0


def test_flat_rate_above_threshold():
    gross_income = 60_000
    expected = (gross_income - SECONDARY_THRESHOLD) * EMPLOYER_NI_RATE
    assert calculate_employer_ni(gross_income) == pytest.approx(expected)


def test_no_reduced_band_at_high_income():
    # unlike employee NI, employer NI keeps the same 15% rate however high
    # earnings go — no upper-earnings-limit split
    gross_income = 200_000
    expected = (gross_income - SECONDARY_THRESHOLD) * EMPLOYER_NI_RATE
    assert calculate_employer_ni(gross_income) == pytest.approx(expected)


def test_negative_income_raises():
    with pytest.raises(ValueError):
        calculate_employer_ni(-1)
