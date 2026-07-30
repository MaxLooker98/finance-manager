import pytest

from finance_manager.ni import calculate_ni


def test_no_ni_below_primary_threshold():
    result = calculate_ni(10_000)
    assert result.total_ni == 0.0


def test_main_rate_band():
    # £30,000: (30,000 - 12,570) * 8% = 1,394.40
    result = calculate_ni(30_000)
    assert result.ni_at_main_rate == pytest.approx(1_394.40)
    assert result.ni_at_additional_rate == 0.0


def test_additional_rate_band():
    # £60,000: main band (50,270 - 12,570) * 8% = 3,016
    #          additional band (60,000 - 50,270) * 2% = 194.60
    result = calculate_ni(60_000)
    assert result.ni_at_main_rate == pytest.approx(3_016.0)
    assert result.ni_at_additional_rate == pytest.approx(194.60)
    assert result.total_ni == pytest.approx(3_210.60)


def test_negative_income_raises():
    with pytest.raises(ValueError):
        calculate_ni(-1)
