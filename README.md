<div align="center">

# Volatility Hedging Lab

**Computational finance · Derivatives trading · Stochastic volatility**

*An independent research programme on dynamic hedging and optimal risk management under market frictions.*

![Python](https://img.shields.io/badge/Language-Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Research](https://img.shields.io/badge/Research-Quantitative_Finance-243B53?style=flat-square)
![Status](https://img.shields.io/badge/Status-Early_Development-D97706?style=flat-square)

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
| 01 | Black–Scholes pricing and analytical Greeks | Planned |
| 02 | Self-financing Monte Carlo hedging engine | Planned |
| 03 | Hedging frequency and model error experiments | Planned |
| 04 | Transaction costs and optimal rebalancing | Planned |
| 05 | Heston simulation and hedging comparison | Planned |
| 06 | Volatility risk premium and P&L attribution | Planned |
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

The [research protocol](RESEARCH_PLAN.md) is available. Numerical implementation, automated tests and experimental results are not yet available. No performance or profitability claims are made.

---

<div align="center">

**Volatility Hedging Lab** · Independent quantitative finance research

</div>
