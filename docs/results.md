# Master Results Index

Every published number, where it came from, and how to reproduce it. All
windows are 2022-08-12 to 2026-06-10 unless stated otherwise; the common
cross-strategy window (2022-11-08 to 2026-06-08) is shorter because of the
delta-arbitrage warm-up.

## Final engine (Strategy 4, the deliverable)

Reproduce all of the below with one command:

```bash
venv/bin/python3 scripts/strategies/floor_engine/reproduce_results.py
```

| Result | Value | Table/CSV | Figure |
|---|---|---|---|
| Collar, frictionless | +15.69% CAGR, -12.29% MaxDD, Calmar 1.277 | `results/floor_engine/summary.csv` | `observations/strategies/final/final_equity_floor_deployment.png` |
| Collar, realized (borrow) | +10.41% CAGR, -15.21% MaxDD | same | same |
| Call-only, frictionless | +14.00% CAGR, -11.29% MaxDD, Calmar 1.240 | same | same |
| Call-only, realized (borrow) | +13.42% CAGR, -15.44% MaxDD, Calmar 0.869 | same | same |
| Guarantee verification | 0 leak-adjusted floor violations, all variants | `results/floor_engine/verification.csv` | n/a |
| Holdout halves | collar H1 +33.16%/H2 -2.08%; call H1 +30.84%/H2 +0.49%; 0 violations | `results/floor_engine/holdout.csv` | n/a |
| Risk dial (x = l = d = g) | frontier peaks near x = 10% | `results/floor_engine/risk_dial.csv` | `observations/strategies/final/final_risk_dial.png` |
| Strategy lineage | static +19.42% reproduced exactly | `results/floor_engine/lineage.csv` | `observations/strategies/final/final_lineage_equity_curves.png` |
| Per-tranche log (collar) | 20 tranches, 18 with put leg | `results/floor_engine/tranche_log_collar.csv` | n/a |
| Report diagnostics | 19 settlements (6 ceiling); mean deployment 32.2% collar / 19.2% call-only; collar borrow drag 4.78 pp/yr (1.42 direct fees, rest path divergence); gate ablation 14.0% to 4.9% CAGR; put liquidity gate 93% pairing, median premium 10.2% of spot | `results/floor_engine/diagnostics.csv` | n/a |

The run also checks every engine number printed in the report (87 values,
listed in `scripts/strategies/floor_engine/published.py`) against its printed
rounding and aborts on any mismatch.

Research record for the same numbers: the notebook archive in
`scripts/utils/sandbox/prod_experiments/` (kept local, gitignored; the
production package is the tracked source of record). Report:
[`latex/tsla_tsll_hedging_report.pdf`](../latex/tsla_tsll_hedging_report.pdf).

## Earlier strategies (historical record; scripts frozen)

| Result | Source script | Outputs |
|---|---|---|
| Naked short: -81.1% MaxDD (common window) | `scripts/strategies/double_short.py` | `observations/strategies/double_short/`, `results/double_short/equity.csv` |
| Delta-arb: Sharpe 2.69 before financing; rejected, -0.9% CAGR with real borrow + margin | `scripts/strategies/delta_arb.py` | `observations/strategies/delta_arb/`, `results/delta_arb/equity.csv` |
| Convexity protection, delta-neutral single-call variants (ATM, 10% OTM, 20% OTM, spread); curves feed the cross-strategy table | `scripts/strategies/convexity_protection.py` | `observations/strategies/convexity_protection/`, `results/convexity_protection/` |
| Convexity CBA, fixed 2% spend (the report's table): A-20% OTM best (+17.4%, -61.2%); asserts the published table | `scripts/backtest/cba_backtest.py --fixed-spend` | `observations/strategies/cba_fixed_spend/`, `results/cba_fixed_spend/` |
| Convexity CBA, delta-neutral sizing + TSLA/TSLL Ensemble (not in the report) | `scripts/backtest/cba_backtest.py` | `observations/strategies/cba/`, `results/cba/` |
| EDA figures used by the report (leverage, decay, short drawdown) | `scripts/eda/market_data_eda.py` | `observations/eda/`, mirrored to `latex/figures/eda_*.png` |
| Cross-strategy table | `scripts/strategies/compare_all.py` | `observations/strategies/results.txt`, `comparison.png` |
| Static guaranteed floor: +19.42%, -19.70%, Calmar 0.986 | `scripts/strategies/static_guaranteed_floor.py` (port of `guaranteed_floor_hybrid_sandbox.ipynb`) | `observations/strategies/static_guaranteed_floor/`, `results/static_guaranteed_floor/equity.csv` |
| Grid search / sensitivity sweeps | `scripts/backtest/grid_search.py` | `observations/strategies/grid_search/` |

## Reproducing the report

From the project root, in this order (naked short first: delta-arb and the
comparison read its equity curve; the comparison also reads the Strategy 3
curves that `convexity_protection.py` writes to `results/convexity_protection/`):

```bash
venv/bin/python3 scripts/eda/market_data_eda.py
venv/bin/python3 scripts/strategies/double_short.py
venv/bin/python3 scripts/strategies/delta_arb.py
venv/bin/python3 scripts/strategies/convexity_protection.py
venv/bin/python3 scripts/strategies/compare_all.py
venv/bin/python3 scripts/backtest/cba_backtest.py --fixed-spend
venv/bin/python3 scripts/strategies/static_guaranteed_floor.py
venv/bin/python3 scripts/strategies/floor_engine/reproduce_results.py
cd latex && pdflatex tsla_tsll_hedging_report.tex && pdflatex tsla_tsll_hedging_report.tex
```

Verified December 2026: on a clean `main`, every script above regenerates its
committed CSVs and figures byte for byte, and all six report figures match
`latex/figures/` exactly.

The compiled PDF is tracked so the report reads on GitHub. pdflatex stamps each
build with its date, so a rebuild always changes the PDF's bytes even when the
content is the same: commit it when the source or a figure changes.

## Reading the numbers

Frictionless results exclude bid-ask spreads (unavailable in this dataset by
scope), commissions, and borrow; realized results add the approximate borrow
series only. The guaranteed MaxDD bounds are theorems given the stated
assumptions; every CAGR is a single 3.8-year history and the returns of the
final engine are crash-regime concentrated by design.
