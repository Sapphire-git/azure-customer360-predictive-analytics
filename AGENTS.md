# Shared development protocol
Both schedules start with git fetch origin, git status, git log and a read of this file, PROJECT_STATUS.md and NEXT_SESSION.md. Work from current origin/main in a clean tree. Preserve unrelated edits. Use a separate worktree if needed. Claim no phase on elapsed time. Run python -m unittest discover -v and relevant integration checks before each commit. Record results and next gates in the continuity files. Fetch again before publishing. If main moved, reconcile on a fresh branch and retest. Push fast-forward only and compare remote SHA. Never force push.
Synthetic inputs only. No network in workloads, paid services, deployments, secrets or generated data in Git. Use GitHub for source sync only. Keep cloud designs disabled. Require a fresh clone with every mandatory offline gate passing before completion.
Use evaluate_lake.py to check replay and identity before changing downstream grains.
Run python audit_gold.py before model changes. Keep churn, identifiers and computed timestamps outside COLUMNS.
Keep October holdout separate. Use fresh ignored data/ directories for model runs.
Run bash verify.sh before handoff. It tests local serving, not cloud deployment or missing runtime gates.
Run python check_notebooks.py separately from verify.sh. Inspect native skips and preserve explicit acceptance gaps.
