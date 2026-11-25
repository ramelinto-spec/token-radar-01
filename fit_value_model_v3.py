#!/usr/bin/env python3
"""Fit implied-value model v3 for Token Radar (Path A, step 2) — 24 Nov 2026.

Builds on v2 (fit_value_model_v2.py): same fitted set (91 traded protocols,
TVL>=US$5m, mcap>0, excluding CEX/Canonical Bridge/Bridge and ratio
outliers >5x / <0.002x), same deterministic held-out split (sorted by name,
every 5th row held out: train 73, test 18), same snapshot
(DefiLlama 2026-11-21). No kit extraction, no network, stdlib only.

v3 adds revenue, using the availability check in
analysis/fee-revenue-availability-2026-11-24.md:
  * Revenue source: data/revenue-overview-2026-11-24.json
    (api.llama.fi/overview/fees?dataType=dailyRevenue, 2,928 protocols,
    downloaded 24 Nov). Joined to the snapshot by DefiLlama id
    (snapshot `id` == revenue `defillamaId`), name fallback.
  * Uses REVENUE 30d annualised (total30d * 12), never raw Fees:
    for curators Fees is total yield generated, not curator income
    (Sentora fee 30d $6.02m vs revenue 30d $0.71m).
  * Zero/missing handling (31/91 fitted rows, 127/237 candidates have no
    revenue 30d > 0): revenue enters as log10(annualised revenue + $10k
    floor) so zero/missing rows stay in the SAME 91-row fit — no subset
    refit, like-for-like with v2. A has_revenue indicator is tested as
    a separate variant. The floor is arbitrary; it is reported, and the
    held-out test is what decides whether revenue helps at all.
  * Caveat carried from the availability check: revenue data is 24 Nov,
    snapshot is 21 Nov (3-day gap); the /overview/revenue endpoint itself
    returned HTTP 500 on 24 Nov, so this uses the ?dataType=dailyRevenue
    overview instead.

Nested models on the SAME held-out test set:
  M3 v2 best (size + growth + maturity + breadth) — benchmark
  M4 M3 + log10(rev_ann + 10k)
  M5 M3 + log10(rev_ann + 10k) + has_revenue indicator
  M6 M3 + has_revenue indicator only
The best held-out model is applied to the 237 clean candidates.
Outputs: analysis/implied-value-model-v3-2026-11-24.json/.md
"""
import json, math, statistics

BASE = "/home/hatch/workspace/makefun/token-radar-01"
SNAP = f"{BASE}/data/protocols-2026-11-21.json"
FILT = f"{BASE}/analysis/token-mapping-full-filter-2026-11-22.json"
REV = f"{BASE}/data/revenue-overview-2026-11-24.json"
SNAP_TS = 1795219200.0  # 2026-11-21 00:00 UTC
REV_FLOOR_USD = 10_000.0  # annualised-revenue floor so log is defined at 0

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
rev_rows = json.load(open(REV))["protocols"]
rev_by_id = {str(r.get("defillamaId")): r for r in rev_rows if r.get("defillamaId")}
rev_by_name = {r["name"]: r for r in rev_rows if r.get("name")}

def revenue_30d(p):
    """Revenue 30d in USD, or None if the protocol has no revenue row."""
    r = rev_by_id.get(str(p.get("id"))) or rev_by_name.get(p.get("name"))
    if r is None:
        return None
    v = r.get("total30d")
    return float(v) if v is not None else None

def has_revenue(p):
    v = revenue_30d(p)
    return 1.0 if (v is not None and v > 0) else 0.0

def log_rev_ann(p):
    v = revenue_30d(p)
    ann = (v or 0.0) * 12.0
    return math.log10(ann + REV_FLOOR_USD)

traded = [p for p in snap if p.get("mcap") and tvl(p) >= 5e6]
EXCLUDE_CATS = {"CEX", "Canonical Bridge", "Bridge"}
fit = []
for p in traded:
    r = p["mcap"] / tvl(p)
    if p.get("category") in EXCLUDE_CATS or r > 5 or r < 0.002:
        continue
    fit.append(p)
assert len(fit) == 91, len(fit)
n_rev_pos = sum(1 for p in fit if has_revenue(p) == 1.0)
n_rev_missing = sum(1 for p in fit if revenue_30d(p) is None)
n_rev_zero = sum(1 for p in fit if revenue_30d(p) == 0)
print(f"fitted n={len(fit)}; revenue>0: {n_rev_pos}, revenue==0: {n_rev_zero}, "
      f"no revenue row: {n_rev_missing}")

ages_fit = [age_years(p) for p in fit if age_years(p) is not None]
MED_AGE = statistics.median(ages_fit)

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
    if "logrev" in spec:
        x.append(log_rev_ann(p))
    if "hasrev" in spec:
        x.append(has_revenue(p))
    return x

def ols_fit(rows, spec):
    X = [feats(p, spec) for p in rows]
    y = [math.log10(p["mcap"]) for p in rows]
    k = len(X[0])
    X = [[1.0] + row for row in X]
    k += 1
    A = [[sum(X[t][i] * X[t][j] for t in range(len(X))) for j in range(k)] for i in range(k)]
    b = [sum(X[t][i] * y[t] for t in range(len(X))) for i in range(k)]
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

BASE_SPEC = ("growth", "maturity", "breadth")  # v2 M3
SPECS = {
    "M3_v2_best": BASE_SPEC,
    "M4_M3+logrev": BASE_SPEC + ("logrev",),
    "M5_M3+logrev+hasrev": BASE_SPEC + ("logrev", "hasrev"),
    "M6_M3+hasrev_only": BASE_SPEC + ("hasrev",),
}
results = {}
for name, spec in SPECS.items():
    beta_tr = ols_fit(train, spec)
    held = factor_errors(test, beta_tr, spec)
    beta_full = ols_fit(fit, spec)
    ins = factor_errors(fit, beta_full, spec)
    results[name] = {"spec": list(spec), "beta_train": [round(b, 4) for b in beta_tr],
                     "beta_full": [round(b, 4) for b in beta_full],
                     "held_out": held, "in_sample_full": ins}
    print(name, "held-out:", held, "beta_train:", [round(b, 3) for b in beta_tr])

best_name = min(SPECS, key=lambda n: results[n]["held_out"]["median_factor_error"])
print("best held-out:", best_name, results[best_name]["held_out"])
best_spec = SPECS[best_name]
best_beta = ols_fit(fit, best_spec)

# --- apply best model to clean candidates ---
filt = json.load(open(FILT))
rows = filt["all_rows"]
clean = [r for r in rows if r.get("verdict") == "CANDIDATE" and not r.get("trap_flags")]
byname = {p["name"]: p for p in snap}
v2 = json.load(open(f"{BASE}/analysis/implied-value-model-v2-2026-11-23.json"))
v2_by_name = {r["name"]: r for r in v2["all_implied_v2"]}

applied = []
for r in clean:
    p = byname.get(r["name"])
    if not p:
        continue
    rev30 = revenue_30d(p)
    applied.append({
        "name": r["name"], "category": r["category"], "tvl_usd": r["tvl_usd"],
        "change_7d_pct": p.get("change_7d"),
        "age_years": round(age_years(p), 2) if age_years(p) is not None else None,
        "age_imputed": age_years(p) is None,
        "n_chains": len(p.get("chains") or []),
        "revenue_30d_usd": rev30,
        "revenue_annualised_usd": round(rev30 * 12) if rev30 is not None else None,
        "has_revenue": has_revenue(p) == 1.0,
        "implied_value_v3_usd": round(predict(p, best_beta, best_spec)),
        "implied_value_v2_usd": (v2_by_name.get(r["name"]) or {}).get("implied_value_v2_usd"),
    })
applied.sort(key=lambda x: -x["implied_value_v3_usd"])
for r in applied[:15]:
    rev_s = f"${r['revenue_30d_usd']/1e6:,.2f}M/30d" if r["revenue_30d_usd"] else "no rev"
    print(f"  v3 ${r['implied_value_v3_usd']/1e6:,.0f}M  {r['name']} ({r['category']}, "
          f"TVL ${r['tvl_usd']/1e6:,.0f}M, {rev_s})  v2 ${((r['implied_value_v2_usd'] or 0)/1e6):,.0f}M")

n_cand_rev = sum(1 for r in applied if r["has_revenue"])
out = {
    "date": "2026-11-24",
    "snapshot": "2026-11-21",
    "revenue_source": "data/revenue-overview-2026-11-24.json (api.llama.fi/overview/fees?dataType=dailyRevenue, 2,928 protocols, 24 Nov 2026); joined by DefiLlama id, name fallback",
    "method": "v3: nested log-log OLS on the v1/v2 fitted set (n=91), same held-out split (train 73 / test 18); M3 replicates v2 best; M4/M5/M6 add annualised revenue-30d as log10(rev_ann + $10k floor) and/or a has_revenue indicator. Revenue, never raw Fees. No kit extraction, no network.",
    "revenue_floor_usd_annualised": REV_FLOOR_USD,
    "fitted_revenue_coverage": {"n": 91, "revenue_gt_0": n_rev_pos,
                                "revenue_eq_0": n_rev_zero, "no_revenue_row": n_rev_missing},
    "candidate_revenue_coverage": {"n": len(applied), "revenue_gt_0": n_cand_rev,
                                   "no_revenue_gt_0": len(applied) - n_cand_rev},
    "median_age_years_imputed": round(MED_AGE, 3),
    "models": results,
    "best_model": best_name,
    "best_beta_full": [round(b, 4) for b in best_beta],
    "v2_benchmark_held_out": {"M3_median_factor_error": 2.00},
    "applied_to_clean_candidates": len(applied),
    "top_implied_v3": applied[:25],
    "all_implied_v3": applied,
    "caveats": [
        "Held-out test is only n=18, so a small change in median factor error is noisy — treat model ranking as indicative, not decisive.",
        "Revenue data is 24 Nov, snapshot is 21 Nov (3-day gap); the /overview/revenue endpoint returned HTTP 500 on 24 Nov, so the ?dataType=dailyRevenue overview was used instead.",
        "The $10k annualised-revenue floor is arbitrary; zero/missing rows are kept in the fit via the floor and (in M5) the has_revenue indicator, not dropped.",
        "Revenue multiples remain too dispersed to price (top-5 implied/annualised-revenue 2.5x-89.6x in the availability check) — revenue can at best re-rank, not set a price, same as TVL in v1/v2.",
        "Tydro's v2 fragility is unchanged in kind: its rank still leans on the clipped +293% change_7d outlier; check its v3 rank and revenue ($43.5k/30d) before the board ranks it near the top.",
    ],
}
json.dump(out, open(f"{BASE}/analysis/implied-value-model-v3-2026-11-24.json", "w"), indent=2)
print("wrote analysis/implied-value-model-v3-2026-11-24.json")
