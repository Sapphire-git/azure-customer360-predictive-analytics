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
