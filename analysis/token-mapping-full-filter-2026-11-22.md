# Filter simbol+induk penuh — 22 Nov 2026 (sore)

Filter simbol dan induk dijalankan ke **seluruh** universe draf, dari snapshot DefiLlama 21 Nov saja — **tanpa mengekstrak kit**. Metode: simbol sendiri, lalu simbol saudara se-induk (`parentProtocol`) di snapshot penuh 9.086 protokol.

## Hasil

| Verdict | Baris | TVL gabungan |
|---|---|---|
| HAS_TOKEN | 248 | $107146.4 jt |
| CANDIDATE | 259 | $50790.2 jt |

Dari 507 baris universe draf (replikasi, lihat catatan di bawah): **248 keluar karena sudah punya token** (simbol sendiri atau lewat induk), **259 kandidat tersisa** dengan simbol `-` dan tanpa token induk, **0 ambigu** (induknya punya >1 simbol berbeda, harus dicek manual).

Dari 259 kandidat, **22 membawa trap flag** (namanya sendiri token/stablecoin/wrapped/staked, atau bridge) dan **237 bersih dari flag itu** — angka bersih inilah batas atas kandidat yang masih layak diperiksa sebagai protokol tanpa token.

## 25 kandidat teratas (simbol `-`, tanpa token induk)

| # | Nama | TVL | Kategori | Trap flag |
|---|---|---|---|---|
| 1 | WBTC | $6491.2 jt | Bridge | name_is_known_token_or_stablecoin |
| 2 | Binance staked ETH | $6011.7 jt | Liquid Staking | staked_or_wrapped_asset |
| 3 | Coinbase Bridge | $5935.5 jt | Bridge | bridge_of_other_chain |
| 4 | Binance Bitcoin | $3799.3 jt | Bridge | bitcoin_wrapped |
| 5 | USDT0 | $3707.1 jt | Bridge | name_is_known_token_or_stablecoin |
| 6 | Sentora Curator | $2565.8 jt | Risk Curators | - |
| 7 | Steakhouse Financial | $2556.7 jt | Risk Curators | - |
| 8 | Gauntlet | $1398.4 jt | Risk Curators | - |
| 9 | Veda | $1350.5 jt | Onchain Capital Allocator | - |
| 10 | USDD | $970.9 jt | CDP | name_is_known_token_or_stablecoin |
| 11 | Unit | $796.2 jt | Bridge | - |
| 12 | Kraken Bitcoin | $699.5 jt | Bridge | bitcoin_wrapped |
| 13 | Binance Staked SOL | $679.9 jt | Liquid Staking | staked_or_wrapped_asset |
| 14 | Upshift | $469.8 jt | Onchain Capital Allocator | - |
| 15 | Function FBTC | $469.0 jt | Bridge | - |
| 16 | Liquid Collective | $440.9 jt | Liquid Staking | - |
| 17 | Nonce Capital | $437.2 jt | Risk Curators | - |
| 18 | Tydro | $434.4 jt | Lending | - |
| 19 | RocketSwap Anubis V2 | $390.1 jt | Dexs | - |
| 20 | Polymarket International | $314.6 jt | Prediction Market | - |
| 21 | Bittensor dTAO | $294.4 jt | Dexs | - |
| 22 | OnRe | $288.2 jt | RWA | - |
| 23 | RockawayX | $264.5 jt | Risk Curators | - |
| 24 | Forward Industries SOL | $257.2 jt | Liquid Staking | - |
| 25 | CIAN Yield Layer | $246.0 jt | Yield Aggregator | - |

Perhatian: 6 dari 10 besar kandidat masih jebakan yang sudah dikenal — WBTC ($6.491 jt), Binance staked ETH ($6.012 jt), Coinbase Bridge ($5.936 jt), Binance Bitcoin ($3.799 jt), USDT0 ($3.707 jt), dan USDD ($971 jt). Mereka **bukan** protokol tanpa token; namanya sendiri adalah aset yang sudah diperdagangkan / jembatan. Setelah mengeluarkan yang ber-flag, 10 besar yang bersih dimulai dari Sentora Curator, Steakhouse Financial, Gauntlet, Veda, dan seterusnya — tapi itu pun masih perlu verifikasi manual, karena kurator/allocator seperti mereka mungkin memang tidak punya token, atau tokennya ada di luar snapshot.

## Validasi metode

Terhadap 38 verdict terverifikasi pagi ini: **38 dari 38 ter-reproduksi** oleh metode ini (termasuk Ethena Pay lewat induk Ethena → ENA). Tidak ada mismatch.

## Verifikasi web 4 kandidat bersih teratas (22 Nov 2026, sore)

Keempatnya dikonfirmasi tanpa token oleh sumber publik independen — jadi 4 besar board yang sebenarnya kini berbentuk, bukan lagi LayerZero/Aave/Morpho:

- **Steakhouse Financial — $2.557 jt, Risk Curators.** Tidak ada token native menurut DefiLlama; bisnis jasa/kurasi, vault-vault Morpho di balik Coinbase DeFi Lend. Catatan jebakan: ada memecoin tak terkait bernama STEAKHOUSE di DEX (mcap ~$2,3 rb) dan token share vault (bbqUSDT/bbqTGBP) — keduanya bukan token Steakhouse. Sumber: dappsatlas.com/dapp/steakhouse-financial.
- **Sentora Curator — $2.566 jt, Risk Curators.** Tidak ada token; firma DeFi institusional dari merger IntoTheBlock + Trident Digital (Mei 2025, Series A $25 jt), kurator vault PYUSD/RLUSD. Sumber: blog.web3wagmi.com/sentora-guide.
- **Gauntlet — $1.398 jt, Risk Curators.** Tidak ada token; perusahaan privat backed-VC (didirikan 2018), vault share (gtUSDC dsb.) adalah tanda terima deposit, bukan token perusahaan. Sumber: blog.web3wagmi.com/gauntlet-guide, dappsatlas.com/dapp/gauntlet.
- **Veda — $1.351 jt, Onchain Capital Allocator.** Tidak ada token VEDA, tidak ada airdrop diumumkan, CoinGecko tidak mencatat token Veda; ada program poin 2024 yang tak pernah dikaitkan ke token; pendanaan $18 jt ekuitas (CoinFund, 2025). Sumber: blog.web3wagmi.com/veda-guide, dappsatlas.com/dapp/veda.

Koroborasi independen: radar pre-token publik lain (agensi.io/skills/pre-token-radar, snapshot 20 Nov) menempatkan tiga nama yang sama di puncak — Steakhouse #1, Sentora #2, Veda #3 — dengan urutan Steakhouse/Sentora yang bertukar karena TVL bergerak harian. Itu memperkuat bahwa himpunan 4 besar ini benar, walau urutan pastinya tergantung tanggal snapshot.

TVL kandidat bersih total **$21.957 jt** (237 baris), sementara 22 baris ber-flag jebakan menyumbang **$28.834 jt** dari TVL kandidat — lebih dari separuh TVL kandidat mentah adalah aset yang sudah diperdagangkan, jadi mengeluarkan jebakan itu penting sebelum board diberi peringkat.

## Catatan replikasi: 507 vs 499

Replikasi aturan draf (mcap/gecko → CEX → Canonical Bridge → nama wrapped/bridged) memberi **507 baris, bukan 499**. Selisih 8: 7 nama yang draf keluarkan dari 25 besar tapi replikasi ini tahan — WBTC, Binance staked ETH, Coinbase Bridge, Hyperliquid Bridge, Ethena USDe, Binance Bitcoin, USDT0 — plus 1 baris di bawah 25 besar yang tidak bisa diidentifikasi karena file draf hanya mencantumkan 25 besar. Jadi angka kandidat di atas memakai universe 507; dengan universe 499 yang sebenarnya, kandidat bersih kemungkinan 1–8 baris lebih sedikit. Hyperliquid Bridge dan Ethena USDe toh keluar juga lewat filter simbol (HYPE/ENA), jadi selisih yang benar-benar memengaruhi kandidat bersih tinggal 5 nama ber-flag di atas.

## Yang belum dikerjakan / masih menunggu keputusan pengguna

- Cek manual antrean kandidat bersih (simbol `-`, tanpa flag) — terutama 10–20 besar — untuk memastikan benar-benar tanpa token sebelum masuk board.
- Kit: ekstrak kit resmi (hash tarball tidak cocok dengan `bundle_sha256`, belum terverifikasi) atau bangun board dari snapshot + starter sendiri tanpa kit. Filter ini membuktikan langkah pemetaan bisa selesai tanpa kit.
- Login: pengguna belum melaporkan handle akun GitHub/Google barunya, jadi link penggabungan @rinka5115 belum bisa dikirim.

File mesin: `token-mapping-full-filter-2026-11-22.json` (folder yang sama) — berisi semua 507 baris dengan verdict, token, metode, dan trap flag.
