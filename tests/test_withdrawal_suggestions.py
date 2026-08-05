import pytest

from finance_manager.pension_withdrawal import estimate_retirement_income
from finance_manager.withdrawal_suggestions import (
    suggestions_for_plan,
    HIGH_EFFECTIVE_TAX_RATE_THRESHOLD,
)


def test_isa_plan_gets_exactly_one_tax_free_tip():
    # even with numbers that would otherwise trip the other rules (huge
    # pot), the is_tax_free short-circuit should mean only one tip
    retirement = estimate_retirement_income(2_000_000, withdrawal_years=1, is_isa=True)
    tips = suggestions_for_plan("isa", retirement)

    assert len(tips) == 1
    assert "tax-free" in tips[0]
    assert "cap" in tips[0]


def test_lump_sum_cap_tip_triggers_when_capped():
    # pot large enough that 25% exceeds the Lump Sum Allowance
    retirement = estimate_retirement_income(1_200_000, withdrawal_years=20, is_isa=False)
    tips = suggestions_for_plan("sacrificed", retirement)

    assert any("Lump Sum Allowance" in tip for tip in tips)


def test_no_lump_sum_cap_tip_when_not_capped():
    retirement = estimate_retirement_income(100_000, withdrawal_years=20, is_isa=False)
    tips = suggestions_for_plan("sacrificed", retirement)

    assert not any("Lump Sum Allowance" in tip for tip in tips)


def test_high_tax_rate_tip_triggers_above_threshold():
    retirement = estimate_retirement_income(1_000_000, withdrawal_years=1, is_isa=False)
    assert retirement.effective_withdrawal_tax_rate > HIGH_EFFECTIVE_TAX_RATE_THRESHOLD

    tips = suggestions_for_plan("sacrificed", retirement)
    assert any("spreading the withdrawal" in tip for tip in tips)


def test_unremarkable_small_pot_gets_no_tips():
    retirement = estimate_retirement_income(50_000, withdrawal_years=20, is_isa=False)
    assert retirement.effective_withdrawal_tax_rate <= HIGH_EFFECTIVE_TAX_RATE_THRESHOLD

    tips = suggestions_for_plan("non_sacrificed", retirement)
    assert tips == []


def test_spreading_over_more_years_can_remove_high_tax_rate_tip():
    pot = 1_000_000
    short = estimate_retirement_income(pot, withdrawal_years=1, is_isa=False)
    long = estimate_retirement_income(pot, withdrawal_years=25, is_isa=False)

    short_tips = suggestions_for_plan("sacrificed", short)
    long_tips = suggestions_for_plan("sacrificed", long)

    assert any("spreading the withdrawal" in tip for tip in short_tips)
    assert not any("spreading the withdrawal" in tip for tip in long_tips)
