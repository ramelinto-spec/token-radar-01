#!/usr/bin/env python3
"""Fit implied-value model v2 for Token Radar (Path A, step 2) — 23 Nov 2026.

Builds on v1 (fit_value_model.py): same fitted set (91 traded protocols,
TVL>=US$5m, mcap>0, excluding CEX/Canonical Bridge/Bridge and ratio
outliers >5x / <0.002x), same deterministic held-out split (sorted by name,
every 5th row held out: train 73, test 18), same snapshot
(DefiLlama 2026-11-21). No kit extraction, no network, stdlib only.

v2 adds, on top of the v1 log-log OLS (log10 mcap ~ log10 TVL):
  * growth: change_7d (TVL % change, clipped to [-60, +100] pp)
  * maturity: log10(age_years + 0.25), age from listedAt to 2026-11-21;
    missing listedAt (23/91 fitted, 8/237 candidates) imputed with the
    fitted-set median age and flagged.
  * breadth: log10(n_chains) (chains list length, min 1).

Four nested models are compared on the SAME held-out test set, so any
improvement over v1's 2.50x median factor error is like-for-like:
  M0 size-only OLS (v1 replication), M1 + growth, M2 + growth + maturity,
  M3 + growth + maturity + breadth.
The best held-out model is applied to the 237 clean candidates; category
medians from v1 are kept alongside for comparison. No fees/revenue field
exists in this snapshot, so that refinement is still outstanding.
Outputs: analysis/implied-value-model-v2-2026-11-23.json/.md
"""
import json, math, statistics
from collections import Counter

BASE = "/home/hatch/workspace/makefun/token-radar-01"
SNAP = f"{BASE}/data/protocols-2026-11-21.json"
FILT = f"{BASE}/analysis/token-mapping-full-filter-2026-11-22.json"
SNAP_TS = 1795219200.0  # 2026-11-21 00:00 UTC

def tvl(p):
    return p.get("tvl") or 0.0

def age_years(p):
    la = p.get("listedAt")
    if not la:
        return None
    return max(0.0, (SNAP_TS - la) / 86400.0 / 365.25)

def growth(p):
    c = p.get("change_7d")
    if c is None:
        return 0.0
    return max(-0.60, min(1.00, c / 100.0))

snap = json.load(open(SNAP))
traded = [p for p in snap if p.get("mcap") and tvl(p) >= 5e6]
EXCLUDE_CATS = {"CEX", "Canonical Bridge", "Bridge"}
fit = []
for p in traded:
    r = p["mcap"] / tvl(p)
    if p.get("category") in EXCLUDE_CATS or r > 5 or r < 0.002:
        continue
    fit.append(p)
assert len(fit) == 91, len(fit)

ages_fit = [age_years(p) for p in fit if age_years(p) is not None]
MED_AGE = statistics.median(ages_fit)
print(f"fitted n={len(fit)}; median age {MED_AGE:.2f}y (n={len(ages_fit)} with listedAt)")

def feats(p, spec):
    x = [math.log10(tvl(p))]
    if "growth" in spec:
        x.append(growth(p))
    if "maturity" in spec:
        a = age_years(p)
        if a is None:
            a = MED_AGE
        x.append(math.log10(a + 0.25))
    if "breadth" in spec:
        x.append(math.log10(max(1, len(p.get("chains") or []))))
    return x

def ols_fit(rows, spec):
    # Multiple OLS via normal equations, Gaussian elimination (stdlib).
    X = [feats(p, spec) for p in rows]
    y = [math.log10(p["mcap"]) for p in rows]
    k = len(X[0])
    # augment with intercept
    X = [[1.0] + row for row in X]
    k += 1
    A = [[sum(X[t][i] * X[t][j] for t in range(len(X))) for j in range(k)] for i in range(k)]
    b = [sum(X[t][i] * y[t] for t in range(len(X))) for i in range(k)]
    # solve A beta = b
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(k):
        piv = max(range(col, k), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(k):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [v - f * w for v, w in zip(M[r], M[col])]
    return [M[i][k] for i in range(k)]

def predict(p, beta, spec):
    x = [1.0] + feats(p, spec)
    return 10 ** sum(b * v for b, v in zip(beta, x))

def factor_errors(rows, beta, spec):
    errs = []
    for p in rows:
        pred = predict(p, beta, spec)
        errs.append(abs(math.log10(pred / p["mcap"])))
    fac = [10 ** e for e in errs]
    return {
        "n": len(rows),
        "median_factor_error": round(statistics.median(fac), 2),
        "mean_log10_abs_error": round(statistics.mean(errs), 3),
        "within_2x_pct": round(100 * sum(1 for f in fac if f <= 2) / len(fac), 1),
        "within_5x_pct": round(100 * sum(1 for f in fac if f <= 5) / len(fac), 1),
    }

fit_sorted = sorted(fit, key=lambda p: p["name"].lower())
test = [p for i, p in enumerate(fit_sorted) if i % 5 == 4]
train = [p for i, p in enumerate(fit_sorted) if i % 5 != 4]

SPECS = {
    "M0_size_only_OLS": (),
    "M1_+growth": ("growth",),
    "M2_+growth_maturity": ("growth", "maturity"),
    "M3_+growth_maturity_breadth": ("growth", "maturity", "breadth"),
}
results = {}
for name, spec in SPECS.items():
    beta_tr = ols_fit(train, spec)
    held = factor_errors(test, beta_tr, spec)
    beta_full = ols_fit(fit, spec)
    # in-sample fit on all 91 for reference
    ins = factor_errors(fit, beta_full, spec)
    results[name] = {"spec": list(spec), "beta_train": [round(b, 4) for b in beta_tr],
                     "beta_full": [round(b, 4) for b in beta_full],
                     "held_out": held, "in_sample_full": ins}
    print(name, "held-out:", held, "beta_train:", [round(b, 3) for b in beta_tr])

best_name = min(SPECS, key=lambda n: results[n]["held_out"]["median_factor_error"])
print("best held-out:", best_name, results[best_name]["held_out"])
best_spec = SPECS[best_name]
best_beta = ols_fit(fit, best_spec)

# --- apply best model + v1 category median to clean candidates ---
filt = json.load(open(FILT))
rows = filt["all_rows"]
clean = [r for r in rows if r.get("verdict") == "CANDIDATE" and not r.get("trap_flags")]
byname = {p["name"]: p for p in snap}
v1 = json.load(open(f"{BASE}/analysis/implied-value-model-2026-11-23.json"))
v1_by_name = {r["name"]: r for r in v1["all_implied"]}

applied = []
for r in clean:
    p = byname.get(r["name"])
    if not p:
        continue
    implied_v2 = predict(p, best_beta, best_spec)
    v1r = v1_by_name.get(r["name"], {})
    applied.append({
        "name": r["name"], "category": r["category"], "tvl_usd": r["tvl_usd"],
        "change_7d_pct": p.get("change_7d"),
        "age_years": round(age_years(p), 2) if age_years(p) is not None else None,
        "age_imputed": age_years(p) is None,
        "n_chains": len(p.get("chains") or []),
        "implied_value_v2_usd": round(implied_v2),
        "implied_value_v1_median_usd": v1r.get("implied_value_usd"),
        "implied_value_v1_loglog_usd": v1r.get("implied_value_loglog_usd"),
        "traded_comps_in_category": v1r.get("traded_comps_in_category"),
    })
applied.sort(key=lambda x: -x["implied_value_v2_usd"])
for r in applied[:15]:
    print(f"  v2 ${r['implied_value_v2_usd']/1e6:,.0f}M  {r['name']} ({r['category']}, TVL ${r['tvl_usd']/1e6:,.0f}M, 7d {r['change_7d_pct']}%, age {r['age_years']}y)  v1-median ${ (r['implied_value_v1_median_usd'] or 0)/1e6:,.0f}M")

out = {
    "date": "2026-11-23",
    "snapshot": "2026-11-21",
    "method": "v2: nested log-log OLS on the v1 fitted set (n=91), same held-out split; M0 replicates v1 OLS; M1 adds change_7d growth; M2 adds listedAt maturity; M3 adds chain breadth. No kit extraction, no network.",
    "median_age_years_imputed": round(MED_AGE, 3),
    "models": results,
    "best_model": best_name,
    "best_beta_full": [round(b, 4) for b in best_beta],
    "v1_benchmark_held_out": {"median_model": 4.26, "loglog_ols": 2.50},
    "applied_to_clean_candidates": len(applied),
    "top_implied_v2": applied[:25],
    "all_implied_v2": applied,
    "caveats": [
        "Held-out test is only n=18, so a small change in median factor error is noisy — treat model ranking as indicative, not decisive.",
        "change_7d is a 7-day TVL move in a down week (fitted median -14%); it is a noisy growth proxy, not a growth rate.",
        "listedAt is a listing date, not a launch date; 23/91 fitted rows and 8/237 candidates lack it and were imputed at the median age.",
        "No fees/revenue field exists in this snapshot — the valuation basis the top categories (Risk Curators, Onchain Capital Allocator) most need is still missing.",
        "Category-comps problem from v1 is unchanged: Risk Curators and Onchain Capital Allocator still have almost no traded comps, so v2's global OLS still values them mainly by size.",
    ],
}
json.dump(out, open(f"{BASE}/analysis/implied-value-model-v2-2026-11-23.json", "w"), indent=2)
print("wrote analysis/implied-value-model-v2-2026-11-23.json")
