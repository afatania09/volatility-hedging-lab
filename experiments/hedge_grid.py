"""Compare hedge frequency and costs on identical fine Heston paths.

Stock and option positions are fee-independent classical policies, so gross
P&L and discounted turnover can be reused for all proportional cost levels.
The simulation grid is fixed independently of the hedge observation grid.
"""
import argparse
import csv
import math
import statistics
from heston import paths
from experiments.heston_variance_hedge import STRATEGIES, hedge_path


def subsample(history, steps):
    fine = len(history)-1
    if not isinstance(steps,int) or steps<1 or fine<steps or fine%steps:
        raise ValueError("Hedge steps must divide simulation steps")
    return history[::fine//steps]


def grid(count=128, simulation_steps=192, frequencies=(12,24,48),
         costs=(0.,.0005,.001), seed=42, xi=.3, nodes=256):
    if not isinstance(count,int) or count<2 or not isinstance(simulation_steps,int) or simulation_steps<1:
        raise ValueError("At least two paths and one simulation step required")
    if not frequencies or len(set(frequencies))!=len(frequencies) or any(
            not isinstance(n,int) or n<1 or simulation_steps%n for n in frequencies):
        raise ValueError("Unique hedge frequencies must divide the fine grid")
    if not costs or len(set(costs))!=len(costs) or any(not math.isfinite(c) or c<0 for c in costs):
        raise ValueError("Unique nonnegative finite costs required")
    # A positive reference fee recovers discounted turnover even for a zero-cost grid.
    reference_cost=max(max(costs),.0001)
    data={(n,name):[] for n in frequencies for name in STRATEGIES}
    limits=dict.fromkeys(frequencies,0)
    for history in paths(count=count,steps=simulation_steps,seed=seed,xi=xi):
        for n in frequencies:
            net,fee,clips=hedge_path(subsample(history,n),cost=reference_cost,xi=xi,nodes=nodes)
            limits[n]+=clips
            for name in STRATEGIES:
                data[n,name].append((net[name]+fee[name],fee[name]/reference_cost))
    rows=[]
    for n in frequencies:
        for c in costs:
            baseline=[g-c*turn for g,turn in data[n,"fixed_bs_delta"]]
            for name in STRATEGIES:
                gross,turnover=zip(*data[n,name])
                pnl=[g-c*turn for g,turn in zip(gross,turnover)]
                sq_diff=[a*a-b*b for a,b in zip(pnl,baseline)]
                sd=statistics.stdev(pnl)
                worst=sorted(pnl)[:max(1,math.ceil(.05*count))]
                rows.append(dict(strategy=name,paths=count,simulation_steps=simulation_steps,
                    hedge_steps=n,seed=seed,xi=xi,nodes=nodes,cost=c,
                    mean=statistics.mean(pnl),mean_se=sd/math.sqrt(count),sd=sd,
                    rmse=math.sqrt(statistics.mean(x*x for x in pnl)),
                    lower_tail_mean=statistics.mean(worst),
                    mean_discounted_turnover=statistics.mean(turnover),
                    mean_discounted_cost=c*statistics.mean(turnover),
                    paired_mse_difference=statistics.mean(sq_diff),
                    paired_mse_se=statistics.stdev(sq_diff)/math.sqrt(count),
                    option_limit_fraction=limits[n]/(count*n) if name==STRATEGIES[-1] else 0.))
    return rows


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--paths",type=int,default=128)
    p.add_argument("--simulation-steps",type=int,default=192)
    p.add_argument("--frequencies",type=int,nargs="+",default=[12,24,48])
    p.add_argument("--costs",type=float,nargs="+",default=[0.,.0005,.001])
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--xi",type=float,default=.3)
    p.add_argument("--nodes",type=int,default=256)
    p.add_argument("--output",default="hedge_grid.csv")
    a=p.parse_args()
    rows=grid(a.paths,a.simulation_steps,tuple(a.frequencies),tuple(a.costs),a.seed,a.xi,a.nodes)
    with open(a.output,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
