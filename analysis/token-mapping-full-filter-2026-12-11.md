# Filter simbol+induk penuh — 11 Des 2026 (rebuild)

Filter simbol dan induk dijalankan ke **seluruh** universe draf, dari snapshot DefiLlama 10 Des saja — **tanpa mengekstrak kit**. Metode sama seperti 22 Nov: simbol sendiri, lalu simbol saudara se-induk (`parentProtocol`) di snapshot penuh 9.222 protokol.

## Hasil

| Verdict | Baris | TVL gabungan |
|---|---|---|
| HAS_TOKEN | 237 | $104008.7 jt |
| CANDIDATE | 243 | $44087.8 jt |

Dari 480 baris universe draf: **237 keluar karena sudah punya token** (simbol sendiri atau lewat induk), **243 kandidat tersisa** dengan simbol `-` dan tanpa token induk, **0 ambigu** (induknya punya >1 simbol berbeda, harus dicek manual).

Dari 243 kandidat, **21 membawa trap flag** (namanya sendiri token/stablecoin/wrapped/staked, atau bridge) dan **222 bersih dari flag itu** — angka bersih inilah batas atas kandidat yang masih layak diperiksa sebagai protokol tanpa token.

## Baru bertoken sejak snapshot 21 Nov

- **Saturn** — STRN, mcap $14.3 jt, TVL $106.3 jt (dulu kandidat bersih, kini HAS_TOKEN; wajib dikeluarkan di rebuild).
- **Doppler Finance** — XDP, mcap $12.8 jt, TVL $72.3 jt (dulu kandidat bersih, kini HAS_TOKEN; wajib dikeluarkan di rebuild).

## 25 kandidat teratas (simbol `-`, tanpa token induk)

| # | Nama | TVL | Kategori | Trap flag |
|---|---|---|---|---|
| 1 | Binance staked ETH | $5693.8 jt | Liquid Staking | staked_or_wrapped_asset |
| 2 | WBTC | $5574.2 jt | Bridge | name_is_known_token_or_stablecoin |
| 3 | USDT0 | $3449.6 jt | Bridge | name_is_known_token_or_stablecoin |
| 4 | Binance Bitcoin | $3240.5 jt | Bridge | bitcoin_wrapped |
| 5 | Coinbase Bridge | $3205.5 jt | Bridge | bridge_of_other_chain |
| 6 | Sentora Curator | $2548.0 jt | Risk Curators | - |
| 7 | Steakhouse Financial | $2174.8 jt | Risk Curators | - |
| 8 | Veda | $1252.3 jt | Onchain Capital Allocator | - |
| 9 | Gauntlet | $1209.0 jt | Risk Curators | - |
| 10 | USDD | $951.0 jt | CDP | name_is_known_token_or_stablecoin |
| 11 | Unit | $850.0 jt | Bridge | - |
| 12 | Kraken Bitcoin | $588.4 jt | Bridge | bitcoin_wrapped |
| 13 | Upshift | $550.7 jt | Onchain Capital Allocator | - |
| 14 | Tydro | $539.3 jt | Lending | - |
| 15 | Binance Staked SOL | $526.9 jt | Liquid Staking | staked_or_wrapped_asset |
| 16 | Nonce Capital | $432.7 jt | Risk Curators | - |
| 17 | RocketSwap Anubis V2 | $432.1 jt | Dexs | - |
| 18 | Defi Saver Asset Management | $412.9 jt | CDP Manager | - |
| 19 | Liquid Collective | $405.8 jt | Liquid Staking | - |
| 20 | Function FBTC | $303.7 jt | Bridge | - |
| 21 | Polymarket International | $297.9 jt | Prediction Market | - |
| 22 | Galaxy Curation | $286.2 jt | Risk Curators | - |
| 23 | Bittensor dTAO | $247.6 jt | Dexs | - |
| 24 | CIAN Yield Layer | $246.6 jt | Yield Aggregator | - |
| 25 | Nexus BTC | $239.4 jt | Bridge | - |

## Validasi metode

Terhadap 38 verdict terverifikasi 22 Nov: **36 dari 38 ter-reproduksi** oleh metode ini. Mismatch: [('Balancer V3', 'not in replicated draft universe'), ('marginfi LST', 'not in replicated draft universe')]

File mesin: `token-mapping-full-filter-2026-12-11.json` (folder yang sama) — berisi semua 480 baris dengan verdict, token, metode, dan trap flag.
