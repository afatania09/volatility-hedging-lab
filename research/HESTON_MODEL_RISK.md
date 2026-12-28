# Heston model-risk stress experiment

## Question

Does stock-plus-option hedging still reduce terminal hedging error when
the hedger's Heston parameters are stale? Option trades must execute
at the actual synthetic market price, not the stale model's price.

## Design

The oracle knows the market Heston parameters and current variance.
The stale hedger observes the same spot and variance but uses a fixed
Greek model with kappa=2, theta=.04, xi=.3, rho=-.7. Both pay the same
true market target premium and use market hedge-option quotes. Cash,
financing, transaction fees and terminal cash settlement are explicit.
Fixed BS delta is identical for oracle and stale policies, a testable
control. The actual market also determines all price and variance paths.

| Market scenario | kappa | theta | xi | rho |
| --- | ---: | ---: | ---: | ---: |
| Reference | 2 | .04 | .30 | -.70 |
| High volatility of variance | 2 | .06 | .45 | -.45 |
| Correlation shift | 2 | .04 | .30 | +.10 |

The stressed scenario changes several parameters jointly; it is not an
isolated xi sensitivity. All markets start at S=100 and variance=.04;
target/hedge strikes 100/110, maturity one year, interest rate 3%.
192 Euler simulation steps, 24 hedge periods, 5 bp proportional costs,
256 base Fourier nodes; two 64-path seeds (42 and 137) per scenario.
Random seeds are reused across scenarios for consistent comparison,
not counted as independent stress-scenario replications. The option
position cap and abstention rules remain those of the earlier pilot.

## Results: discounted terminal RMSE

| Scenario | BS (42) | Oracle stock+option (42) | Stale stock+option (42) | BS (137) | Oracle stock+option (137) | Stale stock+option (137) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reference | 2.383 | .482 | .482 | 1.409 | .486 | .486 |
| High vol of vol | 3.734 | .753 | .877 | 2.617 | .788 | .942 |
| Correlation shift | 2.778 | .735 | 1.343 | 2.058 | .648 | 1.387 |

The stale stock-plus-option policy had lower sample RMSE than the
fixed BS control and both stock-only policies in every tested
scenario/seed. Its correlation-shift RMSE nevertheless increased by
roughly 83% and 114% relative to the oracle. Its paired MSE changes
relative to the oracle were +1.262 (SE .322) and +1.502 (SE .503).
A correlation regime change therefore deserves explicit attention.
Under the high-vol-of-vol scenario the corresponding RMSE increases
were approximately 16% and 20%. Minimum-variance stock-only hedging
was also sensitive to the correlation shift and did not dominate all
other stock-only hedges. These are small synthetic samples; no robust
real-market or profitability claim is made.

The [full 48-row output](heston_model_risk.csv) includes all four
strategies, oracle and stale models, fees, lower-tail means and paired
MSE differences with Monte Carlo standard errors. The two identical
reference policies are a control, not independent results.

## Reproduce

```bash
python -m unittest discover -s tests -v
python -m experiments.model_risk --paths 64 --seed 42 --output model42.csv
python -m experiments.model_risk --paths 64 --seed 137 --output model137.csv
```

## Limits and next research

The actual variance is still supplied to the hedger; misspecified
parameters are fixed, not estimated from market data. The market is
frictional only through proportional fees, with no bid/ask, margin,
or liquidity limits beyond the option quantity cap. Stress sample
sizes are small, and Euler grid convergence is not established.
Next: coupled simulation-grid convergence, variance-state observation
noise, wider stress scenarios, then learned policies on independent
held-out paths.
