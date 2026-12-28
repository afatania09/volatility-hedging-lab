import unittest
from experiments.heston_variance_hedge import quotes, hedge_path, experiment, STRATEGIES
from heston_pricing import call_price, delta_variance
from heston import paths


class HestonVarianceHedgeTests(unittest.TestCase):
    def test_fourier_greeks(self):
        for k in (90.,110.):
            p,d,g = quotes(100.,.04,.5,(k,),nodes=1024)[0]
            reference = dict(s=100.,v=.04,t=.5,k=k,nodes=1024,upper=200.)
            rd,rg = delta_variance(**reference)
            self.assertAlmostEqual(p,call_price(**reference),places=9)
            self.assertAlmostEqual(d,rd,places=6)
            self.assertAlmostEqual(g,rg,places=5)

    def test_short_dated_low_variance(self):
        # Regression for a simulated state where the fixed cutoff failed.
        args=(120.26999803515767,.0018779197336435864,1/24,(100.,110.))
        a,b=quotes(*args,nodes=256),quotes(*args,nodes=512)
        for left,right in zip(a,b):
            for x,y in zip(left,right):
                self.assertAlmostEqual(x,y,places=5)

    def test_cost_accounting(self):
        history=next(paths(count=1,steps=8,seed=19))
        gross,_,_=hedge_path(history,cost=0)
        net,fees,_=hedge_path(history,cost=.001)
        for name in STRATEGIES:
            self.assertGreater(fees[name],0)
            self.assertAlmostEqual(gross[name]-net[name],fees[name],places=9)

    def test_constant_variance_delta_agreement(self):
        history=next(paths(count=1,steps=8,xi=0,seed=19))
        pnl,_,_=hedge_path(history,xi=0)
        self.assertAlmostEqual(pnl["fixed_bs_delta"],pnl["heston_delta"],places=9)

    def test_paired_repeatability(self):
        a=experiment(count=3,steps=4,seed=8)
        self.assertEqual(a,experiment(count=3,steps=4,seed=8))
        self.assertEqual(a[0]["paired_mse_difference"],0)
        self.assertEqual({r["strategy"] for r in a},set(STRATEGIES))


if __name__ == "__main__":
    unittest.main()
