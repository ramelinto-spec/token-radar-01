# Token Radar (token-radar-01) — rencana kerja

Bounty make.fun: "Build the best token launch radar" — dashboard web yang
meranking protokol tanpa token dari snapshot DefiLlama, dinilai AI judge.
Hadiah total **$1.325**, juara 1 **$1.000**, 10 besar berbagi sisanya.
Deadline: **Senin, 14 Des 2026, 18:00 WITA** (10:00 UTC). Hasil: 28 Des 2026.
Syarat: Node.js 22.18+ dan browser — VM ini Node v24.22.1, terpenuhi.

## Status (Jum 11 Des 2026, ~22:45 WITA) — SIAP SUBMIT, MENUNGGU PUSH

- Username GitHub terkonfirmasi: **ramelinto-spec**; repo publik
  https://github.com/ramelinto-spec/token-radar-01 dibuat. SSH push terblokir
  proxy egress VM; push lewat HTTPS (gh CLI device flow, persetujuan user).
- User menyetujui pemakaian kit resmi untuk bundle + submit (11 Des 22:37 WITA).
  Kit diekstrak di luar repo (`~/workspace/makefun/kit-unpacked/`), semua hash
  file cocok dengan kit.json.
- `main.ts` ditulis: port pipeline (filter + overlay verifikasi manual +
  model v2 M3 beta beku + farm plan) ke format snapshot sealed
  (2026-11-14, 758 protokol, watchlist 40). Hasil: 251 baris, watchlist
  40/40, 8 baris off-watchlist disisihkan, 7 baris watchlist bertoken
  ditandai skip. Deterministik (2 run byte-identik), tanpa network.
- Dashboard membaca `../data.js` (data keluar dari app.js; source 24 KB),
  screenshot diambil ulang dari board sealed, README memakai badge make.fun,
  `.makefun/owner.json` ditambahkan, data mentah besar + referensi kompetitor
  dikeluarkan dari repo.
- Berikutnya: push → bundle transkrip (kit CLI) → check → submit sebelum
  Senin 14 Des 2026 18:00 WITA. GitHub About (website make.fun + topic
  makefun) harus diset sebelum submit.

## Status (Jum 11 Des 2026, ~07:45 WITA) — REBUILD SELESAI

- **Rebuild penuh SELESAI 11 Des 2026** (persetujuan user 10 Des 22:49 WITA,
  "Ya, rebuild penuh"). Laporan: `rebuild-report-2026-12-11.md`.
  Snapshot segar 10 Des (9.222 protokol), filter token diulang penuh,
  model v2 M3 di-fit ulang tapi **beta beku 21 Nov dipertahankan**
  (re-fit growth berbalik tanda; held-out n=17 tidak membedakan M0–M3).
- **Board baru**: 212 baris diranking + 11 excluded (10 bertoken + Galaxy
  cadangan), dashboard offline + dossier + 3 screenshot baru, deterministik
  (2x run byte-identik). Top 10: Sentora $53,4 jt, Steakhouse $44,0 jt,
  Defi Saver $39,6 jt (FRAGILE), Veda $32,2 jt, Tydro $31,2 jt,
  Unit $30,4 jt, Gauntlet $29,0 jt, Liquid Collective $28,7 jt,
  Polymarket $27,0 jt, Upshift $22,9 jt; OnRe #11 $22,6 jt (TVL manual).
- **Baru dikeluarkan**: Doppler Finance (XDP) dan Saturn (STRN) — ketahuan
  lewat mcap snapshot; BitFi Basis (BFI, Kraken 20 Nov), 3Jane Lending
  (USD3/JANE), Lofty (token properti) — ketahuan lewat verifikasi manual.
  Galaxy Curation ditahan di cadangan (induk listed), tidak naik ke #10.
- **Baru diverifikasi**: Stellar DeFi Hub tokenless tapi FRAGILE (#13,
  TVL berayun $53–93 jt), Figure Markets tokenless, R25 + stHYPE
  dipertahankan dengan caveat receipt-token. Curvance dibiarkan
  candidate_unverified (CVE belum terkonfirmasi diperdagangkan).
- **Yang masih menghalangi submit** (deadline 14 Des 18:00 WITA): username
  GitHub pengguna belum ada. Cek ulang Defi Saver terjadwal 12 Des 09:00
  WITA; board dibekukan 13 Des. API key make.fun habis 19 Des 2026
  (perbarui sebelum klaim; hasil 28 Des).

## Status (Sel 25 Nov 2026, ~18:38–19:00 WITA) — BOARD SELESAI DIBANGUN

- **Keputusan pengguna 25 Nov 18:37 WITA: "Bangun board sekarang tanpa kit".**
  Kit resmi TIDAK dipakai dan TIDAK pernah diekstrak (hash tarball tidak cocok
  dengan `bundle_sha256` di `references/kit.json`; security hold). Dashboard
  dibangun dari nol dengan HTML/CSS/JS sendiri.
- **Board selesai** (`build_board.py`, stdlib-only, deterministik — dijalankan
  3x, output byte-identik, sha256 `board.json`
  `f153e6d498da2c3f27de844991d28cd9cbec5c923bb4795f76fece3f0584ade9`):
  - `board.json` — **230 baris diranking** + 7 baris excluded + sensus + meta.
    Sensus: 507 → 248 bertoken → 259 kandidat → 22 trap → 237 bersih →
    230 diranking + 7 dikeluarkan. Top 5: Sentora Curator ~$54,3 jt,
    Steakhouse Financial ~$47,7 jt, Tydro ~$46,8 jt (**rapuh** — change_7d
    +293% di-clip), Veda ~$32,9 jt, Gauntlet ~$32,5 jt.
  - `dashboard/` — `index.html` + `app.css` + `app.js` (data ter-embed,
    offline penuh, tanpa CDN). Tabel sortable/filterable, drawer detail,
    sandbox model (slider; rumus terverifikasi mereproduksi implied value
    v2 untuk 237/237 baris), bagian metodologi + caveat, daftar excluded.
  - `screenshots/` — `1-board.png` (1440×1400, 230 baris), `2-detail.png`
    (drawer Sentora Curator), `3-filtered.png` (33 baris Risk Curators).
    Diambil dari dashboard asli via Chromium headless + CDP
    (`take_screenshots.py`). Catatan: `--screenshot`/`--dump-dom` satu tembak
    tidak jalan di build Chromium ini; harus lewat remote-debugging-port
    9222 + policy file WebGL (`hatch-webgl-allowed-domains-v1` + sha256).
  - `dossier.json` — metodologi, sensus, log verifikasi manual, keterbatasan,
    provenance. `README.md` + `LICENSE` (MIT) + `.gitignore` (kit.tar.gz
    di-exclude). Repo git lokal: commit `cde480a` (52 file). **Belum push.**
- **Verifikasi manual 25 Nov 2026** (`analysis/manual-verification-2026-11-25.json`):
  20 besar bersih dicek lewat pencarian web. **Dikeluarkan 7**: Function FBTC
  (FBTC/IFBTC), RocketSwap Anubis V2 (RCKT), Bittensor dTAO (TAO),
  Nexus BTC (wrapped BTC), Hive Protocol (HIVE), GTBTC, Forward Industries SOL
  (saham FWDI + FWDIB). **Dikonfirmasi tanpa token 13** (termasuk 4 besar +
  Unit, Upshift, Nonce Capital, Tydro, Polymarket International, Symbiotic,
  CIAN Yield Layer, RockawayX, Lightning Network — yang terakhir tidak bisa
  di-farm karena tidak ada issuer). **3 dipertahankan dengan caveat
  receipt-token**: Liquid Collective (LsETH), OnRe (ONyc), Tonstakers LSD
  (tsTON) — tesisnya token governance di masa depan.
- Farm plan: 9 verdict `farm`, 220 `thin`, 1 `skip` (Lightning Network).
  214 baris `candidate_unverified` — hanya ~23 baris teratas yang diverifikasi
  manual; sisanya rank model saja. Revenue 30d ter-join di 109/230 baris.
- **Yang masih menghalangi submit** (deadline 14 Des 18:00 WITA): username
  GitHub pengguna belum ada — repo belum bisa dibuat atas nama pengguna dan
  belum bisa submit. API key make.fun habis 19 Des 2026 (perbarui sebelum
  klaim; hasil 28 Des).

## Status (Sab 21 Nov 2026, 22:28 WITA) — riwayat

- News Image 19 Nov **sudah tutup** (tenggat 08:00 WITA hari ini, 23.343 entri
  masuk judging). Entri lokalnya tersimpan di `../news-image-20261119/`
  (commit `1a6d40e`) tapi tidak bisa disubmit lagi.
- Token Radar adalah target utama yang tersisa. **Jalur A (kompetitif, target
  10 besar) dipilih pengguna 21 Nov 22:27 WITA** ("ambil referensi top 1-10,
  unduh otomatis, selesaikan tugasnya").
- Referensi sudah diunduh otomatis ke `references/` (21 Nov 22:28 WITA):
  `data/leaderboard-2026-11-21.json` (15.654 entri), `references/top10.json`
  + 10 screenshot dashboard top-10 (`.webp`), `references/kit.tar.gz`
  (7,1 MB, kit resmi) + `kit.json`.
- **Sumber kode top-10 TIDAK bisa diunduh**: make.fun menahan semua source
  (`source_withheld`, `repo_url`/`clone_url` kosong untuk semua 15.654 entri).
  Referensi yang ada hanya judul, skor judge, dan screenshot dashboard.
- **Tertahan**: kit belum diekstrak — hasil unduhan gagal pemeriksaan risiko
  eksekusi, jadi ekstraksi/pemakaian kit butuh persetujuan eksplisit pengguna
  sebelum dilanjutkan. Board belum dibangun.
- Yang sudah disiapkan di folder ini (21 Nov):
  - `fetch_snapshot.py` — stdlib-only, sudah dijalankan dan terverifikasi.
  - `data/protocols-2026-11-21.json` — snapshot DefiLlama mentah (9.086 protokol).
  - `data/summary-2026-11-21.json` — ringkasan hitungan.
- Yang masih menghalangi submit nanti (bukan sekarang): repo GitHub publik
  atas nama pengguna. Username GitHub belum pernah diterima.

## Yang dicek dari snapshot 21 Nov 2026

- Total protokol: **9.086**. TVL >= $5 jt: **720** (snapshot 14 Nov: 758 —
  semestanya bergerak tiap hari, jadi snapshot harus diberi tanggal).
- 51 kategori, 718 dari 720 punya `change_7d`.
- **Jebakan yang sudah terbukti**: deteksi "tanpa token" yang naif
  (`mcap is None` + tanpa `gecko_id`) memberi 577 protokol, tapi baris
  teratasnya Binance CEX, Bybit, Bitfinex, Aave V3, LayerZero V2 — semuanya
  bursa terpusat atau sudah punya token. Tanpa aturan eksklusi
  (wrapped / staked / bridged dari token yang sudah diperdagangkan, CEX),
  board akan menobatkan Binance CEX di #1. Ini persis kesalahan yang
  diakui penulis "Patient Index" (binance-staked-eth sempat #1 sebelum
  diperbaiki). Pemetaan field yang benar adalah pekerjaan pertama.

## Standar papan atas (leaderboard live, dicek 21 Nov 14:38 WITA)

50 besar semuanya punya pola yang sama, bukan sekadar dashboard cantik:

- Model nilai yang **di-fit dari token yang sudah diperdagangkan**
  (kurva ukuran / comps), lalu **diuji held-out / out-of-sample / blind** —
  bukan angka yang dikarang.
- **Sensus 758/758 protokol** — setiap protokol dipertanggungjawabkan
  (bukan hanya 198 yang diranking).
- **Farm plan berk biaya** di tiap baris (langkah, gas, modal, break-even,
  putusan farm / thin / skip).
- Contoh: #1 @kiencx (setiap suku nilai di-fit + diuji held-out dua kali),
  #3 @sudhan (758 protokol, 66 farm plan), #10 @europa-nova (758/758,
  kalibrasi held-out).

## Dua jalur — perlu diputuskan pengguna

### A. Kompetitif (target 10 besar) — kerja berhari-hari
1. Pemetaan token + eksklusi yang benar dari snapshot.
2. Model implied value di-fit dari comps token yang sudah diperdagangkan
   (median mcap/TVL per kategori, dst.), diuji held-out.
3. Sensus penuh + farm plan berk biaya per baris.
4. Dashboard offline (sortable/filterable, drawer detail, sandbox model),
   screenshot nyata, tes deterministik (run dua kali = output identik).
5. Repo GitHub publik + submit sebelum 14 Des 18:00 WITA.

### B. Entri belajar — kerja ~1 hari
Board gaya radar-2 (implied value = TVL x multiple x growth x maturity),
~198 baris, farm plan 6 langkah, dashboard sederhana. Menyelesaikan alur
submit dan belajar, tapi peluang 10 besar kecil dengan standar di atas.

## Hal lain yang sudah diketahui

- API key make.fun habis **19 Des 2026** — sebelum hasil 28 Des. Kalau menang,
  key harus diperbarui dulu dengan keypair yang sama sebelum klaim.
- Profil @rinka5115 masih kosong (bio, foto, GitHub, Discord, X belum diisi).
