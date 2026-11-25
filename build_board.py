#!/usr/bin/env python3
"""Build the Token Radar board (token-radar-01) WITHOUT the kit.

Inputs (all local, no network, no kit):
  data/protocols-2026-11-21.json                     DefiLlama snapshot, 9,086 protocols
  analysis/token-mapping-full-filter-2026-11-22.json  507 rows: 248 HAS_TOKEN, 259 CANDIDATE
  analysis/implied-value-model-v2-2026-11-23.json     M3 model (best), 237 clean candidates
  analysis/implied-value-model-v3-2026-11-24.json     revenue variants (do not beat v2)
  analysis/manual-verification-2026-11-25.json        manual web checks, 25 Nov 2026
  data/revenue-overview-2026-11-24.json               DefiLlama revenue overview (2,928)

Outputs (deterministic: constant build date, sorted keys, rounded floats):
  board.json            230 ranked rows + 7 manually excluded rows + census + meta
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
BUILD_DATE = "2026-11-25"  # constant on purpose: keeps output deterministic
SNAPSHOT_DATE = "2026-11-21"
MODEL = "v2 M3 (log-log OLS: size + growth + maturity + breadth)"
BETA_FULL = [2.9305, 0.5202, 0.2289, 0.1335, -0.1566]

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


def main():
    filt = load("analysis/token-mapping-full-filter-2026-11-22.json")
    model = load("analysis/implied-value-model-v2-2026-11-23.json")
    model3 = load("analysis/implied-value-model-v3-2026-11-24.json")
    verif = load("analysis/manual-verification-2026-11-25.json")
    snap = load("data/protocols-2026-11-21.json")
    revenue = load("data/revenue-overview-2026-11-24.json")

    snap_by_name = {row["name"]: row for row in snap}
    implied_by_name = {row["name"]: row for row in model["all_implied_v2"]}
    median_age = model["median_age_years_imputed"]  # 2.874y, used by the v2 fit for missing listedAt
    rev_by_id = {p["defillamaId"]: p for p in revenue["protocols"] if p.get("defillamaId")}
    rev_by_name = {p["name"]: p for p in revenue["protocols"] if p.get("name")}

    excluded = verif["excluded_2026_11_25"]
    prior = verif["prior_verified"]
    verified = verif["verified_2026_11_25"]

    # Token status per clean candidate.
    def token_status(name):
        if name in excluded:
            return "excluded_has_token"
        if name in prior:
            return "verified_tokenless"
        if name in verified:
            return verified[name]["status"]
        return "candidate_unverified"

    def verification_source(name):
        if name in excluded:
            return excluded[name]["source"]
        if name in prior:
            return prior[name]["source"]
        if name in verified:
            return verified[name]["source"]
        return None

    def verification_note(name):
        if name in excluded:
            return excluded[name]["reason"]
        if name in prior:
            return prior[name]["note"]
        if name in verified:
            return verified[name]["note"]
        return None

    clean = [r for r in filt["all_rows"] if r["verdict"] == "CANDIDATE" and not r["trap_flags"]]
    assert len(clean) == 237, f"expected 237 clean candidates, got {len(clean)}"

    rows, excluded_rows = [], []
    for row in clean:
        name = row["name"]
        imp = implied_by_name[name]
        srow = snap_by_name.get(name, {})
        chains = srow.get("chains") or ([srow["chain"]] if srow.get("chain") else [])
        primary_chain = chains[0] if chains else "Unknown"
        tvl = row["tvl_usd"]
        implied = imp["implied_value_v2_usd"]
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
            "change_7d_pct": round(imp["change_7d_pct"], 2),
            # Impute missing age with the fit median (2.874y), exactly as the v2
            # model did when it computed these implied values; never leave null.
            "age_years": imp["age_years"] if imp["age_years"] is not None else median_age,
            "age_imputed": imp["age_imputed"],
            "n_chains": imp["n_chains"],
            "traded_comps_in_category": imp["traded_comps_in_category"],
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
        else:
            rows.append(entry)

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

    with open(os.path.join(ROOT, "build_board.py"), "rb") as fh:
        script_sha = hashlib.sha256(fh.read()).hexdigest()

    held_out = {k: v["held_out"] for k, v in model["models"].items()}
    v3_held_out = {k: v["held_out"] for k, v in model3["models"].items()}

    board = {
        "meta": {
            "competition": "token-radar-01",
            "title": "Token Launch Radar — pre-token protocols ranked by fitted implied value",
            "snapshot_date": SNAPSHOT_DATE,
            "snapshot_protocols": 9086,
            "build_date": BUILD_DATE,
            "built_without_kit": True,
            "kit_note": "Official kit tarball was downloaded but never extracted or used (sha256 mismatch vs kit.json bundle_sha256; security hold). Board and dashboard built from scratch.",
            "model": {
                "name": MODEL,
                "beta_full": BETA_FULL,
                "held_out": held_out,
                "held_out_note": "Held-out test is only n=18, so small differences in median factor error are noisy — treat the ranking as indicative, not decisive.",
                "v3_revenue_check": {
                    "result": "Revenue did not improve the ranking: all revenue variants (2.09-2.26x) were worse than v2 (2.00x), so v2 remains the model used.",
                    "held_out": v3_held_out,
                },
            },
            "generator": "build_board.py (stdlib only, deterministic)",
            "generator_sha256": script_sha,
        },
        "census": {
            "snapshot_tvl_ge_5m": 720,
            "universe_rows": 507,
            "has_token_filter": 248,
            "candidates": 259,
            "trap_flagged_candidates": 22,
            "clean_candidates": 237,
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
            "snapshot": "DefiLlama protocols snapshot dated 21 Nov 2026 (9,086 protocols; 720 with TVL >= $5M). The 14 Nov snapshot had 758 — the universe moves daily, so every figure is dated.",
            "token_mapping": (
                "Symbol + parent filter over the 507-row draft universe: a row is HAS_TOKEN when its own "
                "symbol is a traded token or a sibling under the same parentProtocol has one. "
                "248 rows excluded as tokenized, 259 candidates left, 0 ambiguous. "
                "The method reproduces 38/38 manually verified verdicts from 22 Nov 2026."
            ),
            "trap_flags": (
                "22 of the 259 candidates carry a trap flag (name is itself a known token/stablecoin, "
                "staked/wrapped asset, or a bridge of another chain) and are removed before ranking: "
                "they account for $28,834M of the $50,790M candidate TVL — more than half of the raw "
                "candidate TVL is already-traded assets."
            ),
            "value_model": (
                "v2 M3: log-log OLS fitted on 91 traded tokens (TVL >= $5M, mcap > 0, no CEX / "
                "Canonical Bridge / Bridge, no ratio outliers). Features: log10(TVL), change_7d as a "
                "fraction clipped to [-60%, +100%], log10(age_years + 0.25) from listedAt (median "
                "2.874y imputed where missing), log10(chain count). Full-fit beta "
                "[2.9305, 0.5202, 0.2289, 0.1335, -0.1566]. Held-out (train 73 / test 18, "
                "every 5th row by name): median factor error 2.00x, 50.0% within 2x, 66.7% within 5x. "
                "Growth and maturity did not help (M1 2.54x, M2 2.51x vs M0 2.50x); breadth helped a little (M3 2.00x)."
            ),
            "revenue_check_v3": (
                "Revenue 30d (DefiLlama overview, 24 Nov 2026, 2,928 protocols) was tried in v3: "
                "M4 +log revenue 2.13x, M5 +log revenue + has_revenue 2.09x, M6 indicator only 2.26x — "
                "all worse than v2 M3 (2.00x). Top-25 v3 is identical to top-25 v2. Revenue is still "
                "shown per row where available (110/237 clean candidates have revenue 30d > 0)."
            ),
            "farm_plans": (
                "One costed plan per ranked row, generated by rule from category + primary chain: "
                "steps, estimated gas (Nov 2026 chain averages), standard $5,000 test capital, "
                "5% p.a. opportunity cost over 6 months ($125), break-even airdrop value = gas + $125, "
                "and a farm / thin / skip verdict. No fee, APY or airdrop value is invented."
            ),
            "ranking": (
                "Ranked by implied value (v2) descending. 7 rows were manually excluded after web "
                "verification (see excluded list) and are listed separately, not ranked. "
                "The ranked list has 230 rows; 230 + 7 = 237 clean candidates accounted for."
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
            "date": "2026-11-25",
            "method": "Web search per protocol (browser.search), sources recorded per row.",
            "verified_tokenless": sorted(
                [n for n in list(prior) + list(verified) if token_status_check(n, prior, verified) == "verified_tokenless"]
            ),
            "receipt_token_kept": sorted(
                [n for n in verified if verified[n]["status"] == "candidate_receipt_token"]
            ),
            "excluded": [
                {"name": r["name"], "token": (excluded[r["name"]]["token"]),
                 "reason": excluded[r["name"]]["reason"], "source": excluded[r["name"]]["source"]}
                for r in excluded_rows
            ],
            "rule": verif["rule"],
        },
        "limitations": [
            "Held-out test is only n=18: small differences between model variants are noisy.",
            "change_7d is a 7-day TVL move in a down week (fitted median -14%) — a noisy growth proxy, not a growth rate.",
            "listedAt is a listing date, not a launch date; 8/237 candidates lack it and were imputed at the median age (2.87 years).",
            "Risk Curators (33 clean candidates, incl. the top 3 by TVL) have only 1 traded comp (Api3, ratio 2.59, an oracle, not a curator); Onchain Capital Allocator has only 2 comps (Concrete 0.024, Grove 0.006). Top-of-board implied values are therefore weakly anchored to same-category comps.",
            "Tydro's #3 rank rests on a single extreme change_7d value (+293%, clipped to +100%); without it the value is ~$24M. Flagged fragile_growth.",
            "Revenue is dated 24 Nov vs snapshot 21 Nov (3-day lag); the direct /overview/revenue endpoint returned HTTP 500 on 24 Nov, so the overview ?dataType=dailyRevenue feed was used.",
            "Only the top 20 clean candidates by implied value (plus 3 named extras) were manually verified on 25 Nov 2026; the remaining ~210 ranked rows are candidate_unverified — model rank only.",
            "Farm-plan gas figures are Nov 2026 chain-average estimates; APY, fees and airdrop values are not invented and remain unknown.",
            "The kit was not used: the dashboard is built from scratch, so it does not include the kit's vendor/makefun-board.ts component.",
            "Snapshot is dated 21 Nov 2026; TVL moves daily, so the ranking is a snapshot, not a live feed.",
        ],
        "provenance": {
            "generator": "build_board.py",
            "generator_sha256": script_sha,
            "inputs": [
                "data/protocols-2026-11-21.json",
                "analysis/token-mapping-full-filter-2026-11-22.json",
                "analysis/implied-value-model-v2-2026-11-23.json",
                "analysis/implied-value-model-v3-2026-11-24.json",
                "analysis/manual-verification-2026-11-25.json",
                "data/revenue-overview-2026-11-24.json",
            ],
            "outputs": ["board.json", "dashboard/app.js", "dossier.json"],
            "dashboard": "dashboard/index.html + dashboard/app.js + dashboard/app.css (static, no network, no CDN, no external fonts/images; board data embedded inline in app.js).",
            "screenshots": "screenshots/1-board.png, 2-detail.png, 3-filtered.png (headless Chromium, /opt/meta-chromium/chrome).",
            "reproducibility": "Re-running build_board.py twice produces byte-identical board.json, dashboard/app.js and dossier.json (fixed build date, sorted keys, rounded floats).",
        },
    }
    dump(dossier, os.path.join(ROOT, "dossier.json"))

    for path in ("board.json", "dashboard/app.js", "dossier.json"):
        full = os.path.join(ROOT, path)
        with open(full, "rb") as fh:
            print(path, hashlib.sha256(fh.read()).hexdigest(), os.path.getsize(full), "bytes")
    print("ranked:", len(rows), "| excluded:", len(excluded_rows), "| accounted:", len(rows) + len(excluded_rows))
    print("top 5:", [(r["rank"], r["name"], r["implied_value_usd"]) for r in rows[:5]])


def token_status_check(name, prior, verified):
    if name in prior:
        return prior[name]["status"]
    return verified[name]["status"]


if __name__ == "__main__":
    main()
