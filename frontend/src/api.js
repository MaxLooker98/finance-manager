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

export function getTakeHome(grossIncome, studentLoanPlan) {
  return postJSON('/api/take-home', {
    gross_income: grossIncome,
    student_loan_plan: studentLoanPlan || null,
  })
}

export function getPensionSacrifice(grossIncome, targetTakeHome, studentLoanPlan) {
  return postJSON('/api/pension-sacrifice', {
    gross_income: grossIncome,
    target_take_home: targetTakeHome,
    student_loan_plan: studentLoanPlan || null,
  })
}

export function getPensionGrowth(startingBalance, contributions, growthRatePct, years, planType, grossIncome) {
  return postJSON('/api/pension-growth', {
    starting_balance: startingBalance,
    contributions: contributions,
    growth_rate_pct: growthRatePct,
    years: years,
    plan_type: planType,       // 'sacrificed' or 'non_sacrificed'
    gross_income: grossIncome, // only required when planType is 'non_sacrificed'
  })
}
