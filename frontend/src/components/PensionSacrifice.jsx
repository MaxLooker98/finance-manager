import { useState } from 'react'
import { getPensionSacrifice } from '../api.js'
import { formatCurrency } from '../format.js'
import { useSettings } from '../context/SettingsContext.jsx'

export default function PensionSacrifice() {
  const [grossIncome, setGrossIncome] = useState('')
  const [targetTakeHome, setTargetTakeHome] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const { studentLoanPlan, employerRate, employerRateError } = useSettings()

  async function handleSubmit(event) {
    event.preventDefault()
    setError(null)
    setResult(null)

    const parsedGross = parseFloat(grossIncome)
    const parsedTarget = parseFloat(targetTakeHome)

    if (Number.isNaN(parsedGross) || parsedGross < 0) {
      setError('Please enter a valid, non-negative gross salary.')
      return
    }
    if (Number.isNaN(parsedTarget) || parsedTarget < 0) {
      setError('Please enter a valid, non-negative target take-home pay.')
      return
    }
    if (employerRateError) {
      setError(`Employer contribution setting: ${employerRateError}`)
      return
    }

    setLoading(true)
    try {
      const data = await getPensionSacrifice(parsedGross, parsedTarget, studentLoanPlan, employerRate)
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card">
      <h2>Pension Salary Sacrifice Planner</h2>
      <form onSubmit={handleSubmit}>
        <label htmlFor="sacrifice-gross-income">Current gross annual salary (£)</label>
        <input
          id="sacrifice-gross-income"
          type="number"
          min="0"
          step="100"
          value={grossIncome}
          onChange={(e) => setGrossIncome(e.target.value)}
          placeholder="e.g. 60000"
        />

        <label htmlFor="target-take-home">Desired take-home pay (£)</label>
        <input
          id="target-take-home"
          type="number"
          min="0"
          step="100"
          value={targetTakeHome}
          onChange={(e) => setTargetTakeHome(e.target.value)}
          placeholder="e.g. 40000"
        />

        <button type="submit" disabled={loading}>
          {loading ? 'Calculating…' : 'Calculate sacrifice'}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <>
          <p className="summary-line">
            Required pension sacrifice:{' '}
            <strong>{formatCurrency(result.sacrifice_amount)} / year</strong>
            <br />
            New reduced gross salary: {formatCurrency(result.reduced_gross_income)}
          </p>

          <table className="results-table comparison-table">
            <thead>
              <tr>
                <th></th>
                <th>Normal</th>
                <th>Sacrificed</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Income tax</td>
                <td>{formatCurrency(result.before_income_tax)}</td>
                <td>{formatCurrency(result.after_income_tax)}</td>
              </tr>
              <tr>
                <td>National Insurance</td>
                <td>{formatCurrency(result.before_national_insurance)}</td>
                <td>{formatCurrency(result.after_national_insurance)}</td>
              </tr>
              {result.before_student_loan_repayment > 0 && (
                <tr>
                  <td>Student loan</td>
                  <td>{formatCurrency(result.before_student_loan_repayment)}</td>
                  <td>{formatCurrency(result.after_student_loan_repayment)}</td>
                </tr>
              )}
              <tr className="highlight">
                <td>Take-home pay</td>
                <td>{formatCurrency(result.before_take_home)}</td>
                <td>{formatCurrency(result.after_take_home)}</td>
              </tr>
            </tbody>
          </table>

          <table className="results-table">
            <tbody>
              <tr>
                <td>Tax saved by sacrificing</td>
                <td>{formatCurrency(result.tax_saved)}</td>
              </tr>
              <tr>
                <td>NI saved by sacrificing</td>
                <td>{formatCurrency(result.ni_saved)}</td>
              </tr>
              {result.student_loan_saved > 0 && (
                <tr>
                  <td>Student loan saved by sacrificing</td>
                  <td>{formatCurrency(result.student_loan_saved)}</td>
                </tr>
              )}
            </tbody>
          </table>

          <table className="results-table comparison-table">
            <thead>
              <tr>
                <th>Pension contribution</th>
                <th>Normal</th>
                <th>Sacrificed</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Your contribution</td>
                <td>{formatCurrency(result.before_employee_pension_contribution)}</td>
                <td>{formatCurrency(result.sacrifice_amount)}</td>
              </tr>
              <tr>
                <td>Employer contribution</td>
                <td>{formatCurrency(result.employer_pension_contribution)}</td>
                <td>{formatCurrency(result.employer_pension_contribution)}</td>
              </tr>
              <tr>
                <td>Employer NI saved</td>
                <td>{formatCurrency(0)}</td>
                <td>{formatCurrency(result.employer_ni_saved)}</td>
              </tr>
              <tr>
                <td>Employer could contribute (matching NI saved)</td>
                <td>{formatCurrency(result.employer_pension_contribution)}</td>
                <td>{formatCurrency(result.employer_contribution_if_ni_matched)}</td>
              </tr>
              <tr className="highlight">
                <td>Total into pension</td>
                <td>{formatCurrency(result.before_total_pension_contribution)}</td>
                <td>{formatCurrency(result.after_total_pension_contribution)}</td>
              </tr>
            </tbody>
          </table>
        </>
      )}
    </section>
  )
}
