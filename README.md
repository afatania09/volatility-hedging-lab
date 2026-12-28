<div align="center">

# Volatility Hedging Lab

**Computational finance · Derivatives trading · Stochastic volatility**

*An independent research programme on dynamic hedging and optimal risk management under market frictions.*

![Python](https://img.shields.io/badge/Language-Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Research](https://img.shields.io/badge/Research-Quantitative_Finance-243B53?style=flat-square)
![Status](https://img.shields.io/badge/Status-Research_Prototype-2563EB?style=flat-square)

[Research agenda](#research-agenda) · [Mathematical framework](#mathematical-framework) · [Roadmap](#development-roadmap) · [Research protocol](RESEARCH_PLAN.md)

</div>

---

## Overview

How effectively can derivatives portfolios be hedged when volatility is uncertain, trading is costly and rebalancing is discrete?

This laboratory investigates the gap between theoretical replication and practical hedging. It begins with analytical Black–Scholes benchmarks and progresses towards stochastic volatility, volatility risk premiums and learning-based hedging policies.

The emphasis is on **reproducibility, numerical accuracy and economically meaningful comparisons**, rather than maximising simulated returns.

## Research agenda

| Research stream | Central question |
| :--- | :--- |
| Dynamic replication | How does rebalancing frequency affect hedging error? |
| Model risk | How sensitive is replication to volatility misspecification? |
| Market frictions | When do transaction costs outweigh more frequent hedging? |
| Stochastic volatility | Does Heston-based hedging improve risk-adjusted outcomes? |
| Volatility trading | How does implied versus realised variance affect hedged P&L? |
| Deep hedging | Can learned policies outperform classical benchmarks after costs? |

## Mathematical framework

The initial benchmark assumes geometric Brownian motion under the risk-neutral measure:

$$
dS_t = rS_t\,dt + \sigma S_t\,dW_t^{\mathbb Q}.
$$

For an option with value $V(t,S)$, the local delta hedge is determined by

$$
\Delta_t = \frac{\partial V}{\partial S}(t,S_t).
$$

For a long option hedged with a short underlying position, the simplified, financing-adjusted P&L under constant implied volatility and continuous hedging is

$$
d\Pi_t \approx \frac{1}{2}\Gamma_t S_t^2
\left(\sigma_{\mathrm{real}}^2-\sigma_{\mathrm{imp}}^2\right)dt.
$$

Discrete hedging, transaction costs, jumps and changing implied volatility introduce additional risks. These effects will be investigated explicitly rather than assumed away.

## Development roadmap

| Stage | Deliverable | Status |
| :---: | :--- | :--- |
| 00 | Research protocol and experimental design | Complete |
| 01 | Black–Scholes pricing and analytical Greeks | Benchmarked |
| 02 | Self-financing Monte Carlo hedging engine | Implemented and tested |
| 03 | Hedging frequency and model error experiments | Synthetic experiment implemented |
| 04 | Transaction costs and optimal rebalancing | Cost grid implemented; optimisation pending |
| 05 | Heston simulation and hedging comparison | Delta/variance hedge pilot validated |
| 06 | Volatility risk premium and P&L attribution | Attribution and IV inversion prototypes; integration pending |
| 07 | Deep hedging and out-of-sample evaluation | Planned |

## Experimental standards

- Analytical benchmarks and independent numerical checks.
- Seeded simulations and paired comparisons using common random numbers.
- Explicit financing, transaction costs and terminal settlement.
- Distributional P&L analysis, tail risk and Monte Carlo uncertainty.
- Transparent reporting of negative results and model limitations.

Initial experiments will use synthetic data. Historical market validation is subject to data access and licensing.

## Research foundations

- Black, F. & Scholes, M. (1973). *The Pricing of Options and Corporate Liabilities.*
- Heston, S. L. (1993). *A Closed-Form Solution for Options with Stochastic Volatility with Applications to Bond and Currency Options.*
- Leland, H. E. (1985). *Option Pricing and Replication with Transactions Costs.*
- Bühler, H., Gonon, L., Teichmann, J. & Wood, B. (2019). *Deep Hedging.*

## Repository status

The repository contains a standard-library pricing and hedging research prototype, with 34 automated numerical tests. The initial pilot compares fixed Black–Scholes delta, Heston partial delta, and Heston stock-plus-option delta/variance hedging on identical simulated paths. The extended experiment adds a minimum-variance stock hedge and independently specified fine simulation grid.

### Pilot result (28 December 2026)

| Strategy | RMSE (seed 42) | RMSE (seed 137) |
| --- | ---: | ---: |
| Fixed Black–Scholes delta | 2.115 | 2.049 |
| Heston partial delta | 2.358 | 2.380 |
| Heston delta + variance | 0.684 | 0.673 |

Two runs of 128 paths, 24 hedge steps/year, 5 bp transaction cost, identical one-year target call premiums and risk-neutral Heston dynamics. The stock-plus-option policy reduced RMSE by approximately 68% in both runs. This is a small synthetic oracle experiment, not evidence of trading profitability. [Method, caveats and full results](research/HESTON_HEDGE_PILOT.md).

Run locally:

```bash
python -m unittest discover -s tests -v
python -m experiments.heston_variance_hedge --paths 128 --steps 24 --seed 42
python -m research.implied_volatility_benchmark
```

### Extended frequency and cost grid

On 192-step Heston paths, with 48 hedge periods and 5 bp costs:

| Strategy | RMSE (seed 42) | RMSE (seed 137) |
| --- | ---: | ---: |
| Fixed Black–Scholes delta | 1.614 | 1.691 |
| Heston partial delta | 1.897 | 1.982 |
| Heston minimum-variance stock hedge | 1.477 | 1.527 |
| Heston delta + variance | 0.502 | 0.476 |

See the [method and full cost/frequency grid](research/HESTON_FREQUENCY_GRID.md).
The best tested rebalancing frequency was at the boundary (48); a true cost-optimal frequency is not established.

```bash
python -m experiments.hedge_grid --paths 128 --seed 42
```

### Model risk: stale parameter stress

When market correlation shifts from -0.7 to +0.1, the stale
stock-plus-option hedge's RMSE increased from 0.735 to 1.343
(seed 42) and from 0.648 to 1.387 (seed 137), relative to the oracle.
Nevertheless it retained lower sample RMSE than fixed BS in both
runs. Execution uses true synthetic market quotes rather than stale
model prices. See [full stress experiment](research/HESTON_MODEL_RISK.md).

Next: larger multi-seed runs, coupled simulation-grid convergence,
variance-state measurement noise, wider cost/frequency grids,
hedge-strike sensitivity, P&L attribution and held-out learning.

---

<div align="center">

**Volatility Hedging Lab** · Independent quantitative finance research

</div>
