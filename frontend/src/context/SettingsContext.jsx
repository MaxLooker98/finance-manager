// Site-wide settings — student loan and employer pension rate — shared by
// all three calculators. Previously these were duplicated local state in
// TakeHomeCalculator.jsx and PensionSacrifice.jsx (with GrowthProjector.jsx
// missing them entirely, which is why growth projections never accounted
// for student loan). Now there's exactly one source of truth, set once via
// GlobalSettingsBar and read everywhere via useSettings().

import { createContext, useContext, useMemo, useState } from 'react'

const SettingsContext = createContext(null)

export function SettingsProvider({ children }) {
  const [hasStudentLoan, setHasStudentLoan] = useState(false)
  const [studentLoanPlanChoice, setStudentLoanPlanChoice] = useState('plan_2')

  const [hasCustomEmployerRate, setHasCustomEmployerRate] = useState(false)
  const [employerRatePercent, setEmployerRatePercent] = useState('')

  // Normalized values every calculator actually consumes.
  const studentLoanPlan = hasStudentLoan ? studentLoanPlanChoice : null

  const employerRateError = useMemo(() => {
    if (!hasCustomEmployerRate) return null
    if (employerRatePercent === '') return null // not filled in yet, don't nag
    const parsed = parseFloat(employerRatePercent)
    if (Number.isNaN(parsed) || parsed <= 0) {
      return 'Please enter a value greater than 0.'
    }
    return null
  }, [hasCustomEmployerRate, employerRatePercent])

  const employerRate = useMemo(() => {
    if (!hasCustomEmployerRate) return null
    const parsed = parseFloat(employerRatePercent)
    if (Number.isNaN(parsed) || parsed <= 0) return null
    return parsed / 100
  }, [hasCustomEmployerRate, employerRatePercent])

  const value = {
    hasStudentLoan,
    setHasStudentLoan,
    studentLoanPlanChoice,
    setStudentLoanPlanChoice,
    studentLoanPlan, // string | null — ready to pass straight to the API layer

    hasCustomEmployerRate,
    setHasCustomEmployerRate,
    employerRatePercent,
    setEmployerRatePercent,
    employerRateError, // string | null — validation message for the bar to show
    employerRate, // number | null (decimal, e.g. 0.06) — ready for the API layer
  }

  return <SettingsContext.Provider value={value}>{children}</SettingsContext.Provider>
}

export function useSettings() {
  const ctx = useContext(SettingsContext)
  if (!ctx) {
    throw new Error('useSettings must be used within a SettingsProvider')
  }
  return ctx
}
