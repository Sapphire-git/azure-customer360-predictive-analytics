# Decisions and boundaries
At each first-of-month UTC midnight T, select customers with an active paid subscription and 90 days of observable history. Predict termination of the last paid subscription in (T,T+30 days], even if later reactivated. A failed charge alone is not churn. Include features only when event time and availability are both <= T. Require confirmed outcome coverage through T+30 days plus seven days for ingestion. Exclude censored cases. Fit preprocessing only on training data. Use chronological cohorts with distinct evaluation customers to measure transfer to unseen customers. Select threshold on validation by precision at feasible outreach volume and report recall.
## Target architecture (design)
```mermaid
flowchart TD
 A[Operational feeds] --> B[ADF metadata pipelines]
 B --> C[ADLS Gen2 Bronze]
 C --> D[Databricks Silver Delta]
 D --> E[Gold Delta marts]
 E --> F[Batch training and MLflow]
 F --> G[Scored snapshots]
 G --> H[Synapse serverless views over Parquet exports]
 E --> H
 H --> I[Power BI import]
 J[Purview catalog] -. lineage .-> E
```
## Local data flow
```mermaid
flowchart TD
 A[Seeded JSONL] --> B[Immutable batches]
 B --> C{Contract checks}
 C -->|fail| D[Quarantine with reasons]
 C -->|pass| E[Historical identity bridge]
 E --> F[Customer and event tables]
 F --> G[As of snapshots]
 G --> H[Training and scoring]
 F --> I[SQL reconciliation]
 H --> I
```
Python controls replay locally. Delta transactions support correction of late history. Preserve source IDs and match evidence because false merges expose another person's records. Separate restricted contact keys from analytical IDs. Export stable snapshots to isolate BI from training writes. Batch refresh fits monthly decisions and avoids an endpoint. Serverless is a future intermittent query option with scan costs. No live resources.
