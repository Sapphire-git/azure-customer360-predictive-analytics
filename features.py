"""Feature contract v1. UTC calendar days, inclusive cutoff."""
from datetime import datetime, timezone
from gold import profiles, age
from silver import snapshot

VERSION = "v1"
LINEAGE = {
    "crm": "tenure",
    "orders+payments": "spend purchases average failures recency share r f m",
    "usage+engagement": "sessions minutes trend inactive_days",
    "subscriptions": "mrr changes",
}
COLUMNS = tuple(" ".join(LINEAGE.values()).split())


def features(db, cutoff):
    rows, _ = profiles(db, cutoff)
    stamp = datetime.now(timezone.utc).isoformat()
    return {cid: dict(customer=cid, cutoff=cutoff, version=VERSION, computed=stamp,
                      values={k: row[k] for k in COLUMNS})
            for cid, row in rows.items() if row["active"] and row["tenure"] >= 90}


def training(db, observed, cutoffs):
    """Outcomes define sampled cohort membership only after feature computation."""
    labels = snapshot(db, observed)["outcomes"]
    seen = set()
    for cutoff in sorted(set(cutoffs)):
        if age(observed, cutoff) < 37:
            continue
        pool = features(db, cutoff)
        feeds = snapshot(db, cutoff)
        from silver import resolve
        links = resolve(feeds)
        for label in labels:
            if label["day"] != cutoff:
                continue
            cid = links.get(label["source"], (None,))[0]
            if cid not in pool:
                continue
            if cid in seen:
                raise ValueError("customer repeated across evaluation cohorts")
            seen.add(cid)
            yield dict(pool[cid], churn=label["churn"])


def retention(rows):
    from collections import Counter
    counts = Counter((r["cutoff"], r["churn"]) for r in rows)
    for day in sorted({day for day, _ in counts}):
        retained, churn = counts[day,0], counts[day,1]
        yield dict(cutoff=day, eligible=retained+churn, churn=churn,
                   retained=retained, rate=retained/(retained+churn))
