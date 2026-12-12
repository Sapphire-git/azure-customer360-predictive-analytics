"""Common envelope plus feed-specific required fields. Times are UTC days."""
from datetime import date

FIELDS = {
    "crm": "email country",
    "accounts": "account email",
    "subscriptions": "account plan monthly_cents",
    "orders": "account cents",
    "payments": "order status",
    "usage": "minutes",
    "engagement": "channel sessions",
    "campaigns": "campaign opened",
    "feedback": "rating",
    "cancellations": "account reason",
    "outcomes": "churn",
}
NUMERIC = set("monthly_cents cents minutes sessions opened rating churn".split())


def errors(feed, row):
    required = set(FIELDS[feed].split()) | {"id", "source", "day", "available", "version"}
    if feed == "crm" and row.get("version") == 2:
        required.add("locale")
    elif row.get("version") != 1:
        return ["unsupported schema"]
    issues = sorted(set(row) ^ required)
    for key in required.intersection(row):
        value = row[key]
        if key == "country" and value is None:
            continue
        if key in NUMERIC or key == "version":
            if type(value) is not int or value < 0:
                issues.append(key)
        elif not isinstance(value, str) or not value.strip():
            issues.append(key)
    if issues:
        return issues
    try:
        if date.fromisoformat(row["available"]) < date.fromisoformat(row["day"]):
            return ["negative delay"]
    except ValueError:
        return ["date"]
    for key, choices in {"rating": range(1, 6), "opened": (0, 1), "churn": (0, 1),
                         "status": ("failed", "paid"), "channel": ("web", "app")}.items():
        if key in row and row[key] not in choices:
            return [key]
    return []
