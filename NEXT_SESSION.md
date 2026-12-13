# Shared queue • Dec 13 09:30 IST
Fetch main, read AGENTS.md and PROJECT_STATUS.md, verify history and run both audits and unittest discovery. Check offline dependency caches. Carry gates 3–4 forward including ADF controls, persistent identity decisions and PySpark/Delta tests.
1. Build reproducible training frame from features.training and audit_gold.DATES. Check missingness and isolate Jan+Apr / July / October.
2. Fit train-only preprocessing and prior baseline to measure lift.
3. Compare logistic regression and shallow tree with fixed seeds for interpretability.
4. Select threshold on July under explicit contact constraints. Freeze before October.
5. Report held-out metrics, calibration, confusion and explanations.
6. Version model, local MLflow if installed, model card and drift plan. Keep unsupported runtime gate open.
7. Produce executable notebooks and update handoff. Preserve all section 19 scope. Guide has 31 answers.
