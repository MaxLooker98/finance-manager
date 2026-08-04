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

// Suggested (editable) growth rates, just to give people a sane starting point
const SUGGESTED_RATES = { cash_isa: 4, stocks_isa: 7 }

function formatCurrency(amount) {
  return new Intl.NumberFormat('en-GB', {
    style: 'currency',
    currency: 'GBP',
    maximumFractionDigits: 0,
  }).format(amount)
}

// Merges however many plans are added into one recharts-friendly array.
// X-axis values are real calendar years, starting from this year.
function buildChartData(plans) {
  if (plans.length === 0) return []

  const currentYear = new Date().getFullYear()
  const maxYears = Math.max(...plans.map((plan) => plan.records.length))
  const rows = []

  for (let i = 0; i < maxYears; i++) {
    const row = { year: currentYear + i }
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
  const [planType, setPlanType] = useState('sacrificed') // 'sacrificed' | 'non_sacrificed' | 'isa'
  const [grossIncome, setGrossIncome] = useState('')
  const [contributionAmount, setContributionAmount] = useState('')
  const [targetTakeHome, setTargetTakeHome] = useState('')
  const [isaType, setIsaType] = useState('stocks_isa') // 'cash_isa' | 'stocks_isa', cosmetic only
  const [growthRatePct, setGrowthRatePct] = useState('')
  const [years, setYears] = useState('')

  // Plans that have actually been added and are shown on the chart
  const [plans, setPlans] = useState([])

  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  function handleIsaTypeChange(newType) {
    setIsaType(newType)
    if (!growthRatePct) {
      setGrowthRatePct(String(SUGGESTED_RATES[newType]))
    }
  }

  async function handleAddPlan(event) {
    event.preventDefault()
    setError(null)

    const parsedBalance = parseFloat(startingBalance) || 0
    const parsedRate = parseFloat(growthRatePct)
    const parsedYears = parseInt(years, 10)
    const isIsa = planType === 'isa'

    if (Number.isNaN(parsedRate)) {
      setError('Please enter a growth rate, e.g. 5')
      return
    }
    if (Number.isNaN(parsedYears) || parsedYears < 1) {
      setError('Please enter how many years to project (at least 1)')
      return
    }

    let requestParams = {
      startingBalance: parsedBalance,
      growthRatePct: parsedRate,
      years: parsedYears,
      planType,
    }

    if (isIsa) {
      const parsedGrossIncome = parseFloat(grossIncome)
      const parsedTarget = parseFloat(targetTakeHome)
      if (Number.isNaN(parsedGrossIncome) || parsedGrossIncome < 0) {
        setError('Enter your gross annual salary.')
        return
      }
      if (Number.isNaN(parsedTarget) || parsedTarget < 0) {
        setError('Enter your target take-home pay.')
        return
      }
      requestParams.grossIncome = parsedGrossIncome
      requestParams.targetTakeHome = parsedTarget
    } else {
      const parsedContribution = parseFloat(contributionAmount)
      if (Number.isNaN(parsedContribution) || parsedContribution < 0) {
        setError('Please enter a contribution amount, e.g. 5000')
        return
      }
      requestParams.contributionAmount = parsedContribution

      if (planType === 'non_sacrificed') {
        const parsedGrossIncome = parseFloat(grossIncome)
        if (Number.isNaN(parsedGrossIncome) || parsedGrossIncome < 0) {
          setError('Enter your gross salary so we can work out the statutory baseline.')
          return
        }
        requestParams.grossIncome = parsedGrossIncome
      }
    }

    // Auto-generate a name if the user didn't give one, and make sure it's
    // unique among plans currently on the chart (so chips/lines don't clash)
    const defaultNames = { sacrificed: 'Sacrificed Plan', non_sacrificed: 'Non-Sacrificed Plan', isa: 'ISA Plan' }
    let name = planName.trim() || defaultNames[planType]
    const existingNames = new Set(plans.map((p) => p.name))
    if (existingNames.has(name)) {
      let suffix = 2
      while (existingNames.has(`${name} (${suffix})`)) suffix += 1
      name = `${name} (${suffix})`
    }

    setLoading(true)
    try {
      const contributions = { [name]: requestParams.contributionAmount || 0 }
      const data = await getPensionGrowth({ ...requestParams, contributions })
      const records = data[name]
      const color = LINE_COLORS[plans.length % LINE_COLORS.length]

      setPlans((prev) => [
        ...prev,
        { id: nextPlanId++, name, color, type: isIsa ? 'isa' : 'pension', records },
      ])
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
        Add Sacrificed, Non-Sacrificed, or ISA plans to overlay them on the same chart.
      </p>

      <form onSubmit={handleAddPlan}>
        <label htmlFor="plan-type">Plan type</label>
        <select id="plan-type" value={planType} onChange={(e) => setPlanType(e.target.value)}>
          <option value="sacrificed">Sacrificed pension — contribution below is the full total</option>
          <option value="non_sacrificed">Non-Sacrificed pension — auto-add the statutory 8% baseline</option>
          <option value="isa">ISA — contribution worked out from a target take-home pay</option>
        </select>

        <label htmlFor="plan-name">Plan name (optional)</label>
        <input
          id="plan-name"
          type="text"
          value={planName}
          onChange={(e) => setPlanName(e.target.value)}
          placeholder="e.g. Sacrifice £8k/yr"
        />

        <label htmlFor="starting-balance">Current balance (£, 0 if none)</label>
        <input
          id="starting-balance"
          type="number"
          min="0"
          step="100"
          value={startingBalance}
          onChange={(e) => setStartingBalance(e.target.value)}
          placeholder="e.g. 20000"
        />

        {planType === 'isa' ? (
          <>
            <label htmlFor="isa-type">ISA type</label>
            <select id="isa-type" value={isaType} onChange={(e) => handleIsaTypeChange(e.target.value)}>
              <option value="cash_isa">Cash ISA (lower risk, lower growth)</option>
              <option value="stocks_isa">Stocks & Shares ISA / index fund (higher risk, higher growth)</option>
            </select>

            <label htmlFor="isa-gross-income">Gross annual salary (£)</label>
            <input
              id="isa-gross-income"
              type="number"
              min="0"
              step="100"
              value={grossIncome}
              onChange={(e) => setGrossIncome(e.target.value)}
              placeholder="e.g. 60000"
            />

            <label htmlFor="isa-target-take-home">Target take-home pay (£)</label>
            <input
              id="isa-target-take-home"
              type="number"
              min="0"
              step="100"
              value={targetTakeHome}
              onChange={(e) => setTargetTakeHome(e.target.value)}
              placeholder="e.g. 40000"
            />
          </>
        ) : (
          <>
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
              step="1"
              value={contributionAmount}
              onChange={(e) => setContributionAmount(e.target.value)}
              placeholder="e.g. 5000"
            />
          </>
        )}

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
              {plans.map((plan) => {
                const finalGross = plan.records[plan.records.length - 1]?.end_balance ?? 0

                return (
                  <tr key={plan.id}>
                    <td>{plan.name}</td>
                    <td>Final: {formatCurrency(finalGross)}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>

          <div className="chart-wrapper">
            <ResponsiveContainer width="100%" height={340}>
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
