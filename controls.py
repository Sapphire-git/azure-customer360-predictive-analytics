"""Release gate independent of the serving SQL. Fail closed on corrupt exports."""
from pathlib import Path
import pandas as pd
import math


def check(root):
    frame = pd.read_csv(root/"customer360.csv")
    scores = pd.read_csv(root/"scores.csv")
    summary = pd.read_csv(root/"portfolio.csv")
    keys = ["customer","cutoff"]
    if len(summary)!=1 or frame.cutoff.nunique()!=1 or frame.duplicated(keys).any():
        raise ValueError("snapshot grain")
    row = summary.iloc[0]
    if row.cutoff != frame.cutoff.iloc[0]:
        raise ValueError("cutoff")
    actual = frame[frame.risk.notna()]
    pd.testing.assert_frame_equal(actual[scores.columns].sort_values(keys).reset_index(drop=True),
                                  scores.sort_values(keys).reset_index(drop=True),check_dtype=False)
    if not scores.risk.between(0,1).all() or not (scores.flagged == (scores.risk>=scores.threshold)).all():
        raise ValueError("score policy")
    eligible = frame[(frame.active==1) & (frame.tenure>=90)]
    if set(actual.customer)!=set(eligible.customer):
        raise ValueError("eligibility")
    labels = pd.read_csv(root/"outcomes.csv")
    matched = labels[labels.cutoff==row.cutoff]
    if matched.duplicated(keys).any() or dict(zip(matched.customer,matched.churn)) != dict(
            zip(frame.dropna(subset=["churn"]).customer,frame.churn.dropna())):
        raise ValueError("label join")
    high = frame[frame.flagged==1]
    expected = dict(customers=len(frame),active_customers=len(frame[frame.active==1]),
                    paid_cents=sum(frame.spend),historical_clv_cents=frame.spend.mean(),
                    mrr_cents=sum(frame.mrr),arpu_cents=sum(frame.mrr)/sum(frame.active),
                    scored=len(scores),high_risk=len(high),risk_cents=sum(high.mrr),
                    engagement=frame.sessions.mean(),mature=len(matched),
                    churn_rate=matched.churn.mean(),retention=(matched.churn==0).mean())
    for key,value in expected.items():
        if not math.isclose(row[key],value):
            raise ValueError(key)
    return len(high)/len(scores)


if __name__=="__main__":
    import sys
    fraction = check(Path(sys.argv[1]))
    print("Portfolio reconciled. Flag fraction",fraction)
    if fraction > .2:
        raise SystemExit("Hold release for capacity review")
