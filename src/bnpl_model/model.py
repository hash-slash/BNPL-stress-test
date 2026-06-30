from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class BNPLAssumptions:
    """Transaction-level assumptions for a BNPL unit-economics model."""

    aov: float = 6000.0
    monthly_transactions: int = 100_000
    merchant_fee_rate: float = 0.052
    consumer_fee_rate: float = 0.002
    late_fee_rate: float = 0.003
    funding_apr: float = 0.10
    loan_tenure_months: float = 2.0
    default_rate: float = 0.02
    recovery_rate: float = 0.30
    payment_processing_rate: float = 0.006
    servicing_cost_per_loan: float = 20.0
    cac_per_customer: float = 240.0
    repeat_transactions_per_customer: float = 6.0
    fixed_opex_per_loan: float = 15.0
    regulatory_cost_per_loan: float = 0.0
    approval_rate: float = 0.80
    merchant_churn_rate: float = 0.05

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


@dataclass(frozen=True)
class UnitEconomicsResult:
    merchant_fee_income: float
    consumer_fee_income: float
    late_fee_income: float
    total_revenue: float
    funding_cost: float
    expected_credit_loss: float
    payment_processing_cost: float
    servicing_cost: float
    cac_allocated: float
    fixed_opex: float
    regulatory_cost: float
    total_cost: float
    contribution_profit_per_loan: float
    contribution_margin: float
    approved_monthly_transactions: float
    monthly_contribution_profit: float
    annual_contribution_profit: float
    breakeven_default_rate: float
    breakeven_merchant_fee_rate: float

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


def calculate_unit_economics(assumptions: BNPLAssumptions) -> UnitEconomicsResult:
    """Calculate transaction and annual contribution economics."""

    loss_given_default = 1.0 - assumptions.recovery_rate

    merchant_fee_income = assumptions.aov * assumptions.merchant_fee_rate
    consumer_fee_income = assumptions.aov * assumptions.consumer_fee_rate
    late_fee_income = assumptions.aov * assumptions.late_fee_rate * assumptions.default_rate
    total_revenue = merchant_fee_income + consumer_fee_income + late_fee_income

    funding_cost = (
        assumptions.aov
        * assumptions.funding_apr
        * assumptions.loan_tenure_months
        / 12.0
    )
    expected_credit_loss = (
        assumptions.aov * assumptions.default_rate * loss_given_default
    )
    payment_processing_cost = assumptions.aov * assumptions.payment_processing_rate
    servicing_cost = assumptions.servicing_cost_per_loan
    cac_allocated = (
        assumptions.cac_per_customer / assumptions.repeat_transactions_per_customer
        if assumptions.repeat_transactions_per_customer > 0
        else assumptions.cac_per_customer
    )
    fixed_opex = assumptions.fixed_opex_per_loan
    regulatory_cost = assumptions.regulatory_cost_per_loan

    total_cost = (
        funding_cost
        + expected_credit_loss
        + payment_processing_cost
        + servicing_cost
        + cac_allocated
        + fixed_opex
        + regulatory_cost
    )
    contribution_profit_per_loan = total_revenue - total_cost
    contribution_margin = (
        contribution_profit_per_loan / assumptions.aov if assumptions.aov > 0 else 0.0
    )

    retained_merchant_volume = 1.0 - assumptions.merchant_churn_rate
    approved_monthly_transactions = (
        assumptions.monthly_transactions
        * assumptions.approval_rate
        * retained_merchant_volume
    )
    monthly_contribution_profit = (
        contribution_profit_per_loan * approved_monthly_transactions
    )
    annual_contribution_profit = monthly_contribution_profit * 12.0

    non_credit_costs = total_cost - expected_credit_loss
    breakeven_loss_pool = max(total_revenue - non_credit_costs, 0.0)
    breakeven_default_rate = (
        breakeven_loss_pool / (assumptions.aov * loss_given_default)
        if assumptions.aov > 0 and loss_given_default > 0
        else 0.0
    )

    revenue_without_merchant_fee = consumer_fee_income + late_fee_income
    required_merchant_revenue = max(total_cost - revenue_without_merchant_fee, 0.0)
    breakeven_merchant_fee_rate = (
        required_merchant_revenue / assumptions.aov if assumptions.aov > 0 else 0.0
    )

    return UnitEconomicsResult(
        merchant_fee_income=merchant_fee_income,
        consumer_fee_income=consumer_fee_income,
        late_fee_income=late_fee_income,
        total_revenue=total_revenue,
        funding_cost=funding_cost,
        expected_credit_loss=expected_credit_loss,
        payment_processing_cost=payment_processing_cost,
        servicing_cost=servicing_cost,
        cac_allocated=cac_allocated,
        fixed_opex=fixed_opex,
        regulatory_cost=regulatory_cost,
        total_cost=total_cost,
        contribution_profit_per_loan=contribution_profit_per_loan,
        contribution_margin=contribution_margin,
        approved_monthly_transactions=approved_monthly_transactions,
        monthly_contribution_profit=monthly_contribution_profit,
        annual_contribution_profit=annual_contribution_profit,
        breakeven_default_rate=breakeven_default_rate,
        breakeven_merchant_fee_rate=breakeven_merchant_fee_rate,
    )
