"""Report diagnostics: engine facts quoted in the report that are not already
columns of the summary, verification, holdout or risk-dial tables.

    put_liquidity_check   the pre-registered collar liquidity gate, run before
                          the collar engine was built: same-expiry call/put
                          pairing rate and matched-put premium
    run_diagnostics       tranche and settlement counts, mean deployment,
                          the borrow-drag split, and the cost-gate ablation

Nothing here changes the engine: every number comes from portfolio_engine
.simulate with its existing parameters, or from the selection functions it
already uses.
"""
import numpy as np
import pandas as pd

from config import PUT_MONEY_LO, PUT_MONEY_HI
from portfolio_engine import simulate
from selection import select_call
from stats import quick_stats
from verify import verify

# Pre-registered pass criteria for the collar liquidity gate
MIN_PAIRING_RATE = 0.50
MIN_MEDIAN_PREMIUM = 0.01


def put_liquidity_check(md) -> dict:
    """For each sim day, take the call anchor the engine would open, and ask
    whether a same-expiry put 10-30% out of the money traded (volume > 0)
    that day. The matched put is the one closest to 10% OTM (the richest).
    Returns counts, the pairing rate, the median matched premium as a
    fraction of spot, and whether both pre-registered criteria pass."""
    n_anchor = n_paired = 0
    prem, money = [], []
    for d in md.sim_dates:
        row, _ = select_call(md, d, None)
        if row is None:
            continue
        n_anchor += 1
        p = md.tsll_pvol[(md.tsll_pvol["date"] == d)
                         & (md.tsll_pvol["expiry"] == pd.Timestamp(row["expiry"]))
                         & (md.tsll_pvol["moneyness"] >= PUT_MONEY_LO)
                         & (md.tsll_pvol["moneyness"] <= PUT_MONEY_HI)]
        if p.empty:
            continue
        best = p.sort_values("moneyness").iloc[-1]
        n_paired += 1
        prem.append(float(best["px_last"]) / float(best["spot"]))
        money.append(float(best["moneyness"]))
    rate = n_paired / n_anchor if n_anchor else float("nan")
    med = float(np.median(prem)) if prem else float("nan")
    return {"anchor_days": n_anchor, "paired_days": n_paired, "pairing_rate": rate,
            "median_premium": med,
            "median_moneyness": float(np.median(money)) if money else float("nan"),
            "passed": bool(rate >= MIN_PAIRING_RATE and med >= MIN_MEDIAN_PREMIUM)}


def _borrow_drag(fric, borrow) -> tuple:
    """Total drag = annualized ratio of the frictionless and realized
    terminal equities; direct = borrow paid per year (fraction of initial
    notional); path divergence = the remainder."""
    days = (fric.equity.index[-1] - fric.equity.index[0]).days
    total = (fric.equity.iloc[-1] / borrow.equity.iloc[-1]) ** (365.25 / days) - 1.0
    direct = float(borrow.diag["borrow_cum"].iloc[-1]) / (days / 365.25)
    return total, direct, total - direct


def run_diagnostics(md, runs) -> dict:
    """runs: the four headline EngineResults keyed as in reproduce_results."""
    collar = runs["Collar (frictionless)"]
    call   = runs["Call-only (frictionless)"]
    out = {
        "collar_tranches":            len(collar.log),
        "collar_tranches_with_put":   int(collar.log["has_put"].sum()),
        "collar_settlements":         len(collar.checkpoints),
        "collar_ceiling_settlements": int((collar.checkpoints["type"] == "ceiling").sum()),
        "mean_deployed_collar":       float(collar.deployed_frac.mean()),
        "mean_deployed_call":         float(call.deployed_frac.mean()),
    }
    for tag, fric, bor in [("collar", collar, runs["Collar with borrow (realized)"]),
                           ("call", call, runs["Call-only with borrow (realized)"])]:
        total, direct, path = _borrow_drag(fric, bor)
        out[f"borrow_drag_{tag}_total"]  = total
        out[f"borrow_drag_{tag}_direct"] = direct
        out[f"borrow_drag_{tag}_path"]   = path

    # Cost-gate ablation: the call-only engine with the gate removed
    ungated = simulate(md, use_puts=False, cost_gate=float("inf"))
    out["gate_ablation_cagr_gated"]       = quick_stats(call.equity, "")["CAGR"]
    out["gate_ablation_cagr_ungated"]     = quick_stats(ungated.equity, "")["CAGR"]
    out["gate_ablation_floor_violations"] = verify(ungated, label="")["floor_violations"]

    liq = put_liquidity_check(md)
    for k, v in liq.items():
        out[f"put_liquidity_{k}"] = v
    return out
