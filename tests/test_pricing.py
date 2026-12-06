import unittest
from math import exp
from pricing import price_greeks

class PricingTests(unittest.TestCase):
    def test_reference(self):
        c=price_greeks(100,100,1,.05,.2)
        self.assertAlmostEqual(c["price"],10.4505835722,places=8)
        self.assertAlmostEqual(c["delta"],.6368306512,places=8)

    def test_parity(self):
        c=price_greeks(100,105,1,.03,.25)
        p=price_greeks(100,105,1,.03,.25,"put")
        self.assertAlmostEqual(c["price"]-p["price"],100-105*exp(-.03))
        self.assertAlmostEqual(c["delta"]-p["delta"],1)

    def test_finite_differences(self):
        for kind in ("call","put"):
            s,k,t,r,v=100,105,.7,.03,.25
            h=.01
            f=lambda x,y: price_greeks(x,k,t,r,y,kind)["price"]
            g=price_greeks(s,k,t,r,v,kind)
            self.assertAlmostEqual(g["delta"],(f(s+h,v)-f(s-h,v))/(2*h),places=6)
            self.assertAlmostEqual(g["gamma"],(f(s+h,v)-2*f(s,v)+f(s-h,v))/h**2,places=6)
            e=.00001
            self.assertAlmostEqual(g["vega"],(f(s,v+e)-f(s,v-e))/(2*e),places=5)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            price_greeks(100,100,0,.05,.2)

if __name__=="__main__":
    unittest.main()
