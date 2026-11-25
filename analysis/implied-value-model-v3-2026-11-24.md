# Model implied value v3 — 24 Nov 2026

Langkah 2 jalur A, lanjutan v2 — dikerjakan dari snapshot DefiLlama 21 Nov
+ revenue DefiLlama 24 Nov, **tanpa mengekstrak kit**, jadi tidak menunggu
keputusan kit/board. Script: `fit_value_model_v3.py` (stdlib only,
deterministik, tanpa network; dijalankan 2x, hash JSON output identik).
File mesin: `implied-value-model-v3-2026-11-24.json` (folder yang sama).

## Set fit & uji — sama persis dengan v1/v2 (perbandingan apple-to-apple)

- Set fit yang sama: 91 token diperdagangkan (TVL >= $5 jt, mcap > 0,
  tanpa CEX/Canonical Bridge/Bridge, tanpa outlier rasio >5x / <0,002x).
- Split held-out yang sama: diurutkan per nama, tiap baris ke-5 ditahan
  (latih 73, uji 18).
- Benchmark v2: M3 (ukuran + pertumbuhan + maturitas + breadth) 2,00x.

## Revenue — cara pakainya, sesuai cek ketersediaan 24 Nov

- Sumber: `data/revenue-overview-2026-11-24.json`
  (`api.llama.fi/overview/fees?dataType=dailyRevenue`, 2.928 protokol).
  Join ke snapshot lewat DefiLlama id (`id` snapshot == `defillamaId`),
  fallback nama — kedua join memberi nilai yang sama untuk semua 91
  baris fit, jadi join tidak ambigu.
- Yang dipakai: **revenue 30d x 12 (tahunan), bukan Fees mentah**.
  Fees kurator adalah total yield yang dihasilkan, bukan pendapatan
  kurator (Sentora fee 30d $6,02 jt vs revenue 30d $0,71 jt).
- Nol/hilang: 60/91 baris fit punya revenue 30d > 0; 13 bernilai 0;
  15 tanpa baris revenue; 3 punya baris tapi `total30d` null (Chutes,
  Equilibria, Resolv USR) — jadi 31/91 tanpa revenue > 0, sesuai cek
  ketersediaan. Revenue masuk sebagai log10(rev tahunan + floor $10 rb)
  supaya ke-91 baris tetap dalam fit yang sama, bukan refit subset.
  Varian dengan indikator has_revenue juga diuji.
- Kandidat bersih 237: 110 punya revenue 30d > 0, 127 tidak.
- Catatan tanggal: revenue 24 Nov vs snapshot 21 Nov (selisih 3 hari);
  endpoint `/overview/revenue` langsung masih HTTP 500 pada 24 Nov,
  jadi dipakai overview `?dataType=dailyRevenue`.

## Empat model bersarang diuji di test set yang sama

| Model | Median factor error | Dalam 2x | Dalam 5x |
|---|---|---|---|
| M3 v2 (tanpa revenue) | **2,00x** | 50,0% | 66,7% |
| M4 M3 + log revenue | 2,13x | 50,0% | 72,2% |
| M5 M3 + log revenue + has_revenue | 2,09x | 44,4% | 72,2% |
| M6 M3 + has_revenue saja | 2,26x | 44,4% | 66,7% |

## Hasil jujur: revenue TIDAK membantu — v2 tetap model terbaik

- Koefisien log-revenue di full fit M4 hanya +0,09 (M5: +0,18 dengan
  indikator has_revenue −0,26) — sinyalnya lemah, dan semua varian
  revenue lebih buruk dari M3 di held-out (2,09–2,26x vs 2,00x).
  Dalam-5x naik sedikit (72,2% vs 66,7%) tapi median error memburuk,
  dan test set hanya n=18 — jangan klaim perbaikan dari situ.
- Kenapa masuk akal: kelipatan implied/revenue menyebar 2,5x–89,6x
  (Veda 2,5x, Sentora 6,3x, Gauntlet 40,5x, Tydro 89,6x); Polymarket
  punya revenue 30d terbesar di 10 besar ($19,14 jt) tapi implied-nya
  tetap ~$28 jt. Revenue tidak menyelesaikan masalah comps tipis —
  Risk Curators tetap hampir tanpa comps yang diperdagangkan.
- **Top-25 v3 identik dengan top-25 v2** (nama dan urutan sama persis,
  karena model terbaiknya memang M3): Sentora ~$54 jt, Steakhouse
  ~$48 jt, Tydro ~$47 jt, Veda ~$33 jt, Gauntlet ~$32 jt.
- Tydro tetap rapuh seperti di v2: ranking #3-nya bersandar pada
  change_7d +293% yang di-clip, sementara revenue-nya cuma $43,5 rb/30d
  (kelipatan 89,6x — paling ekstrem di 5 besar).

## Keputusan yang kini terjawab

- Pertanyaan pagi ini — lanjut v3 atau bangun board dari v2 — terjawab
  oleh hasil ini: **v3 sudah dicoba dan tidak memperbaiki ranking, jadi
  tidak ada lagi alasan model untuk menunda board.** Board bisa dibangun
  dari v2 (= v3 terbaik) sekarang; satu-satunya keputusan yang tersisa
  adalah soal kit (bangun tanpa kit atau tunggu keputusan kit).
- Login: pengguna belum melaporkan handle akun GitHub/Google barunya.
- GitHub username masih dibutuhkan saat submit (deadline 14 Des 18:00 WITA).
