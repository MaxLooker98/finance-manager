# Finance Manager (UK)

A UK personal finance toolkit, built iteratively:

- **Phase 1 (done):** gross salary → income tax, National Insurance, take-home pay
- **Phase 2 (done):** pension salary sacrifice — enter a target take-home pay, get the £ sacrifice needed
- **Phase 3 (done):** pension growth projections at a chosen interest rate, comparable across different contribution levels
- **Phase 4 (done):** a real website — FastAPI backend + React frontend, all three tools working end-to-end in the browser
- **Auto-enrolment (done):** the statutory workplace pension minimum (5% you, 3% employer, on qualifying earnings £6,240–£50,270) is built into both the standard calculator and the sacrifice planner — see below
- **Student loans (done):** optional Plan 1/2/4/5 repayments (9% above your plan's threshold), correctly reduced by salary sacrifice since it lowers your contractual pay — see below
- **ISA vs pension (done):** compare growth of an ISA contribution against pension sacrifice for the same target take-home pay, including the pension withdrawal tax an ISA never has to pay — see below
- **Employer NI savings (done):** the sacrifice planner supports a custom employer contribution rate above the statutory 3%, and shows what your employer saves in NI from your sacrifice and what they could pass back — see below

Rates used: England / Wales / Northern Ireland, 2026/27 tax year.

## Project structure

```
finance-manager/
├── src/finance_manager/   # the actual package
│   ├── tax.py             # income tax
│   ├── ni.py               # National Insurance
│   ├── employer_ni.py      # employer secondary NI (sacrifice planner only)
│   ├── salary.py           # combines tax + NI into take-home pay
│   ├── pension.py          # pension salary sacrifice solver
│   ├── pension_growth.py   # growth projection engine (pure data, no rendering)
│   ├── charts.py            # matplotlib chart rendering (swappable later)
│   ├── cli.py                 # take-home pay calculator (CLI)
│   ├── pension_cli.py         # pension sacrifice planner (CLI)
│   ├── pension_growth_cli.py  # pension growth projector (CLI)
│   └── main.py                 # menu that ties all tools together — RUN THIS ONE
├── backend/                # FastAPI web API (Phase 4) — wraps finance_manager, no new logic
│   ├── app.py
│   └── requirements.txt
├── frontend/                # React web UI (Phase 4)
│   ├── package.json
│   └── src/
├── tests/                  # pytest tests, one file per module
├── .github/workflows/      # CI: runs tests automatically on every push
├── pyproject.toml          # package metadata / config
└── requirements.txt        # dev dependencies (pytest)
```

This is a **src-layout** package — a standard, professional way to structure
Python projects so the package can later be installed, imported, and reused
(e.g. by a future web backend) without any restructuring.

## Running it locally

```bash
# 1. create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate      # on Windows: .venv\Scripts\activate

# 2. install the package in "editable" mode, plus dev dependencies
pip install -e .
pip install -r requirements.txt

# 3. run the app (shows a menu: take-home calculator, pension planner)
python -m finance_manager.main

# 4. run the tests
pytest -v
```

## Using the pension sacrifice planner (Phase 2)

Run `python -m finance_manager.main`, choose option **2**, then enter:
1. Your current gross annual salary
2. The take-home pay you'd like to have instead (must be lower than what you take home now)

It works backwards to tell you the £ pension sacrifice needed, and prints a
before/after table of tax, NI, and take-home pay so you can see exactly what
you're trading off.

## Auto-enrolment: the statutory workplace pension minimum

By UK law, employees earning above £10,000/year are automatically enrolled
into a workplace pension. The minimum contribution is **8% of "qualifying
earnings"** — not your whole salary, only the slice between £6,240 and
£50,270 — split **5% from you, 3% from your employer**. This is implemented
in `auto_enrolment.py` and built into two places:

- **Take-home pay calculator:** now shows this as the realistic default.
  Your 5% comes out of your pay *before* tax is calculated (reducing your
  tax bill) but doesn't affect National Insurance. Your employer's 3% is
  separate — it doesn't reduce your pay at all.
- **Pension sacrifice planner:** the "Before" column is this same statutory
  baseline. Choosing to sacrifice **replaces** your 5% (sacrifice becomes
  the whole of your side of the contribution, saving NI as well as tax),
  while your employer's 3% carries over unchanged either way.

One thing worth understanding, not just accepting: for the *same* hit to
your take-home pay, salary sacrifice moves more money into your pension
than the standard 5% would, because sacrifice gets relief on both tax and
NI (~28% combined) versus tax only (~20%) for the standard contribution.

## Employer NI savings (pension sacrifice planner)

If your employer actually contributes more than the statutory 3%, tick
"My employer contributes more than 3%" on the sacrifice planner and enter
their real rate — as a % of your **full salary**, since that's how real
"employer matches X%" offers are usually quoted (not the £6,240–£50,270
qualifying-earnings band the statutory minimum uses).

Separately, the planner now shows what your **employer** saves by you
sacrificing. Employer secondary Class 1 NI is 15% on earnings above a
£5,000/year threshold — with no reduced band at higher earnings, unlike
your own NI. Because sacrifice lowers your contractual gross pay, your
employer's NI bill drops too, on exactly the sacrificed amount. This is
implemented in `employer_ni.py` and is completely independent of whatever
rate your employer contributes at — a company contributing exactly 3%
saves just as much employer NI from your sacrifice as one contributing
10% would.

Some employers pass some or all of that saving back into your pension (an
"NI rebate" scheme) — the planner shows what that would look like as an
extra employer contribution, so you have a concrete number to ask about.
This only applies to the sacrifice planner: outside of sacrifice, nothing
reduces your gross pay, so there's no employer NI saving to show on the
plain take-home calculator.

## Student loans

Optional in both the take-home calculator and the sacrifice planner — tick
"I have a student loan" and pick your plan. Implemented in
`student_loan.py`, with 2026/27 thresholds verified against the official
GOV.UK guide:

| Plan | Threshold | Rate |
|---|---|---|
| Plan 1 | £26,900 | 9% |
| Plan 2 | £29,385 | 9% |
| Plan 4 (Scotland) | £33,795 | 9% |
| Plan 5 | £25,000 | 9% |

**Earnings basis:** student loan repayments use the exact same earnings
figure as National Insurance — not income tax. That means:
- The auto-enrolment 5% net-pay pension contribution does **not** reduce
  what your repayment is calculated on (same as NI).
- Salary sacrifice **does** reduce it, since sacrifice lowers your
  contractual gross pay before payroll ever sees it (also same as NI). The
  sacrifice planner's "Before"/"After" comparison reflects this directly —
  sacrificing more genuinely lowers your student loan repayment too, not
  just your tax and NI.

Postgraduate Loans (6% above £21,000) aren't implemented yet — only
undergraduate Plans 1, 2, 4 and 5, one at a time.

## ISA vs pension: comparing like for like

An ISA contribution is fundamentally different from a pension sacrifice:
it comes out of your ALREADY-TAXED take-home pay, with no relief going in
— but in exchange, growth and withdrawals are completely tax-free,
forever, and accessible any time. A pension sacrifice gets tax + NI
relief going in (so more money ends up invested for the same hit to your
take-home pay), but it's locked away and the 75% non-tax-free portion is
taxed as income when you eventually withdraw it.

To compare them fairly, both routes start from the same question: "I
want my take-home pay to be £X." The ISA contribution is just the gap
between your normal take-home and that target (`isa.py` — no tax
relief means no complex maths, just subtraction). The pension route
reuses the existing sacrifice solver. For the same £ given up in
take-home pay, you'll generally see the pension route accumulate
noticeably more — but the growth projector's dashed "net if withdrawn"
line (see below) shows what's actually left after the withdrawal tax
bites, which narrows that gap.

**Pension withdrawal tax** (`pension_withdrawal.py`): 25% of a pension
pot can be withdrawn completely tax-free (capped at the Lump Sum
Allowance, £268,275 for 2026/27); the remaining 75% is taxed as income
at your normal marginal rate. Spreading withdrawals over more years
keeps each year's taxable amount lower, often meaning less total tax —
the growth projector lets you set how many years to assume. This models
withdrawing as your only income in the withdrawal year(s), which is a
simplification (no state pension, no other income) — illustrative, not
retirement advice.

## Using the pension growth projector (Phase 3)

Run `python -m finance_manager.main`, choose option **3**, then enter:
1. Your current pension balance (£0 if you don't have one yet)
2. Whether these contributions are for a **Non-Sacrificed** plan (the
   statutory 8% baseline is added automatically — you'll be asked for your
   salary to work it out) or a **Sacrificed** plan (your numbers are used
   exactly as typed, since sacrifice already includes everything)
   ISA (a target take-home pay, from which the ISA contribution is worked out)
3. One or more annual contribution amounts (or target take-homes, for ISA) to
   compare, comma-separated (e.g. `3000, 6000, 9000`)
4. An assumed annual growth rate as a %, e.g. `5` — this stays fixed for every year of the projection
5. How many years to project forward

You'll get a final-balance summary for each scenario, the option to see a full
year-by-year table for any one scenario, and the option to save a comparison
chart as a PNG. For Non-Sacrificed and Sacrificed (pension) scenarios, you can
also see what you'd actually net after withdrawal tax, spread over however
many years you choose. Note the CLI runs one plan type per session — to
directly overlay a pension plan against an ISA plan on the same chart, use
the website.

**On the website**, the growth projector works a bit differently: instead of
entering several contribution amounts to compare at once, you configure and
**Add Plan** one at a time — each with its own name, starting balance, plan
type (Sacrificed, Non-Sacrificed, or ISA), and contribution. Every added plan
appears as a removable chip and a line on the same chart, so you can freely
overlay, say, a Sacrificed pension against an ISA targeting the same
take-home pay, and remove any one of them without resetting the others.
Pension-type plans (Sacrificed/Non-Sacrificed) also get a second, dashed line
showing "net if withdrawn" — the same pot value after the 25% tax-free lump
sum and tax on the rest — so the withdrawal tax hit is visible directly on
the chart, not just in the summary table underneath it.

**Design note:** the maths (`pension_growth.py`) is kept completely separate
from how it's displayed (`charts.py`, `pension_growth_cli.py`). The
calculation functions only return plain data — dataclasses that convert
straight to dict/JSON via `projection_to_dicts()`. That's intentional: when
Phase 4 moves to a website, the backend can serve that exact same JSON to a
JS charting library, and none of the calculation logic needs to change.

## Running the website (Phase 4)

The website has two halves that run as **two separate processes, in two
separate terminal windows, at the same time**: the Python backend (the
"engine") and the React frontend (what you see in the browser). Neither one
does anything useful without the other running too.

### One-time setup

**Backend** (from the repo root, with your existing `.venv` activated):
```bash
pip install -r backend/requirements.txt
```

**Frontend** (Node.js needs to be installed on your machine first — check
with `node --version`; if that fails, install Node from
[nodejs.org](https://nodejs.org)):
```bash
cd frontend
npm install
cd ..
```
`npm install` reads `frontend/package.json` and downloads React, Vite, etc.
into a `frontend/node_modules` folder — this can take a minute or two, and
you'll see a lot of output. That's normal.

### Every time you want to run it

**Terminal window 1 — start the backend:**
```bash
uvicorn backend.app:app --reload --port 8000
```
You should see a line like `Uvicorn running on http://127.0.0.1:8000`. Leave
this running. You can check it's working by opening
**http://localhost:8000/docs** in your browser — FastAPI auto-generates an
interactive page listing every endpoint, where you can try them out directly
without the frontend at all.

**Terminal window 2 — start the frontend:**
```bash
cd frontend
npm run dev
```
You should see a line like `Local: http://localhost:5173/`. Open that URL in
your browser — that's the actual website. Type a salary into the calculator
and click Calculate: the number that comes back has travelled from your
browser → the React app → the FastAPI backend → your `finance_manager`
Python code → and all the way back.

**If the calculator shows an error instead of a result:** almost always it
means the backend (terminal window 1) isn't running, isn't on port 8000, or
you haven't run `pip install -r backend/requirements.txt` yet. Check that
terminal for errors first.

### What's built so far, and what's next

All three tools are now wired up in the browser: the take-home pay calculator,
the pension sacrifice planner, and the growth projector (with a Recharts
comparison chart). Each was added the same way — a new component in
`frontend/src/components/`, calling an endpoint that already existed and was
already tested on the backend. That pattern is the template for any future
feature: new calculation module + tests → new endpoint → new component → new
branch → PR → merge.

## Getting this onto GitHub (beginner walkthrough)

You only need to do steps 1–3 once ever. From then on it's just step 4 (commit) and step 5 (push).

### 1. Install Git and tell it who you are
Download Git from [git-scm.com](https://git-scm.com/downloads) if you don't have it, then in a terminal:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

### 2. Create the repository
- On GitHub.com, click **New repository**.
- Name it `finance-manager`, leave it empty (no README/license — you already have those), and click **Create repository**.
- GitHub will show you a remote URL like `https://github.com/yourname/finance-manager.git` — keep that page open.

### 3. Turn this local folder into a Git repo and push it
From inside the `finance-manager` folder:

```bash
git init
git add .
git commit -m "Phase 1: income tax, NI, and take-home pay calculator"
git branch -M main
git remote add origin https://github.com/yourname/finance-manager.git
git push -u origin main
```

Refresh the GitHub page — your code (and the CI workflow) is now live. Check the
**Actions** tab; you should see the test workflow run automatically and pass ✅.

### 4. Your everyday workflow from now on
Every time you make changes:

```bash
git status              # see what changed
git add .                # stage the changes
git commit -m "Add pension sacrifice calculator"   # describe what you did
git push                 # send it to GitHub
```

Small, frequent, clearly-described commits are much more useful than one giant
commit at the end — they're what let you (or anyone else) understand the
project's history later.

### 5. Working on a feature branch (exact steps, in order)

This is the workflow used for Phase 2 onwards. Every step below is typed into
**the same terminal/VS Code terminal you've already been using**, from
**inside the `finance-manager` folder** (same place as always — `cd` into it
first if you've opened a fresh terminal).

**Step 1 — make sure you're starting from an up-to-date `main`:**
```bash
git checkout main
git pull
```

**Step 2 — create your feature branch and switch to it:**
```bash
git checkout -b pension-salary-sacrifice
```
Your terminal prompt (or VS Code's branch indicator in the bottom-left corner)
will now say `pension-salary-sacrifice` instead of `main`. That's confirmation
you've switched — everything you commit from here goes onto this branch, not `main`.

**Step 3 — make your code changes as normal**, saving files in VS Code exactly
as you've been doing. Nothing about *editing* changes — only where the commits go.

**Step 4 — commit as you go, same as before:**
```bash
git add .
git commit -m "Add pension salary sacrifice solver"
```
You can do this more than once as you build the feature — e.g. one commit for
the calculation logic, another for the CLI, another for tests.

**Step 5 — push the branch to GitHub** (note: NOT just `git push`, since this
branch doesn't exist on GitHub yet — the `-u origin <branch-name>` tells Git
to create it there and link them):
```bash
git push -u origin pension-salary-sacrifice
```

**Step 6 — open a Pull Request on GitHub:**
- Go to your repo on GitHub.com
- You'll see a yellow banner: *"pension-salary-sacrifice had recent pushes"* with a **Compare & pull request** button — click it
- Add a short description of what you built, then click **Create pull request**
- Wait for the **Actions** check to run (you'll see a small yellow dot → green ✅ or red ❌ on the PR page) — this confirms your tests still pass
- If it's green, click **Merge pull request**, then **Confirm merge**

**Step 7 — clean up locally, back on `main`:**
```bash
git checkout main
git pull
```
This switches you back to `main` and pulls down the change you just merged, so
your local `main` matches GitHub. You can now delete the old branch if you want
(optional, GitHub will offer a button for this too):
```bash
git branch -d pension-salary-sacrifice
```

**Every future feature repeats steps 1–7** with a new branch name (e.g.
`pension-growth-projections` for Phase 3). This costs almost nothing for a
solo project, but it's exactly the habit that matters the moment you
collaborate with anyone else — and it's also where the CI workflow proves its
worth, catching breakages before they ever reach `main`.

## Tax figures used (2026/27, England/Wales/NI)

| | |
|---|---|
| Personal Allowance | £12,570 (tapers £1 per £2 over £100k, gone at £125,140) |
| Basic rate | 20% on taxable income up to £37,700 |
| Higher rate | 40% on taxable income £37,700–£125,140 |
| Additional rate | 45% on taxable income above £125,140 |
| Employee NI | 8% between £12,570–£50,270, 2% above |
