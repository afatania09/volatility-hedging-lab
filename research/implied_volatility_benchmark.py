"""Independent European call implied-volatility benchmark (standard library only)."""
import math

def call_price(spot, strike, maturity, rate, volatility):
    if not all(math.isfinite(x) for x in (spot,strike,maturity,rate,volatility)):
        raise ValueError("Inputs must be finite")
    if min(spot,strike,maturity)<=0 or volatility<0:
        raise ValueError("Positive spot, strike and maturity; nonnegative volatility required")
    discounted = strike * math.exp(-rate*maturity)
    if volatility == 0:
        return max(spot-discounted,0.0)
    scale = volatility*math.sqrt(maturity)
    d1 = (math.log(spot/strike)+rate*maturity)/scale + scale/2
    d2 = d1-scale
    cdf = lambda x: 0.5*math.erfc(-x/math.sqrt(2))
    return spot*cdf(d1)-discounted*cdf(d2)

def implied_volatility(price, spot, strike, maturity, rate, tolerance=1e-10):
    """Invert a European call using bracketed bisection; no dividends."""
    lower = call_price(spot,strike,maturity,rate,0)
    if not math.isfinite(price) or not math.isfinite(tolerance) or tolerance<=0:
        raise ValueError("Invalid price or tolerance")
    if price<lower or price>=spot:
        raise ValueError("Price outside finite-volatility no-arbitrage bounds")
    if price==lower:
        return 0.0
    lo,hi=0.0,1.0
    while call_price(spot,strike,maturity,rate,hi)<price:
        hi*=2
        if hi>1024:
            raise ValueError("Unable to bracket implied volatility")
    for _ in range(200):
        mid=(lo+hi)/2
        if hi-lo<=tolerance:
            return mid
        if call_price(spot,strike,maturity,rate,mid)<price:
            lo=mid
        else:
            hi=mid
    raise RuntimeError("Bisection did not converge")

def self_check():
    for strike in (80,100,120):
        for maturity in (0.25,1.0,2.0):
            for vol in (0.2,0.4,0.8):
                price=call_price(100,strike,maturity,0.03,vol)
                recovered=implied_volatility(price,100,strike,maturity,0.03)
                assert abs(recovered-vol)<1e-7
    assert implied_volatility(0,100,120,1,0)==0
    for bad in (-1,100):
        try:
            implied_volatility(bad,100,100,1,0)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid price accepted")

if __name__ == "__main__":
    self_check()
    print("Implied volatility benchmark self-checks passed")
