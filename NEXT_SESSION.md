# Shared queue for both runs
Fetch main and read AGENTS.md, PROJECT_STATUS.md and this file before acting. Compare git log against the roadmap. Continue from the first unverified gate.
Dec 12 23:30 IST targets gates 3–4. Check local Spark, Delta jars and wheel caches first. If unavailable, implement and test portable behavior separately and leave Delta gates open. Never download at runtime.
1. Verify manifest and allowlist feeds to exclude truth.
2. Implement immutable batch storage and replay audit to avoid duplicates.
3. Route contract rejects and reconcile all counts.
4. Commit watermarks only after successful writes. Inject failures and exercise backfills.
5. Specify parameterized ADF dependencies, retries and failure paths.
6. Resolve aliases with dated evidence, abstain on conflicts and measure against truth.
7. Implement Silver history corrections with PySpark Delta and rerun tests where available.
Keep the complete original brief as scope. Final handoff requires all section 19 items including 30+ answered interview questions.
