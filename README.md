# Finance Manager (UK)

A UK personal finance toolkit, built iteratively:

- **Phase 1 (done):** gross salary → income tax, National Insurance, take-home pay
- **Phase 2 (done):** pension salary sacrifice — enter a target take-home pay, get the £ sacrifice needed
- **Phase 3 (done):** pension growth projections at a chosen interest rate, comparable across different contribution levels
- **Phase 4:** turn this into a real website (API backend + graphical frontend)

Rates used: England / Wales / Northern Ireland, 2026/27 tax year.

## Project structure

```
finance-manager/
├── src/finance_manager/   # the actual package
│   ├── tax.py             # income tax
│   ├── ni.py               # National Insurance
│   ├── salary.py           # combines tax + NI into take-home pay
│   ├── pension.py          # pension salary sacrifice solver
│   ├── pension_growth.py   # growth projection engine (pure data, no rendering)
│   ├── charts.py            # matplotlib chart rendering (swappable later)
│   ├── cli.py                 # take-home pay calculator (CLI)
│   ├── pension_cli.py         # pension sacrifice planner (CLI)
│   ├── pension_growth_cli.py  # pension growth projector (CLI)
│   └── main.py                 # menu that ties all tools together — RUN THIS ONE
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

## Using the pension growth projector (Phase 3)

Run `python -m finance_manager.main`, choose option **3**, then enter:
1. Your current pension balance (£0 if you don't have one yet)
2. One or more annual contribution amounts to compare, comma-separated (e.g. `3000, 6000, 9000`)
3. An assumed annual growth rate as a %, e.g. `5` — this stays fixed for every year of the projection
4. How many years to project forward

You'll get a final-balance summary for each scenario, the option to see a full
year-by-year table for any one scenario, and the option to save a comparison
chart as a PNG.

**Design note:** the maths (`pension_growth.py`) is kept completely separate
from how it's displayed (`charts.py`, `pension_growth_cli.py`). The
calculation functions only return plain data — dataclasses that convert
straight to dict/JSON via `projection_to_dicts()`. That's intentional: when
Phase 4 moves to a website, the backend can serve that exact same JSON to a
JS charting library, and none of the calculation logic needs to change.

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
