import unittest
from gold import commerce, transactions


class Gold(unittest.TestCase):
    def test_money(self):
        feeds = dict(orders=[dict(id=i, account=s, source=s, cents=100, day="2025-01-01")
                             for i,s in enumerate("aabb")],
                     payments=[dict(order=i, source=s, status=status)
                               for i,s,status in [(0,"a","paid"),(1,"a","failed"),(2,"b","paid")]])
        sales, errors = commerce(feeds, {"a":("C",)})
        self.assertEqual(errors, dict(unresolved_paid=100, pending=1))
        self.assertEqual(transactions(sales["C"], "2025-01-03"),
                         dict(spend=100, purchases=1, average=100, recency=2, failures=1))
        feeds["payments"] *= 2
        with self.assertRaises(ValueError):
            commerce(feeds, {})

    def test_behavior(self):
        from gold import engagement, segment
        events = [dict(day=d, minutes=10) for d in ("2025-01-01","2025-03-02","2025-03-03")]
        self.assertEqual(engagement(events, "2025-04-01"),
                         dict(sessions=0, minutes=10, trend=0, inactive_days=29))
        for days, label in [(30,"champion"),(61,"lapsed"),(None,"no purchase")]:
            self.assertEqual(segment(dict(recency=days, purchases=6 if days else 0,
                                          spend=40000))["segment"], label)
