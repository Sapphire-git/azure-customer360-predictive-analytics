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


def engagement(events, cutoff):
    recent = prior = sessions = 0
    last = None
    for r in events:
        days = age(cutoff, r["day"])
        if 0 <= days < 90:
            last = min(last, days) if last is not None else days
            sessions += r.get("sessions", 0)
            if days < 30:
                recent += r.get("minutes", 0)
            elif days < 60:
                prior += r.get("minutes", 0)
    return dict(sessions=sessions, minutes=recent, trend=recent-prior, inactive_days=last)


def segment(row):
    days = row["recency"]
    r = 0 if days is None else 1 + int(days <= 60) + int(days <= 30)
    f = sum(row["purchases"] >= x for x in (1, 3, 6))
    m = sum(row["spend"] >= x for x in (1, 20000, 40000))
    group = ("no purchase" if not f else "lapsed" if r == 1 else
             "champion" if r + f + m >= 8 else "regular")
    return dict(r=r, f=f, m=m, segment=group)


def profiles(db, cutoff):
    feeds = snapshot(db, cutoff)
    links = resolve(feeds)
    sales, audit = commerce(feeds, links)
    groups = defaultdict(lambda: defaultdict(list))
    for feed in ("usage", "engagement", "cancellations", "subscriptions"):
        records = history(feeds[feed]) if feed == "subscriptions" else feeds[feed]
        for row in records:
            cid = links.get(row["source"], (None,))[0]
            if cid:
                groups[cid][feed].append(row)
    result = {}
    total = sum(transactions(rows, cutoff)["spend"] for rows in sales.values())
    for cid, crm in customers(feeds, links).items():
        g = groups[cid]
        plans = g["subscriptions"]
        current = [p for p in plans if p["valid_to"] is None and p["monthly_cents"] > 0]
        if len(current) > 1:
            raise ValueError("multiple concurrent plans outside v1")
        active = bool(current and not g["cancellations"])
        tx = transactions(sales.get(cid, []), cutoff)
        result[cid] = dict(**crm, **tx, **segment(tx), active=active, cutoff=cutoff,
                           tenure=age(cutoff, crm["joined"]), changes=max(0,len(plans)-1),
                           mrr=current[0]["monthly_cents"] if active else 0,
                           share=tx["spend"]/total if total else 0,
                           **engagement(g["usage"] + g["engagement"], cutoff))
    return result, audit
