"""Paired, self-financing stock/option hedging under synthetic Heston paths.

All strategies buy the same Heston-priced target call. The additional hedge
instrument is a cash-settled call with a different strike and the same expiry.
Heston model parameters are known to the hedger (an oracle benchmark).
"""
import argparse
import cmath
import csv
import math
import statistics
from heston import paths
from heston_pricing import characteristic
from pricing import price_greeks

STRATEGIES = ("fixed_bs_delta", "heston_delta", "heston_min_variance", "heston_delta_variance")


def quotes(s, v, t, strikes, *, r=.03, kappa=2., theta=.04, xi=.3,
           rho=-.7, upper=200., nodes=256):
    """Price, spot delta and variance Greek; shared Fourier nodes for all strikes.

    Delta is P1 under the stock numeraire. Differentiating the Heston
    characteristic function with respect to initial variance multiplies it
    by the affine coefficient D. This works at v=0 without a negative bump.
    """
    if not all(math.isfinite(x) for x in (s,v,t,r,kappa,theta,xi,rho,upper,*strikes)):
        raise ValueError("Finite inputs required")
    if min(s, t, upper, kappa) <= 0 or min(v, theta, xi) < 0 or abs(rho) >= 1:
        raise ValueError("Invalid Heston pricing inputs")
    if not isinstance(nodes, int) or nodes < 1 or not strikes or min(strikes) <= 0:
        raise ValueError("Positive nodes and strikes required")
    if xi == 0:
        a = -math.expm1(-kappa*t)/kappa
        vol = math.sqrt((theta*t+(v-theta)*a)/t)
        if vol == 0:
            raise ValueError("Zero integrated variance is unsupported")
        result = []
        for k in strikes:
            g = price_greeks(s, k, t, r, vol)
            result.append((g["price"], g["delta"], g["vega"]*a/(2*vol*t)))
        return result

    def affine_d(u):
        b = kappa-rho*xi*1j*u
        d = cmath.sqrt(b*b+xi*xi*(u*u+1j*u))
        g = (b-d)/(b+d)
        e = cmath.exp(-d*t)
        return (b-d)/xi**2*(1-e)/(1-g*e)

    # Short-dated, near-zero variance paths can have long Fourier tails.
    # Double cutoff and node count together until both transforms (including
    # the variance derivative) decay. This preserves the base quadrature step.
    forward = s*math.exp(r*t)
    for _ in range(7):
        tail1 = characteristic(upper-1j,s,t,r,v,kappa,theta,xi,rho)/forward
        tail2 = characteristic(upper,s,t,r,v,kappa,theta,xi,rho)
        tail = max(abs(tail1),abs(tail2),abs(tail1*affine_d(upper-1j)),
                   abs(tail2*affine_d(upper)))
        if tail < 1e-8:
            break
        upper *= 2
        nodes *= 2
    else:
        raise ArithmeticError("Fourier tail did not decay; unsupported regime")
    h = upper/nodes
    accum = [[0., 0., 0., 0.] for _ in strikes]
    logs = [math.log(k) for k in strikes]
    for j in range(nodes):
        u = (j+.5)*h
        f1 = characteristic(u-1j, s,t,r,v,kappa,theta,xi,rho)/forward
        f2 = characteristic(u, s,t,r,v,kappa,theta,xi,rho)
        df1, df2 = f1*affine_d(u-1j), f2*affine_d(u)
        for a, logk in zip(accum, logs):
            w = cmath.exp(-1j*u*logk)/(1j*u)
            a[0] += (w*f1).real
            a[1] += (w*f2).real
            a[2] += (w*df1).real
            a[3] += (w*df2).real
    factor = h/math.pi
    result = []
    for k, (p1,p2,d1,d2) in zip(strikes, accum):
        discounted = k*math.exp(-r*t)
        delta = .5+factor*p1
        raw = s*delta-discounted*(.5+factor*p2)
        # Bound tiny quadrature errors without turning gross errors into quotes.
        lower = max(s-discounted, 0.)
        if not lower-.01 <= raw <= s+.01 or not -.001 <= delta <= 1.001:
            raise ArithmeticError("Fourier quote outside bounds; refine quadrature")
        result.append((min(s,max(lower,raw)), min(1.,max(0.,delta)),
                       factor*(s*d1-discounted*d2)))
    return result


def minimum_variance_stock_holding(delta, variance_greek, spot, rho, xi):
    """Instantaneous least-variance stock holding for a long Heston call.

    Cov(dV,dS)/Var(dS) = V_S + rho*xi*V_v/S for positive variance;
    at zero variance we use its continuous extension.
    """
    if not all(math.isfinite(x) for x in (delta,variance_greek,spot,rho,xi)) or spot<=0 or abs(rho)>1 or xi<0:
        raise ValueError("Invalid minimum-variance inputs")
    return -delta-rho*xi*variance_greek/spot


def hedge_path(history, *, k=100., hedge_k=110., t=1., r=.03, implied=.2,
               cost=0., max_contracts=5., min_variance_greek=.5, market_model=None, **model):
    """Return discounted P&L and discounted trading costs by strategy.

    Option hedge size is capped; if its variance Greek is too small, abstain
    from option hedging. Stock holdings neutralise the total portfolio delta.
    If market_model is provided, premiums and option execution prices use
    that model; hedge ratios use model. Spot and variance states are observed.
    Costs apply to hedge trades (opening, rebalancing and final stock sale);
    target acquisition and cash settlement at expiry have no modelled fee.
    """
    if not all(math.isfinite(x) for x in (k,hedge_k,t,r,implied,cost,max_contracts,min_variance_greek)):
        raise ValueError("Finite inputs required")
    if len(history) < 2 or min(k,hedge_k,t,implied,max_contracts,min_variance_greek) <= 0 or k == hedge_k or cost < 0:
        raise ValueError("Invalid hedge inputs")
    n = len(history)-1
    dt = t/n
    cash = holdings = None
    fees = dict.fromkeys(STRATEGIES, 0.)
    clips = 0
    for j,(s,v) in enumerate(history[:-1]):
        tau = t-j*dt
        target, hedge = quotes(s,v,tau,(k,hedge_k),r=r,**model)
        market_target, market_hedge = (target,hedge) if market_model is None or market_model==model else quotes(
            s,v,tau,(k,hedge_k),r=r,**market_model)
        if j == 0:
            cash = dict.fromkeys(STRATEGIES, -market_target[0])
            holdings = {name:(0.,0.) for name in STRATEGIES}
        else:
            cash = {name:amount*math.exp(r*dt) for name,amount in cash.items()}
        raw = -target[2]/hedge[2] if abs(hedge[2]) >= min_variance_greek else 0.
        q = max(-max_contracts,min(max_contracts,raw))
        clips += int(q != raw or abs(hedge[2]) < min_variance_greek)
        positions = {
            "fixed_bs_delta": (-price_greeks(s,k,tau,r,implied)["delta"],0.),
            "heston_delta": (-target[1],0.),
            "heston_min_variance": (minimum_variance_stock_holding(
                target[1],target[2],s,model.get("rho",-.7),model.get("xi",.3)),0.),
            "heston_delta_variance": (-target[1]-q*hedge[1],q),
        }
        for name,(stock,option) in positions.items():
            ds,do = stock-holdings[name][0],option-holdings[name][1]
            fee = cost*(abs(ds)*s+abs(do)*market_hedge[0])
            cash[name] -= ds*s+do*market_hedge[0]+fee
            fees[name] += math.exp(-r*j*dt)*fee
        holdings = positions
    s = history[-1][0]
    pnl = {}
    for name,(stock,option) in holdings.items():
        fee = cost*abs(stock)*s
        fees[name] += math.exp(-r*t)*fee
        pnl[name] = math.exp(-r*t)*(cash[name]*math.exp(r*dt)+stock*s-fee+
                   option*max(s-hedge_k,0.)+max(s-k,0.))
    return pnl,fees,clips


def experiment(count=128, steps=24, seed=42, cost=.0005, xi=.3, nodes=256):
    if count < 2 or steps < 1:
        raise ValueError("At least two paths and one step required")
    samples = {name:[] for name in STRATEGIES}
    fees = {name:[] for name in STRATEGIES}
    clips = 0
    for history in paths(count=count,steps=steps,seed=seed,xi=xi):
        p,f,c = hedge_path(history,cost=cost,xi=xi,nodes=nodes)
        clips += c
        for name in STRATEGIES:
            samples[name].append(p[name])
            fees[name].append(f[name])
    baseline = samples["fixed_bs_delta"]
    rows = []
    for name,p in samples.items():
        sd = statistics.stdev(p)
        loss_diff = [a*a-b*b for a,b in zip(p,baseline)]
        tail = sorted(p)[:max(1,math.ceil(.05*count))]
        rows.append(dict(strategy=name,paths=count,steps=steps,seed=seed,cost=cost,
                    xi=xi,nodes=nodes,mean=statistics.mean(p),mean_se=sd/math.sqrt(count),
                    sd=sd,rmse=math.sqrt(statistics.mean(x*x for x in p)),
                    lower_tail_mean=statistics.mean(tail),mean_discounted_cost=statistics.mean(fees[name]),
                    paired_mse_difference=statistics.mean(loss_diff),
                    paired_mse_se=statistics.stdev(loss_diff)/math.sqrt(count),
                    option_limit_fraction=clips/(count*steps) if name==STRATEGIES[-1] else 0.))
    return rows


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--paths",type=int,default=128)
    p.add_argument("--steps",type=int,default=24)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--cost",type=float,default=.0005)
    p.add_argument("--xi",type=float,default=.3)
    p.add_argument("--nodes",type=int,default=256)
    p.add_argument("--output",default="heston_variance_results.csv")
    a=p.parse_args()
    rows=experiment(a.paths,a.steps,a.seed,a.cost,a.xi,a.nodes)
    with open(a.output,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
