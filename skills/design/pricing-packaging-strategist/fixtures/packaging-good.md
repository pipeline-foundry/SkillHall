# Plan Pricing and Packaging Decision — Project-Management SaaS

## 1. Plan matrix

All prices are USD, billed **per user per month**, shown on the plan page before checkout.

| Plan | Price (per user per month) | Users targeted | Entitlements | Cost driver |
| :--- | :--- | :--- | :--- | :--- |
| Starter | $10 | 1–20 seats | 500 exports per user per month, 3 project templates | Export compute |
| Pro | $25 | 20–200 seats | 2,000 exports per user per month, SSO, audit trail | Export compute + support |
| Enterprise | $60 (provisional) | 200+ seats | Unlimited exports, SSO, audit logs, role controls, named support | Support hours + governance |

## 2. Value metric and upgrade boundary

- Value metric: **active seats**, with a metered **export allowance** on top, because seats track collaboration value and exports track our cost-to-serve.
- Gaming test: exports are counted server-side per completed file, so a customer cannot inflate the count without producing an artifact.
- Double-charging test: seats and exports measure different value; no customer pays twice for one unit.
- Upgrade boundary: Starter accounts crossing 500 exports per user per month are prompted to upgrade to Pro. SSO is a governance entitlement packaged with audit logs at Enterprise, not a punitive wall on Pro.

## 3. Scenario arithmetic and margin

Assumptions: export cost is $0.15 per export; support cost is $3 per seat per month across all tiers; margin floor is 70%.

- Light user (10 seats, 100 exports each): revenue = 10 × $10 = $100. Cost = 1,000 × $0.15 = $150 in exports plus 10 × $3 = $30 support = $180. Margin = (100 − 180) / 100 = −80%, which breaches the margin floor, so the Starter allowance is cut to 300 exports per user.
- Heavy user (10 seats, 4,000 exports each, with the revised 300 allowance): the account crosses the upgrade boundary and moves to Pro at $25 per seat. Revenue = $250. Cost = 40,000 × $0.15 = $6,000 in exports, which still breaches the floor, so Pro adds a metered overage at $0.10 per export above allowance.
- Upgrade-trigger customer (50 seats): revenue = 50 × $25 = $1,250. Cost = 50 × $3 support = $150 plus 2,000 × 50 × $0.15 if fully used. Overage metering keeps gross margin at or above the 70% floor.

## 4. Transparency

- Monthly and annual prices, renewal terms, and per-seat totals are visible on the plan page; nothing is hidden until checkout.
- No false scarcity claims and no hidden fees; the annual plan is offered with an explicit labeled savings figure rather than being preselected.
- Willingness-to-pay for the provisional Enterprise price is a hypothesis until measured in pricing conversations.

## 5. Pricing experiment

- Hypothesis: publishing a visible export allowance with metered overage above it will reduce margin loss from heavy users without lowering Starter conversion by more than 3%.
- Arms: A, current unlimited exports; B, visible allowance with metered overage.
- Primary metric: 30-day gross margin per account.
- Guardrails: refund rate under 1%, churn delta under 0.5 points, complaint rate under 0.5%, support contacts per account flat.
- Decision threshold: ship B if margin per account improves and no guardrail breaches; revert if any guardrail breaches for two consecutive weeks; treat as inconclusive if margin is flat.
- Finance and legal review own renewal, tax, and contract language.
