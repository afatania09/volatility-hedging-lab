# Heston stock-plus-option hedge pilot — 28 December 2026

## Research design

Compare three policies that buy the same European call at its Heston model price, then use (i) a fixed Black–Scholes hedge, (ii) a Heston partial-derivative delta hedge, or (iii) a Heston delta-and-variance hedge with a second call. All policies receive identical simulated paths, financing and proportional hedge trading fees.

For a long target call V and traded hedge call H, the hedge option holding is q = -V_v/H_v and stock holding is -V_S-q H_S. The variance sensitivity is with respect to initial instantaneous variance, not volatility. We limit the option holding to five contracts per target call and abstain when |H_v| < 0.5. Stock rebalancing remains active. The reported option-limit fraction includes both caps and abstentions.

The characteristic-function integration differentiates with respect to variance under the Fourier integral and evaluates P1 as delta. Tests compare to finite-difference Greeks from the existing Heston pricer. The cutoff doubles when transform or derivative tails have not decayed, and the method rejects material no-arbitrage bound violations. Small rounding-level price/delta violations are clipped. This is a numerical tail heuristic, not a proof of global convergence.

## Reproducibility

- S0=100, target strike=100, hedge strike=110; both expire in one year.
- Annual risk-free rate 3%, initial variance 0.04, long-run variance 0.04, mean reversion 2, volatility of variance 0.3, correlation -0.7.
- Fixed BS implied vol 20%; 24 steps/year, full-truncation Euler Heston simulation (same grid as hedge times).
- 128 paths per seed (42 and 137); proportional cost 0.0005 (5 bp) of stock/option traded notional, opening and final stock liquidation included. Both calls cash settle with no expiry transaction fee; no target entry fee.
- Default Fourier step 200/256; cutoff adapted as described above. Refined run doubles base nodes.
- All terminal P&L and costs discounted to inception. Lower-tail mean averages the worst ceil(5% of sample size) P&Ls.
- Run: `python -m experiments.heston_variance_hedge --paths 128 --steps 24 --seed 42 --output seed42.csv`. Repeat with seed 137 and with seed 42, nodes 512.

## Results

| Seed | Fixed BS RMSE | Heston partial delta RMSE | Heston delta/variance RMSE | Paired MSE difference (stock+option minus fixed BS) ± 1 SE |
|---|---:|---:|---:|---:|
| 42 | 2.115 | 2.358 | 0.684 | -4.005 ± 0.749 |
| 137 | 2.049 | 2.380 | 0.673 | -3.748 ± 0.693 |

The seed-42 run refined to 512 base quadrature nodes reproduced all three RMSEs to six decimals. Near-zero short-dated states are included in the numerical regression test. Full machine-readable outputs are in [pilot CSV](heston_hedge_pilot.csv). These results are not a statistically definitive out-of-sample claim.

## Interpretation

Partial Heston delta alone performed worse than the fixed-volatility delta in RMSE in these two small samples. In correlated stochastic volatility a partial delta is not necessarily a minimum-variance stock hedge, because stock and variance shocks are correlated. The second call can offset variance exposure, and the RMSE reduction here is substantial. However its hedge is capped/abstains in 17.8% and 15.8% of time steps respectively. No positive mean-P&L claim is made.

## Limitations and next gates

Known model and instantaneous variance are supplied to the hedger; neither is observable in this way in real markets. No bid/ask variation, liquidity, discrete quotes, calibration error, margin, jumps, or volatility risk premium is modelled. The path discretisation and hedge frequency are conflated; 24 steps is not a converged simulation grid. Use finer path grids versus rebalancing grids, many more seeds/paths, cost/strike stress, parameter error and minimum-variance hedge comparisons, then integrate P&L attribution and evaluate held-out data before any real-market conclusion.
