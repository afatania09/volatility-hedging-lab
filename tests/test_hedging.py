import unittest
from hedging import simulate

class HedgingTests(unittest.TestCase):
    def test_reproducibility(self):
        self.assertEqual(simulate(paths=10,steps=12),simulate(paths=10,steps=12))

    def test_costs_reduce_each_path_pnl(self):
        a=simulate(paths=30,steps=12,cost=0)
        b=simulate(paths=30,steps=12,cost=.001)
        self.assertTrue(all(x>y for x,y in zip(a,b)))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            simulate(steps=0)
