// All communication with the Python backend lives in this one file.
// Every component imports from here rather than calling fetch()
// directly — that way, if the backend URL or shape of a response
// ever changes, there's exactly one place to update.

const API_BASE_URL = 'http://localhost:8000'

async function postJSON(path, body) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}))
    throw new Error(errorBody.detail || `Request to ${path} failed`)
  }

  return response.json()
}

export const STUDENT_LOAN_PLANS = ['plan_1', 'plan_2', 'plan_4', 'plan_5']

export const STUDENT_LOAN_PLAN_LABELS = {
  plan_1: 'Plan 1 (Started Uni 1998–2011)',
  plan_2: 'Plan 2 (Started Uni 2012–2022)',
  plan_4: 'Plan 4 (Started Uni in Scotland from 1998)',
  plan_5: 'Plan 5 (Started Uni 2023 onwards)',
}

export function getTakeHome(grossIncome, studentLoanPlan, employerRate) {
  return postJSON('/api/take-home', {
    gross_income: grossIncome,
    student_loan_plan: studentLoanPlan || null,
    employer_rate: employerRate || null,
  })
}

export function getPensionSacrifice(grossIncome, targetTakeHome, studentLoanPlan, employerRate) {
  return postJSON('/api/pension-sacrifice', {
    gross_income: grossIncome,
    target_take_home: targetTakeHome,
    student_loan_plan: studentLoanPlan || null,
    employer_rate: employerRate || null,
  })
}

// Switched to a single options object here since this call now has many
// possible fields (ISA/Sacrificed plans need target_take_home too) —
// positional arguments were getting hard to read at the call site.
//
// Response shape: { plans: { [label]: { records, breakdown, retirement,
// suggestions } } } — breakdown/retirement/suggestions are only populated
// when the plan type carries enough info to compute them (always true for
// 'non_sacrificed' and 'isa'; true for 'sacrificed' only when
// targetTakeHome is given).
export function getPensionGrowth({
  startingBalance,
  contributions,
  growthRatePct,
  years,
  planType,           // 'sacrificed' | 'non_sacrificed' | 'isa'
  grossIncome,        // required for 'non_sacrificed', 'isa', and 'sacrificed' (target-take-home mode)
  targetTakeHome,     // required for 'isa'; opts a 'sacrificed' plan into solving for the sacrifice amount
  studentLoanPlan,
  employerRate,       // ignored for 'isa'
  drawdownYears,      // retirement drawdown horizon, defaults to 20 server-side
}) {
  return postJSON('/api/pension-growth', {
    starting_balance: startingBalance,
    contributions: contributions,
    growth_rate_pct: growthRatePct,
    years: years,
    plan_type: planType,
    gross_income: grossIncome,
    target_take_home: targetTakeHome,
    student_loan_plan: studentLoanPlan || null,
    employer_rate: employerRate || null,
    drawdown_years: drawdownYears,
  })
}

// Given a series of pot values (e.g. one per year of a growth projection),
// returns the withdrawal tax breakdown for each one — pensions only, ISAs
// are never taxed on withdrawal so there's nothing to call this for.
export function getPensionWithdrawalSeries(potValues, withdrawalYears) {
  return postJSON('/api/pension-withdrawal-series', {
    pot_values: potValues,
    withdrawal_years: withdrawalYears,
  })
}
