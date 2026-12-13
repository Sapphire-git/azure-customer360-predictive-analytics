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

## Local lake rehearsal
Run `python evaluate_lake.py` for a disposable end-to-end Bronze and identity audit, then `python -m unittest discover -v`. See PROJECT_LEARNING_GUIDE.md for recovery and interpretation. SQLite and Python are reference implementations. Spark and Delta verification remains open.

## Gold and churn cohorts
Run `python audit_gold.py` to reconcile paid revenue, segments and mature labels from disposable synthetic data. See gold.py for customer-day products and features.py for the predictor allowlist. The final audit date is unsuitable for campaign targeting because source activity stops at each cohort cutoff.

## Retention experiment
With requirements.txt dependencies available locally run `python model.py` once per fresh output directory. See [model card](MODEL_CARD.md) and [metrics](evaluation.json).
[Open training notebook in Colab](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/08_churn_model_training.ipynb) requires repository modules and matplotlib. Cells tested locally only.

## Serving and release checks
Run `bash verify.sh` for disposable local CI. See [operations](OPERATIONS.md), [semantic model](POWERBI.md) and [Open notebook 10 in Colab](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/10_batch_scoring_and_kpi_validation.ipynb). Repository modules and matplotlib required. Cells tested locally only.
