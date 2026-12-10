#!/usr/bin/env python3
"""Full symbol+parent filter over the Token Radar draft universe — REBUILD 11 Dec 2026.

Same method as run_full_filter.py (22 Nov 2026), re-run on the fresh
DefiLlama snapshot data/protocols-2026-12-10.json (9,222 protocols).
Snapshot-only, no kit extraction. Applies:
  1. own symbol != '-'            -> HAS_TOKEN (snapshot symbol)
  2. parent group has exactly one distinct non-'-' symbol among its
     sibling rows in the full snapshot -> HAS_TOKEN (that symbol, via parent)
  3. parent group has >1 distinct symbol -> AMBIGUOUS_PARENT (manual)
  4. symbol '-' and no parent token -> CANDIDATE (manual check needed;
     NOT a NO_TOKEN verdict - name traps like WBTC / USDT0 / staked ETH
     sit in this bucket and must be excluded by hand)

Writes token-mapping-full-filter-2026-12-11.json/.md into analysis/.
"""
import json, re, collections
from pathlib import Path

BASE = Path(__file__).resolve().parent  # token-radar-01/
SNAP = BASE / "data" / "protocols-2026-12-10.json"
DRAFT = BASE / "analysis" / "token-mapping-draft-2026-11-22.json"
VERIFIED = BASE / "analysis" / "token-mapping-verified-2026-11-22.json"
OUT_JSON = BASE / "analysis" / "token-mapping-full-filter-2026-12-11.json"
OUT_MD = BASE / "analysis" / "token-mapping-full-filter-2026-12-11.md"

protos = json.load(open(SNAP))
draft = json.load(open(DRAFT))
verified = json.load(open(VERIFIED))

def has_token_field(p):
    return p.get("mcap") is not None or p.get("gecko_id")

def wrapped_name(p):
    return bool(re.search(r"\b(wrapped|bridged)\b", p["name"].lower()))

big = [p for p in protos if (p.get("tvl") or 0) >= 5_000_000]
kept, excl = [], collections.Counter()
for p in big:
    if has_token_field(p):
        excl["has_token_field"] += 1; continue
    if p.get("category") == "CEX":
        excl["cex"] += 1; continue
    if p.get("category") == "Canonical Bridge":
        excl["canonical_bridge"] += 1; continue
    if wrapped_name(p):
        excl["wrapped_or_bridged_name"] += 1; continue
    kept.append(p)

# Parent sibling symbols over the FULL snapshot (not just the draft).
parent_symbols = collections.defaultdict(set)
for p in protos:
    par = p.get("parentProtocol")
    if par and p.get("symbol") not in (None, "-"):
        parent_symbols[par].add(p["symbol"])

# Trap flags for CANDIDATE rows: name itself is a token / wrapped /
# staked / bridged asset, or a bridge of someone else's chain.
TRAP_PATTERNS = {
    "name_is_known_token_or_stablecoin": re.compile(
        r"^(wbtc|usdd|usdt0|usde|dai|usdc|usdt|tbtc|cbbtc|weth|steth|reth)$",
        re.I),
    "staked_or_wrapped_asset": re.compile(r"\b(staked|wrapped|bridged)\b", re.I),
    "bridge_of_other_chain": re.compile(r"\bbridge\b", re.I),
    "bitcoin_wrapped": re.compile(r"\bbitcoin\b", re.I),
}
def trap_flags(p):
    name = p["name"]
    return [k for k, rx in TRAP_PATTERNS.items() if rx.search(name)]

results = []
for p in sorted(kept, key=lambda x: -x["tvl"]):
    sym = p.get("symbol")
    par = p.get("parentProtocol")
    sib = parent_symbols.get(par, set()) if par else set()
    if sym not in (None, "-"):
        verdict, token, how = "HAS_TOKEN", sym, "own_symbol"
    elif len(sib) == 1:
        verdict, token, how = "HAS_TOKEN", next(iter(sib)), "parent_sibling_symbol"
    elif len(sib) > 1:
        verdict, token, how = "AMBIGUOUS_PARENT", None, "parent_has_%d_symbols" % len(sib)
    else:
        verdict, token, how = "CANDIDATE", None, "symbol_dash_no_parent_token"
    results.append({
        "name": p["name"], "category": p.get("category"),
        "tvl_usd": p.get("tvl"), "symbol": sym, "parent": par,
        "verdict": verdict, "token": token, "method": how,
        "parent_sibling_symbols": sorted(sib),
        "trap_flags": trap_flags(p) if verdict == "CANDIDATE" else [],
    })

counts = collections.Counter(r["verdict"] for r in results)
tvl = {v: sum(r["tvl_usd"] for r in results if r["verdict"] == v) for v in counts}
cands = [r for r in results if r["verdict"] == "CANDIDATE"]
ambig = [r for r in results if r["verdict"] == "AMBIGUOUS_PARENT"]
trapped = [r for r in cands if r["trap_flags"]]
clean_cands = [r for r in cands if not r["trap_flags"]]

# Validation: reproduce the 38 verified verdicts in substance (22 Nov set).
by_name = {p["name"]: p for p in protos}
val_ok, val_bad = [], []
for v in verified["manual_review_verdicts"]:
    r = next((x for x in results if x["name"] == v["name"]), None)
    if r is None:
        val_bad.append((v["name"], "not in replicated draft universe")); continue
    expect_has = v["verdict"] == "HAS_TOKEN"
    got_has = r["verdict"] == "HAS_TOKEN"
    tok = (v.get("token") or "").split(" ")[0]
    if expect_has == got_has and (not expect_has or r["token"] == tok):
        val_ok.append(v["name"])
    else:
        val_bad.append((v["name"], "expected %s %s, got %s %s" % (
            v["verdict"], v.get("token"), r["verdict"], r["token"])))

# Newly tokenized since 21 Nov snapshot: rows that were clean candidates
# in the 22 Nov filter but now carry mcap/symbol in the fresh snapshot.
old_filt = json.load(open(BASE / "analysis" / "token-mapping-full-filter-2026-11-22.json"))
old_clean = {r["name"] for r in old_filt["all_rows"]
             if r["verdict"] == "CANDIDATE" and not r["trap_flags"]}
newly_tokenized = []
for p in protos:
    if p["name"] in old_clean and has_token_field(p):
        newly_tokenized.append({"name": p["name"], "symbol": p.get("symbol"),
                                "mcap": p.get("mcap"), "gecko_id": p.get("gecko_id"),
                                "tvl_usd": p.get("tvl")})

out = {
    "date": "2026-12-11",
    "snapshot": "2026-12-10",
    "method": "symbol + parent-sibling-symbol over snapshot data/protocols-2026-12-10.json (9,222 protocols); no kit extraction; same method as 22 Nov 2026 run",
    "replication": {
        "tvl_ge_5m": len(big),
        "excluded": dict(excl),
        "kept_replicated": len(kept),
        "kept_draft_claimed": draft["kept_draft"],
        "difference": len(kept) - draft["kept_draft"],
        "note": ("The 22 Nov draft's kept_draft (499) refers to the 21 Nov snapshot; "
                 "this run re-derives the universe from the 10 Dec snapshot, so the "
                 "difference is expected to move with the snapshot, not a method change."),
    },
    "counts": dict(counts),
    "tvl_usd_by_verdict": tvl,
    "candidates_total": len(cands),
    "candidates_with_trap_flags": len(trapped),
    "candidates_clean_of_trap_flags": len(clean_cands),
    "ambiguous_parent_total": len(ambig),
    "validation_vs_verified_38": {
        "reproduced": len(val_ok), "mismatched": val_bad,
        "note": "Substance check only: verified token strings like 'ENA (parent Ethena)' are compared by their first token. The 38 verdicts are from 22 Nov 2026; a mismatch here means the row's token status changed since then, not a method failure.",
    },
    "newly_tokenized_since_2026_11_21": newly_tokenized,
    "top_candidates": cands[:25],
    "ambiguous_parent_rows": ambig,
    "trap_flagged_candidates": trapped,
    "all_rows": results,
}
json.dump(out, open(OUT_JSON, "w"), indent=2, ensure_ascii=False)

def jt(x): return "$%.1f jt" % (x / 1e6)
lines = []
lines.append("# Filter simbol+induk penuh — 11 Des 2026 (rebuild)")
lines.append("")
lines.append("Filter simbol dan induk dijalankan ke **seluruh** universe draf, dari snapshot DefiLlama 10 Des saja — **tanpa mengekstrak kit**. Metode sama seperti 22 Nov: simbol sendiri, lalu simbol saudara se-induk (`parentProtocol`) di snapshot penuh 9.222 protokol.")
lines.append("")
lines.append("## Hasil")
lines.append("")
lines.append("| Verdict | Baris | TVL gabungan |")
lines.append("|---|---|---|")
for v in ["HAS_TOKEN", "CANDIDATE", "AMBIGUOUS_PARENT"]:
    if v in counts:
        lines.append("| %s | %d | %s |" % (v, counts[v], jt(tvl[v])))
lines.append("")
lines.append("Dari %d baris universe draf: **%d keluar karena sudah punya token** (simbol sendiri atau lewat induk), **%d kandidat tersisa** dengan simbol `-` dan tanpa token induk, **%d ambigu** (induknya punya >1 simbol berbeda, harus dicek manual)." % (
    len(kept), counts.get("HAS_TOKEN", 0), len(cands), len(ambig)))
lines.append("")
lines.append("Dari %d kandidat, **%d membawa trap flag** (namanya sendiri token/stablecoin/wrapped/staked, atau bridge) dan **%d bersih dari flag itu** — angka bersih inilah batas atas kandidat yang masih layak diperiksa sebagai protokol tanpa token." % (
    len(cands), len(trapped), len(clean_cands)))
lines.append("")
lines.append("## Baru bertoken sejak snapshot 21 Nov")
lines.append("")
if newly_tokenized:
    for r in newly_tokenized:
        lines.append("- **%s** — %s, mcap %s, TVL %s (dulu kandidat bersih, kini HAS_TOKEN; wajib dikeluarkan di rebuild)." % (
            r["name"], r["symbol"], jt(r["mcap"]) if r["mcap"] else "-", jt(r["tvl_usd"]) if r["tvl_usd"] else "-"))
else:
    lines.append("Tidak ada kandidat bersih 21 Nov yang kini bertoken.")
lines.append("")
lines.append("## 25 kandidat teratas (simbol `-`, tanpa token induk)")
lines.append("")
lines.append("| # | Nama | TVL | Kategori | Trap flag |")
lines.append("|---|---|---|---|---|")
for i, r in enumerate(cands[:25], 1):
    lines.append("| %d | %s | %s | %s | %s |" % (
        i, r["name"], jt(r["tvl_usd"]), r["category"] or "-",
        ", ".join(r["trap_flags"]) or "-"))
lines.append("")
lines.append("## Validasi metode")
lines.append("")
lines.append("Terhadap 38 verdict terverifikasi 22 Nov: **%d dari 38 ter-reproduksi** oleh metode ini. %s" % (
    len(val_ok), ("Tidak ada mismatch." if not val_bad else "Mismatch: %s" % val_bad)))
lines.append("")
lines.append("File mesin: `token-mapping-full-filter-2026-12-11.json` (folder yang sama) — berisi semua %d baris dengan verdict, token, metode, dan trap flag." % len(results))
open(OUT_MD, "w").write("\n".join(lines) + "\n")
print("kept:", len(kept), "excl:", dict(excl))
print("counts:", dict(counts))
print("candidates:", len(cands), "trapped:", len(trapped), "clean:", len(clean_cands))
print("ambiguous:", len(ambig))
print("validation reproduced:", len(val_ok), "mismatched:", val_bad)
print("newly tokenized since 21 Nov:", [(r["name"], r["symbol"]) for r in newly_tokenized])
print("top 10 clean candidates:")
for r in clean_cands[:10]:
    print(" ", r["name"], jt(r["tvl_usd"]), r["category"])
