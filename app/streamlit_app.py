import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from bnpl_model import BNPLAssumptions, calculate_unit_economics, run_monte_carlo, run_scenarios, run_sensitivity
from bnpl_model.formatting import inr, pct


st.set_page_config(
    page_title="BNPL Profitability Stress-Test",
    page_icon="₹",
    layout="wide",
)


def sidebar_assumptions() -> BNPLAssumptions:
    st.sidebar.header("Base Case Assumptions")

    return BNPLAssumptions(
        aov=st.sidebar.number_input("Average order value", 500.0, 20_000.0, 6000.0, 250.0),
        monthly_transactions=st.sidebar.number_input("Monthly transactions", 10_000, 1_000_000, 100_000, 10_000),
        merchant_fee_rate=st.sidebar.slider("Merchant fee", 1.0, 8.0, 5.2, 0.1) / 100,
        consumer_fee_rate=st.sidebar.slider("Consumer fee", 0.0, 3.0, 0.2, 0.1) / 100,
        late_fee_rate=st.sidebar.slider("Late fee yield", 0.0, 3.0, 0.3, 0.1) / 100,
        funding_apr=st.sidebar.slider("Funding APR", 5.0, 25.0, 10.0, 0.5) / 100,
        loan_tenure_months=st.sidebar.slider("Loan tenure months", 1.0, 12.0, 2.0, 0.5),
        default_rate=st.sidebar.slider("Default rate", 0.0, 20.0, 2.0, 0.25) / 100,
        recovery_rate=st.sidebar.slider("Recovery rate", 0.0, 80.0, 30.0, 1.0) / 100,
        payment_processing_rate=st.sidebar.slider("Payment processing cost", 0.0, 3.0, 0.6, 0.1) / 100,
        servicing_cost_per_loan=st.sidebar.number_input("Servicing cost per loan", 0.0, 250.0, 20.0, 5.0),
        cac_per_customer=st.sidebar.number_input("CAC per customer", 0.0, 3000.0, 240.0, 25.0),
        repeat_transactions_per_customer=st.sidebar.slider("Repeat transactions/customer", 1.0, 12.0, 6.0, 0.5),
        fixed_opex_per_loan=st.sidebar.number_input("Fixed opex per loan", 0.0, 250.0, 15.0, 5.0),
        regulatory_cost_per_loan=st.sidebar.number_input("Regulatory cost per loan", 0.0, 250.0, 0.0, 5.0),
        approval_rate=st.sidebar.slider("Approval rate", 20.0, 100.0, 80.0, 1.0) / 100,
        merchant_churn_rate=st.sidebar.slider("Merchant churn", 0.0, 50.0, 5.0, 1.0) / 100,
    )


def metric_card(label: str, value: str, delta: str | None = None) -> None:
    st.metric(label, value, delta=delta)


def dataframe_for_display(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    return df.loc[:, columns].copy()


base = sidebar_assumptions()
result = calculate_unit_economics(base)

st.title("BNPL Profitability Stress-Test")
st.caption("Unit economics, stress scenarios, Monte Carlo simulation, and breakeven sensitivity for a BNPL lender.")

top = st.columns(4)
with top[0]:
    metric_card("Profit / Loan", inr(result.contribution_profit_per_loan))
with top[1]:
    metric_card("Contribution Margin", pct(result.contribution_margin))
with top[2]:
    metric_card("Annual Contribution", inr(result.annual_contribution_profit))
with top[3]:
    profitable = "Yes" if result.annual_contribution_profit > 0 else "No"
    metric_card("Base Case Profitable", profitable)

st.divider()

left, right = st.columns([1, 1])

with left:
    st.subheader("Per-Loan Revenue and Cost")
    economics_table = pd.DataFrame(
        [
            ("Merchant fee income", result.merchant_fee_income),
            ("Consumer fee income", result.consumer_fee_income),
            ("Late fee income", result.late_fee_income),
            ("Funding cost", -result.funding_cost),
            ("Expected credit loss", -result.expected_credit_loss),
            ("Payment processing", -result.payment_processing_cost),
            ("Servicing cost", -result.servicing_cost),
            ("CAC allocated", -result.cac_allocated),
            ("Fixed opex", -result.fixed_opex),
            ("Regulatory cost", -result.regulatory_cost),
            ("Contribution profit", result.contribution_profit_per_loan),
        ],
        columns=["Line item", "₹ / loan"],
    )
    st.dataframe(economics_table, hide_index=True, width="stretch")
    st.bar_chart(economics_table.set_index("Line item"))

with right:
    st.subheader("Breakeven Markers")
    breakeven = pd.DataFrame(
        [
            ("Current default rate", pct(base.default_rate)),
            ("Breakeven default rate", pct(result.breakeven_default_rate)),
            ("Current merchant fee", pct(base.merchant_fee_rate)),
            ("Breakeven merchant fee", pct(result.breakeven_merchant_fee_rate)),
            ("Approved monthly transactions", f"{result.approved_monthly_transactions:,.0f}"),
        ],
        columns=["Metric", "Value"],
    )
    st.dataframe(breakeven, hide_index=True, width="stretch")

st.divider()

st.subheader("Stress Scenarios")
scenario_df = run_scenarios(base)
scenario_display = dataframe_for_display(
    scenario_df,
    [
        "scenario",
        "aov",
        "merchant_fee_rate",
        "default_rate",
        "recovery_rate",
        "approval_rate",
        "merchant_churn_rate",
        "contribution_profit_per_loan",
        "annual_contribution_profit",
        "contribution_margin",
    ],
)
st.dataframe(scenario_display, hide_index=True, width="stretch")
st.bar_chart(scenario_df.set_index("scenario")["annual_contribution_profit"])

st.divider()

st.subheader("Monte Carlo Simulation")
sim_cols = st.columns([1, 3])
with sim_cols[0]:
    iterations = st.number_input("Iterations", 100, 20_000, 1000, 100)
    seed = st.number_input("Random seed", 1, 9999, 42, 1)

monte_carlo = run_monte_carlo(base, iterations=int(iterations), seed=int(seed))
probability = monte_carlo["is_profitable"].mean()
profit_percentiles = monte_carlo["annual_contribution_profit"].quantile([0.05, 0.50, 0.95])

with sim_cols[1]:
    mc_metrics = st.columns(4)
    with mc_metrics[0]:
        metric_card("Profitability Probability", pct(probability))
    with mc_metrics[1]:
        metric_card("5th Percentile Profit", inr(profit_percentiles.loc[0.05]))
    with mc_metrics[2]:
        metric_card("Median Profit", inr(profit_percentiles.loc[0.50]))
    with mc_metrics[3]:
        metric_card("95th Percentile Profit", inr(profit_percentiles.loc[0.95]))

    st.line_chart(monte_carlo["annual_contribution_profit"])

st.divider()

st.subheader("Breakeven Sensitivity")
sensitivity = run_sensitivity(base)
st.dataframe(
    sensitivity[
        [
            "parameter",
            "low_value",
            "high_value",
            "profit_at_low",
            "profit_at_high",
            "absolute_swing",
        ]
    ],
    hide_index=True,
    width="stretch",
)
st.bar_chart(sensitivity.set_index("parameter")["absolute_swing"])

top_two = sensitivity.head(2)["parameter"].tolist()
st.info(f"Current sensitivity read: the two largest breakeven drivers are {top_two[0]} and {top_two[1]}.")
