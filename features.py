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
