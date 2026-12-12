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
