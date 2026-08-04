# CLAUDE.md

Context for Claude Code when working in this repository. Read this first.

## What this project is

A UK personal finance toolkit: gross salary → tax/NI/take-home, pension
salary sacrifice planning, pension growth projections, and ISA vs pension
comparisons. Built iteratively as a learning project — both the app itself
and the GitHub workflow around it (branches, PRs, CI) are deliberate
teaching tools, not just implementation detail.

Two interfaces share the exact same calculation code:
- A terminal CLI (`python -m finance_manager.main`)
- A website: FastAPI backend + React (Vite) frontend

## Architecture

**Core principle: calculation logic is completely separate from display.**
`src/finance_manager/*.py` modules only return plain dataclasses/dicts —
no printing, no HTTP, no charting. The CLI, the FastAPI backend, and the
React frontend are three different skins over the same engine. When
fixing a bug or changing a number, the fix belongs in `src/finance_manager/`,
never in `cli.py`, `backend/app.py`, or a `.jsx` file.

```
finance-manager/
├── src/finance_manager/    # ALL business logic lives here (src-layout package)
│   ├── tax.py                 # income tax (England/Wales/NI, 2026/27 bands)
│   ├── ni.py                  # National Insurance
│   ├── auto_enrolment.py      # statutory pension minimum (5% employee/3% employer)
│   ├── salary.py              # combines tax+NI(+pension) → take-home pay
│   ├── pension.py             # salary sacrifice solver + before/after comparison
│   ├── student_loan.py        # Plan 1/2/4/5 repayments
│   ├── isa.py                 # ISA contribution (post-tax, no relief)
│   ├── pension_growth.py      # compound growth projections (pure data, no rendering)
│   ├── pension_withdrawal.py  # 25% tax-free lump sum + tax on the rest
│   ├── charts.py              # matplotlib rendering (CLI only — separate from the maths)
│   ├── cli.py / pension_cli.py / pension_growth_cli.py   # terminal screens
│   └── main.py                 # menu tying the CLI screens together
├── backend/
│   └── app.py                  # FastAPI — thin HTTP wrapper, imports finance_manager directly
├── frontend/src/
│   ├── api.js                  # ALL fetch() calls live here, nowhere else
│   └── components/              # TakeHomeCalculator, PensionSacrifice, GrowthProjector
├── tests/                      # one test file per src module, same name (test_tax.py etc.)
└── .github/workflows/tests.yml # CI: runs pytest on every push/PR
```

## Phases built so far (all done)

1. **Take-home calculator** — gross salary → income tax, NI, take-home pay
2. **Pension salary sacrifice** — target take-home pay → required sacrifice %,
   before/after comparison
3. **Pension growth projections** — compound growth at a chosen rate,
   compare multiple contribution scenarios
4. **Website** — FastAPI backend + React frontend, all three tools working
   end-to-end in the browser
5. **Auto-enrolment** — the statutory 5%/3% workplace pension minimum
   (on "qualifying earnings" £6,240–£50,270) is the realistic default
   baseline everywhere; sacrifice REPLACES the employee 5%, employer's 3%
   is untouched by sacrifice
6. **Student loans** — optional Plan 1/2/4/5 repayments (9% above
   threshold), correctly reduced by salary sacrifice since sacrifice lowers
   contractual gross pay (same earnings basis as NI); postgraduate loans
   not yet implemented
7. **ISA vs pension** — the growth projector supports adding multiple named
   "plans" (Sacrificed / Non-Sacrificed / ISA) that overlay on one chart via
   an Add Plan / removable-chip UI. Pension-type plans also show a dashed
   "net if withdrawn" line, using `pension_withdrawal.py` (25% tax-free,
   capped at the £268,275 Lump Sum Allowance, 75% taxed at marginal rate)

## Key domain rules (don't relitigate these without cause)

- **Tax year 2026/27**, England/Wales/NI rates only (no Scotland yet).
- **Auto-enrolment is the default assumption** for any "no sacrifice"
  baseline — not a bare pension-free calculation. `calculate_take_home_pay()`
  (no pension) still exists and is reused internally by the sacrifice
  solver's "after" case; `calculate_take_home_pay_with_pension()` is the
  realistic default shown to users.
- **Sacrifice replaces the statutory 5%, not additive to it.** Employer's
  3% is constant regardless of sacrifice amount.
- **Student loan and NI share the same earnings basis** — both reduced by
  sacrifice, both unaffected by the net-pay 5% pension deduction.
- **ISA contributions have no tax relief** — the calculation is simple
  subtraction (baseline take-home − target), no binary search needed,
  unlike the sacrifice solver.
- All optional feature params (`student_loan_plan`, etc.) default to
  `None`/off and must not change behaviour for existing callers who omit
  them — this project has a strong backward-compatibility habit; check
  existing tests still pass before changing a shared function's defaults.

## Conventions to follow

- **src-layout package** (`src/finance_manager/`), installed editable
  (`pip install -e .`). Import as `from finance_manager.X import Y`.
- **One test file per module, same name.** `tax.py` → `tests/test_tax.py`.
  Every new module needs tests before it's considered done. Tests use
  `pytest` + `pytest.approx()` for float comparisons.
- **Dataclasses, not dicts**, for structured results, with `@property` for
  derived values (e.g. `take_home_pay` computed from stored fields, not
  stored itself).
- **Branch-per-feature workflow**: `git checkout -b <feature-name>` → commit
  as you go → `git push -u origin <feature-name>` → open a PR → confirm the
  Actions check is green → merge → `git checkout main && git pull`. Don't
  commit straight to `main`.
- **Backward compatibility over convenience**: prefer adding an optional
  parameter with a safe default over changing an existing function's
  behaviour outright, especially in `salary.py` and `pension.py`, which
  several other modules build on.
- **Currency formatting**: `£{amount:,.2f}` in Python, `Intl.NumberFormat('en-GB', {style:'currency', currency:'GBP'})` in JS. Keep these consistent.

## Running things

```bash
# Backend
pip install -e . -r requirements.txt -r backend/requirements.txt
uvicorn backend.app:app --reload --port 8000    # http://localhost:8000/docs for interactive API

# Frontend (separate terminal)
cd frontend && npm install && npm run dev        # http://localhost:5173

# CLI
python -m finance_manager.main

# Tests
pytest -v
```

## Known gaps / natural next steps

- Postgraduate Loan support (module already has the threshold/rate, just
  not wired into the CLI/backend/frontend loan-plan selectors)
- Scottish income tax bands
- Deployment (currently `localhost:8000` is hardcoded in `frontend/src/api.js`)
- Mobile-responsive styling hasn't had a real pass yet
