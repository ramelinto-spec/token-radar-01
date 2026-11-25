# Model implied value v2 — 23 Nov 2026

Langkah 2 jalur A, lanjutan v1 — dikerjakan dari snapshot DefiLlama 21 Nov
saja, **tanpa mengekstrak kit**, jadi tidak menunggu keputusan kit/board.
Script: `fit_value_model_v2.py` (stdlib only, deterministik, tanpa network;
dijalankan 3x, hash JSON output identik). File mesin:
`implied-value-model-v2-2026-11-23.json` (folder yang sama).

## Set fit & uji — sama persis dengan v1 (perbandingan apple-to-apple)

- Set fit yang sama: 91 token diperdagangkan (TVL >= $5 jt, mcap > 0,
  tanpa CEX/Canonical Bridge/Bridge, tanpa outlier rasio >5x / <0,002x).
- Split held-out yang sama: diurutkan per nama, tiap baris ke-5 ditahan
  (latih 73, uji 18).
- v1 sebagai benchmark: median per kategori 4,26x; log-log OLS 2,50x.

## Empat model bersarang diuji di test set yang sama

| Model | Median factor error | Dalam 2x | Dalam 5x |
|---|---|---|---|
| M0 OLS ukuran saja (replikasi v1) | 2,50x | 44,4% | 66,7% |
| M1 + pertumbuhan (change_7d) | 2,54x | 44,4% | 66,7% |
| M2 + pertumbuhan + maturitas (listedAt) | 2,51x | 44,4% | 66,7% |
| M3 + pertumbuhan + maturitas + jumlah chain | **2,00x** | **50,0%** | 66,7% |

## Hasil jujur: pertumbuhan & maturitas tidak membantu; breadth sedikit

- **Pertumbuhan tidak membantu.** Koefisien change_7d di full fit M1
  hanya +0,03 dan held-out M1 malah sedikit lebih buruk (2,54x vs 2,50x).
  change_7d adalah pergerakan TVL 7 hari di minggu yang turun (median fit
  −14%) — proxy pertumbuhan yang berisik, bukan laju pertumbuhan.
- **Maturitas tidak membantu.** M2 praktis sama dengan M0 (2,51x).
  listedAt adalah tanggal listing, bukan tanggal peluncuran; 23/91 baris
  fit dan 8/237 kandidat tidak punya listedAt dan diimputasi ke median
  umur (2,87 tahun).
- **M3 sedikit lebih baik, tapi jangan terlalu percaya.** Median error
  2,50x → 2,00x dan dalam-2x 44,4% → 50,0%, tapi dalam-5x tidak bergerak
  (66,7%) dan test set hanya n=18 — selisih sekecil ini berisik.
  Koefisiennya juga tidak stabil: pertumbuhan berubah tanda antara M1
  (−0,08 di train) dan M3 (+0,24 di train), dan breadth negatif
  (−0,25 train / −0,16 full). Model ini boleh dipakai sebagai ranking,
  bukan sebagai harga.

## Diterapkan ke 237 kandidat bersih (model terbaik M3)

Perbandingan yang benar adalah dengan **OLS v1, bukan median v1**
(median v1 $485 jt untuk Sentora adalah fallback global yang sudah
diketahui menyesatkan). Skala v2 dekat dengan OLS v1:

| # | Nama | TVL | v2 | v1-OLS | v1-median |
|---|---|---|---|---|---|
| 1 | Sentora Curator | $2.566 jt | ~$54 jt | ~$59 jt | ~$485 jt |
| 2 | Steakhouse Financial | $2.557 jt | ~$48 jt | ~$59 jt | ~$483 jt |
| 3 | Tydro | $434 jt | ~$47 jt | ~$24 jt | ~$61 jt |
| 4 | Veda | $1.351 jt | ~$33 jt | ~$43 jt | ~$255 jt |
| 5 | Gauntlet | $1.398 jt | ~$32 jt | ~$44 jt | ~$264 jt |

- 9 dari 10 nama teratas v2 sama dengan 10 besar OLS v1 (yang baru masuk:
  Polymarket International; yang keluar: Upshift). Rankingnya stabil
  terhadap perbaikan model — kabar baik untuk board.
- **Tydro naik #10 → #3 hanya karena satu angka ekstrem**: change_7d
  +293% (di-clip ke +100% di model). Kalau pertumbuhan itu noise,
  Tydro kembali ke ~$24 jt. Tandai sebagai rapuh sebelum board
  merankingnya setinggi itu.
- Skala yang dikonfirmasi: 4 besar sebenarnya di kisaran **~$33–54 jt**
  menurut OLS, bukan ~$255–485 jt menurut median — sejalan dengan
  peringatan v1 bahwa comps Veda sendiri menyiratkan ~$8–32 jt.

## Yang masih belum dikerjakan

- Fee/pendapatan: tidak ada field itu di snapshot ini — basis valuasi
  yang paling dibutuhkan kategori teratas (Risk Curators, Onchain
  Capital Allocator) masih hilang.
- Board: masih menunggu keputusan pengguna soal kit (bangun tanpa kit
  atau tunggu keputusan kit).
- Login: pengguna belum melaporkan handle akun GitHub/Google barunya.
- GitHub username masih dibutuhkan saat submit (deadline 14 Des 18:00 WITA).
