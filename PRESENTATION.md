---
marp: true
paginate: true
---
# Customer 360
## Which customers should retention teams review first?
Synthetic subscription commerce • Offline engineering demonstration

**Decision** — rank customers for review and quantify the monthly subscription value associated with flags.

---
## 1 · Protect customer identity
11 feeds contain conflicting accounts, delayed orders and invalid values.

- Preserve raw inputs and isolate 12 invalid rows.
- Resolve 755 of 775 non-anchor identifiers correctly.
- Withhold 20 contradictory links and reconcile their revenue separately.

**Demo** — python evaluate_lake.py

---
## 2 · Build a time-safe customer view
One profile per customer per cutoff. Use only visible observations and 90 days of history.

Measure payments, recency, engagement trends and plan changes. Wait 37 days before evaluating a 30-day outcome.

**Demo** — notebook 07 compares score eligibility with sample maturity.

---
## 3 · Choose an outreach policy
Fit on 290 customers, choose the rule on 145 July customers and test on 145 October customers.

| October | Logistic | Tree |
|---|---:|---:|
| Flags | 20 | 26 |
| Churners identified | 6 | 8 |
| Average precision | 0.356 | 0.322 |

July precision favored logistic regression. October exposed 17 missed churners.

---
## 4 · Quantify exposure
**20 of 505** eligible profiles flagged. Their monthly subscriptions total **290 of 8,575** synthetic currency units.

Exposure is not a forecast of lost revenue. Older cohorts have stale histories. Review calibration and coverage before testing an intervention.

**Demo** — notebook 10 and portfolio.csv

---
## 5 · What is ready?
Run bash verify.sh to reproduce the Python and SQLite release and reject a one-cent error.

Native Spark, Delta and MLflow verification remains open. Azure and Power BI artifacts describe a future deployment. No production data, customer contacts or cloud provisioning.
