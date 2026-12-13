# Rebuilding Customer 360
## From decision to input files
Start with the prediction contract in ARCHITECTURE.md. Create contracts.FIELDS and errors first. A feed plus id identifies one source record. source is the local entity key. day is event date, available is the earliest visible date, both UTC. CRM v2 adds locale. Missing country is valid. Unsupported versions and negative amounts fail. Preserve rejects for later quarantine.

In sources.generate, follow one iteration per person. The nested emit assigns IDs and availability. CRM and accounts are observations, subscriptions are plan effective changes, orders are purchases in USD cents, payments are attempts per order, usage and engagement are weekly samples, campaigns are contacts, feedback is a response, cancellations terminate a plan and outcomes record a person at cutoff. Only one account per person holds a paid plan. Normalize whitespace and case before comparing email. Treat reassigned emails as conflicts. The separate truth map enables match evaluation.

The default 600 customers rotate through Jan, Apr, Jul and Oct 2025. Known countries are sampled 40% India and 20% each US, UK and Germany. About 30% start on Plus. Weekly order probability is 35%, with 9% failure per attempt. Some payments arrive before orders. About 16% stop activity for five weeks. Risk starts at 3.5%, adding 24 percentage points for inactivity, 11 per failure up to two and 8 for low latent satisfaction. A uniform draw determines churn. Feedback is only sampled for some people. This synthetic pattern tests engineering, not real retention effectiveness.

Run the README commands. Check 104 positives and 12 invalid amounts. For experiments call export(Path("data/trial"), size=1200, seed=7) after importing Path from pathlib and export from export. If counts differ, check seed, Python version and generator revision. A missing manifest indicates an incomplete export. Retry in a fresh folder.

## Interview practice
1. Why two dates? An old event may arrive after cutoff. Filter both dates to reproduce what was knowable.
2. Why delay labels? Absence of cancellation is ambiguous until the outcome window and ingestion allowance close.
3. Why retain bad orders? They exercise rejection and count reconciliation without silently biasing sales.
4. Why keep truth separate? Source aliases can measure matching errors but revealing them to the resolver would invalidate evaluation.
5. Why integer cents? Summing exact units prevents binary rounding differences during reconciliation.

## Rebuild ingestion and identity
1. Run python export.py data/run2 with a new directory. Keep the manifest and files together and immutable. Never change generator size or seed within a stream because row IDs depend on emission order.
2. In Python import sqlite3, Path from pathlib and ingest from bronze. Open db = sqlite3.connect("lake.db") and call ingest(db, Path("data/run2"), "arrival1", 1). Use one writer. A manifest sequence is the cursor, independent of business dates so delayed purchases can arrive in a later batch. This reads whole batches, including on replay.
3. Query SELECT feed,count(*) FROM quarantine GROUP BY feed and inspect audit for failed attempts. A gap requires the missing sequence first. Restore corrupted input from its trusted original and retry the same ID. For an independent historical manifest use backfill=True with a distinct ID. Check cursor_log afterwards. SQLite triggers protect ordinary updates and deletes, not privileged writers.
4. Import snapshot, resolve, customers and history from silver. Use f = snapshot(db, "2025-01-01"), then d = resolve(f) and customers(f,d). Recompute at each scoring date to reconstruct mapping decisions. Exclude outcomes and cancellations from predictors. Materialize list(history(f["subscriptions"])) to see exclusive interval ends. Recompute when a correction splits an interval.
5. Run python evaluate_lake.py. At 2026-01-01 the default fixture links 755 of 775 non-anchor identifiers correctly. Abstaining on 20 contradictory accounts sacrifices recall to protect precision. Exact email is only reliable under the synthetic assumptions. Shared or reassigned addresses need stronger proof in production.

### Interview practice
1. Why watermark arrivals? Business dates can precede delivery, so an event-date cursor can silently skip corrections.
2. Why keep rejected bytes? They let operators reproduce validation failures after a contract change.
3. Why exclude CRM anchors from precision? Self-matches inflate apparent linking quality.
4. Why use exclusive ends? A change on a boundary belongs to exactly one plan.

## Rebuild Gold and features
Run python audit_gold.py from the repository root. Read audit() from top to bottom. The temporary database isolates each experiment. To inspect individual records, pause immediately before db.close() and evaluate profiles(db, "2025-04-01")[0]["C00005"]. Compare with features.features(db, "2025-04-01") after importing the features module. Profiles retain inactive customers. The feature pool requires a positive current plan, no known cancellation and at least 90 days since CRM creation. The fixture has one subscription per customer, no reactivation and complete observation since signup.

Gold keys are (canonical customer, cutoff) for profiles, nested transaction and engagement measures and RFM. Rebuild snapshots for each required UTC day and retain prior versions externally if needed. The reference returns in-memory dictionaries. Plan intervals use account and effective start. Cohort retention uses cutoff alone and counts only mature resolved labels. Retention equals one minus observed termination fraction. The terminal January 2026 audit is for lifetime reconciliation only. All purchases are stale by then because the simulator stops activity at cohort dates. Use the original cohort dates for segmentation demonstrations.

Feature keys add version. computed is UTC run metadata. LINEAGE names upstream feeds, all customer measures depend on identity resolution. Spend, purchases, average, failed attempts and paid order recency cover visible history. Share divides by all resolved paid cents at cutoff. Sessions and inactivity use ages 0–89 days. Trend subtracts minutes at ages 30–59 from minutes at ages 0–29. Missing activity and purchase recencies stay null. MRR is current monthly cents. Changes count subsequent plan intervals. R counts recency bands through 30, 60 and older days. F counts thresholds 1/3/6 and M counts 1/20000/40000 cents. No purchase takes priority over lapsed (>60 days), champion (sum at least 8), then regular. Change segment() and boundary tests together and bump VERSION for feature changes.

For training use list(training(db, "2026-01-01", DATES)) before closing the connection in audit_gold.py. Split January and April for fitting, July for validation and October for final testing. Outcomes identify sampled customers only after scoring features exist. Do not use this sampled set as the operational contact population.

### Interview practice continued
5. What is grain? The set of keys defining one record, here a customer and cutoff.
6. Why store cents? Integer addition avoids binary rounding drift in reconciliation.
7. Why separate unresolved revenue? Finance needs total sales even when attribution is unsafe.
8. What causes fanout? Multiple payment rows joined to one order can repeat its value.
9. How would retries change commerce? Aggregate successful settlements by order and reconcile refunds before joining.
10. Why distinguish pending from failed? An absent payment may arrive tomorrow.
11. Why use fixed RFM bands? They keep segment definitions comparable across refreshes.
12. Why keep null recency? Zero means a purchase today, which differs from never purchasing.
13. How is trend calculated? Subtract prior 30-day usage from recent 30-day usage.
14. Why exclude a 90-day-old event? Ages zero through 89 already cover 90 daily buckets.
15. What is an as-of join? Select only evidence available at the decision time.
16. Why check availability? Backdated transactions can otherwise leak into training.
17. Why wait 37 days? Allow 30 days for termination plus seven for reporting.
18. What is censoring? The complete outcome window has not yet been observed.
19. Why separate labels? Outcomes describe the future and must never enter predictors.
20. Why split chronologically? Future cohorts approximate later operational decisions.
21. Why isolate customers? Repeated identities can overstate generalization.
22. How do you verify retention? Compare labels independently with qualifying cancellation events.
23. How does a late correction affect SCD history? It can split intervals and move the previous end date.
24. Why track feature versions? A changed formula can invalidate an existing model.
25. What is training-serving skew? Scoring and fitting compute different representations of the same input.
26. How should nulls be imputed? Fit imputation on training rows and reuse the fitted transformation.
27. Why report PR-AUC? It emphasizes positive retrieval under class imbalance.
28. How should an outreach threshold be chosen? Compare validation precision and recall under a contact budget.
29. Why monitor segment mix? Sudden shifts may expose stale feeds or changed customer behavior.
30. How would Delta improve recovery? Transaction logs enable consistent table snapshots and replayable writes. Cross-table coordination still needs orchestration.
31. Why retain a baseline? It measures whether added model complexity produces useful lift.

## Rebuild retention-1
From the repository root run python model.py data/rebuild1. Use a new path on rerun because existing experiments are protected. Read evaluation.json inside that folder and compare the winner, threshold and confusion counts with the checked-in report. scores.csv contains only the October holdout, one row per customer, with risk, cutoff, threshold, model and flag. Only load locally generated trusted joblib files.

Trace cohorts → split → fit → select → metrics in model.py. To debug a changed result inspect training missingness, confirm feature order and verify the three customer sets are disjoint. To experiment change the validation budget and model version, preserve the old report and reserve fresh unseen data before making performance claims. See MODEL_CARD.md for interpretation. Optional python tracking.py expects the default data/retention-1 directory and a locally installed MLflow. Only payload extraction has been tested.

## Rebuild the serving release
Follow OPERATIONS.md to produce six CSVs. Trace serving.batch from features through model.score without outcome selection. Join labels afterwards on customer and cutoff. Compare portfolio.csv to controls.check and inspect segments.csv for allocation. To debug an inflated total check duplicate keys and filter to one snapshot before changing a measure. The release test deliberately adds one cent to exposure and expects rejection.

At Oct 1 2025, 20 of 505 eligible customers were flagged (3.96%). The same 20 flags appear in the 145-member held-out sample (13.79%). Earlier cohorts lack fresh behavior and include training customers. Never evaluate accuracy on the full snapshot or describe its score mix as real customer behavior. Review missing activity and the validation coverage assumption before using this policy. No contacts are made.

## Integration lab
Follow HANDOFF.md and keep the working directory at repository root. After ingesting into a disposable SQLite file, call silver.audit_identity(db, "2024-12-01") and again for "2025-01-01". Query SELECT cutoff, customer, reason FROM identity_history WHERE source='acct-0' ORDER BY revision. The initial unique email becomes a conflict. Repeat the latter cutoff and verify no duplicate decision appears. Evidence stores record IDs and availability. Restrict history access just like the identity bridge.

The optional spark_lake module takes a preconfigured local Spark session. Notebook 04 shows how to pass it as local_spark. The Bronze merge inserts unseen batch/feed/line keys and rejects a reused batch with a different digest. The Silver merge uses a separate directory per cutoff to preserve history. This trades extra storage for reproducible snapshots. It does not yet port all subscription corrections, identity rules or cursor recovery to Delta. If dependencies are missing, inspect the explicit skip and retain the open gate. See OPERATIONS.md for the future Azure sequence and recovery boundaries.
