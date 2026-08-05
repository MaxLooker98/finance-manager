import { useState } from 'react'
import { getTakeHome } from '../api.js'
import { formatCurrency } from '../format.js'
import { useSettings } from '../context/SettingsContext.jsx'

export default function TakeHomeCalculator() {
  const [grossIncome, setGrossIncome] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const { studentLoanPlan, employerRate } = useSettings()
  const employerRatePercentLabel = employerRate ? `${(employerRate * 100).toFixed(1)}%` : '3%'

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
      const data = await getTakeHome(parsed, studentLoanPlan, employerRate)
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
      <p className="card-subtitle">
        Includes standard auto-enrolment pension (5% you, {employerRatePercentLabel} employer).
      </p>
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
            Plus your employer's {employerRatePercentLabel} (free): {formatCurrency(result.employer_pension_contribution)}
            <br />
            Total going into your pension: <strong>{formatCurrency(result.total_pension_contribution)}</strong>
          </p>
        </>
      )}
    </section>
  )
}
