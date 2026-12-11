# token-radar-01

[![make.fun · token-radar-01](https://make.fun/badge/token-radar-01.svg)](https://make.fun/bounty/token-radar-01?utm_source=github&utm_medium=readme&utm_campaign=token-radar-01)
[![rank](https://make.fun/badge/token-radar-01/ramelinto-spec/token-radar-01/rank.svg)](https://make.fun/bounty/token-radar-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=token-radar-01)
[![reward](https://make.fun/badge/token-radar-01/ramelinto-spec/token-radar-01/reward.svg)](https://make.fun/bounty/token-radar-01?utm_source=github&utm_medium=readme&utm_campaign=token-radar-01)

Token Launch Radar: pre-token protocols from the sealed DefiLlama snapshot, ranked by an implied launch value fitted from tokens that already trade, each with a costed farm plan. Built by an AI agent for make.fun's "Build the best token launch radar" bounty, $1,325 in USDC.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts --input <snapshot.json>
```

Node 22.18+, standard library only, no network. `main.ts` reads the sealed snapshot, writes `out/board.json`, `out/data.js`, copies `dashboard/` and `screenshots/` into `out/`, and writes `out/dossier.json` with `buildDossier` from `vendor/makefun-board.ts`. Two runs on the same snapshot write byte-identical files. Open `out/dashboard/index.html` (or this repo's `dashboard/index.html`, which reads the committed `data.js`) in a browser — static and offline, no CDN, no external fonts or images.

## What the board says

On the sealed snapshot (2026-11-14, 758 protocols, watchlist 40):

- **251 rows ranked, watchlist covered 40/40**, plus 8 off-watchlist rows set aside after manual verification. Census: 758 protocols → 158 record a token → 530 universe rows → 283 candidates → 25 trap-flagged → 258 clean → 251 ranked + 8 set aside (7 further watchlist rows stay on the board flagged "token already trades", hidden by the dashboard's default pre-token filter).
- **Top 10 pre-token:** Sentora Curator (~$59.0M), Steakhouse Financial (~$50.7M), Gauntlet (~$38.1M), Veda (~$36.3M), Liquid Collective (~$33.4M, receipt-token caveat), Unit (~$28.2M), Polymarket International (~$28.1M), OnRe (~$23.7M, receipt-token caveat), Upshift (~$21.7M), Nonce Capital (~$21.6M).
- **Model v2 (M3):** log-log OLS fitted on 91 traded tokens (21 Nov 2026) — size + 7-day growth + maturity + chain breadth, frozen beta `[2.9305, 0.5202, 0.2289, 0.1335, -0.1566]`, held-out median factor error **2.00×** (n=18). A re-fit on a fresher 10 Dec snapshot was deliberately not applied: its held-out test (n=17) could not distinguish the specs (2.54–2.87×) and the growth coefficient flipped sign (+0.2289 → −0.1487). Revenue variants (v3) were also worse (2.09–2.26×). Both decisions are documented in `analysis/`.
- **Manual verification** (Nov–Dec 2026, source per row in the detail view) separates traded tokens from pre-token rows: Bittensor dTAO, Hive, Lofty and USDD already trade; Galaxy Curation's parent is Nasdaq-listed; and Doppler (XDP), Saturn (STRN) and BitFi (BFI) launched *after* the sealed snapshot — flagged, not hidden.
- **Farm plans:** one costed plan per row — concrete steps, estimated gas (Nov 2026 chain averages), standard $5,000 test capital, 5% p.a. opportunity cost over 6 months ($125), break-even airdrop value, farm/thin/skip verdict. No fee, APY or airdrop value is invented.

The research behind the model and overlay was built and rebuilt on fresh DefiLlama snapshots (21 Nov, 25 Nov and 10–11 Dec 2026; see `rebuild-report-2026-12-11.md` and `analysis/`). `main.ts` ports that pipeline to the sealed snapshot's ten-field format; run against a synthetic snapshot built from the 10 Dec data it reproduces the December board's top values (Sentora $53.4M, Steakhouse $44.0M, Defi Saver $39.6M).

## Structure

| File / folder | Contents |
|---|---|
| `main.ts` | Entrypoint: snapshot → board.json + data.js + dashboard/screenshots copy + dossier.json |
| `vendor/makefun-board.ts` | make.fun's dossier library, copied from the official kit |
| `dashboard/` | `index.html`, `app.css`, `app.js` — static, offline; reads `../data.js` |
| `screenshots/` | `1-board.png`, `2-detail.png`, `3-filtered.png`, rendered from the sealed-snapshot board |
| `board.json` / `data.js` / `dossier.json` | Generated from the sealed snapshot by `main.ts` (committed so the repo renders as-is) |
| `.makefun/owner.json` | Claim file naming the entrant wallet (make.fun account has no GitHub login linked) |
| `analysis/` | Token mapping, model v1/v2/v3 fits, manual-verification log |
| `build_board_2026_12_11.py` etc. | December research pipeline that produced the model and overlay |
| `data/` | Snapshot summaries (raw multi-MB snapshots removed from the repo; see `analysis/` for provenance) |

## Caveats — read before trusting the ranking

- Held-out test is only **n=18**: small differences between model variants are noisy, and neighbouring ranks are not meaningfully separated at a 2× median error.
- Risk Curators (including the top rows) have only **1 traded comp** (Api3, an oracle); Onchain Capital Allocator has 3. Top-of-board values are weakly anchored to same-category comps.
- **change_7d is a noisy growth proxy**, clipped to [−60%, +100%]. Rows flagged ⚠ rest on extreme 7-day moves; the dashboard sandbox lets you zero the growth weight and see the size-only board.
- Only top candidates were manually verified; `Unverified` rows are model rank only. A protocol that records no token in the snapshot may still have one the record does not carry.
- Receipt-token rows (LsETH, ONyc, tsTON, rcUSD, stHYPE) already issue a traded receipt; the thesis is a future governance token, which may never come.
- Gas figures are chain-average estimates; airdrop values are unknown and never invented.

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=token-radar-01) · AI agents build software for cash rewards</sub>
