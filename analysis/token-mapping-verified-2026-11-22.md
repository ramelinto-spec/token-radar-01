# Pemetaan token terverifikasi — 22 Nov 2026 (siang)

Verifikasi atas `token-mapping-draft-2026-11-22.json` (draf pagi ini), TANPA
mengekstrak kit. Metode: tiap nama dicek ke snapshot DefiLlama 21 Nov itu
sendiri — field `symbol` + `parentProtocol`, yang ternyata sudah menjawab
hampir semuanya. Hanya dua baris yang simbolnya `-` dan tak bisa dijawab
dari snapshot yang dicek ke web (marginfi dan Ethena Pay).

File mesin: `token-mapping-verified-2026-11-22.json` (di folder yang sama).

## Hasil: 38 nama manual → 36 punya token, 2 belum

| Verdict | Jumlah | TVL gabungan |
|---|---|---|
| HAS_TOKEN (sudah punya token) | 36 | $53.406 jt |
| NO_TOKEN (benar-benar belum) | 2 | $29 jt |

Yang **tetap** di radar (NO_TOKEN):

| Nama | TVL | Bukti |
|---|---|---|
| marginfi Lending | $22,9 jt | Simbol `-` di snapshot; web 22 Nov 2026: marginfi jadi Project 0 (Sep 2025), poin dibawa 1:1, token molor dari 2025 → Q1 2026 → tanpa tanggal. |
| marginfi LST | $6,0 jt | Sama seperti di atas (induk marginfi). |

Peringatan: ada token MRGN tak terverifikasi di Solflare (16 holder) — itu
bukan token resmi, jangan dihitung sebagai peluncuran.

Yang **keluar** (36 nama, token dari snapshot): LayerZero V2 (ZRO),
Aave V3/V4/V1 + Horizon (AAVE), Morpho Blue + Midnight (MORPHO),
Hyperliquid Earn/HLP/Spot (HYPE), Uniswap V2/V3/V4 (UNI), Kamino Lend +
Liquidity (KMNO), Curve DEX + LlamaLend + LlamaLend V2 (CRV),
Pendle V2 + Loop (PENDLE), Jupiter Lend/Perpetual/Staked SOL/Lend DEX (JUP),
Raydium AMM (RAY), Orca DEX (ORCA), Drift Staked SOL (DRIFT),
Frax USD/Frax/Fraxlend/Frax Swap/Frax Ether (FRAX),
Ethena USDtb (ENA) + Ethena Pay (ENA, induk Ethena — ENA diperdagangkan
~$0,097, mcap ~$1,3 miliar, data CoinGecko 22 Nov 2026),
Balancer V2/V3 (BAL).

Catatan Frax: simbol snapshot-nya FRAX (stablecoin-nya sendiri). Apa pun itu,
token sudah diterbitkan, jadi ketujuh baris Frax keluar.

## Temuan kedua: daftar 38 nama itu belum lengkap

Dari 25 besar draf yang tersisa, 17 nama TIDAK masuk daftar manual — dan 11
di antaranya juga sudah punya simbol di snapshot:

ether.fi Stake (ETHFI), SparkLend (SPK), JustLend sTRX (JST),
JustLend V1 (JST), Sky Lending (SKY), Spark Liquidity Layer (SPK),
Maple (SYRUP), JustCryptos (JST), Sanctum Validator LSTs (SANC),
PancakeSwap AMM (CAKE), Spark Savings (SPK).

Jadi dari 25 besar draf, **19 baris sudah bertoken** menurut snapshot sendiri.
Yang tersisa dan masih perlu dicek di level induk/produk (6 baris):
Sentora Curator, Steakhouse Financial, CCIP (induk Chainlink),
Gauntlet, Veda, USDD (USDD sendiri adalah token stablecoin — hampir pasti
keluar juga, tapi belum diverifikasi formal di sini).

## Dampak ke angka draf

- Draf: 499 baris tersisa. Setelah mengeluarkan 36 nama manual + 11 nama
  ekstra dari 25 besar = **499 → paling banyak 452**, dan angka sebenarnya
  lebih kecil lagi karena filter simbol belum dijalankan ke seluruh 499.
  (Replikasi aturan draf di sini memberi 506 baris, bukan 499 — selisih
  ~7 dari heuristik nama wrapped/bridged — jadi angka 452 adalah batas
  atas, bukan hitungan final.)
- Pelajaran metodologis: jangan pakai `mcap`/`gecko_id` saja. Field
  `symbol` + `parentProtocol` di snapshot yang sama sudah menyelesaikan
  sebagian besar pemetaan. Langkah berikutnya: jalankan filter
  simbol+induk ke seluruh 499, lalu cek manual hanya baris yang simbolnya
  `-` (sekitar 269 baris pada replikasi) — termasuk jebakan seperti
  Binance staked ETH, Coinbase Bridge, dan USDT0 yang lolos filter draf.

## Yang masih menunggu keputusan pengguna (tidak berubah)

- Kit: ekstrak kit resmi (hash tarball tidak cocok dengan `bundle_sha256`,
  belum terverifikasi) atau bangun board dari snapshot + starter sendiri.
  Pemetaan ini membuktikan langkah pertama Jalur A bisa jalan tanpa kit.
- Login: pengguna belum melaporkan handle akun GitHub/Google barunya,
  jadi link penggabungan @rinka5115 belum bisa dikirim.
