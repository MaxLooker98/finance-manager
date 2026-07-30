import { useState } from 'react'
import { getTakeHome } from '../api.js'

function formatCurrency(amount) {
  return new Intl.NumberFormat('en-GB', { style: 'currency', currency: 'GBP' }).format(amount)
}

export default function TakeHomeCalculator() {
  const [grossIncome, setGrossIncome] = useState('')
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
      const data = await getTakeHome(parsed)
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
      )}
    </section>
  )
}
