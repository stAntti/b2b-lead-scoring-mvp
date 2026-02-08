# B2B Lead Scoring MVP (Synthetic Data)

A simple Python MVP showing how inbound + outbound lead signals can be ingested from CSV, scored with explainable rules, segmented, and mapped to next actions.

## MVP scope

- Synthetic data only (no CRM integration).
- Ingestion via CSV files under `data/`.
- Explainable weighted scoring (human-readable reason breakdown).
- Segment assignment (`Hot`, `Warm`, `Cold`) and playbook actions.

## Proposed repository structure

```text
b2b-lead-scoring-mvp/
├── data/
│   ├── raw/                    # input synthetic CSVs
│   └── processed/              # scored output CSVs
├── scripts/
│   ├── generate_synthetic_data.py
│   └── run_scoring_pipeline.py
├── src/
│   ├── __init__.py
│   ├── config.py               # scoring weights + thresholds
│   └── scoring.py              # scoring, segmentation, recommendations
└── README.md
```

## Playbook logic (explainable)

### 1) Input signals

Each lead includes simple intent + fit fields, for example:

- Inbound intent: `visited_pricing_page`, `requested_demo`, `content_downloads`, `email_clicks`
- Outbound/account fit: `icp_tier`, `company_size_band`, `tech_stack_match`
- Risk signals: `unsubscribed`, `last_30d_events`

### 2) Scoring

The model applies fixed points to each signal:

- Positive examples:
  - pricing page visit: +20
  - demo request: +30
  - ICP tier A fit: +20
- Negative examples:
  - unsubscribed: -30
  - low recent activity (`last_30d_events < 2`): -10

The pipeline stores `score_breakdown` so each lead's total is auditable.

### 3) Segmentation

- `Hot`: score >= 70
- `Warm`: 45 <= score < 70
- `Cold`: score < 45

### 4) Recommended next action

- `Hot` -> assign AE for immediate outreach + personalized demo.
- `Warm` -> run 10-day multichannel sequence.
- `Cold` -> nurture campaign; revisit in 30 days.

## Quickstart

### 1) Generate synthetic data

```bash
python scripts/generate_synthetic_data.py --rows 250 --seed 42
```

### 2) Run scoring pipeline

```bash
python scripts/run_scoring_pipeline.py
```

### 3) Inspect output

- Input: `data/raw/leads.csv`
- Output: `data/processed/scored_leads.csv`

## Notes

- This is intentionally simple and transparent for MVP/demo purposes.
- Future upgrades can add model training, calibration, and CRM connectors.
