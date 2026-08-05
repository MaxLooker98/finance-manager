// Site-wide settings bar: student loan and employer pension rate, applied
// to the Take-Home Calculator, Pension Sacrifice Planner, and Growth
// Projector alike. This replaces what used to be separate, duplicated
// checkboxes on individual cards.
import { STUDENT_LOAN_PLANS, STUDENT_LOAN_PLAN_LABELS } from '../api.js'
import { useSettings } from '../context/SettingsContext.jsx'

export default function GlobalSettingsBar() {
  const {
    hasStudentLoan,
    setHasStudentLoan,
    studentLoanPlanChoice,
    setStudentLoanPlanChoice,
    hasCustomEmployerRate,
    setHasCustomEmployerRate,
    employerRatePercent,
    setEmployerRatePercent,
    employerRateError,
  } = useSettings()

  return (
    <section className="card settings-bar">
      <h2>Your situation</h2>
      <p className="card-subtitle">Applied automatically to every calculator below.</p>

      <div className="settings-bar-fields">
        <div className="settings-bar-field">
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
              <label htmlFor="global-student-loan-plan">Repayment plan</label>
              <select
                id="global-student-loan-plan"
                value={studentLoanPlanChoice}
                onChange={(e) => setStudentLoanPlanChoice(e.target.value)}
              >
                {STUDENT_LOAN_PLANS.map((plan) => (
                  <option key={plan} value={plan}>
                    {STUDENT_LOAN_PLAN_LABELS[plan]}
                  </option>
                ))}
              </select>
            </>
          )}
        </div>

        <div className="settings-bar-field">
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={hasCustomEmployerRate}
              onChange={(e) => setHasCustomEmployerRate(e.target.checked)}
            />
            My employer contributes more than 3%
          </label>

          {hasCustomEmployerRate && (
            <>
              <label htmlFor="global-employer-rate-percent">
                Employer contribution (% of your full salary)
              </label>
              <input
                id="global-employer-rate-percent"
                type="number"
                min="0"
                step="0.5"
                value={employerRatePercent}
                onChange={(e) => setEmployerRatePercent(e.target.value)}
                placeholder="e.g. 6"
              />
              {employerRateError && <p className="error">{employerRateError}</p>}
            </>
          )}
        </div>
      </div>
    </section>
  )
}
