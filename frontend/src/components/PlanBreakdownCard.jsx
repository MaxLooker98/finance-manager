// One card per Growth Projector plan: who paid what, how tax-efficient it
// was, and what the final pot could mean in retirement. breakdown/
// retirement/suggestions come straight off the /api/pension-growth
// response for this plan (see api.js's getPensionGrowth doc comment).
import { formatCurrency, formatCurrencyWhole } from '../format.js'

function leverageLine(plan) {
  const { breakdown, name, type } = plan
  if (!breakdown || breakdown.leverage_ratio === null) {
    return (
      <p className="leverage-line leverage-line-muted">
        — this plan is the baseline, so there's no take-home reduction to compare against.
      </p>
    )
  }

  const ratio = breakdown.leverage_ratio.toFixed(2)
  const destination = type === 'isa' ? 'invested in your ISA' : 'invested in your pension'

  return (
    <p className="leverage-line">
      For <strong>{name}</strong>, every £1 lost from take-home becomes <strong>£{ratio}</strong> {destination}.
    </p>
  )
}

function retirementBlock(plan) {
  const { retirement } = plan
  if (!retirement) return null

  if (retirement.is_tax_free) {
    return (
      <div className="retirement-line">
        <span className="tax-free-badge">Tax-free</span>
        <p>
          If drawn down evenly over {retirement.withdrawal_years} years:{' '}
          <strong>{formatCurrencyWhole(retirement.annual_income)}/year</strong>
        </p>
      </div>
    )
  }

  return (
    <div className="retirement-line">
      <p>
        If drawn down evenly over {retirement.withdrawal_years} years:{' '}
        <strong>{formatCurrencyWhole(retirement.annual_income)}/year</strong>
      </p>
      <p className="retirement-detail">
        Tax-free lump sum {formatCurrencyWhole(retirement.tax_free_lump_sum)}, then{' '}
        {formatCurrencyWhole(retirement.total_tax)} tax on the rest (
        {(retirement.effective_withdrawal_tax_rate * 100).toFixed(1)}% effective rate).
      </p>
    </div>
  )
}

export default function PlanBreakdownCard({ plan }) {
  const finalBalance = plan.records[plan.records.length - 1]?.end_balance ?? 0

  if (!plan.breakdown) {
    // Legacy path: a "sacrificed" plan added without a target take-home
    // has no salary context to compute a breakdown from.
    return (
      <div className="plan-breakdown-card" style={{ '--plan-color': plan.color }}>
        <h3>
          <span className="plan-chip-dot" style={{ backgroundColor: plan.color }} />
          {plan.name}
        </h3>
        <p>Final balance: {formatCurrencyWhole(finalBalance)}</p>
      </div>
    )
  }

  const { breakdown } = plan

  return (
    <div className="plan-breakdown-card" style={{ '--plan-color': plan.color }}>
      <h3>
        <span className="plan-chip-dot" style={{ backgroundColor: plan.color }} />
        {plan.name}
      </h3>

      <table className="results-table breakdown-table">
        <tbody>
          <tr>
            <td>{plan.planType === 'sacrificed' ? 'Salary sacrificed' : 'Your contribution'}</td>
            <td>{formatCurrency(breakdown.self_contribution)}</td>
          </tr>
          <tr>
            <td>Employer contribution</td>
            <td>{formatCurrency(breakdown.employer_contribution)}</td>
          </tr>
          <tr>
            <td>Tax you pay</td>
            <td>{formatCurrency(breakdown.tax_paid)}</td>
          </tr>
          <tr>
            <td>Tax + NI saved /year</td>
            <td>{formatCurrency(breakdown.tax_avoided)}</td>
          </tr>
          {breakdown.student_loan_saved > 0 && (
            <tr>
              <td>Student loan saved /year</td>
              <td>{formatCurrency(breakdown.student_loan_saved)}</td>
            </tr>
          )}
          <tr className="highlight">
            <td>Take-home pay</td>
            <td>{formatCurrency(breakdown.take_home_pay)}</td>
          </tr>
        </tbody>
      </table>

      {leverageLine(plan)}
      {retirementBlock(plan)}

      {plan.suggestions && plan.suggestions.length > 0 && (
        <ul className="suggestions-list">
          {plan.suggestions.map((tip, i) => (
            <li key={i}>{tip}</li>
          ))}
        </ul>
      )}

      <p className="final-balance-note">Final balance: {formatCurrencyWhole(finalBalance)}</p>
    </div>
  )
}
