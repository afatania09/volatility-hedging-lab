"""Paired Heston-path comparison; state-dependent BS is not Heston delta."""
import argparse
import csv
import math
import statistics
from heston import paths
from pricing import price_greeks

def hedge(history, k=100., r=.03, t=1., implied=.2, cost=0., adaptive=False):
    n=len(history)-1
    dt=t/n
    s,v=history[0]
    premium=price_greeks(s,k,t,r,implied)["price"]
    vol=max(math.sqrt(v),.0001) if adaptive else implied
    shares=-price_greeks(s,k,t,r,vol)["delta"]
    cash=-premium-shares*s-cost*abs(shares)*s
    for j,(s,v) in enumerate(history[1:],1):
        cash*=math.exp(r*dt)
        if j<n:
            vol=max(math.sqrt(v),.0001) if adaptive else implied
            target=-price_greeks(s,k,t-j*dt,r,vol)["delta"]
            trade=target-shares
            cash-=trade*s+cost*abs(trade)*s
            shares=target
    return math.exp(-r*t)*(cash+shares*s-cost*abs(shares)*s+max(s-k,0))

def experiment(count=2000,seed=42):
    rows=[]
    for xi in (0.,.3,.6):
        samples={c:[] for c in (0.,.0005,.001)}
        for history in paths(xi=xi,count=count,seed=seed):
            for c in samples:
                a=hedge(history,cost=c)
                b=hedge(history,cost=c,adaptive=True)
                samples[c].append((a,b))
        for c,pairs in samples.items():
            a,b=zip(*pairs)
            diff=[y-x for x,y in pairs]
            rows.append(dict(xi=xi,cost=c,count=count,seed=seed,
                fixed_mean=statistics.mean(a),adaptive_mean=statistics.mean(b),
                fixed_sd=statistics.stdev(a),adaptive_sd=statistics.stdev(b),
                paired_mean_difference=statistics.mean(diff),
                paired_se=statistics.stdev(diff)/math.sqrt(count)))
    return rows

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--paths",type=int,default=2000)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--output",default="heston_hedging.csv")
    a=p.parse_args()
    if a.paths<2: p.error("at least two paths required")
    rows=experiment(a.paths,a.seed)
    with open(a.output,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
