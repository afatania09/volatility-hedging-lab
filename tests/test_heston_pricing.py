import unittest
from heston_pricing import call_price, delta_variance
from pricing import price_greeks

class HestonPricingTests(unittest.TestCase):
    def test_constant_variance(self):
        self.assertAlmostEqual(call_price(xi=0),price_greeks(100,100,1,.03,.2)["price"],places=10)
    def test_reference(self):
        # Standard Heston benchmark: S=K=100, r=5%, T=1, v=theta=.04,
        # kappa=2, xi=.3, rho=-.7.
        self.assertAlmostEqual(call_price(r=.05),10.394218565,places=5)
    def test_quadrature(self):
        self.assertAlmostEqual(call_price(upper=100,nodes=1024),call_price(upper=150,nodes=2048),places=5)
    def test_delta_limit(self):
        delta,_=delta_variance(xi=0)
        self.assertAlmostEqual(delta,price_greeks(100,100,1,.03,.2)["delta"],places=6)
