CREATE UNIQUE INDEX profile_key ON profile(customer,cutoff);
CREATE UNIQUE INDEX score_key ON scores(customer,cutoff);
CREATE UNIQUE INDEX outcome_key ON outcomes(customer,cutoff);
CREATE VIEW customer360 AS
SELECT p.*, s.risk,s.flagged,s.model,s.threshold,s.feature_version,o.churn
FROM profile p LEFT JOIN scores s USING(customer,cutoff)
LEFT JOIN outcomes o USING(customer,cutoff);
CREATE VIEW portfolio AS
SELECT cutoff, count(*) customers,sum(active) active_customers,
 sum(spend) paid_cents,avg(spend) historical_clv_cents,
 sum(mrr) mrr_cents,1.0*sum(mrr)/nullif(sum(active),0) arpu_cents,
 count(risk) scored,coalesce(sum(flagged),0) high_risk,
 sum(case when flagged=1 then mrr else 0 end) risk_cents,
 avg(sessions) engagement,count(churn) mature,avg(churn) churn_rate,
 1.0-avg(churn) retention
FROM customer360 GROUP BY cutoff;
CREATE VIEW segments AS SELECT cutoff,segment,count(*) customers,sum(spend) paid_cents
FROM customer360 GROUP BY cutoff,segment;
CREATE VIEW distribution AS SELECT cutoff,flagged,count(*) customers FROM customer360
GROUP BY cutoff,flagged;
