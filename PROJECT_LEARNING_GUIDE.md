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
