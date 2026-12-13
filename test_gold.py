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
