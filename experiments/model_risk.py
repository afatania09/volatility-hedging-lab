"""Paired oracle vs misspecified Heston hedge ratios at actual market prices.

Market and hedger share observed spot and instantaneous variance. Market
prices use the true synthetic pricing model. A stale hedger can use different
parameters for Greeks but cannot transact at its own theoretical prices.
"""
import argparse
import csv
import math
import statistics
from heston import paths
from experiments.heston_variance_hedge import hedge_path, STRATEGIES
from experiments.hedge_grid import subsample

BASE = dict(kappa=2.,theta=.04,xi=.3,rho=-.7)
SCENARIOS = {
    "reference": BASE,
    "high_vol_of_vol": dict(kappa=2.,theta=.06,xi=.45,rho=-.45),
    "correlation_shift": dict(kappa=2.,theta=.04,xi=.3,rho=.1),
}


def stress(count=64, seed=42, simulation_steps=192, hedge_steps=24,
           cost=.0005, nodes=256, scenarios=None):
    if not isinstance(count,int) or count<2 or not isinstance(simulation_steps,int) or not isinstance(hedge_steps,int) or hedge_steps<1 or simulation_steps<hedge_steps or simulation_steps%hedge_steps:
        raise ValueError("At least two paths; hedge steps must divide simulation steps")
    if not math.isfinite(cost) or cost<0:
        raise ValueError("Nonnegative finite costs required")
    scenarios=SCENARIOS if scenarios is None else scenarios
    rows=[]
    for label,params in scenarios.items():
        actual=dict(params,nodes=nodes)
        stale=dict(BASE,nodes=nodes)
        samples={(policy,name):[] for policy in ("oracle","stale") for name in STRATEGIES}
        fees={key:[] for key in samples}
        for history in paths(count=count,steps=simulation_steps,seed=seed,**params):
            h=subsample(history,hedge_steps)
            oracle,fo,_=hedge_path(h,cost=cost,**actual)
            # Identity is checked by tests; no need to reprice an identical model.
            wrong,fw,_=(oracle,fo,0) if actual==stale else hedge_path(
                h,cost=cost,market_model=actual,**stale)
            for tag,pnl,fee in (("oracle",oracle,fo),("stale",wrong,fw)):
                for name in STRATEGIES:
                    samples[tag,name].append(pnl[name])
                    fees[tag,name].append(fee[name])
        for (policy,name),p in samples.items():
            comparison=samples["oracle",name]
            baseline=samples["oracle","fixed_bs_delta"]
            change=[x*x-y*y for x,y in zip(p,comparison)]
            vs_bs=[x*x-y*y for x,y in zip(p,baseline)]
            sd=statistics.stdev(p)
            rows.append(dict(scenario=label,policy=policy,strategy=name,paths=count,
                seed=seed,simulation_steps=simulation_steps,hedge_steps=hedge_steps,
                cost=cost,nodes=nodes,market_kappa=params["kappa"],market_theta=params["theta"],
                market_xi=params["xi"],market_rho=params["rho"],
                hedge_kappa=(params if policy=="oracle" else BASE)["kappa"],
                hedge_theta=(params if policy=="oracle" else BASE)["theta"],
                hedge_xi=(params if policy=="oracle" else BASE)["xi"],
                hedge_rho=(params if policy=="oracle" else BASE)["rho"],
                mean=statistics.mean(p),mean_se=sd/math.sqrt(count),sd=sd,
                rmse=math.sqrt(statistics.mean(x*x for x in p)),
                lower_tail_mean=statistics.mean(sorted(p)[:max(1,math.ceil(.05*count))]),
                mean_discounted_cost=statistics.mean(fees[policy,name]),
                paired_mse_change_vs_oracle=statistics.mean(change),
                paired_mse_change_se=statistics.stdev(change)/math.sqrt(count),
                paired_mse_vs_bs=statistics.mean(vs_bs),
                paired_mse_vs_bs_se=statistics.stdev(vs_bs)/math.sqrt(count)))
    return rows


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paths",type=int,default=64)
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--simulation-steps",type=int,default=192)
    parser.add_argument("--hedge-steps",type=int,default=24)
    parser.add_argument("--cost",type=float,default=.0005)
    parser.add_argument("--nodes",type=int,default=256)
    parser.add_argument("--output",default="model_risk.csv")
    a=parser.parse_args()
    rows=stress(a.paths,a.seed,a.simulation_steps,a.hedge_steps,a.cost,a.nodes)
    with open(a.output,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
