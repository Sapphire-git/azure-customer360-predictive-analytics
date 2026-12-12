# Customer 360 & Predictive Analytics Platform
A subscription retailer needs one profile per person across accounts. Retention managers need a monthly contact list ranked by churn risk and recurring revenue exposed. Finance needs reconciled realized spend, and product teams need usage trends by plan and cohort.

[Architecture and prediction contract](ARCHITECTURE.md) · [Acceptance gates](PROJECT_ROADMAP.md)

## Rebuild the synthetic inputs
From the root on Python 3.12, no packages or credentials required, run

```sh
python -m unittest discover -v
python export.py data/source
```

Choose a new directory on a repeat run. Inspect manifest.json before consuming any JSONL. Compare hashes between batches with the same seed. Never train on identity_truth.json or outcomes as predictors. [Learning guide](PROJECT_LEARNING_GUIDE.md) · [Progress](PROJECT_STATUS.md) · [Next steps](NEXT_SESSION.md)
