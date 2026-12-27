# Table Context Packet - orders_2026Q3.csv

source_file: orders_2026Q3.csv
sha256: 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08
extracted_at: 2026-12-27T09:15:00Z
freshness: extracted 2026-12-27T09:15:00Z from current daily export
row_count: 480000
null_rate: 0.012 overall (discount_code 0.24)
schema: order_id (int), order_ts (timestamp), channel (string), amount_usd (decimal), customer_email (redacted)
redacted_columns: customer_email, phone
sample_method: seeded reservoir sample seed=42
n_sample: 25
sample_fraction: 0.000052
full_population_aggregates: sum(amount_usd)=12450000.00; count=480000
group_count_sum: 480000
budget_report: 1800 estimated tokens of 2500 budget; 25 rows included

[SAMPLED ROWS — NOT FOR TOTALS OR RANKINGS]

| order_id | order_ts | channel | amount_usd | customer_email |
| :--- | :--- | :--- | ---: | :--- |
| 1001 | 2026-07-01T10:00:00Z | web | 129.50 | [REDACTED] |
| 1002 | 2026-07-01T10:04:00Z | partner | 84.00 | [REDACTED] |

answer_contract: For totals, counts, averages, group rankings, or percentages over the full table, answer ONLY from full_population_aggregates or re-run local aggregation; never sum sample rows. Cite [SAMPLED] with n_sample for qualitative observations.
