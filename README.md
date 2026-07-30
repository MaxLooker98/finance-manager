# Finance Manager (UK)

A UK personal finance toolkit, built iteratively:

- **Phase 1 (done):** gross salary → income tax, National Insurance, take-home pay
- **Phase 2 (next):** pension salary sacrifice — enter a target take-home pay, get the sacrifice % needed
- **Phase 3:** pension growth projections at a chosen interest rate, comparable across different sacrifice levels
- **Phase 4:** turn this into a real website (API backend + graphical frontend)

Rates used: England / Wales / Northern Ireland, 2026/27 tax year.

## Project structure

```
finance-manager/
├── src/finance_manager/   # the actual package
│   ├── tax.py             # income tax
│   ├── ni.py               # National Insurance
│   ├── salary.py           # combines tax + NI into take-home pay
│   └── cli.py               # command-line interface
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

# 3. run the calculator
python -m finance_manager.cli

# 4. run the tests
pytest -v
```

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

### 5. A lightweight branching habit worth building now
Once Phase 2 starts, rather than committing straight to `main`, create a branch per feature:

```bash
git checkout -b pension-salary-sacrifice
# ... make changes, commit as you go ...
git push -u origin pension-salary-sacrifice
```

Then open a **Pull Request** on GitHub to merge it into `main`. This costs almost
nothing for a solo project, but it's exactly the habit that matters the moment
you collaborate with anyone else — and it's also where the CI workflow proves
its worth (it runs on every pull request, catching breakages before they hit `main`).

## Tax figures used (2026/27, England/Wales/NI)

| | |
|---|---|
| Personal Allowance | £12,570 (tapers £1 per £2 over £100k, gone at £125,140) |
| Basic rate | 20% on taxable income up to £37,700 |
| Higher rate | 40% on taxable income £37,700–£125,140 |
| Additional rate | 45% on taxable income above £125,140 |
| Employee NI | 8% between £12,570–£50,270, 2% above |
