#!/usr/bin/env python3
"""Fit implied-value model for Token Radar (Path A, step 2) — REBUILD 11 Dec 2026.

Training data: DefiLlama snapshot 2026-12-10 (9,222 protocols), traded
protocols with mcap>0 and TVL>=US$5m. No kit extraction.

Method (v1, size-only — no growth/maturity adjustment yet):
  * Exclude CEX / Canonical Bridge / Bridge from fitting: their mcap/TVL
    reflects an exchange or an underlying chain/wrapped asset, not a
    protocol token comparable to a pre-token protocol.
  * Exclude ratio outliers mcap/TVL > 5 or < 0.002 (a handful of
    mislabelled / dust-mcap rows).
  * Model A (primary): per-category median mcap/TVL, categories with
    n>=4; otherwise the global median of the fitted set.
  * Model B (cross-check): log-log OLS log10(mcap) = a + b*log10(TVL).
  * Held-out test: deterministic split — traded rows sorted by name,
    every 5th row held out; medians/OLS fit on the other 80% only.
    Error reported as factor error on mcap (10^|log10 error|).
  * Applied to the 237 clean candidates from
    token-mapping-full-filter-2026-11-22.json (verdict CANDIDATE,
    no trap flags). Categories with no traded comps fall back to the
    global median and are flagged low-confidence — this matters most
    for Risk Curators (0 traded comps) and Onchain Capital Allocator
    (2 traded comps), i.e. the current top 4 by TVL.

Deterministic: no randomness, no network, stdlib only.
Outputs: analysis/implied-value-model-2026-11-23.json/.md
"""
import json, math, statistics
from collections import Counter, defaultdict

BASE = "/home/hatch/workspace/makefun/token-radar-01"
SNAP = f"{BASE}/data/protocols-2026-12-10.json"
FILT = f"{BASE}/analysis/token-mapping-full-filter-2026-12-11.json"
OUT_JSON = f"{BASE}/analysis/implied-value-model-2026-12-11.json"

def tvl(p):
    return p.get("tvl") or 0.0

snap = json.load(open(SNAP))
traded = [p for p in snap if p.get("mcap") and tvl(p) >= 5e6]
print(f"traded TVL>=5m, mcap>0: {len(traded)}")

EXCLUDE_CATS = {"CEX", "Canonical Bridge", "Bridge"}
fit = []
excluded = []
for p in traded:
    r = p["mcap"] / tvl(p)
    if p.get("category") in EXCLUDE_CATS:
        excluded.append((p["name"], p["category"], "category excluded"))
    elif r > 5 or r < 0.002:
        excluded.append((p["name"], p["category"], f"ratio outlier {r:.3g}"))
    else:
        fit.append(p)
print(f"fitted set: {len(fit)}; excluded: {len(excluded)}")
for e in excluded:
    print("  excluded:", e)

ratios = [p["mcap"] / tvl(p) for p in fit]
global_med = statistics.median(ratios)
print(f"global median mcap/TVL: {global_med:.3f} (n={len(fit)})")

# --- held-out split: sorted by name, every 5th row is test ---
fit_sorted = sorted(fit, key=lambda p: p["name"].lower())
test = [p for i, p in enumerate(fit_sorted) if i % 5 == 4]
train = [p for i, p in enumerate(fit_sorted) if i % 5 != 4]
print(f"held-out: train {len(train)}, test {len(test)}")

def cat_medians(rows):
    by = defaultdict(list)
    for p in rows:
        by[p["category"]].append(p["mcap"] / tvl(p))
    return {c: statistics.median(v) for c, v in by.items() if len(v) >= 4}, Counter(p["category"] for p in rows)

train_med, train_counts = cat_medians(train)
train_global = statistics.median([p["mcap"] / tvl(p) for p in train])

def ols(rows):
    xs = [math.log10(tvl(p)) for p in rows]
    ys = [math.log10(p["mcap"]) for p in rows]
    mx, my = statistics.mean(xs), statistics.mean(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    a = my - b * mx
    return a, b

a_tr, b_tr = ols(train)

def predict_median(p, medians, g):
    return tvl(p) * medians.get(p["category"], g)

def predict_ols(p, a, b):
    return 10 ** (a + b * math.log10(tvl(p)))

def factor_errors(rows, pred_fn):
    errs = []
    for p in rows:
        pred = pred_fn(p)
        errs.append(abs(math.log10(pred / p["mcap"])))
    fac = [10 ** e for e in errs]
    return {
        "n": len(rows),
        "median_factor_error": round(statistics.median(fac), 2),
        "mean_log10_abs_error": round(statistics.mean(errs), 3),
        "within_2x_pct": round(100 * sum(1 for f in fac if f <= 2) / len(fac), 1),
        "within_5x_pct": round(100 * sum(1 for f in fac if f <= 5) / len(fac), 1),
    }

held_median = factor_errors(test, lambda p: predict_median(p, train_med, train_global))
held_ols = factor_errors(test, lambda p: predict_ols(p, a_tr, b_tr))
print("held-out median-model:", held_median)
print("held-out log-log OLS:", held_ols, f"a={a_tr:.3f} b={b_tr:.3f}")

# --- full fit for application ---
full_med, full_counts = cat_medians(fit)
a_full, b_full = ols(fit)
print("full-fit OLS: a=%.3f b=%.3f" % (a_full, b_full))
print("category medians (n>=4):")
for c, m in sorted(full_med.items(), key=lambda kv: -kv[1]):
    print(f"  {c}: n={full_counts[c]} median={m:.3f}")

# --- apply to clean candidates ---
filt = json.load(open(FILT))
rows = filt["all_rows"]
clean = [r for r in rows if r.get("verdict") == "CANDIDATE" and not r.get("trap_flags")]
print(f"clean candidates: {len(clean)}")

# traded comp counts per candidate category (full fitted set)
comp_n = Counter(p["category"] for p in fit)
applied = []
for r in clean:
    cat = r["category"]
    mult = full_med.get(cat, global_med)
    source = "category_median" if cat in full_med else "global_median_fallback"
    implied = r["tvl_usd"] * mult
    implied_ols = 10 ** (a_full + b_full * math.log10(r["tvl_usd"]))
    applied.append({
        "name": r["name"], "category": cat, "tvl_usd": r["tvl_usd"],
        "multiple": round(mult, 4), "multiple_source": source,
        "traded_comps_in_category": comp_n.get(cat, 0),
        "implied_value_usd": round(implied),
        "implied_value_loglog_usd": round(implied_ols),
        "confidence": "low (no category comps; global fallback)" if cat not in full_med
                      else ("medium" if comp_n.get(cat, 0) < 8 else "medium-high"),
    })
applied.sort(key=lambda x: -x["implied_value_usd"])
for r in applied[:15]:
    print(f"  ${r['implied_value_usd']/1e6:,.0f}M  {r['name']} ({r['category']}, TVL ${r['tvl_usd']/1e6:,.0f}M, x{r['multiple']}, {r['multiple_source']}, comps={r['traded_comps_in_category']})")

out = {
    "date": "2026-12-11",
    "snapshot": "2026-12-10",
    "method": "v1 size-only: per-category median mcap/TVL (n>=4) else global median; log-log OLS cross-check; no kit extraction; no growth/maturity adjustment yet",
    "training": {
        "traded_tvl_ge_5m_mcap_gt_0": len(traded),
        "fitted_n": len(fit),
        "excluded_n": len(excluded),
        "excluded_categories": sorted(EXCLUDE_CATS),
        "excluded_rows": [{"name": n, "category": c, "reason": r} for n, c, r in excluded],
        "global_median_mcap_tvl": round(global_med, 4),
        "category_medians": {c: round(m, 4) for c, m in sorted(full_med.items())},
        "category_counts_fitted": dict(full_counts),
        "loglog_ols_full": {"a": round(a_full, 4), "b": round(b_full, 4)},
    },
    "held_out": {
        "split": "sorted by name, every 5th row held out",
        "train_n": len(train), "test_n": len(test),
        "median_model": held_median,
        "loglog_ols": held_ols,
        "loglog_ols_train": {"a": round(a_tr, 4), "b": round(b_tr, 4)},
    },
    "applied_to_clean_candidates": len(clean),
    "top_implied": applied[:25],
    "all_implied": applied,
    "caveats": [
        "Risk Curators (%d clean candidates incl. top-3 by TVL) have %d traded comp(s) in the fitted set%s: their implied values use the global median and are low-confidence, order-of-magnitude only." % (
            sum(1 for r in clean if r["category"] == "Risk Curators"),
            comp_n.get("Risk Curators", 0),
            (" (" + ", ".join("%s ratio %.2f" % (p["name"], p["mcap"] / tvl(p)) for p in fit if p["category"] == "Risk Curators") + ")" if comp_n.get("Risk Curators", 0) else "")),
        "Onchain Capital Allocator (%d clean) has %d traded comp(s)%s: both ratios are far below the global median %.3f, so global-fallback implied values for this category are likely overstated — n is too thin to trust either number; this category needs a different valuation basis (fees/revenue) before the board ranks on it." % (
            sum(1 for r in clean if r["category"] == "Onchain Capital Allocator"),
            comp_n.get("Onchain Capital Allocator", 0),
            (" (" + ", ".join("%s %.3f" % (p["name"], p["mcap"] / tvl(p)) for p in fit if p["category"] == "Onchain Capital Allocator") + ")" if comp_n.get("Onchain Capital Allocator", 0) else ""),
            global_med),
        "Median factor error on held-out traded tokens is large (see held_out): this model ranks candidates, it does not price them precisely.",
        "No growth (change_7d), maturity, revenue or fee adjustment yet — that is the next refinement before a board ranking can rely on it.",
    ],
}
json.dump(out, open(OUT_JSON, "w"), indent=2)
print("wrote analysis/implied-value-model-2026-12-11.json")
