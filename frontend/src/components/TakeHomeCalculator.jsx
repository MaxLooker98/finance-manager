import { useState } from 'react'
import { getTakeHome, STUDENT_LOAN_PLANS } from '../api.js'

function formatCurrency(amount) {
  return new Intl.NumberFormat('en-GB', { style: 'currency', currency: 'GBP' }).format(amount)
}

export default function TakeHomeCalculator() {
  const [grossIncome, setGrossIncome] = useState('')
  const [hasStudentLoan, setHasStudentLoan] = useState(false)
  const [studentLoanPlan, setStudentLoanPlan] = useState('plan_2')
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError(null)
    setResult(null)

    const parsed = parseFloat(grossIncome)
    if (Number.isNaN(parsed) || parsed < 0) {
      setError('Please enter a valid, non-negative salary.')
      return
    }

    setLoading(true)
    try {
      const data = await getTakeHome(parsed, hasStudentLoan ? studentLoanPlan : null)
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card">
      <h2>Take-Home Pay Calculator</h2>
      <p className="card-subtitle">Includes standard auto-enrolment pension (5% you, 3% employer).</p>
      <form onSubmit={handleSubmit}>
        <label htmlFor="gross-income">Gross annual salary (£)</label>
        <input
          id="gross-income"
          type="number"
          min="0"
          step="100"
          value={grossIncome}
          onChange={(e) => setGrossIncome(e.target.value)}
          placeholder="e.g. 45000"
        />

        <label className="checkbox-label">
          <input
            type="checkbox"
            checked={hasStudentLoan}
            onChange={(e) => setHasStudentLoan(e.target.checked)}
          />
          I have a student loan
        </label>

        {hasStudentLoan && (
          <>
            <label htmlFor="student-loan-plan">Repayment plan</label>
            <select
              id="student-loan-plan"
              value={studentLoanPlan}
              onChange={(e) => setStudentLoanPlan(e.target.value)}
            >
              {STUDENT_LOAN_PLANS.map((plan) => (
                <option key={plan} value={plan}>
                  {plan.replace('_', ' ').replace(/^\w/, (c) => c.toUpperCase())}
                </option>
              ))}
            </select>
          </>
        )}

        <button type="submit" disabled={loading}>
          {loading ? 'Calculating…' : 'Calculate'}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <>
          <table className="results-table">
            <tbody>
              <tr>
                <td>Gross salary</td>
                <td>{formatCurrency(result.gross_income)}</td>
              </tr>
              <tr>
                <td>Income tax</td>
                <td>-{formatCurrency(result.income_tax)}</td>
              </tr>
              <tr>
                <td>National Insurance</td>
                <td>-{formatCurrency(result.national_insurance)}</td>
              </tr>
              <tr>
                <td>Pension (your 5%, auto-enrolment)</td>
                <td>-{formatCurrency(result.employee_pension_contribution)}</td>
              </tr>
              {result.student_loan_repayment > 0 && (
                <tr>
                  <td>Student loan repayment</td>
                  <td>-{formatCurrency(result.student_loan_repayment)}</td>
                </tr>
              )}
              <tr className="highlight">
                <td>Take-home pay</td>
                <td>{formatCurrency(result.take_home_pay)}</td>
              </tr>
              <tr>
                <td>Effective tax rate</td>
                <td>{(result.effective_tax_rate * 100).toFixed(1)}%</td>
              </tr>
            </tbody>
          </table>

          <p className="summary-line">
            Plus your employer's 3% (free): {formatCurrency(result.employer_pension_contribution)}
            <br />
            Total going into your pension: <strong>{formatCurrency(result.total_pension_contribution)}</strong>
          </p>
        </>
      )}
    </section>
  )
}
