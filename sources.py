"""Synthetic subscription cohorts. Restrict truth and outcomes to evaluation."""
from datetime import date, timedelta
from random import Random
from contracts import FIELDS


def generate(size=600, seed=360):
    rng = Random(seed)
    feeds = {name: [] for name in FIELDS}
    truth = {}
    for i in range(size):
        cutoff = date(2025, 1 + 3 * (i % 4), 1)
        crm, account = f"C{i:05}", f"acct-{i}"
        email = f"user{i}@example.invalid"
        truth[crm] = truth[account] = crm

        def emit(feed, offset, source=account, delay=0, version=1, **fields):
            key = f"{feed}-{len(feeds[feed])}"
            day = cutoff + timedelta(days=offset)
            feeds[feed].append(dict(id=key, source=source, day=str(day),
                                     available=str(day + timedelta(days=delay)),
                                     version=version, **fields))
            return key

        start = -rng.randint(100, 720)
        country = rng.choice(["IN", "IN", "US", "GB", "DE"]) if i % 9 else None
        emit("crm", start, crm, email=email, country=country)
        emit("accounts", start, account=account, email=email)
        if i % 5 == 0:
            alias = f"legacy-{i}"
            truth[alias] = crm
            emit("crm", -45, alias, email=f" {email.upper()} ", country=country,
                 version=2, locale="en")
        if i % 11 == 0:
            extra = account + "-alt"
            truth[extra] = crm
            emit("accounts", -60, extra, account=extra, email=email)
        if i % 31 == 0:
            emit("accounts", -15, account=account, email=f"user{i+1}@example.invalid")
        premium = rng.random() < .3
        emit("subscriptions", start, account=account, plan="plus" if premium else "basic",
             monthly_cents=2500 if premium else 1000)
        if not premium and i % 4 == 0:
            emit("subscriptions", -30, account=account, plan="plus", monthly_cents=2500)
    return feeds, truth
