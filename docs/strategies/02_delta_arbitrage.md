# Strategy 2: Delta-Adjusted Arbitrage (Rejected)

## Idea

Long h times TSLA against short $1 TSLL. Sizing the long TSLA leg to TSLL's
realized leverage neutralizes most day-to-day market exposure, leaving the
LETF's tracking drag and decay as the harvested return, while the long TSLA
leg shields against the rally that would blow up a naked short.

## Variants

- Primary: dynamic hedge ratio h_t equal to the rolling 63-day realized beta
  of TSLL on TSLA, lagged one day, rebalanced daily.
- Sensitivities: static h = 2.0; financing cost sweeps on the ~2.8x gross
  notional; a real-data estimate using the TSLL borrow-fee series for the
  short leg plus an assumed margin-loan rate on the long leg.

## Headline result, and why it is rejected

Before financing costs the dynamic variant was the best number in the
project: CAGR 15.5%, annualized volatility 5.4%, Sharpe 2.69, maximum drawdown
-10.0%, Calmar 1.54 on the common window.

The hedge ratio is not the problem. h_t uses trailing returns lagged one day,
and `scripts/utils/sandbox/baseline_strategies_sandbox.ipynb` re-derives it a
second way (lagging the returns before estimating) and asserts the two agree
exactly (max absolute difference 0), so it uses no same-day or future data.

The edge does not survive financing. The position carries about 2.8x gross
notional (short $1 TSLL, long ~$1.79 TSLA on average) rebalanced daily, so each
point of annual financing cost on gross notional removes close to three points
of return (`observations/strategies/delta_arb/results.txt`):

| Financing | CAGR | Sharpe | Max DD |
|---|---|---|---|
| None (headline) | +15.5% | 2.69 | -10.0% |
| Flat 3%/yr on gross notional | +6.3% | 1.15 | -10.2% |
| Flat 6%/yr | -2.2% | -0.39 | -12.8% |
| Flat 10%/yr | -12.5% | -2.44 | -38.0% |
| TSLL borrow series (short leg) + 6.5% margin (long TSLA leg) | -0.9% | -0.13 | -10.3% |

The hedge still removes most of the naked short's risk, but the decay it
isolates is smaller than the cost of carrying the position, and TSLL is most
expensive to borrow in the volatile regimes where its decay is largest.

Consequence for later work: the final engine (doc 04) charges borrow inside
the simulation, so its sizing and settlement decisions see the cost, and
reports realized returns alongside frictionless ones; it is also model-free,
with every risk statement derived and registered before the data run. The
strategy is retained as the historical record.

Correction note (December 2026): an earlier version of this document and of
the report attributed the rejection to look-ahead bias. The project's
look-ahead finding (the earlier main report, Section 10, on the
`report-az-decomposition` branch) concerned the convexity-hedge grid search,
which chose its roll schedule on the full sample, not this hedge ratio; that
report describes the one-day lag here as a safeguard against look-ahead.

## Code and reproduction

- `scripts/strategies/delta_arb.py` (frozen historical record):
  `venv/bin/python3 scripts/strategies/delta_arb.py`
- Figures: `observations/strategies/delta_arb/`; equity CSV:
  `results/delta_arb/equity.csv`
- Cross-strategy table: `observations/strategies/results.txt` (produced by
  `scripts/strategies/compare_all.py`)
