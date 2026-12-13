"""Customer-day marts from contract-valid Silver snapshots. Money in cents."""
from collections import defaultdict, Counter
from datetime import date
from silver import customers, history, resolve, snapshot


def age(end, start):
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


def commerce(feeds, links):
    """One payment per order in v1. Never multiply revenue on a broken join."""
    payments = {}
    for p in feeds["payments"]:
        if p["order"] in payments:
            raise ValueError("multiple payment attempts outside v1")
        payments[p["order"]] = p
    sales, excluded = defaultdict(list), Counter()
    for row in feeds["orders"]:
        p = payments.get(row["id"])
        cid = links.get(row["source"], (None,))[0]
        if not p:
            excluded["pending"] += 1
        elif p["source"] != row["source"] or row["account"] != row["source"]:
            excluded["mismatch"] += 1
        elif not cid:
            excluded["unresolved_" + p["status"]] += row["cents"]
        else:
            sales[cid].append((row, p["status"]))
    return sales, excluded


def transactions(rows, cutoff):
    paid = [r for r, status in rows if status == "paid"]
    cents = sum(r["cents"] for r in paid)
    return dict(spend=cents, purchases=len(paid), average=cents / len(paid) if paid else 0,
                recency=min((age(cutoff, r["day"]) for r in paid), default=None),
                failures=len(rows) - len(paid))
