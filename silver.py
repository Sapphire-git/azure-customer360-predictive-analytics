"""Point-in-time reference transformations on accepted Bronze records."""
import json
from collections import defaultdict


def snapshot(db, cutoff):
    latest = {}
    for feed, payload in db.execute("SELECT feed,payload FROM accepted"):
        row = json.loads(payload)
        if row["available"] <= cutoff:
            key = feed, row["id"]
            value = row["available"], payload
            if key in latest and latest[key][0] == value[0] and latest[key] != value:
                raise ValueError("ambiguous revision")
            latest[key] = max(value, latest.get(key, value))
    feeds = defaultdict(list)
    for (feed, _), (_, payload) in sorted(latest.items()):
        row = json.loads(payload)
        if "email" in row:
            row["email"] = row["email"].strip().casefold()
        feeds[feed].append(row)
    return feeds


def resolve(feeds):
    anchors, evidence = defaultdict(set), defaultdict(set)
    for row in feeds["crm"] + feeds["accounts"]:
        source, email = row["source"], row["email"]
        evidence[source].add(email)
        if source.startswith("C") and row in feeds["crm"]:
            anchors[email].add(source)
    decisions = {}
    for source, emails in evidence.items():
        candidates = set().union(*(anchors[e] for e in emails))
        if len(emails) > 1 or len(candidates) > 1:
            decisions[source] = None, "conflict"
        elif candidates:
            decisions[source] = min(candidates), "unique email"
        else:
            decisions[source] = None, "unmatched"
    return decisions


def customers(feeds, decisions):
    """Prefer the authoritative CRM then latest non-null alias country."""
    grouped = defaultdict(list)
    for row in feeds["crm"]:
        canonical = decisions[row["source"]][0]
        if canonical:
            grouped[canonical].append(row)
    result = {}
    for key, group in grouped.items():
        group.sort(key=lambda r: (r["source"] == key, r["day"], r["id"]), reverse=True)
        result[key] = dict(country=next((r["country"] for r in group if r["country"]), None),
                           joined=min(r["day"] for r in group))
    return result


def history(rows):
    """Rebuild affected accounts from the full visible subscription snapshot."""
    grouped = defaultdict(dict)
    for row in rows:
        days = grouped[row["account"]]
        day = row["day"]
        if day not in days or (row["available"], row["id"]) > (days[day]["available"], days[day]["id"]):
            days[day] = row
    for account, days in sorted(grouped.items()):
        dates = sorted(days)
        for start, end in zip(dates, dates[1:] + [None]):
            yield dict(days[start], valid_to=end)


def audit_identity(db, cutoff):
    """Append changed decisions only, preserving prior same-day revisions."""
    feeds = snapshot(db, cutoff)
    decisions = resolve(feeds)
    evidence = defaultdict(list)
    for row in feeds["crm"] + feeds["accounts"]:
        evidence[row["source"]].append((row["id"], row["available"]))
    with db:
        db.execute("""CREATE TABLE IF NOT EXISTS identity_history(
          revision INTEGER PRIMARY KEY, cutoff TEXT, source TEXT, customer TEXT,
          reason TEXT, evidence TEXT, recorded TEXT DEFAULT CURRENT_TIMESTAMP)""")
        db.execute("""CREATE INDEX IF NOT EXISTS decisions_by_source ON
                      identity_history(cutoff,source,revision)""")
        for source, (customer, reason) in sorted(decisions.items()):
            key = cutoff, source
            value = customer, reason, json.dumps(sorted(evidence[source]))
            last = db.execute("""SELECT customer,reason,evidence FROM identity_history
                WHERE cutoff=? AND source=? ORDER BY revision DESC LIMIT 1""", key).fetchone()
            if last != value:
                db.execute("""INSERT INTO identity_history(cutoff,source,customer,reason,evidence)
                              VALUES(?,?,?,?,?)""", key + value)
    return decisions
