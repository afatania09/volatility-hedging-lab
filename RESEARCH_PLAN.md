# Volatility Hedging Lab — research protocol

## Research question
How do hedge frequency, volatility misspecification and transaction costs affect the distribution of self-financing delta-hedged option P&L?

## Stage 1: benchmarks
Implement Black–Scholes European call and put prices and analytical delta, gamma and vega. Validate put-call parity, finite-difference Greeks, boundary conditions and independent reference values.

## Stage 2: self-financing hedging
Simulate exact GBM paths with seeded random generators. Track cash accrual, stock holdings, option premium, terminal payoff and proportional trading costs, including opening and liquidation trades. Report discounted terminal P&L. Use common random numbers for paired comparisons.

## Stage 3: experiments
Compare 12, 52, 252 and 1008 rebalances per year, matched and misspecified volatility, and 0, 1, 5 and 10 basis-point costs. Report mean, standard deviation, RMSE, quantiles and Monte Carlo uncertainty. Distinguish risk-neutral simulation from physical-measure experiments.

## Later stages
Conventional Heston simulation and hedging; gamma/vega hedges; volatility risk premium; deep hedging with held-out paths and classical baselines. Rough volatility is deferred until fractional-process foundations are validated.

## Acceptance criteria
Reproducible seeded runs, unit tests, documented assumptions, convergence checks and experiment manifests. No claims of profitability or originality without evidence. Synthetic data initially; market-data validation subject to access and licensing.

## Status
Black–Scholes, self-financing GBM and Heston paths/pricing are implemented and tested. Initial frequency/cost experiments and the Heston stock-plus-option pilot are implemented. See [pilot results](research/HESTON_HEDGE_PILOT.md). The minimum-variance stock baseline and paired transaction-cost/frequency grid on independently specified fine paths are now implemented. The model-risk experiment now compares oracle and stale-model hedge ratios at identical market execution prices; see [model-risk stress test](research/HESTON_MODEL_RISK.md). Next gates: coupled path-discretisation convergence, larger multi-seed grids, variance-state measurement error, hedge-strike and friction sensitivity; then integrate attribution and evaluate held-out deep hedging.
