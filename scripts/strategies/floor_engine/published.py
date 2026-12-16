"""Every engine number quoted in latex/tsla_tsll_hedging_report.tex, as printed.

reproduce_results.py recomputes each one and aborts if any differs from its
printed value by more than the printed rounding (half a unit in the last
digit), so the report cannot silently drift away from the code. If a
deliberate change moves a number, update it here AND in the report.

Keys are "table|row|column"; values are (printed value, decimals of the
fraction as printed: 15.69% -> 4, Sharpe 0.899 -> 3, counts -> 0). Strings
must match exactly.
"""


def _table(name, cols, decimals, rows):
    return {f"{name}|{row}|{col}": (v, dec)
            for row, vals in rows.items()
            for col, v, dec in zip(cols, vals, decimals)}


_PERF = ("CAGR", "Sharpe", "MaxDD", "Calmar")
_PERF_DEC = (4, 3, 4, 3)

PUBLISHED = {
    # Headline results table
    **_table("summary", _PERF, _PERF_DEC, {
        "Collar (frictionless)":            (0.1569, 0.899, -0.1229, 1.277),
        "Collar with borrow (realized)":    (0.1041, 0.680, -0.1521, 0.684),
        "Call-only (frictionless)":         (0.1400, 0.841, -0.1129, 1.240),
        "Call-only with borrow (realized)": (0.1342, 0.706, -0.1544, 0.869),
    }),
    # Strategy lineage: naked short and static floor rows
    **_table("lineage", _PERF, _PERF_DEC, {
        "Naked Short TSLL":                            (0.1193, 0.469, -0.7420, 0.161),
        "Static Convexity Protection (full notional)": (0.1942, 0.928, -0.1970, 0.986),
    }),
    # Leak-adjusted bounds and leaks
    "verification|Collar with borrow (realized)|bound_leak_adjusted":    (0.1754, 4),
    "verification|Call-only with borrow (realized)|bound_leak_adjusted": (0.1623, 4),
    "verification|Collar with borrow (realized)|max_leak_dB":            (0.0426, 4),
    "verification|Call-only with borrow (realized)|max_cycle_borrow":    (0.0169, 4),
    # Holdout halves
    "holdout|split|date": ("2024-07-12", None),
    **_table("holdout", _PERF, _PERF_DEC, {
        "collar H1":    (0.3316, 1.273, -0.1229, 2.698),
        "collar H2":    (-0.0208, -0.038, -0.1144, -0.182),
        "call-only H1": (0.3084, 1.255, -0.1129, 2.731),
        "call-only H2": (0.0049, 0.101, -0.1178, 0.042),
    }),
    # Risk dial
    **_table("risk_dial", _PERF, _PERF_DEC, {
        "2%":  (0.0623, 0.995, -0.0372, 1.675),
        "4%":  (0.0943, 0.836, -0.0501, 1.883),
        "6%":  (0.0618, 0.454, -0.0757, 0.816),
        "8%":  (0.1575, 0.903, -0.1209, 1.303),
        "10%": (0.1757, 0.892, -0.1373, 1.280),
        "12%": (0.1350, 0.683, -0.1608, 0.840),
        "15%": (0.1332, 0.637, -0.1865, 0.714),
    }),
    "risk_dial|envelope_used|min":        (0.65, 2),
    "risk_dial|envelope_used|max":        (0.95, 2),
    "risk_dial|2%|excess_over_risk_free": (0.012, 3),
    # Diagnostics (tranche counts, deployment, borrow drag, ablation, liquidity)
    "diagnostics|collar_tranches|value":              (20, 0),
    "diagnostics|collar_tranches_with_put|value":     (18, 0),
    "diagnostics|collar_settlements|value":           (19, 0),
    "diagnostics|collar_ceiling_settlements|value":   (6, 0),
    "diagnostics|mean_deployed_collar|value":         (0.322, 3),
    "diagnostics|mean_deployed_call|value":           (0.192, 3),
    "diagnostics|borrow_drag_collar_total|value":     (0.0478, 4),
    "diagnostics|borrow_drag_collar_direct|value":    (0.014, 3),
    "diagnostics|gate_ablation_cagr_ungated|value":   (0.049, 3),
    "diagnostics|put_liquidity_pairing_rate|value":   (0.93, 2),
    "diagnostics|put_liquidity_median_premium|value": (0.102, 3),
}


def check_published(computed: dict) -> list:
    """Compare computed values against PUBLISHED. Returns mismatch messages
    (empty list = every published number reproduced)."""
    bad = []
    for key, (pub, dec) in PUBLISHED.items():
        if key not in computed:
            bad.append(f"{key}: not computed")
            continue
        got = computed[key]
        if dec is None:
            if str(got) != str(pub):
                bad.append(f"{key}: got {got}, published {pub}")
        elif abs(float(got) - pub) > 0.5 * 10 ** (-dec) + 1e-12:
            bad.append(f"{key}: got {float(got):.6f}, published {pub}")
    return bad
