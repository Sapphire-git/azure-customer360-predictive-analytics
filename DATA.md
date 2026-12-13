# Data dictionary and quality evidence
Seed 360 produces 600 synthetic customers. Every source record has a feed-local event id, source identity, UTC event day, earliest available day and schema version. Days use YYYY-MM-DD. Monetary fields are integer cents. The identity truth file is evaluation-only. See contracts.py for types and allowed values.

| Feed | One row represents | Fields and interpretation |
|---|---|---|
| crm | Profile observation | Restricted email, nullable country, locale in v2 |
| accounts | Account link observation | Account identifier and restricted email |
| subscriptions | Plan start | Account, plan and monthly_cents until next change or cancellation |
| orders | Order | Account and gross cents before settlement |
| payments | Settlement attempt | Order id and status, one attempt per order in this simulation |
| usage | Product activity | Minutes of use |
| engagement | Channel observation | Web or app and session count |
| campaigns | Campaign exposure | Campaign and binary opened indicator |
| feedback | Response | Rating from 1 to 5 |
| cancellations | Termination | Account and reason, no reactivation in v1 |
| outcomes | Sampled prediction date | Binary churn within 30 days, available after 37 days |

## Derived contracts
- Bronze raw key is batch, feed and line. Payload preserves record bytes. Issues is an array of contract errors. Loaded is UTC ingestion time. Treat quarantine as restricted.
- Silver uses latest visible feed and id. identity_history stores revision, cutoff, source, nullable customer, reason, evidence record IDs and availability, plus recorded time. Invoke audit_identity explicitly on a persistent Bronze connection. No automatic scheduler writes this table.
- Customer360 is unique by customer and cutoff. Country may be missing. Joined is earliest profile day. Active requires a current paid plan and no visible termination. MRR is monthly cents. See PROJECT_LEARNING_GUIDE.md for all feature formulas.
- Scores carry model, feature_version, risk, threshold and flagged. Null risk means unscored. Outcomes carry sampled cutoff, customer and churn. Null churn means unknown. Never impute a negative label.
- Portfolio groups by cutoff, segments by cutoff and segment, distribution by cutoff and nullable flag. Financial totals in CSV are cents. POWERBI.md specifies conversion and filter context.

## Reproduced quality report
At the terminal audit, 22,305 source rows reconcile to 22,293 accepted plus 12 deliberately negative orders. Of 775 non-anchor identifiers, 755 matched correctly and 20 conflicted. Precision 100%, recall 97.42% on this fixture. There are 712 plan intervals. Paid 18,162,148 cents equals 17,611,181 attributed plus 550,967 unresolved. Do not compare these final balances directly with earlier snapshots.

At Oct 1 2025, 600 profiles yield 505 active, 20 flagged and 29,000 cents exposed against 857,500 cents MRR. Historical attributed spend is 17,526,007 cents. Of 145 mature labels, 23 are positive. Only the sampled holdout supports reported predictive metrics. Earlier customers have stale activity. Resolve observation coverage before real use.

Reproduce with bash verify.sh. A deliberate one-cent increase must fail the exposure control. On mismatch, inspect order settlement multiplicity, disputed accounts, cutoff and currency units before changing the expected total.
