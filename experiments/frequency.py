"""Paired hedging experiment on a common fine GBM grid."""
import argparse
import csv
import math
import random
import statistics
from pricing import price_greeks

def experiment(paths=2000, seed=42):
    frequencies=(12,52,252,1008)
    # Least common multiple ensures exactly nested observation grids.
    fine=math.lcm(*frequencies)
    r=.03
    rng=random.Random(seed)
    rows=[]
    for realised in (.15,.2,.3):
        cases=[(n,c) for n in frequencies for c in (0.,.0001,.0005,.001)]
        samples={case:[] for case in cases}
        initial=price_greeks(100,100,1,r,.2)
        for _ in range(paths):
            # Aggregate independent fine-grid Gaussian increments into each hedge grid.
            increments=[rng.gauss(0,1)/math.sqrt(fine) for _ in range(fine)]
            for n in frequencies:
                stride=fine//n
                spot=100.
                shares=-initial["delta"]
                cash={c:-initial["price"]-shares*spot-c*abs(shares)*spot for c in (0.,.0001,.0005,.001)}
                for j in range(1,n+1):
                    dw=sum(increments[(j-1)*stride:j*stride])
                    spot*=math.exp((r-realised**2/2)/n+realised*dw)
                    for c in cash:
                        cash[c]*=math.exp(r/n)
                    if j<n:
                        target=-price_greeks(spot,100,1-j/n,r,.2)["delta"]
                        trade=target-shares
                        for c in cash:
                            cash[c]-=trade*spot+c*abs(trade)*spot
                        shares=target
                for c in cash:
                    samples[n,c].append(math.exp(-r)*(cash[c]+shares*spot-c*abs(shares)*spot+max(spot-100,0)))
        for (n,c),pnl in samples.items():
            mean=statistics.mean(pnl)
            sd=statistics.stdev(pnl)
            rows.append(dict(realised=realised,implied=.2,steps=n,cost=c,paths=paths,seed=seed,mean=mean,sd=sd,mean_se=sd/math.sqrt(paths),rmse=math.sqrt(statistics.mean(x*x for x in pnl)),q05=sorted(pnl)[int(.05*(paths-1))]))
    return rows

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--paths",type=int,default=2000)
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--output",default="frequency_results.csv")
    args=parser.parse_args()
    if args.paths<2:
        parser.error("at least two paths required")
    rows=experiment(args.paths,args.seed)
    with open(args.output,"w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
