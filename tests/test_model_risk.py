import unittest
from heston import paths
from experiments.heston_variance_hedge import hedge_path, STRATEGIES
from experiments.model_risk import BASE, SCENARIOS, stress


class ModelRiskTests(unittest.TestCase):
    def test_identical_market_model(self):
        history=next(paths(count=1,steps=8))
        self.assertEqual(hedge_path(history,**BASE),hedge_path(history,market_model=BASE,**BASE))

    def test_market_prices_and_fixed_bs_invariant(self):
        model=SCENARIOS["correlation_shift"]
        h=next(paths(count=1,steps=8,**model))
        a,fa,_=hedge_path(h,cost=.001,**model)
        b,fb,_=hedge_path(h,cost=.001,market_model=model,**BASE)
        self.assertAlmostEqual(a["fixed_bs_delta"],b["fixed_bs_delta"],places=10)
        self.assertAlmostEqual(fa["fixed_bs_delta"],fb["fixed_bs_delta"],places=10)
        self.assertNotAlmostEqual(a["heston_delta_variance"],b["heston_delta_variance"],places=5)

    def test_wrong_model_cost_ledger(self):
        model=SCENARIOS["high_vol_of_vol"]
        h=next(paths(count=1,steps=8,**model))
        a,_,_=hedge_path(h,cost=0,market_model=model,**BASE)
        b,fees,_=hedge_path(h,cost=.001,market_model=model,**BASE)
        for name in STRATEGIES:
            self.assertAlmostEqual(a[name]-b[name],fees[name],places=9)

    def test_stress_pairing(self):
        a=stress(count=3,simulation_steps=8,hedge_steps=4,seed=11)
        self.assertEqual(a,stress(count=3,simulation_steps=8,hedge_steps=4,seed=11))
        self.assertEqual(len(a),3*2*len(STRATEGIES))
        for row in a:
            if row["policy"]=="oracle" or row["strategy"]=="fixed_bs_delta" or row["scenario"]=="reference":
                self.assertAlmostEqual(row["paired_mse_change_vs_oracle"],0,places=10)

    def test_invalid_grid(self):
        with self.assertRaises(ValueError):
            stress(count=3,simulation_steps=8,hedge_steps=3)


if __name__=="__main__":
    unittest.main()
