from dataclasses import replace

import numpy as np
import pandas as pd

from .model import BNPLAssumptions, calculate_unit_economics


SCENARIOS: dict[str, dict[str, float]] = {
    "Base Case": {},
    "Rising NPAs": {
        "default_rate": 0.085,
        "recovery_rate": 0.22,
        "approval_rate": 0.72,
    },
    "RBI Regulation": {
        "approval_rate": 0.65,
        "regulatory_cost_per_loan": 18.0,
        "fixed_opex_per_loan": 28.0,
    },
    "CAC Inflation": {
        "cac_per_customer": 650.0,
        "repeat_transactions_per_customer": 3.0,
    },
    "Low AOV": {
        "aov": 2500.0,
        "merchant_fee_rate": 0.035,
    },
    "Merchant Churn": {
        "merchant_churn_rate": 0.22,
        "merchant_fee_rate": 0.032,
        "monthly_transactions": 70_000,
    },
}


def run_scenarios(base: BNPLAssumptions) -> pd.DataFrame:
    rows = []
    for scenario, overrides in SCENARIOS.items():
        assumptions = replace(base, **overrides)
        result = calculate_unit_economics(assumptions)
        rows.append(
            {
                "scenario": scenario,
                **assumptions.to_dict(),
                **result.to_dict(),
            }
        )
    return pd.DataFrame(rows)


def run_monte_carlo(
    base: BNPLAssumptions,
    iterations: int = 1000,
    seed: int = 42,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []

    for iteration in range(1, iterations + 1):
        assumptions = BNPLAssumptions(
            aov=float(max(800, rng.normal(base.aov, 1400))),
            monthly_transactions=int(max(10_000, rng.normal(base.monthly_transactions, 25_000))),
            merchant_fee_rate=float(rng.triangular(0.025, base.merchant_fee_rate, 0.06)),
            consumer_fee_rate=float(rng.triangular(0.0, base.consumer_fee_rate, 0.008)),
            late_fee_rate=float(rng.triangular(0.0, base.late_fee_rate, 0.01)),
            funding_apr=float(rng.triangular(0.09, base.funding_apr, 0.20)),
            loan_tenure_months=float(rng.triangular(1.0, base.loan_tenure_months, 6.0)),
            default_rate=float(rng.beta(2.0, 70.0)),
            recovery_rate=float(rng.triangular(0.10, base.recovery_rate, 0.55)),
            payment_processing_rate=float(rng.triangular(0.003, base.payment_processing_rate, 0.012)),
            servicing_cost_per_loan=float(rng.triangular(10.0, base.servicing_cost_per_loan, 50.0)),
            cac_per_customer=float(rng.lognormal(mean=np.log(base.cac_per_customer), sigma=0.35)),
            repeat_transactions_per_customer=float(rng.triangular(1.5, base.repeat_transactions_per_customer, 8.0)),
            fixed_opex_per_loan=float(rng.triangular(10.0, base.fixed_opex_per_loan, 50.0)),
            regulatory_cost_per_loan=float(rng.triangular(0.0, base.regulatory_cost_per_loan + 4.0, 35.0)),
            approval_rate=float(rng.triangular(0.50, base.approval_rate, 0.92)),
            merchant_churn_rate=float(rng.beta(2.0, 25.0)),
        )
        result = calculate_unit_economics(assumptions)
        rows.append(
            {
                "iteration": iteration,
                **assumptions.to_dict(),
                **result.to_dict(),
                "is_profitable": result.annual_contribution_profit > 0,
            }
        )

    return pd.DataFrame(rows)


def run_sensitivity(base: BNPLAssumptions) -> pd.DataFrame:
    tests = {
        "Default Rate": ("default_rate", 0.02, 0.12),
        "Merchant Fee": ("merchant_fee_rate", 0.025, 0.06),
        "CAC": ("cac_per_customer", 200.0, 850.0),
        "AOV": ("aov", 1500.0, 9000.0),
        "Funding APR": ("funding_apr", 0.08, 0.22),
        "Recovery Rate": ("recovery_rate", 0.10, 0.55),
        "Merchant Churn": ("merchant_churn_rate", 0.02, 0.30),
    }

    rows = []
    base_profit = calculate_unit_economics(base).annual_contribution_profit
    for label, (field, low, high) in tests.items():
        low_result = calculate_unit_economics(replace(base, **{field: low}))
        high_result = calculate_unit_economics(replace(base, **{field: high}))
        swing = high_result.annual_contribution_profit - low_result.annual_contribution_profit
        rows.append(
            {
                "parameter": label,
                "low_value": low,
                "high_value": high,
                "profit_at_low": low_result.annual_contribution_profit,
                "profit_at_high": high_result.annual_contribution_profit,
                "absolute_swing": abs(swing),
                "directional_swing": swing,
                "base_profit": base_profit,
            }
        )

    return pd.DataFrame(rows).sort_values("absolute_swing", ascending=False)
