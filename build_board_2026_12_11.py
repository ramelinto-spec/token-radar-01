#!/usr/bin/env python3
"""Build the Token Radar board (token-radar-01) WITHOUT the kit — REBUILD 11 Dec 2026.

Rebuild of the 25 Nov 2026 board on the fresh DefiLlama snapshot
data/protocols-2026-12-10.json (9,222 protocols), with the full filter
re-run, the model re-fit (see below), and manual verification refreshed.

MODEL DECISION (documented in analysis/implied-value-model-v2-2026-12-11.json):
the v2 M3 model was re-fit on the 10 Dec snapshot, but the re-fit betas
are NOT applied. Its held-out test (n=17) could not distinguish the four
specs (2.54-2.87x) and the growth coefficient flipped sign (+0.2289 ->
-0.1487), so the FROZEN 21 Nov 2026 beta_full below is retained and
applied to the fresh snapshot inputs. Median age imputed stays 2.874y.

Inputs (all local, no network, no kit):
  data/protocols-2026-12-10.json                     DefiLlama snapshot, 9,222 protocols
  analysis/token-mapping-full-filter-2026-12-11.json  480 rows: 237 HAS_TOKEN, 243 CANDIDATE
  analysis/implied-value-model-2026-12-11.json        v1 re-fit (category comps from fresh snapshot)
  analysis/implied-value-model-v2-2026-12-11.json     v2 re-fit record + beta retention decision
  analysis/implied-value-model-v3-2026-11-24.json     revenue variants (do not beat v2; 24 Nov)
  analysis/manual-verification-2026-12-11.json        manual web checks, 11 Dec 2026
  data/revenue-overview-2026-11-24.json               DefiLlama revenue overview (2,928; 16-day lag)

Outputs (deterministic: constant build date, sorted keys, rounded floats):
  board.json            ranked rows + manually excluded rows + census + meta
  dashboard/app.js      dashboard/app.js.src with __BOARD_JSON__ replaced by board.json
  dossier.json          methodology, census, verification log, limitations, provenance

Run twice: output must be byte-identical (sha256 printed at the end).
Stdlib only.
"""

import hashlib
import json
import math
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD_DATE = "2026-12-11"  # constant on purpose: keeps output deterministic
SNAPSHOT_DATE = "2026-12-10"
MODEL = "v2 M3 (log-log OLS: size + growth + maturity + breadth) — frozen 21 Nov 2026 beta"
# Frozen beta from the 21 Nov 2026 fit (see retention decision in
# analysis/implied-value-model-v2-2026-12-11.json). The 10 Dec re-fit
# betas are recorded there but NOT applied.
BETA_FULL = [2.9305, 0.5202, 0.2289, 0.1335, -0.1566]
MEDIAN_AGE = 2.874  # frozen median age imputed, same as the 21 Nov fit
ASOF_TS = 1796947200.0  # 2026-12-11 00:00 UTC (age reference date)
ONRE_MANUAL_TVL = 279_000_000  # AlphaGrowth 7 Dec 2026; DefiLlama TVL null

# Estimated gas cost per on-chain transaction, Nov 2026 averages (USD).
# Labelled as estimates in every farm plan; no fee data is invented.
GAS_PER_TX = {
    "Ethereum": 3.00, "Base": 0.30, "Arbitrum": 0.30, "Optimism": 0.30,
    "OP Mainnet": 0.30, "Solana": 0.01, "BNB Chain": 0.15, "Binance": 0.15,
    "Polygon": 0.05, "Avalanche": 0.30, "Mantle": 0.10, "Scroll": 0.10,
    "Linea": 0.10, "zkSync Era": 0.10, "Mode": 0.10, "Blast": 0.10,
    "Sonic": 0.10, "Berachain": 0.10, "Hyperliquid": 0.10, "Bitcoin": 1.50,
    "TON": 0.05, "Sui": 0.05, "Aptos": 0.05, "Stellar": 0.01,
    "Sei": 0.05, "Monad": 0.10, "Plasma": 0.10, "World Chain": 0.10,
    "Celo": 0.05, "Gnosis": 0.10, "Fantom": 0.10, "Kava": 0.10,
    "Cronos": 0.10, "ZetaChain": 0.10, "Abstract": 0.10, "Ink": 0.05,
    "Anubis": 0.10, "Flare": 0.05, "XRP Ledger": 0.01, "Starknet": 0.20,
    "Cardano": 0.20, "Near": 0.01, "Tron": 0.10, "Litecoin": 0.05,
}
DEFAULT_GAS = 0.50
STANDARD_CAPITAL_USD = 5000.0      # modelling assumption, stated in every plan
OPPORTUNITY_RATE_ANNUAL = 0.05     # 5% p.a.
HOLD_MONTHS = 6
OPPORTUNITY_COST_USD = round(STANDARD_CAPITAL_USD * OPPORTUNITY_RATE_ANNUAL * HOLD_MONTHS / 12, 2)

# Farm-plan step templates by category: (text, is_onchain_tx).
# {name} and {chain} are filled per row.
STEPS = {
    "Risk Curators": [
        ("Acquire the deposit asset (usually USDC) on {chain}", True),
        ("Deposit into {name}'s curated vault and receive vault shares", True),
        ("Hold the shares through the points/rewards window", False),
        ("Redeem shares at TGE / redemption window", True),
    ],
    "Onchain Capital Allocator": [
        ("Acquire the deposit asset (usually USDC) on {chain}", True),
        ("Deposit into {name}'s vault and receive vault shares", True),
        ("Hold the shares through the points/rewards window", False),
        ("Redeem shares at TGE / redemption window", True),
    ],
    "Lending": [
        ("Supply collateral (e.g. ETH or a stablecoin) to {name} on {chain}", True),
        ("Optionally borrow against it, keeping health factor above 1.5", True),
        ("Hold the position and accrue any points the protocol tracks", False),
        ("Repay and withdraw at TGE / when the program ends", True),
    ],
    "Liquid Staking": [
        ("Stake the native asset with {name} on {chain}", True),
        ("Receive the liquid-staking receipt token", True),
        ("Optionally use the receipt token in DeFi (LP or collateral)", True),
        ("Unstake or sell the receipt token to exit", True),
    ],
    "Bridge": [
        ("Bridge the native asset into {name} on {chain}", True),
        ("Use the bridged asset in the destination chain's DeFi", True),
        ("Bridge back before the snapshot / TGE window closes", True),
    ],
    "Dexs": [
        ("Provide liquidity to {name}'s main pool on {chain}", True),
        ("Hold the LP position and collect trading fees", False),
        ("Remove liquidity at TGE / when the program ends", True),
    ],
    "RWA": [
        ("Complete KYC if the issuer requires it", False),
        ("Deposit stablecoins into {name} on {chain}", True),
        ("Receive the yield-bearing token and hold it", True),
        ("Optionally use the token as collateral in lending", True),
        ("Redeem at TGE / when the program ends", True),
    ],
    "Prediction Market": [
        ("Fund the account with USDC on {chain}", True),
        ("Trade markets regularly (volume, not wash trading)", True),
        ("Provide liquidity where the market supports it", True),
    ],
    "Yield Aggregator": [
        ("Deposit the vault's underlying asset into {name} on {chain}", True),
        ("Hold the vault shares while the strategy compounds", False),
        ("Withdraw at TGE / when the program ends", True),
    ],
    "Yield": [
        ("Deposit the vault's underlying asset into {name} on {chain}", True),
        ("Hold the vault shares while the strategy compounds", False),
        ("Withdraw at TGE / when the program ends", True),
    ],
    "Collateral Markets": [
        ("Deposit collateral into a {name} vault on {chain}", True),
        ("Hold the position and accrue any points the protocol tracks", False),
        ("Withdraw at TGE / when the program ends", True),
    ],
    "Basis Trading": [
        ("Deposit into {name}'s basis strategy on {chain}", True),
        ("Hold the position and accrue any points the protocol tracks", False),
        ("Withdraw at TGE / when the program ends", True),
    ],
    "CDP": [
        ("Lock collateral in {name} on {chain} and mint its stable asset", True),
        ("Hold or use the minted asset in DeFi", True),
        ("Repay and unlock collateral at TGE / when the program ends", True),
    ],
    "Restaked BTC": [
        ("Stake BTC through {name} on {chain} and receive the receipt token", True),
        ("Hold the receipt token; optionally use it as collateral", True),
        ("Unstake / redeem at TGE / when the program ends", True),
    ],
    "Payments": [
        ("No farmable on-chain action: {name} is a payment rail, not a yield product", False),
    ],
    "Chain": [
        ("No farmable on-chain action: {name} is a chain, not a protocol with a token program", False),
    ],
}
DEFAULT_STEPS = [
    ("Deposit into {name}'s main product on {chain}", True),
    ("Hold the position and accrue any points the protocol tracks", False),
    ("Withdraw at TGE / when the program ends", True),
]


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return json.load(fh)


def gas_per_tx(chain):
    return GAS_PER_TX.get(chain, DEFAULT_GAS)


def farm_plan(name, category, chain):
    """Costed farm plan. All money figures are model estimates, labelled as such."""
    templates = STEPS.get(category, DEFAULT_STEPS)
    steps = [t.format(name=name, chain=chain) for t, _ in templates]
    n_tx = sum(1 for _, is_tx in templates if is_tx)
    gas = round(n_tx * gas_per_tx(chain), 2)
    return {
        "steps": steps,
        "est_gas_usd": gas,
        "capital_usd": STANDARD_CAPITAL_USD,
        "opportunity_cost_usd": OPPORTUNITY_COST_USD,
        "break_even_airdrop_usd": round(gas + OPPORTUNITY_COST_USD, 2),
        "assumptions": (
            "Standard $5,000 test capital; 5%% p.a. opportunity cost over 6 months; "
            "gas per tx is a Nov 2026 chain average estimate (%s, $%.2f/tx). "
            "No fee, APY or airdrop value is invented — the airdrop value is unknown, "
            "so break-even is only the cost that any future distribution must cover."
            % (chain, gas_per_tx(chain))
        ),
    }


def verdict_for(name, status, rank, points_program):
    """Farm / thin / skip decision. Honest: unverified rows are thin by default."""
    if name == "Lightning Network":
        return ("skip", "No issuer, no company and no token path — a payment rail, not a farmable launch.")
    if name == "RockawayX":
        return ("thin", "Investment firm, not a protocol. Farm its curated vaults (Kamino, Upshift), not a token.")
    if status == "verified_tokenless":
        if points_program or rank <= 10:
            return ("farm", "Verified tokenless" + (" with an active points program." if points_program else "; top-10 model rank."))
        return ("thin", "Verified tokenless, but no points program found — farm only if a program appears.")
    if status == "candidate_receipt_token":
        return ("thin", "Protocol issues a traded receipt token and has no governance token; the thesis is a future governance token (LDO/RPL precedent).")
    return ("thin", "Not manually verified — model rank only. Check token status before farming.")


def predict_implied(tvl, change_7d_pct, age_years, n_chains):
    """Frozen v2 M3 beta applied to fresh snapshot inputs (see module docstring)."""
    g = 0.0 if change_7d_pct is None else max(-0.60, min(1.00, change_7d_pct / 100.0))
    a = MEDIAN_AGE if age_years is None else age_years
    logv = (BETA_FULL[0] + BETA_FULL[1] * math.log10(tvl) + BETA_FULL[2] * g
            + BETA_FULL[3] * math.log10(a + 0.25)
            + BETA_FULL[4] * math.log10(max(1, n_chains)))
    return 10 ** logv


def age_years_from_listed(listed_at):
    if not listed_at:
        return None
    return max(0.0, (ASOF_TS - listed_at) / 86400.0 / 365.25)


def main():
    filt = load("analysis/token-mapping-full-filter-2026-12-11.json")
    model_v1 = load("analysis/implied-value-model-2026-12-11.json")
    model2 = load("analysis/implied-value-model-v2-2026-12-11.json")
    model2_frozen = load("analysis/implied-value-model-v2-2026-11-23.json")
    model3 = load("analysis/implied-value-model-v3-2026-11-24.json")
    verif = load("analysis/manual-verification-2026-12-11.json")
    snap = load("data/protocols-2026-12-10.json")
    revenue = load("data/revenue-overview-2026-11-24.json")

    snap_by_name = {row["name"]: row for row in snap}
    comps_by_name = {row["name"]: row for row in model_v1["all_implied"]}
    rev_by_id = {p["defillamaId"]: p for p in revenue["protocols"] if p.get("defillamaId")}
    rev_by_name = {p["name"]: p for p in revenue["protocols"] if p.get("name")}

    excluded = verif["excluded_2026_12_11"]
    reserve = verif["reserve_2026_12_11"]
    # Merged verified dicts: later checks override earlier ones.
    verified = {}
    verified.update(verif["prior_verified"])
    verified.update(verif["verified_2026_11_25"])
    verified.update(verif["verified_2026_12_08"])
    verified.update(verif["verified_2026_12_11"])

    # Token status per clean candidate.
    def token_status(name):
        if name in excluded:
            return "excluded_has_token"
        if name in reserve:
            return "excluded_listed_parent_reserve"
        if name in verified:
            return verified[name]["status"]
        return "candidate_unverified"

    def verification_source(name):
        if name in excluded:
            return excluded[name]["source"]
        if name in reserve:
            return reserve[name]["source"]
        if name in verified:
            return verified[name]["source"]
        return None

    def verification_note(name):
        if name in excluded:
            return excluded[name]["reason"]
        if name in reserve:
            return reserve[name]["reason"]
        if name in verified:
            return verified[name]["note"]
        return None

    clean = [r for r in filt["all_rows"] if r["verdict"] == "CANDIDATE" and not r["trap_flags"]]
    assert len(clean) == filt["candidates_clean_of_trap_flags"], (
        f"expected {filt['candidates_clean_of_trap_flags']} clean candidates, got {len(clean)}")
    assert len(clean) == 222, f"expected 222 clean candidates, got {len(clean)}"

    rows, excluded_rows = [], []
    for row in clean:
        name = row["name"]
        srow = snap_by_name.get(name, {})
        chains = srow.get("chains") or ([srow["chain"]] if srow.get("chain") else [])
        primary_chain = chains[0] if chains else "Unknown"
        tvl = row["tvl_usd"]
        chg = srow.get("change_7d")
        age = age_years_from_listed(srow.get("listedAt"))
        n_chains = len(srow.get("chains") or [])
        implied = predict_implied(tvl, chg, age, n_chains)
        status = token_status(name)

        # Revenue 30d: join by snapshot id, fallback by name.
        rev = None
        sid = str(srow.get("id")) if srow.get("id") is not None else None
        if sid and sid in rev_by_id:
            rev = rev_by_id[sid]
        elif name in rev_by_name:
            rev = rev_by_name[name]
        rev30 = rev["total30d"] if rev and rev.get("total30d") else None
        rev30 = round(rev30, 2) if rev30 else None

        flags = []
        if verified.get(name, {}).get("fragile"):
            flags.append("fragile_growth")
        if status == "candidate_receipt_token":
            flags.append("receipt_token")
        if name == "Lightning Network":
            flags.append("no_issuer")
        if name == "RockawayX":
            flags.append("firm_not_protocol")
        if verified.get(name, {}).get("points_program"):
            flags.append("points_program")

        entry = {
            "name": name,
            "slug": srow.get("slug"),
            "category": row["category"],
            "chains": chains,
            "primary_chain": primary_chain,
            "url": srow.get("url"),
            "description": (srow.get("description") or "")[:500],
            "tvl_usd": round(tvl, 2),
            "implied_value_usd": int(implied),
            "implied_multiple": round(implied / tvl, 6) if tvl else None,
            "change_7d_pct": round(chg, 2) if chg is not None else None,
            # Impute missing age with the frozen fit median (2.874y), exactly as
            # the frozen v2 model did; never leave null.
            "age_years": age if age is not None else MEDIAN_AGE,
            "age_imputed": age is None,
            "n_chains": n_chains,
            "traded_comps_in_category": comps_by_name.get(name, {}).get("traded_comps_in_category", 0),
            "revenue_30d_usd": rev30,
            "revenue_annual_usd": round(rev30 * 12, 2) if rev30 else None,
            "implied_to_annual_revenue": round(implied / (rev30 * 12), 2) if rev30 else None,
            "token_status": status,
            "verification_source": verification_source(name),
            "verification_note": verification_note(name),
            "flags": flags,
        }
        if status == "excluded_has_token":
            excluded_rows.append(entry)
            entry["token"] = excluded[name]["token"]
        elif status == "excluded_listed_parent_reserve":
            excluded_rows.append(entry)
            entry["token"] = "GLXY (listed parent equity — reserve, not a protocol token)"
        else:
            rows.append(entry)

    # OnRe: DefiLlama reports TVL null, so it is not in the filter universe.
    # Add it manually with TVL ~$279M (AlphaGrowth 7 Dec 2026) and the frozen
    # beta, exactly as the 8-11 Dec freshness recalculations did.
    onre_snap = snap_by_name.get("OnRe", {})
    onre_chains = onre_snap.get("chains") or []
    onre_age = age_years_from_listed(onre_snap.get("listedAt"))
    onre_implied = predict_implied(ONRE_MANUAL_TVL, None, onre_age,
                                    len(onre_chains))
    onre_rev = None
    onre_sid = str(onre_snap.get("id")) if onre_snap.get("id") is not None else None
    if onre_sid and onre_sid in rev_by_id:
        onre_rev = rev_by_id[onre_sid]
    elif "OnRe" in rev_by_name:
        onre_rev = rev_by_name["OnRe"]
    onre_rev30 = onre_rev["total30d"] if onre_rev and onre_rev.get("total30d") else None
    onre_rev30 = round(onre_rev30, 2) if onre_rev30 else None
    onre_entry = {
        "name": "OnRe",
        "slug": onre_snap.get("slug"),
        "category": onre_snap.get("category") or "RWA",
        "chains": onre_chains,
        "primary_chain": onre_chains[0] if onre_chains else "Solana",
        "url": onre_snap.get("url"),
        "description": (onre_snap.get("description") or "")[:500],
        "tvl_usd": round(float(ONRE_MANUAL_TVL), 2),
        "implied_value_usd": int(onre_implied),
        "implied_multiple": round(onre_implied / ONRE_MANUAL_TVL, 6),
        "change_7d_pct": None,
        "age_years": onre_age if onre_age is not None else MEDIAN_AGE,
        "age_imputed": onre_age is None,
        "n_chains": len(onre_chains),
        "traded_comps_in_category": comps_by_name.get("OnRe", {}).get("traded_comps_in_category", 0),
        "revenue_30d_usd": onre_rev30,
        "revenue_annual_usd": round(onre_rev30 * 12, 2) if onre_rev30 else None,
        "implied_to_annual_revenue": round(onre_implied / (onre_rev30 * 12), 2) if onre_rev30 else None,
        "token_status": "candidate_receipt_token",
        "verification_source": verification_source("OnRe"),
        "verification_note": verification_note("OnRe"),
        "flags": ["receipt_token"],
        "manual_tvl": True,
    }
    rows.append(onre_entry)

    # Rank by implied value, highest first.
    rows.sort(key=lambda r: -r["implied_value_usd"])
    for i, r in enumerate(rows, 1):
        r["rank"] = i
        plan = farm_plan(r["name"], r["category"], r["primary_chain"])
        verdict, reason = verdict_for(
            r["name"], r["token_status"], i,
            verified.get(r["name"], {}).get("points_program", False),
        )
        plan["verdict"] = verdict
        plan["verdict_reason"] = reason
        r["farm_plan"] = plan
    # Rank key first for readability (dict order is preserved by sort_keys=False below;
    # board.json is written with sort_keys=True, so this is cosmetic only).
    for r in rows:
        r2 = {"rank": r.pop("rank")}
        r2.update(r)
        r.clear()
        r.update(r2)

    excluded_rows.sort(key=lambda r: -r["tvl_usd"])
    for r in excluded_rows:
        r["farm_plan"] = None

    with open(os.path.join(ROOT, "build_board_2026_12_11.py"), "rb") as fh:
        script_sha = hashlib.sha256(fh.read()).hexdigest()

    # Held-out figures for the FROZEN beta actually applied (21 Nov fit, n=18);
    # the 10 Dec re-fit held-out (n=17) is recorded in model2, not applied.
    held_out = {k: v["held_out"] for k, v in model2_frozen["models"].items()}
    v3_held_out = {k: v["held_out"] for k, v in model3["models"].items()}

    board = {
        "meta": {
            "competition": "token-radar-01",
            "title": "Token Launch Radar — pre-token protocols ranked by fitted implied value",
            "snapshot_date": SNAPSHOT_DATE,
            "snapshot_protocols": 9222,
            "build_date": BUILD_DATE,
            "built_without_kit": True,
            "kit_note": "Official kit tarball was downloaded but never extracted or used (sha256 mismatch vs kit.json bundle_sha256; security hold). Board and dashboard built from scratch. Rebuild of the 25 Nov 2026 board on a fresh 10 Dec 2026 snapshot.",
            "model": {
                "name": MODEL,
                "beta_full": BETA_FULL,
                "beta_note": ("Frozen 21 Nov 2026 beta retained. The model was re-fit on the 10 Dec snapshot "
                              "(fitted n=87, median age 2.695y); its held-out test (n=17) could not distinguish "
                              "M0-M3 (2.54-2.87x) and the growth coefficient flipped sign (+0.2289 -> -0.1487), "
                              "so the re-fit betas were not applied. See analysis/implied-value-model-v2-2026-12-11.json."),
                "held_out": held_out,
                "held_out_note": "Held-out test is only n=18, so small differences in median factor error are noisy — treat the ranking as indicative, not decisive.",
                "v3_revenue_check": {
                    "result": "Revenue did not improve the ranking: all revenue variants (2.09-2.26x) were worse than v2 (2.00x), so v2 remains the model used.",
                    "held_out": v3_held_out,
                },
            },
            "generator": "build_board_2026_12_11.py (stdlib only, deterministic)",
            "generator_sha256": script_sha,
        },
        "census": {
            "snapshot_tvl_ge_5m": 682,
            "universe_rows": 480,
            "has_token_filter": 237,
            "candidates": 243,
            "trap_flagged_candidates": 21,
            "clean_candidates": 222,
            "ranked": len(rows),
            "excluded_manual": len(excluded_rows),
            "accounted": len(rows) + len(excluded_rows),
        },
        "rows": rows,
        "excluded": excluded_rows,
    }

    def dump(obj, path):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=2, sort_keys=True, ensure_ascii=False)
            fh.write("\n")

    dump(board, os.path.join(ROOT, "board.json"))

    # Dashboard: inject the board into app.js.src.
    with open(os.path.join(ROOT, "dashboard", "app.js.src"), encoding="utf-8") as fh:
        src = fh.read()
    assert "__BOARD_JSON__" in src, "dashboard/app.js.src must contain __BOARD_JSON__"
    app_js = src.replace("__BOARD_JSON__", json.dumps(board, sort_keys=True, ensure_ascii=False))
    with open(os.path.join(ROOT, "dashboard", "app.js"), "w", encoding="utf-8") as fh:
        fh.write(app_js)

    # Dossier.
    dossier = {
        "competition": "token-radar-01",
        "title": "Token Launch Radar — build dossier",
        "build_date": BUILD_DATE,
        "built_without_kit": True,
        "methodology": {
            "snapshot": "DefiLlama protocols snapshot dated 10 Dec 2026 (9,222 protocols; 682 with TVL >= $5M). The 21 Nov snapshot had 9,086 protocols / 720 with TVL >= $5M — the universe moves daily, so every figure is dated. This board is a rebuild of the 25 Nov 2026 board (snapshot 21 Nov) on the fresh snapshot.",
            "token_mapping": (
                "Symbol + parent filter over the 480-row draft universe: a row is HAS_TOKEN when its own "
                "symbol is a traded token or a sibling under the same parentProtocol has one. "
                "237 rows excluded as tokenized, 243 candidates left, 0 ambiguous. "
                "The method reproduces 36/38 manually verified verdicts from 22 Nov 2026 (the other two left "
                "the universe: Balancer V3 fell below $5M TVL; marginfi LST left the snapshot). "
                "Two names that were clean candidates on 21 Nov are now HAS_TOKEN in the fresh snapshot: "
                "Doppler Finance (XDP, mcap $12.8M) and Saturn (STRN, mcap $14.3M)."
            ),
            "trap_flags": (
                "21 of the 243 candidates carry a trap flag (name is itself a known token/stablecoin, "
                "staked/wrapped asset, or a bridge of another chain) and are removed before ranking: "
                "they account for $23,805M of the $44,088M candidate TVL — more than half of the raw "
                "candidate TVL is already-traded assets."
            ),
            "value_model": (
                "v2 M3: log-log OLS fitted on 91 traded tokens on 21 Nov 2026 (TVL >= $5M, mcap > 0, no CEX / "
                "Canonical Bridge / Bridge, no ratio outliers). Features: log10(TVL), change_7d as a "
                "fraction clipped to [-60%, +100%], log10(age_years + 0.25) from listedAt (median "
                "2.874y imputed where missing), log10(chain count). Full-fit beta "
                "[2.9305, 0.5202, 0.2289, 0.1335, -0.1566]. Held-out (train 73 / test 18, "
                "every 5th row by name): median factor error 2.00x, 50.0% within 2x, 66.7% within 5x. "
                "Growth and maturity did not help (M1 2.54x, M2 2.51x vs M0 2.50x); breadth helped a little (M3 2.00x). "
                "RE-FIT 11 Dec 2026: the model was re-fit on the 10 Dec snapshot (fitted n=87, median age 2.695y), "
                "but its betas were NOT applied — its held-out test (n=17) could not distinguish M0-M3 "
                "(2.54-2.87x) and the growth coefficient flipped sign (+0.2289 -> -0.1487), i.e. coefficient "
                "instability on a small fitted set, not a real signal. The frozen 21 Nov beta is retained for "
                "this rebuild; the re-fit is fully recorded in analysis/implied-value-model-v2-2026-12-11.json."
            ),
            "revenue_check_v3": (
                "Revenue 30d (DefiLlama overview, 24 Nov 2026, 2,928 protocols) was tried in v3: "
                "M4 +log revenue 2.13x, M5 +log revenue + has_revenue 2.09x, M6 indicator only 2.26x — "
                "all worse than v2 M3 (2.00x). Top-25 v3 is identical to top-25 v2. Revenue is still "
                "shown per row where available (revenue file is 24 Nov, 16 days older than this snapshot)."
            ),
            "farm_plans": (
                "One costed plan per ranked row, generated by rule from category + primary chain: "
                "steps, estimated gas (Nov 2026 chain averages), standard $5,000 test capital, "
                "5% p.a. opportunity cost over 6 months ($125), break-even airdrop value = gas + $125, "
                "and a farm / thin / skip verdict. No fee, APY or airdrop value is invented."
            ),
            "ranking": (
                "Ranked by implied value (frozen v2 M3 beta on fresh 10 Dec inputs) descending. 10 rows were "
                "manually excluded as already tokenized after web verification, plus Galaxy Curation held in "
                "reserve (listed parent — not promoted to the top 10); all 11 are listed separately, not ranked. "
                "OnRe is included with a manual TVL of $279M (AlphaGrowth 7 Dec 2026) because DefiLlama reports "
                "its TVL as null. The ranked list has 212 rows; 212 + 11 = 223 rows accounted for "
                "(222 clean candidates + OnRe manual)."
            ),
            "onre_manual_tvl": (
                "OnRe's DefiLlama TVL series stopped on 17 Nov 2026 ($295.6M). Manual TVL $279M from AlphaGrowth "
                "(7 Dec 2026, $278.64M), corroborated by DefiLlama RWA onchain AUM $277.57M. change_7d is null, so "
                "the growth term is 0. Implied value ~$22.6M (frozen beta), effectively #11."
            ),
            "galaxy_reserve": (
                "Galaxy Curation has no native crypto token, but its parent Galaxy Digital is Nasdaq-listed (GLXY). "
                "It is held in reserve and NOT promoted to the top 10 — the same listed-parent logic that excludes "
                "Forward Industries SOL. Its frozen-model implied value ($26.6M) would rank #10 raw; the effective "
                "#10 is Upshift. Its +156.32% change_7d likely reflects DefiLlama newly counting the Stable chain."
            ),
        },
        "census": board["census"],
        "top_ranked": [
            {"rank": r["rank"], "name": r["name"], "category": r["category"],
             "tvl_usd": r["tvl_usd"], "implied_value_usd": r["implied_value_usd"],
             "token_status": r["token_status"], "farm_verdict": r["farm_plan"]["verdict"]}
            for r in rows[:10]
        ],
        "manual_verification": {
            "date": "2026-12-11",
            "method": "Web search per protocol (browser.search), sources recorded per row. Carries the 25 Nov 2026 and 8 Dec 2026 verdicts; top 30 clean candidates by implied value re-checked on 11 Dec 2026.",
            "verified_tokenless": sorted(
                [n for n in verified if verified[n]["status"] == "verified_tokenless"]
            ),
            "receipt_token_kept": sorted(
                [n for n in verified if verified[n]["status"] == "candidate_receipt_token"]
            ),
            "excluded": [
                {"name": r["name"], "token": r.get("token"),
                 "reason": r.get("verification_note"), "source": r.get("verification_source"),
                 "status": r["token_status"]}
                for r in excluded_rows
            ],
            "not_verified_note": verif.get("not_verified_2026_12_11", {}),
            "rule": verif["rule"],
        },
        "limitations": [
            "Held-out test is only n=18: small differences between model variants are noisy.",
            "change_7d is a 7-day TVL move — a noisy growth proxy, not a growth rate. Defi Saver's #3 rank rests on a +93.34% change_7d surge; if its TVL falls back to ~$210-235M, its implied value drops to ~$13M. Stellar DeFi Hub's #16 rank rests on a +151.85% spike off a ~$53M base that is already partly reversing. Both are flagged fragile_growth.",
            "listedAt is a listing date, not a launch date; 7/222 candidates lack it and were imputed at the median age (2.87 years).",
            "Risk Curators (29 clean candidates, incl. the top 2 by TVL) have only 1 traded comp (Api3, ratio 2.59, an oracle, not a curator); Onchain Capital Allocator has only 3 comps (Concrete 0.030, Grove 0.005, Enzyme 0.047). Top-of-board implied values are therefore weakly anchored to same-category comps.",
            "The frozen 21 Nov beta was retained over the 10 Dec re-fit (see methodology/value_model). If the re-fit betas had been applied, Defi Saver would be ~$16.1M instead of ~$39.6M and Galaxy ~$11.5M instead of ~$26.6M — the board's growth-driven ranks are sensitive to which fit is used, and the choice is documented, not hidden.",
            "Revenue is dated 24 Nov vs snapshot 10 Dec (16-day lag); the direct /overview/revenue endpoint returned HTTP 500 on 24 Nov, so the overview ?dataType=dailyRevenue feed was used.",
            "Only the top 30 clean candidates by implied value were manually verified on 11 Dec 2026 (carrying earlier verdicts); the remaining ~190 ranked rows are candidate_unverified — model rank only.",
            "OnRe's TVL is manual ($279M, AlphaGrowth 7 Dec) because DefiLlama reports it as null; its change_7d is null so the growth term is 0. If DefiLlama resumes reporting at a very different TVL, OnRe's rank moves.",
            "BitFi Basis (BFI, launched on Kraken 20 Nov) was caught only by manual verification — DefiLlama still shows no mcap for it. Other rows may have launched tokens that neither the snapshot nor the manual checks caught.",
            "Farm-plan gas figures are Nov 2026 chain-average estimates; APY, fees and airdrop values are not invented and remain unknown.",
            "The kit was not used: the dashboard is built from scratch, so it does not include the kit's vendor/makefun-board.ts component.",
            "Snapshot is dated 10 Dec 2026; TVL moves daily, so the ranking is a snapshot, not a live feed.",
        ],
        "provenance": {
            "generator": "build_board_2026_12_11.py",
            "generator_sha256": script_sha,
            "inputs": [
                "data/protocols-2026-12-10.json",
                "analysis/token-mapping-full-filter-2026-12-11.json",
                "analysis/implied-value-model-2026-12-11.json",
                "analysis/implied-value-model-v2-2026-12-11.json",
                "analysis/implied-value-model-v2-2026-11-23.json",
                "analysis/implied-value-model-v3-2026-11-24.json",
                "analysis/manual-verification-2026-12-11.json",
                "data/revenue-overview-2026-11-24.json",
            ],
            "outputs": ["board.json", "dashboard/app.js", "dossier.json"],
            "dashboard": "dashboard/index.html + dashboard/app.js + dashboard/app.css (static, no network, no CDN, no external fonts/images; board data embedded inline in app.js).",
            "screenshots": "screenshots/1-board.png, 2-detail.png, 3-filtered.png (headless Chromium, /opt/meta-chromium/chrome).",
            "reproducibility": "Re-running build_board_2026_12_11.py twice produces byte-identical board.json, dashboard/app.js and dossier.json (fixed build date, sorted keys, rounded floats).",
        },
    }
    dump(dossier, os.path.join(ROOT, "dossier.json"))

    for path in ("board.json", "dashboard/app.js", "dossier.json"):
        full = os.path.join(ROOT, path)
        with open(full, "rb") as fh:
            print(path, hashlib.sha256(fh.read()).hexdigest(), os.path.getsize(full), "bytes")
    print("ranked:", len(rows), "| excluded:", len(excluded_rows), "| accounted:", len(rows) + len(excluded_rows))
    print("top 5:", [(r["rank"], r["name"], r["implied_value_usd"]) for r in rows[:5]])


if __name__ == "__main__":
    main()
