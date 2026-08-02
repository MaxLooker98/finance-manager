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

const LINE_COLORS = ['#2f6f4f', '#d97706', '#2563eb', '#dc2626', '#7c3aed', '#0891b2', '#be185d']

function formatCurrency(amount) {
  return new Intl.NumberFormat('en-GB', {
    style: 'currency',
    currency: 'GBP',
    maximumFractionDigits: 0,
  }).format(amount)
}

// Merge however many plans are currently added into one recharts-friendly
// array: [ { year: 1, "Plan A": 1234, "Plan B": 5678 }, ... ]. Plans with
// different year lengths are handled fine — recharts just stops that line
// early wherever a plan has no more data.
function buildChartData(plans) {
  if (plans.length === 0) return []

  const maxYears = Math.max(...plans.map((plan) => plan.records.length))
  const rows = []

  for (let i = 0; i < maxYears; i++) {
    const row = { year: i + 1 }
    for (const plan of plans) {
      if (plan.records[i]) {
        row[plan.name] = plan.records[i].end_balance
      }
    }
    rows.push(row)
  }

  return rows
}

let nextPlanId = 1

export default function GrowthProjector() {
  // Form fields for the plan currently being configured (not yet added)
  const [planName, setPlanName] = useState('')
  const [startingBalance, setStartingBalance] = useState('')
  const [planType, setPlanType] = useState('sacrificed') // 'sacrificed' | 'non_sacrificed'
  const [grossIncome, setGrossIncome] = useState('')
  const [contributionAmount, setContributionAmount] = useState('')
  const [growthRatePct, setGrowthRatePct] = useState('')
  const [years, setYears] = useState('')

  // Plans that have actually been added and are shown on the chart
  const [plans, setPlans] = useState([])

  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  async function handleAddPlan(event) {
    event.preventDefault()
    setError(null)

    const parsedBalance = parseFloat(startingBalance) || 0
    const parsedContribution = parseFloat(contributionAmount)
    const parsedRate = parseFloat(growthRatePct)
    const parsedYears = parseInt(years, 10)
    const parsedGrossIncome = parseFloat(grossIncome)

    if (Number.isNaN(parsedContribution) || parsedContribution < 0) {
      setError('Please enter a contribution amount, e.g. 5000')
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
    if (planType === 'non_sacrificed' && (Number.isNaN(parsedGrossIncome) || parsedGrossIncome < 0)) {
      setError('Enter your gross salary so we can work out the statutory baseline.')
      return
    }

    // Auto-generate a name if the user didn't give one, and make sure it's
    // unique among plans currently on the chart (so chips/lines don't clash)
    let name = planName.trim() || `${planType === 'non_sacrificed' ? 'Non-Sacrificed' : 'Sacrificed'} Plan`
    const existingNames = new Set(plans.map((p) => p.name))
    if (existingNames.has(name)) {
      let suffix = 2
      while (existingNames.has(`${name} (${suffix})`)) suffix += 1
      name = `${name} (${suffix})`
    }

    setLoading(true)
    try {
      const data = await getPensionGrowth(
        parsedBalance,
        { [name]: parsedContribution },
        parsedRate,
        parsedYears,
        planType,
        planType === 'non_sacrificed' ? parsedGrossIncome : undefined,
      )
      const records = data[name]
      const color = LINE_COLORS[plans.length % LINE_COLORS.length]

      setPlans((prev) => [...prev, { id: nextPlanId++, name, color, records }])
      setPlanName('') // clear the name field so the next plan needs a fresh one
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function handleRemovePlan(id) {
    setPlans((prev) => prev.filter((plan) => plan.id !== id))
  }

  const chartData = buildChartData(plans)

  return (
    <section className="card">
      <h2>Pension Growth Projector</h2>
      <p className="card-subtitle">
        Add one or more plans to overlay them on the same chart — great for comparing Sacrificed vs Non-Sacrificed, or different contribution levels.
      </p>

      <form onSubmit={handleAddPlan}>
        <label htmlFor="plan-name">Plan name (optional)</label>
        <input
          id="plan-name"
          type="text"
          value={planName}
          onChange={(e) => setPlanName(e.target.value)}
          placeholder="e.g. Sacrifice £8k/yr"
        />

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
        <select id="plan-type" value={planType} onChange={(e) => setPlanType(e.target.value)}>
          <option value="sacrificed">Sacrificed — contribution below is the full total</option>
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

        <label htmlFor="contribution-amount">
          {planType === 'non_sacrificed'
            ? 'Extra voluntary contribution on top of the baseline (£, 0 for baseline only)'
            : 'Annual contribution (£)'}
        </label>
        <input
          id="contribution-amount"
          type="number"
          min="0"
          step="100"
          value={contributionAmount}
          onChange={(e) => setContributionAmount(e.target.value)}
          placeholder="e.g. 5000"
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
          {loading ? 'Adding…' : '+ Add Plan'}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {plans.length > 0 && (
        <>
          <div className="plan-chips">
            {plans.map((plan) => (
              <span key={plan.id} className="plan-chip" style={{ borderColor: plan.color }}>
                <span className="plan-chip-dot" style={{ backgroundColor: plan.color }} />
                {plan.name}
                <button
                  type="button"
                  className="plan-chip-remove"
                  onClick={() => handleRemovePlan(plan.id)}
                  aria-label={`Remove ${plan.name}`}
                >
                  ×
                </button>
              </span>
            ))}
          </div>

          <table className="results-table">
            <tbody>
              {plans.map((plan) => (
                <tr key={plan.id}>
                  <td>{plan.name}</td>
                  <td>
                    {formatCurrency(plan.records[0]?.contribution ?? 0)}/yr &middot; final:{' '}
                    {formatCurrency(plan.records[plan.records.length - 1]?.end_balance ?? 0)}
                  </td>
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
                {plans.map((plan) => (
                  <Line
                    key={plan.id}
                    type="monotone"
                    dataKey={plan.name}
                    stroke={plan.color}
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
