# Training loader notes

The loader selects all columns from prod.events and filters event_date >= CURRENT_DATE - INTERVAL '30 days'.
Baseline file is downloaded from https://files.example.com/data/latest/benchmark.csv on each run.
Local inputs live in the raw data folder and are overwritten when the team exports a fresh copy.
Re-running next week may give different numbers. FIXME: decide on pinning later.
