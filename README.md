# Customer 360 & Predictive Analytics Platform
A subscription retailer needs one profile per person across accounts. Retention managers need a monthly contact list ranked by churn risk and recurring revenue exposed. Finance needs reconciled realized spend, and product teams need usage trends by plan and cohort.

[Architecture and prediction contract](ARCHITECTURE.md) · [Acceptance gates](PROJECT_ROADMAP.md)

[Integration handoff](HANDOFF.md) · [Data and quality](DATA.md) · [Presentation](PRESENTATION.md) · [Resume](RESUME.md)

## Platform architecture

The monthly run answers two questions. **Who is likely to cancel in the next 30 days?** **How much monthly recurring revenue is associated with those customers?**

```mermaid
flowchart TD
    A["11 synthetic feeds · CRM, billing, usage and more"] --> B["Bronze · Verify manifests and retain raw batches"]
    B -->|Invalid rows| Q["Quarantine with rejection reasons"]
    B -->|Accepted rows| C["Silver · Resolve identities and rebuild plan history"]
    C --> D["Gold · One profile per customer and cutoff"]
    D --> F["Point-in-time features · Spend, activity and payment history"]
    F -->|Historical cohorts| T["Train and compare models on time-ordered cohorts"]
    L["Mature churn labels"] --> T
    T -->|Selected model and threshold| S["Score every eligible customer"]
    F -->|Current snapshot| S
    D -->|All profiles| J["SQLite · Join on customer and cutoff"]
    S -->|Risk scores| J
    L -->|Observed outcomes| J
    J --> R["Export six CSVs · Profiles, portfolio, segments, distribution, outcomes and scores"]
    R --> V["Reconcile customer counts, revenue and risk totals"]
    classDef lake fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e
    classDef ml fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef review fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef result fill:#d1fae5,stroke:#047857,color:#064e3b
    class B,C,D lake
    class F,T,S,L ml
    class Q review
    class J,V,R result
```

**Why the branches matter.** At the October 2025 cutoff, the join preserved all 600 profiles. Of those, 505 qualified for scoring and 20 were flagged. Only 145 had mature holdout labels for evaluating the model. Keeping outcomes separate from predictors prevents future information from influencing a score.

### Azure deployment design

The diagram above follows the offline Python and SQLite implementation. The Azure design below is unexecuted.

| Stage | Planned Azure implementation |
| --- | --- |
| Ingest and replay | Azure Data Factory orchestrates manifest checks and copies raw batches into ADLS Gen2. |
| Resolve and aggregate | Azure Databricks uses PySpark and Delta Lake for identity history, customer snapshots and feature tables. |
| Train and score | MLflow tracks experiments and model versions. A batch job applies the selected model to eligible customers. |
| Serve and govern | Synapse serverless SQL exposes approved Parquet releases to Power BI Import. Microsoft Purview catalogs assets, ownership and lineage. |

[Prediction rules](ARCHITECTURE.md) · [Model evaluation](MODEL_CARD.md) · [SQL joins and KPIs](local.sql) · [Deployment and recovery](OPERATIONS.md)

## Rebuild the synthetic inputs
From the root with Python 3.12 and requirements.txt dependencies installed, run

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

The final offline inventory is python release_acceptance.py. It verifies the section-19 artifact groups, notebook contracts, disabled ADF package, private-by-default Bicep design and governance lineage. The clean-tree reference path has 33 tests. Native Spark/Delta, actual MLflow, Azure, Colab and Power BI runtime acceptance remain explicitly open.

## Notebook index
Upload the repository and work from its root. Links require repository access.

- [01 customer data generation](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/01_customer_data_generation.ipynb)
- [02 exploratory data analysis](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/02_exploratory_data_analysis.ipynb)
- [03 bronze ingestion](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/03_bronze_ingestion.ipynb)
- [04 pyspark customer transformations](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/04_pyspark_customer_transformations.ipynb)
- [05 customer identity resolution](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/05_customer_identity_resolution.ipynb)
- [06 customer360 and segmentation](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/06_customer360_and_segmentation.ipynb)
- [07 ml feature engineering](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/07_ml_feature_engineering.ipynb)
- [08 churn model training](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/08_churn_model_training.ipynb)
- [09 model evaluation and explainability](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/09_model_evaluation_and_explainability.ipynb)
- [10 batch scoring and kpi validation](https://colab.research.google.com/github/Sapphire-git/azure-customer360-predictive-analytics/blob/main/10_batch_scoring_and_kpi_validation.ipynb)
