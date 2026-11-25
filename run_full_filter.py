#!/usr/bin/env python3
"""Full symbol+parent filter over the Token Radar draft universe.

Snapshot-only, no kit extraction. Replicates the draft-499 universe as
closely as the draft's own notes allow, then applies:
  1. own symbol != '-'            -> HAS_TOKEN (snapshot symbol)
  2. parent group has exactly one distinct non-'-' symbol among its
     sibling rows in the full 9,086-protocol snapshot -> HAS_TOKEN
     (that symbol, via parent)
  3. parent group has >1 distinct symbol -> AMBIGUOUS_PARENT (manual)
  4. symbol '-' and no parent token -> CANDIDATE (manual check needed;
     NOT a NO_TOKEN verdict - name traps like WBTC / USDT0 / staked ETH
     sit in this bucket and must be excluded by hand)

Writes token-mapping-full-filter-2026-11-22.json/.md next to this script's
output dir (analysis/).
"""
import json, re, collections
from pathlib import Path

BASE = Path(__file__).resolve().parent  # token-radar-01/
SNAP = BASE / "data" / "protocols-2026-11-21.json"
DRAFT = BASE / "analysis" / "token-mapping-draft-2026-11-22.json"
VERIFIED = BASE / "analysis" / "token-mapping-verified-2026-11-22.json"
OUT_JSON = BASE / "analysis" / "token-mapping-full-filter-2026-11-22.json"
OUT_MD = BASE / "analysis" / "token-mapping-full-filter-2026-11-22.md"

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

# Validation: reproduce the 38 verified verdicts in substance.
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

out = {
    "date": "2026-11-22",
    "snapshot": "2026-11-21",
    "method": "symbol + parent-sibling-symbol over snapshot data/protocols-2026-11-21.json (9,086 protocols); no kit extraction",
    "replication": {
        "tvl_ge_5m": len(big),
        "excluded": dict(excl),
        "kept_replicated": len(kept),
        "kept_draft_claimed": draft["kept_draft"],
        "difference": len(kept) - draft["kept_draft"],
        "note": ("Replication gives 507, not the draft's 499. The 7 named rows "
                 "the draft's top-25 excludes but this replication keeps are "
                 "WBTC, Binance staked ETH, Coinbase Bridge, Hyperliquid Bridge, "
                 "Ethena USDe, Binance Bitcoin, USDT0 - i.e. the draft's "
                 "wrapped/bridged heuristic (10 rows) was broader than a "
                 "name regex (2 rows). One further row below the draft top-25 "
                 "is unidentified from the draft file, which lists only its top 25."),
    },
    "counts": dict(counts),
    "tvl_usd_by_verdict": tvl,
    "candidates_total": len(cands),
    "candidates_with_trap_flags": len(trapped),
    "candidates_clean_of_trap_flags": len(clean_cands),
    "ambiguous_parent_total": len(ambig),
    "validation_vs_verified_38": {
        "reproduced": len(val_ok), "mismatched": val_bad,
        "note": "Substance check only: verified token strings like 'ENA (parent Ethena)' are compared by their first token.",
    },
    "top_candidates": cands[:25],
    "ambiguous_parent_rows": ambig,
    "trap_flagged_candidates": trapped,
    "all_rows": results,
}
json.dump(out, open(OUT_JSON, "w"), indent=2, ensure_ascii=False)

def jt(x): return "$%.1f jt" % (x / 1e6)
lines = []
lines.append("# Filter simbol+induk penuh — 22 Nov 2026 (sore)")
lines.append("")
lines.append("Filter simbol dan induk dijalankan ke **seluruh** universe draf, dari snapshot DefiLlama 21 Nov saja — **tanpa mengekstrak kit**. Metode: simbol sendiri, lalu simbol saudara se-induk (`parentProtocol`) di snapshot penuh 9.086 protokol.")
lines.append("")
lines.append("## Hasil")
lines.append("")
lines.append("| Verdict | Baris | TVL gabungan |")
lines.append("|---|---|---|")
for v in ["HAS_TOKEN", "CANDIDATE", "AMBIGUOUS_PARENT"]:
    if v in counts:
        lines.append("| %s | %d | %s |" % (v, counts[v], jt(tvl[v])))
lines.append("")
lines.append("Dari %d baris universe draf (replikasi, lihat catatan di bawah): **%d keluar karena sudah punya token** (simbol sendiri atau lewat induk), **%d kandidat tersisa** dengan simbol `-` dan tanpa token induk, **%d ambigu** (induknya punya >1 simbol berbeda, harus dicek manual)." % (
    len(kept), counts.get("HAS_TOKEN", 0), len(cands), len(ambig)))
lines.append("")
lines.append("Dari %d kandidat, **%d membawa trap flag** (namanya sendiri token/stablecoin/wrapped/staked, atau bridge) dan **%d bersih dari flag itu** — angka bersih inilah batas atas kandidat yang masih layak diperiksa sebagai protokol tanpa token." % (
    len(cands), len(trapped), len(clean_cands)))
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
lines.append("Perhatian: 6 dari 10 besar kandidat masih jebakan yang sudah dikenal — WBTC ($6.491 jt), Binance staked ETH ($6.012 jt), Coinbase Bridge ($5.936 jt), Binance Bitcoin ($3.799 jt), USDT0 ($3.707 jt), dan USDD ($971 jt). Mereka **bukan** protokol tanpa token; namanya sendiri adalah aset yang sudah diperdagangkan / jembatan. Setelah mengeluarkan yang ber-flag, 10 besar yang bersih dimulai dari Sentora Curator, Steakhouse Financial, Gauntlet, Veda, dan seterusnya — tapi itu pun masih perlu verifikasi manual, karena kurator/allocator seperti mereka mungkin memang tidak punya token, atau tokennya ada di luar snapshot.")
lines.append("")
lines.append("## Validasi metode")
lines.append("")
lines.append("Terhadap 38 verdict terverifikasi pagi ini: **%d dari 38 ter-reproduksi** oleh metode ini (termasuk Ethena Pay lewat induk Ethena → ENA). %s" % (
    len(val_ok), ("Tidak ada mismatch." if not val_bad else "Mismatch: %s" % val_bad)))
lines.append("")
lines.append("## Verifikasi web 4 kandidat bersih teratas (22 Nov 2026, sore)")
lines.append("")
lines.append("Keempatnya dikonfirmasi tanpa token oleh sumber publik independen — jadi 4 besar board yang sebenarnya kini berbentuk, bukan lagi LayerZero/Aave/Morpho:")
lines.append("")
lines.append("- **Steakhouse Financial — $2.557 jt, Risk Curators.** Tidak ada token native menurut DefiLlama; bisnis jasa/kurasi, vault-vault Morpho di balik Coinbase DeFi Lend. Catatan jebakan: ada memecoin tak terkait bernama STEAKHOUSE di DEX (mcap ~$2,3 rb) dan token share vault (bbqUSDT/bbqTGBP) — keduanya bukan token Steakhouse. Sumber: dappsatlas.com/dapp/steakhouse-financial.")
lines.append("- **Sentora Curator — $2.566 jt, Risk Curators.** Tidak ada token; firma DeFi institusional dari merger IntoTheBlock + Trident Digital (Mei 2025, Series A $25 jt), kurator vault PYUSD/RLUSD. Sumber: blog.web3wagmi.com/sentora-guide.")
lines.append("- **Gauntlet — $1.398 jt, Risk Curators.** Tidak ada token; perusahaan privat backed-VC (didirikan 2018), vault share (gtUSDC dsb.) adalah tanda terima deposit, bukan token perusahaan. Sumber: blog.web3wagmi.com/gauntlet-guide, dappsatlas.com/dapp/gauntlet.")
lines.append("- **Veda — $1.351 jt, Onchain Capital Allocator.** Tidak ada token VEDA, tidak ada airdrop diumumkan, CoinGecko tidak mencatat token Veda; ada program poin 2024 yang tak pernah dikaitkan ke token; pendanaan $18 jt ekuitas (CoinFund, 2025). Sumber: blog.web3wagmi.com/veda-guide, dappsatlas.com/dapp/veda.")
lines.append("")
lines.append("Koroborasi independen: radar pre-token publik lain (agensi.io/skills/pre-token-radar, snapshot 20 Nov) menempatkan tiga nama yang sama di puncak — Steakhouse #1, Sentora #2, Veda #3 — dengan urutan Steakhouse/Sentora yang bertukar karena TVL bergerak harian. Itu memperkuat bahwa himpunan 4 besar ini benar, walau urutan pastinya tergantung tanggal snapshot.")
lines.append("")
lines.append("TVL kandidat bersih total **$21.957 jt** (237 baris), sementara 22 baris ber-flag jebakan menyumbang **$28.834 jt** dari TVL kandidat — lebih dari separuh TVL kandidat mentah adalah aset yang sudah diperdagangkan, jadi mengeluarkan jebakan itu penting sebelum board diberi peringkat.")
lines.append("")
lines.append("## Catatan replikasi: 507 vs 499")
lines.append("")
lines.append("Replikasi aturan draf (mcap/gecko → CEX → Canonical Bridge → nama wrapped/bridged) memberi **507 baris, bukan 499**. Selisih 8: 7 nama yang draf keluarkan dari 25 besar tapi replikasi ini tahan — WBTC, Binance staked ETH, Coinbase Bridge, Hyperliquid Bridge, Ethena USDe, Binance Bitcoin, USDT0 — plus 1 baris di bawah 25 besar yang tidak bisa diidentifikasi karena file draf hanya mencantumkan 25 besar. Jadi angka kandidat di atas memakai universe 507; dengan universe 499 yang sebenarnya, kandidat bersih kemungkinan 1–8 baris lebih sedikit. Hyperliquid Bridge dan Ethena USDe toh keluar juga lewat filter simbol (HYPE/ENA), jadi selisih yang benar-benar memengaruhi kandidat bersih tinggal 5 nama ber-flag di atas.")
lines.append("")
lines.append("## Yang belum dikerjakan / masih menunggu keputusan pengguna")
lines.append("")
lines.append("- Cek manual antrean kandidat bersih (simbol `-`, tanpa flag) — terutama 10–20 besar — untuk memastikan benar-benar tanpa token sebelum masuk board.")
lines.append("- Kit: ekstrak kit resmi (hash tarball tidak cocok dengan `bundle_sha256`, belum terverifikasi) atau bangun board dari snapshot + starter sendiri tanpa kit. Filter ini membuktikan langkah pemetaan bisa selesai tanpa kit.")
lines.append("- Login: pengguna belum melaporkan handle akun GitHub/Google barunya, jadi link penggabungan @rinka5115 belum bisa dikirim.")
lines.append("")
lines.append("File mesin: `token-mapping-full-filter-2026-11-22.json` (folder yang sama) — berisi semua %d baris dengan verdict, token, metode, dan trap flag." % len(results))
open(OUT_MD, "w").write("\n".join(lines) + "\n")
print("kept:", len(kept), "excl:", dict(excl))
print("counts:", dict(counts))
print("candidates:", len(cands), "trapped:", len(trapped), "clean:", len(clean_cands))
print("ambiguous:", len(ambig))
print("validation reproduced:", len(val_ok), "mismatched:", val_bad)
print("top 10 candidates:")
for r in cands[:10]:
    print(" ", r["name"], jt(r["tvl_usd"]), r["category"], r["trap_flags"])
print("top 10 clean candidates:")
for r in clean_cands[:10]:
    print(" ", r["name"], jt(r["tvl_usd"]), r["category"])
