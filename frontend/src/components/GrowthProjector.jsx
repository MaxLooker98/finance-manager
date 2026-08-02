import { useState } from 'react'
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from 'recharts'
import { getPensionGrowth } from '../api.js'

const LINE_COLORS = ['#2f6f4f', '#d97706', '#2563eb', '#dc2626', '#7c3aed']

function formatCurrency(amount) {
  return new Intl.NumberFormat('en-GB', {
    style: 'currency',
    currency: 'GBP',
    maximumFractionDigits: 0,
  }).format(amount)
}

// "3000, 8000" -> { "£3,000/yr": 3000, "£8,000/yr": 8000 }
function parseContributions(raw) {
  const contributions = {}

  for (const part of raw.split(',')) {
    const cleaned = part.trim().replace(/[£,]/g, '')
    if (!cleaned) continue

    const amount = parseFloat(cleaned)
    if (!Number.isNaN(amount) && amount >= 0) {
      const label = `${formatCurrency(amount)}/yr`
      contributions[label] = amount
    }
  }

  return contributions
}

// Turns { label: [ {year, end_balance, ...}, ... ] } into recharts-friendly
// rows: [ { year: 1, "label a": 1234, "label b": 5678 }, ... ]
function buildChartData(scenarios) {
  const labels = Object.keys(scenarios)
  if (labels.length === 0) return []

  const years = scenarios[labels[0]].length
  const rows = []

  for (let i = 0; i < years; i++) {
    const row = { year: scenarios[labels[0]][i].year }
    for (const label of labels) {
      row[label] = scenarios[label][i].end_balance
    }
    rows.push(row)
  }

  return rows
}

export default function GrowthProjector() {
  const [startingBalance, setStartingBalance] = useState('')
  const [contributionsInput, setContributionsInput] = useState('')
  const [growthRatePct, setGrowthRatePct] = useState('')
  const [years, setYears] = useState('')
  const [planType, setPlanType] = useState('sacrificed') // 'sacrificed' | 'non_sacrificed'
  const [grossIncome, setGrossIncome] = useState('')
  const [scenarios, setScenarios] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError(null)
    setScenarios(null)

    const parsedBalance = parseFloat(startingBalance) || 0
    const parsedRate = parseFloat(growthRatePct)
    const parsedYears = parseInt(years, 10)
    const contributions = parseContributions(contributionsInput)

    if (Object.keys(contributions).length === 0) {
      setError('Enter at least one contribution amount, e.g. 3000, 8000')
      return
    }
    if (Number.isNaN(parsedRate)) {
      setError('Please enter a growth rate, e.g. 5')
      return
    }
    if (Number.isNaN(parsedYears) || parsedYears < 1) {
      setError('Please enter how many years to project (at least 1)')
      return
    }

    const parsedGrossIncome = parseFloat(grossIncome)
    if (planType === 'non_sacrificed' && (Number.isNaN(parsedGrossIncome) || parsedGrossIncome < 0)) {
      setError('Enter your gross salary so we can work out the statutory baseline.')
      return
    }

    setLoading(true)
    try {
      const data = await getPensionGrowth(
        parsedBalance,
        contributions,
        parsedRate,
        parsedYears,
        planType,
        planType === 'non_sacrificed' ? parsedGrossIncome : undefined,
      )
      setScenarios(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const chartData = scenarios ? buildChartData(scenarios) : []
  const labels = scenarios ? Object.keys(scenarios) : []

  return (
    <section className="card">
      <h2>Pension Growth Projector</h2>
      <p className="card-subtitle">
        Non-Sacrificed plans get the statutory 8% baseline added automatically; Sacrificed plans use your numbers as entered.
      </p>
      <form onSubmit={handleSubmit}>
        <label htmlFor="starting-balance">Current pension balance (£, 0 if none)</label>
        <input
          id="starting-balance"
          type="number"
          min="0"
          step="100"
          value={startingBalance}
          onChange={(e) => setStartingBalance(e.target.value)}
          placeholder="e.g. 20000"
        />

        <label htmlFor="plan-type">Plan type</label>
        <select
          id="plan-type"
          value={planType}
          onChange={(e) => setPlanType(e.target.value)}
        >
          <option value="sacrificed">Sacrificed — contributions typed below are the full total</option>
          <option value="non_sacrificed">Non-Sacrificed — auto-add the statutory 8% baseline</option>
        </select>

        {planType === 'non_sacrificed' && (
          <>
            <label htmlFor="growth-gross-income">Gross annual salary (for the statutory baseline)</label>
            <input
              id="growth-gross-income"
              type="number"
              min="0"
              step="100"
              value={grossIncome}
              onChange={(e) => setGrossIncome(e.target.value)}
              placeholder="e.g. 45000"
            />
          </>
        )}

        <label htmlFor="contributions">
          {planType === 'non_sacrificed'
            ? 'Extra voluntary contribution(s) on top of the baseline (£, comma-separated, 0 for baseline only)'
            : 'Annual contribution(s) to compare (£, comma-separated)'}
        </label>
        <input
          id="contributions"
          type="text"
          value={contributionsInput}
          onChange={(e) => setContributionsInput(e.target.value)}
          placeholder="e.g. 3000, 6000, 9000"
        />

        <label htmlFor="growth-rate">Assumed annual growth rate (%, fixed each year)</label>
        <input
          id="growth-rate"
          type="number"
          step="0.1"
          value={growthRatePct}
          onChange={(e) => setGrowthRatePct(e.target.value)}
          placeholder="e.g. 5"
        />

        <label htmlFor="years">Project forward how many years?</label>
        <input
          id="years"
          type="number"
          min="1"
          value={years}
          onChange={(e) => setYears(e.target.value)}
          placeholder="e.g. 20"
        />

        <button type="submit" disabled={loading}>
          {loading ? 'Projecting…' : 'Project growth'}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {scenarios && (
        <>
          <table className="results-table">
            <tbody>
              {labels.map((label) => (
                <tr key={label}>
                  <td>{label}</td>
                  <td>{formatCurrency(scenarios[label][scenarios[label].length - 1].end_balance)}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height={320}>
              <LineChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
                <XAxis dataKey="year" label={{ value: 'Year', position: 'insideBottom', offset: -5 }} />
                <YAxis tickFormatter={(value) => formatCurrency(value)} width={90} />
                <Tooltip formatter={(value) => formatCurrency(value)} />
                <Legend />
                {labels.map((label, index) => (
                  <Line
                    key={label}
                    type="monotone"
                    dataKey={label}
                    stroke={LINE_COLORS[index % LINE_COLORS.length]}
                    strokeWidth={2}
                    dot={false}
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </div>
        </>
      )}
    </section>
  )
}
