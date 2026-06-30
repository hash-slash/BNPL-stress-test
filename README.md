# BNPL Profitability Stress-Test

An interactive fintech risk model that tests when a Buy Now Pay Later business model
breaks under default, regulation, CAC, AOV, funding-cost, and merchant-churn stress.

The project combines BNPL unit economics, credit-risk assumptions, Monte Carlo
simulation, breakeven sensitivity analysis, and a Streamlit dashboard for
consulting-style investment analysis.

## Overview

BNPL providers earn a small spread from merchant fees and consumer charges, but that
spread can disappear quickly when defaults rise, funding costs increase, CAC inflates,
or merchants push down take rates. This model asks a practical investment question:

```text
Across realistic downside cases, how often does a BNPL lender remain profitable?
```

The default model is India-oriented and includes RBI digital lending regulation as a
stress factor, while keeping assumptions editable for other BNPL markets.

## Features

- Transaction-level BNPL unit economics
- Five stress scenarios: rising NPAs, RBI regulation, CAC inflation, low AOV, merchant churn
- 1,000+ iteration Monte Carlo simulation
- Breakeven default-rate and merchant-fee analysis
- Sensitivity ranking to identify the largest breakeven drivers
- Streamlit dashboard for interactive consulting-style analysis
- Analyst note outline for PE-style investment conclusions

## Tech Stack

- Python
- Streamlit
- Pandas
- NumPy
- Matplotlib / Seaborn
- OpenPyXL / XlsxWriter

## Core Profit Formula

```text
Contribution Profit / Loan
= Merchant Fee Income
+ Consumer Fee Income
+ Late Fee Income
- Funding Cost
- Expected Credit Loss
- Payment Processing Cost
- Servicing Cost
- CAC Allocation
- Fixed Opex
- Regulatory Cost
```

Expected credit loss is modeled as:

```text
Expected Credit Loss = AOV x Default Rate x (1 - Recovery Rate)
```

## Project Structure

```text
app/streamlit_app.py          Streamlit dashboard
src/bnpl_model/model.py       Unit-economics model
src/bnpl_model/simulation.py  Scenarios, Monte Carlo, sensitivity
data/                         Research inputs and assumptions
reports/                      Analyst note drafts and exports
notebooks/                    Optional exploratory notebooks
```

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the dashboard:

```bash
streamlit run app/streamlit_app.py
```

Then open:

```text
http://localhost:8501
```

## Consulting Questions Answered

- Is the base-case BNPL transaction profitable?
- How much default-rate stress can the business absorb?
- What merchant fee is required to breakeven?
- What is the probability of profitability across simulated futures?
- Which two variables matter most for breakeven?
- Does the business remain attractive for a PE investor after downside stress?

## Current Default Case

The default case is India-oriented and intentionally adjustable:

- AOV: INR 6,000
- Merchant fee: 5.2%
- Funding APR: 10.0%
- Loan tenure: 2 months
- Default rate: 2.0%
- Recovery rate: 30.0%
- CAC/customer: INR 240
- Repeat transactions/customer: 6

These are placeholders for analysis. The next phase is to replace them with a
benchmark-backed assumption set from Klarna, Afterpay/Block, LazyPay/PayU, RBI
digital lending rules, and consumer credit-risk research.

## Suggested GitHub Topics

```text
fintech
bnpl
financial-modeling
streamlit
monte-carlo-simulation
credit-risk
unit-economics
stress-testing
python
private-equity
risk-analysis
rbi
```
