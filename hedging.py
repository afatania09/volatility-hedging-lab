"""Simulate a long European option with a dynamically short delta hedge."""
from math import exp, sqrt, isfinite
from random import Random
from pricing import price_greeks

def simulate(s=100., k=100., t=1., r=.03, implied=.2, realised=.2,
             steps=252, paths=1000, cost=0., seed=42, kind="call", drift=None):
    """Return discounted terminal P&L samples; cost is proportional to notional."""
    initial=price_greeks(s,k,t,r,implied,kind)
    mu=r if drift is None else drift
    if not all(isfinite(x) for x in (realised,cost,mu)) or realised<0 or cost<0:
        raise ValueError("Invalid simulation parameters")
    if not isinstance(steps,int) or not isinstance(paths,int) or min(steps,paths)<1:
        raise ValueError("Positive integer steps and paths required")
    rng=Random(seed)
    dt=t/steps
    growth=exp(r*dt)
    result=[]
    for _ in range(paths):
        spot=s
        shares=-initial["delta"]
        cash=-initial["price"]-shares*spot-cost*abs(shares)*spot
        for j in range(1,steps+1):
            spot*=exp((mu-realised**2/2)*dt+realised*sqrt(dt)*rng.gauss(0,1))
            cash*=growth
            if j<steps:
                target=-price_greeks(spot,k,t-j*dt,r,implied,kind)["delta"]
                trade=target-shares
                cash-=trade*spot+cost*abs(trade)*spot
                shares=target
        payoff=max(spot-k,0) if kind=="call" else max(k-spot,0)
        result.append(exp(-r*t)*(cash+shares*spot-cost*abs(shares)*spot+payoff))
    return result
