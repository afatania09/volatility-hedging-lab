import unittest
from heston import paths
from experiments.heston_hedging import hedge, experiment

class HestonHedgingTests(unittest.TestCase):
    def test_constant_variance_equivalence(self):
        for p in paths(xi=0,count=4,steps=12):
            self.assertAlmostEqual(hedge(p),hedge(p,adaptive=True),places=10)
    def test_costs(self):
        p=next(paths(count=1,steps=12))
        for adaptive in (False,True):
            self.assertGreater(hedge(p,adaptive=adaptive),hedge(p,cost=.001,adaptive=adaptive))
    def test_experiment(self):
        rows=experiment(3,7)
        self.assertEqual(len(rows),9)
        self.assertTrue(all(abs(r["paired_mean_difference"])<1e-10 for r in rows if r["xi"]==0))
