# Heston hedge-frequency and transaction-cost grid

## Design

The experiment extends the previous stock-plus-option pilot with the
instantaneous minimum-variance stock hedge. For a long call, the stock
holding is minus Cov(dV,dS)/Var(dS), which under Heston equals
-V_S - rho*xi*V_v/S. This minimises instantaneous diffusion variance
when variance is positive, not necessarily discrete terminal P&L risk.
At zero variance we use the continuous limit. It is not cost-optimal.

A single 192-step full-truncation Euler path is subsampled at 12, 24 and
48 hedge periods per year. All policies and costs share the same paths.
Costs are proportional to discounted turnover, and positions are
independent of cost; the grid recovers gross P&L and discounted turnover
once then evaluates net P&L at 0, 5 and 10 bp without re-simulating.
Pricing, strikes, model parameters, fees and option-position limits are
otherwise identical to the [earlier pilot](HESTON_HEDGE_PILOT.md).
There are 128 paths per seed, seeds 42 and 137, and 256 base Fourier nodes.
The two seeds are independent samples; within each seed comparisons are paired.

Run:

```bash
python -m experiments.hedge_grid --paths 128 --seed 42 --output grid42.csv
python -m experiments.hedge_grid --paths 128 --seed 137 --output grid137.csv
python -m unittest discover -s tests -v
```

## Results (5 bp, 48 rebalances)

| Strategy | RMSE seed 42 | RMSE seed 137 |
| --- | ---: | ---: |
| Fixed Black–Scholes delta | 1.614 | 1.691 |
| Heston partial delta | 1.897 | 1.982 |
| Heston minimum-variance stock hedge | 1.477 | 1.527 |
| Heston delta/variance stock-plus-option hedge | 0.502 | 0.476 |

The two-instrument strategy reduced RMSE by 68.9% and 71.9% versus
fixed BS at this frequency. Its paired MSE differences were -2.353
(SE 0.552) and -2.632 (SE 0.405). The minimum-variance stock hedge had
lower RMSE than the two other stock-only strategies in all 18
seed/frequency/cost cells; the paired MSE uncertainty varies,
and these small samples do not establish statistically robust dominance.

At 5 bp the option strategy's RMSE decreased from 1.217 to 0.697 to 0.502
for seed 42 and 0.995 to 0.707 to 0.476 for seed 137 as the frequency
rose from 12 to 24 to 48. Its mean discounted hedge costs increased
from 0.087 to 0.107 to 0.132 and 0.092 to 0.114 to 0.140 respectively.

Every strategy achieved its lowest sample RMSE at 48 rebalances across
this tested cost range in both seeds. This is a boundary result, **not**
an identified optimum. The 72 rows, including tail means, paired MSE
standard errors and costs, are in [CSV](heston_frequency_grid.csv).

## Remaining research gates

The sample is small, model parameters/variance are known, and the
Euler fine grid itself is not yet independently converged. Run coupled
finer grids and higher costs/frequencies, widen volatility/model-risk
scenarios and compare strikes and cost-aware hedges. Only then
evaluate learned policies on held-out paths. No real-market or
profitability claim is made.
