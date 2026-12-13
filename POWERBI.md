# Customer Intelligence · import design
Load customer360.csv as Snapshot or import dbo.Customer360 from a reviewed serverless release. Set customer and segment to text, cutoff to date, active, flagged, churn, spend, mrr and sessions to whole numbers (nullable), risk to decimal. Preserve blanks. Derive distinct Date, Customer, Segment and Country dimensions from the snapshot, mapping missing country to Unknown. Each key filters Snapshot one-to-many, single direction. Use a required single-select Date[cutoff] slicer. Customer is a pseudonym. Restrict detail access to retention analysts. For historical cohort charts import dbo.Cohorts separately with only a Date relationship and no customer filters.

## Rules
One row per customer at one cutoff. Total includes inactive profiles. Active means a positive current subscription without known cancellation. Churn is the fraction of labelled members terminating in 30 days and retention is its complement. Revenue is cumulative attributed paid orders. Observed CLV is mean realized lifetime spend per visible customer, identical here to cumulative revenue per customer. It excludes margin and future value. MRR uses current plans. ARPU divides it by active count. High risk requires flag 1. Exposure is flagged MRR, with no assumed loss probability. Engagement is mean sessions during days 0–89. Segment performance is paid revenue share across selected segments.

## Six pages
1. Executive — date header, customer and MRR cards, segment share bars, exposure callout.
2. Demographics — country by segment matrix including Unknown, drill to customer summaries.
3. Revenue and retention — MRR, ARPU and observed CLV cards plus cohort retention line with sample sizes.
4. Engagement — mean sessions by segment and country, zero-session counts and coverage note.
5. Risk — probability histogram, flagged count and exposure, restricted drill-through. Show unscored separately.
6. Monitoring — load evaluation.json test metrics and audit counts as disconnected release tables. Compare calibration bins, quarantine, coverage and duplicate counts against release controls.

Use navy headers, teal actuals and amber exceptions with text labels. Display cutoff, model and cohort denominator. Never mix snapshots in additive cards. Compare Desktop totals to portfolio.csv before release. Local reference for Oct 1 2025 is 600 customers, 505 active, 8575 MRR, 20 flags, 290 exposure, 145 labelled and 84.14% retention. Desktop and DAX execution pending.
