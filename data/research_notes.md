# Research Notes

## BNPL Unit Economics

BNPL profitability is fragile because merchant fee income is usually only a few
percentage points of transaction value. Credit losses, CAC, and funding cost can
consume that spread quickly.

Key model variables:

- AOV: average order value
- Merchant fee rate: fee paid by the merchant to the BNPL provider
- Funding APR: cost of capital used to fund merchant settlement
- Default rate: share of loans that fail to repay
- Recovery rate: share of defaulted amount recovered through collections
- CAC: customer acquisition cost
- Repeat transactions: number of transactions over which CAC can be spread
- Approval rate: share of applications approved
- Merchant churn: share of merchant volume lost
- Regulatory cost: compliance and reporting cost per loan

## Research Themes to Incorporate

1. Consumer overextension and loan stacking
   - BNPL users may hold several simultaneous loans.
   - Heavy users can have weaker credit profiles.
   - Model implication: default rate should be stochastic and may worsen in stress.

2. Regulatory stress
   - RBI digital lending rules increase the importance of disclosure, data consent,
     APR transparency, credit bureau reporting, and regulated-entity responsibility.
   - Model implication: add compliance cost, lower approval rate, and higher opex.

3. Merchant economics
   - Merchants pay BNPL providers because BNPL can improve conversion and average
     order value.
   - Model implication: merchant fee compression and churn are central downside risks.

4. Credit-risk modeling
   - Profitability depends on probability of default and loss given default.
   - Model implication: use expected credit loss and Monte Carlo sampling.

## Sources for Next Benchmark Pass

- Klarna annual reports and IPO disclosures
- Block annual reports and Afterpay disclosures
- PayU / Prosus annual reports and LazyPay commentary
- RBI digital lending guidelines
- CFPB BNPL reports
- Academic papers on BNPL consumer risk and credit default modeling
