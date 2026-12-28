import math
import unittest
from heston import paths
from experiments.hedge_grid import grid, subsample
from experiments.heston_variance_hedge import minimum_variance_stock_holding, hedge_path, STRATEGIES


class HedgeGridTests(unittest.TestCase):
    def test_covariance_minimizer(self):
        d,g,s,rho,xi=.6,25.,100.,-.7,.3
        h=minimum_variance_stock_holding(d,g,s,rho,xi)
        def local_var(z):
            return (d+z)**2*s*s+2*(d+z)*s*g*rho*xi+(g*xi)**2
        self.assertLess(local_var(h),local_var(-d))
        self.assertLess(local_var(h),local_var(h+.01))
        self.assertLess(local_var(h),local_var(h-.01))
        self.assertEqual(minimum_variance_stock_holding(d,g,s,0,xi),-d)

    def test_subsample(self):
        h=next(paths(count=1,steps=12))
        self.assertEqual(subsample(h,3),[h[0],h[4],h[8],h[12]])
        with self.assertRaises(ValueError):
            subsample(h,5)

    def test_grid_cost_and_repeatability(self):
        a=grid(count=3,simulation_steps=8,frequencies=(2,4),costs=(0.,.001),seed=7)
        self.assertEqual(a,grid(count=3,simulation_steps=8,frequencies=(2,4),costs=(0.,.001),seed=7))
        self.assertEqual(len(a),2*2*len(STRATEGIES))
        m={(r["hedge_steps"],r["strategy"],r["cost"]):r for r in a}
        for n in (2,4):
            for name in STRATEGIES:
                gross,net=m[n,name,0.],m[n,name,.001]
                self.assertAlmostEqual(gross["mean"]-net["mean"],net["mean_discounted_cost"],places=10)
                self.assertGreaterEqual(net["mean_discounted_turnover"],0.)
        self.assertEqual(m[2,"fixed_bs_delta",0.]["paired_mse_difference"],0.)

    def test_direct_cost_equivalence(self):
        h=next(paths(count=1,steps=8,seed=3))
        net,fee,_=hedge_path(h,cost=.001)
        direct,_,_=hedge_path(h,cost=.0005)
        for name in STRATEGIES:
            self.assertAlmostEqual(net[name]+fee[name]/2,direct[name],places=9)

    def test_constant_variance(self):
        h=next(paths(count=1,steps=8,xi=0))
        net,_,_=hedge_path(h,xi=0)
        self.assertAlmostEqual(net["heston_delta"],net["heston_min_variance"],places=10)


if __name__=="__main__":
    unittest.main()
