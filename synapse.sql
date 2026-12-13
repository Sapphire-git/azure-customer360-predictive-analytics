-- Disabled template. Substitute a reviewed immutable release URL before manual use.
CREATE VIEW dbo.Customer360 AS
SELECT customer,cutoff,country,segment,active,spend,mrr,sessions,risk,flagged,model,threshold,feature_version,churn
FROM OPENROWSET(BULK 'https://ACCOUNT.dfs.core.windows.net/serving/RELEASE/customer360/*.parquet',
FORMAT='PARQUET') AS src;
GO
CREATE VIEW dbo.Cohorts AS
SELECT cutoff,COUNT_BIG(*) AS mature,SUM(CAST(churn AS bigint)) AS lost,
1.0-AVG(CAST(churn AS float)) AS retention
FROM OPENROWSET(BULK 'https://ACCOUNT.dfs.core.windows.net/serving/RELEASE/outcomes/*.parquet',
FORMAT='PARQUET') AS src GROUP BY cutoff;
GO
CREATE VIEW dbo.Segments AS
SELECT cutoff,segment,COUNT_BIG(*) AS customers,SUM(CAST(spend AS bigint))/100.0 AS revenue,
AVG(CAST(spend AS float))/100 AS observed_clv FROM dbo.Customer360 GROUP BY cutoff,segment;
GO
CREATE VIEW dbo.RiskDistribution AS
SELECT cutoff,flagged,COUNT_BIG(*) AS customers,SUM(CAST(mrr AS bigint))/100.0 AS monthly_value
FROM dbo.Customer360 GROUP BY cutoff,flagged;
GO
CREATE VIEW dbo.Scores AS
SELECT customer,cutoff,risk,flagged,model,threshold,feature_version FROM dbo.Customer360 WHERE risk IS NOT NULL;
GO
-- Reject release on duplicate keys or a mismatch with portfolio.csv totals.
SELECT customer,cutoff,COUNT_BIG(*) AS copies FROM dbo.Customer360
GROUP BY customer,cutoff HAVING COUNT_BIG(*)<>1;
SELECT cutoff,COUNT_BIG(*) AS customers,SUM(CAST(spend AS bigint)) AS paid_cents,
SUM(CAST(mrr AS bigint)) AS mrr_cents,COUNT_BIG(risk) AS scored
FROM dbo.Customer360 GROUP BY cutoff;
