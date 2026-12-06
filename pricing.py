"""European Black–Scholes benchmarks (no dividends)."""
from math import erf, exp, log, pi, sqrt, isfinite

def _cdf(x):
    return 0.5 * (1 + erf(x / sqrt(2)))

def price_greeks(s, k, t, r, sigma, kind="call"):
    """Return price, delta, gamma and vega per unit volatility."""
    if not all(isfinite(x) for x in (s,k,t,r,sigma)) or min(s,k,t,sigma)<=0:
        raise ValueError("Positive finite spot, strike, maturity and volatility required")
    if kind not in ("call","put"):
        raise ValueError("kind must be call or put")
    d1=(log(s/k)+(r+sigma*sigma/2)*t)/(sigma*sqrt(t))
    d2=d1-sigma*sqrt(t)
    pdf=exp(-d1*d1/2)/sqrt(2*pi)
    discount=exp(-r*t)
    if kind=="call":
        price=s*_cdf(d1)-k*discount*_cdf(d2)
        delta=_cdf(d1)
    else:
        price=k*discount*_cdf(-d2)-s*_cdf(-d1)
        delta=_cdf(d1)-1
    return {"price":price,"delta":delta,"gamma":pdf/(s*sigma*sqrt(t)),
            "vega":s*pdf*sqrt(t)}
