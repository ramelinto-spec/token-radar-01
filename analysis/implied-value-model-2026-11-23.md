# Model implied value v1 — 23 Nov 2026

Langkah 2 jalur A, dikerjakan dari snapshot DefiLlama 21 Nov saja — **tanpa
mengekstrak kit**, jadi tidak menunggu keputusan kit/board. Script:
`fit_value_model.py` (stdlib only, deterministik, tanpa network).
File mesin: `implied-value-model-2026-11-23.json` (folder yang sama).

## Latihan (training set)

- Token yang sudah diperdagangkan, TVL >= $5 jt, mcap > 0: **121**.
- Setelah eksklusi: **91** dipakai fit.
  - Dikecualikan per kategori: CEX (9), Canonical Bridge (7), Bridge (5) —
    mcap/TVL mereka mencerminkan bursa atau aset underlying, bukan token
    protokol yang sebanding.
  - Dikecualikan sebagai outlier rasio: 9 baris (mis. Aave V2 17,7x,
    Bitway Earn 32x, FlokiFi Locker 17,5x).
- Median global mcap/TVL: **0,189**. Median per kategori (n>=4): Dexs 0,299
  (n=11), Lending 0,141 (n=11), Liquid Staking 0,047 (n=8), RWA 0,315 (n=7),
  Yield 0,189 (n=7), Basis Trading 0,428 (n=6), Yield Aggregator 0,146 (n=4),
  Cross Chain Bridge 1,425 (n=4).
- Log-log OLS penuh: log10(mcap) = 2,940 + 0,514·log10(TVL).

## Uji held-out (ini yang penting, standar papan atas)

Split deterministik — diurutkan per nama, tiap baris ke-5 ditahan:
latih 73, uji 18.

| Model | Median factor error | Dalam 2x | Dalam 5x |
|---|---|---|---|
| Median per kategori | **4,26x** | 27,8% | 61,1% |
| Log-log OLS | **2,50x** | 44,4% | 66,7% |

**Kesimpulan jujur: model v1 yang hanya memakai ukuran (TVL) ini lemah.**
Ia meranking kandidat, bukan mematok harga. OLS log-log lebih baik dari
median kategori di held-out — jadi model berikutnya harus memakai OLS
sebagai basis, ditambah pertumbuhan (change_7d), maturitas, dan kalau bisa
fee/pendapatan, sebelum ranking board mengandalkannya.

## Diterapkan ke 237 kandidat bersih

Implied value = TVL × median kategori (atau median global bila kategori
tidak punya cukup comps). 5 besar:

| # | Nama | TVL | Implied (median) | Basis |
|---|---|---|---|---|
| 1 | Sentora Curator | $2.566 jt | **~$485 jt** | median global (fallback) |
| 2 | Steakhouse Financial | $2.557 jt | **~$483 jt** | median global (fallback) |
| 3 | Gauntlet | $1.398 jt | **~$264 jt** | median global (fallback) |
| 4 | Veda | $1.351 jt | **~$255 jt** | median global (fallback) |
| 5 | Unit | $796 jt | ~$150 jt | median global (fallback) |

## Peringatan terbesar: 4 besar tidak punya comps

- **Risk Curators** (33 kandidat bersih, termasuk 3 besar TVL): hanya 1
  comps yang diperdagangkan di set fit — Api3 (TVL $9,8 jt, rasio 2,59),
  itu pun oracle, bukan kurator. Jadi angka ~$485 jt untuk Sentora/
  Steakhouse adalah fallback global, bukan hasil comps sejenis.
- **Onchain Capital Allocator** (19 kandidat, termasuk Veda): hanya 2
  comps — Concrete (rasio 0,024) dan Grove Finance (0,006). Keduanya
  jauh di bawah median global 0,189. Kalau kedua comps itu yang dipakai,
  Veda jadinya **~$8–32 jt, bukan ~$255 jt**. n=2 terlalu tipis untuk
  dipercaya begitu saja, tapi arahnya jelas: kurator/allocator kemungkinan
  besar nilainya jauh di bawah kelipatan global. Kategori ini butuh basis
  valuasi lain (fee/pendapatan) sebelum board merankingnya.
- Kandidat dengan comps yang lebih bisa dipercaya: RocketSwap Anubis V2
  (Dexs, ~$117 jt, 11 comps), OnRe (RWA, ~$91 jt, 7 comps), Tydro
  (Lending, ~$61 jt, 11 comps).

## Yang belum dikerjakan / masih menunggu keputusan pengguna

- Perhalus model: OLS log-log + pertumbuhan + maturitas, uji held-out lagi.
- Board: bangun dari pemetaan + model ini, atau tunggu keputusan kit
  (hash tarball masih tidak cocok dengan `bundle_sha256`, belum terverifikasi).
- Login: pengguna belum melaporkan handle akun GitHub/Google barunya, jadi
  link penggabungan @rinka5115 belum bisa dikirim.
- GitHub username masih dibutuhkan saat submit (deadline 14 Des 18:00 WITA).
