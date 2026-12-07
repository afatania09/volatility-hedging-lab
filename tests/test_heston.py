import unittest
from heston import paths

class HestonTests(unittest.TestCase):
    def test_constant_variance(self):
        p=next(paths(v0=.04,theta=.04,xi=0,steps=12,count=1))
        self.assertEqual(len(p),13)
        self.assertTrue(all(v==.04 for _,v in p))
    def test_positive_states(self):
        for p in paths(xi=1.,steps=12,count=10):
            self.assertTrue(all(s>0 and v>=0 for s,v in p))
    def test_reproducibility(self):
        self.assertEqual(list(paths(count=2,steps=12)),list(paths(count=2,steps=12)))
