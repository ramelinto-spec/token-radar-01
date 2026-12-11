# Token Launch Radar — token-radar-01

Entri untuk kompetisi make.fun **"Build the best token launch radar"**
(total hadiah $1.325, juara 1 $1.000; deadline **Senin, 14 Des 2026, 18:00 WITA**).

Dashboard web yang meranking protokol **tanpa token** dari snapshot DefiLlama
berdasarkan **implied value yang di-fit dari token yang sudah diperdagangkan**,
lengkap dengan farm plan berk biaya di tiap baris.

Build final: **11 Des 2026**, dari snapshot DefiLlama **10 Des 2026**
(9.222 protokol). Ini rebuild penuh dari board 25 Nov 2026: filter token
diulang untuk semua kandidat, bukan hanya 10 besar.

## Hasil utama

- **212 protokol diranking** + 11 baris dikeluarkan (10 bertoken/berbentuk
  token + 1 cadangan). Sensus: 480 baris universe (TVL ≥ $5 jt) → 237 sudah
  bertoken → 243 kandidat → 21 trap → 222 bersih → 212 diranking +
  11 dikeluarkan.
- **Top 10:** Sentora Curator (~$53,4 jt), Steakhouse Financial (~$44,0 jt),
  Defi Saver Asset Management (~$39,6 jt — **rapuh**, lihat caveat),
  Veda (~$32,2 jt), Tydro (~$31,2 jt), Unit (~$30,4 jt), Gauntlet (~$29,0 jt),
  Liquid Collective (~$28,7 jt, caveat receipt token), Polymarket
  International (~$27,0 jt), Upshift (~$22,9 jt). OnRe #11 (~$22,6 jt,
  TVL manual) dan Nonce Capital #12 (~$20,6 jt).
- **Model nilai v2 (M3):** log-log OLS dari token yang diperdagangkan —
  ukuran + pertumbuhan + maturitas + breadth. Beta yang dipakai adalah beta
  beku hasil fit 21 Nov 2026 (held-out n=18, median factor error **2,00x**).
  Re-fit ke snapshot 10 Des sengaja **tidak** dipakai: koefisien growth-nya
  berbalik tanda (+0,2289 → −0,1487) dan akan menghukum lonjakan yang justru
  ingin dideteksi radar. Keputusan ini didokumentasikan di
  `analysis/implied-value-model-v2-2026-12-11.json`. Revenue (v3) juga dicoba
  dan tidak memperbaiki ranking.
- **Farm verdicts:** 10 farm, 201 thin, 1 skip (Lightning Network).
- Dashboard **statis dan offline**: tanpa network, tanpa CDN, tanpa
  font/gambar eksternal. Data board di-embed inline di `dashboard/app.js`.

## Cara menjalankan dashboard (offline)

Buka `dashboard/index.html` di browser — tidak perlu server, tidak perlu
internet. (Kalau dibuka lewat server lokal, `python3 -m http.server` dari
folder ini lalu buka `http://localhost:8000/dashboard/` juga bisa.)

Fitur: tabel sortable/filterable (cari nama, filter kategori, filter status),
drawer detail per protokol (semua field + farm plan + caveat), sandbox model
(slider pengali yang menghitung ulang implied value dari rumus M3), bagian
metodologi + caveat, dan daftar baris yang dikeluarkan.

## Cara regenerasi board.json

```bash
python3 build_board_2026_12_11.py
```

Stdlib Python saja, deterministik: dijalankan dua kali menghasilkan
`board.json`, `dashboard/app.js`, dan `dossier.json` yang **byte-identik**
(sha256 board.json
`3e1b11cc9b21019f796129883dd226f2d2f9c1bd1309002cc9573637425a9d57`).
Sandbox model mereproduksi implied value untuk 212/212 baris.

## Struktur

| File / folder | Isi |
|---|---|
| `board.json` | 212 baris ranking + 11 baris excluded + sensus + meta model |
| `dashboard/` | `index.html`, `app.css`, `app.js` (data ter-embed), `app.js.src` (template) |
| `screenshots/` | `1-board.png`, `2-detail.png`, `3-filtered.png` (Chromium headless, dari dashboard final) |
| `dossier.json` | Metodologi, sensus, keputusan beta beku, log verifikasi manual, keterbatasan, provenance |
| `build_board_2026_12_11.py` | Generator deterministik build final (stdlib-only) |
| `run_full_filter_2026_12_11.py` | Filter token penuh atas snapshot 10 Des |
| `fit_value_model_v2_2026_12_11.py` | Re-fit model v2 ke snapshot 10 Des (hasilnya didokumentasikan, tidak dipakai) |
| `rebuild-report-2026-12-11.md` | Laporan rebuild penuh: hasil, verifikasi, keputusan model |
| `take_screenshots.py` | Pengambil screenshot via Chrome DevTools Protocol (stdlib-only) |
| `data/` | Snapshot DefiLlama 10 Des 2026 (9.222 protokol) + snapshot lama + overview revenue 24 Nov 2026 |
| `analysis/` | Token mapping, model v1/v2/v3, verifikasi manual 25 Nov & 11 Des 2026 |
| `references/` | Screenshot dashboard top-10 + `top10.json` (referensi publik). `kit.tar.gz` **tidak dipakai** |
| `fetch_snapshot.py` | Pengambil snapshot DefiLlama (stdlib-only) |

## Metodologi singkat

1. **Token mapping** — filter symbol + parent atas 480 baris universe: baris
   dianggap bertoken kalau simbolnya sendiri token yang diperdagangkan atau
   ada saudara di bawah parent protocol yang sama yang punya token. Filter
   diulang penuh pada rebuild 11 Des dan mengeluarkan dua nama yang baru
   bertoken sejak 25 Nov: Doppler Finance (XDP) dan Saturn (STRN).
2. **Trap removal** — 21 kandidat adalah jebakan (nama itu sendiri token /
   stablecoin, aset staked/wrapped, atau bridge) dan dibuang sebelum ranking.
3. **Model nilai v2** — di-fit dari token yang diperdagangkan; beta beku
   21 Nov dipertahankan (lihat Hasil utama). Revenue tidak membantu.
4. **Verifikasi manual** — nama-nama teratas dan nama baru dicek satu per satu
   lewat pencarian web (25 Nov dan 11 Des 2026). Rebuild mengeluarkan
   BitFi Basis (BFI), 3Jane (USD3/JANE), dan Lofty (token ASA per properti)
   yang lolos filter otomatis. Galaxy Curation ditahan di cadangan, tidak
   dipromosikan ke 10 besar, karena induknya perusahaan listed (Nasdaq: GLXY)
   — logika yang sama dengan Forward Industries SOL. Liquid Collective dan
   OnRe dipertahankan dengan caveat receipt token.
5. **Farm plan** — per baris: langkah, estimasi gas, modal standar $5.000,
   opportunity cost 5% p.a. × 6 bulan ($125), break-even airdrop, verdict
   farm / thin / skip. Tidak ada fee, APY, atau nilai airdrop yang dikarang.

## Caveat — baca sebelum percaya ranking

- Held-out test hanya **n=18**: selisih kecil antar varian model itu noisy,
  dan re-fit 10 Des tidak bisa membedakan spesifikasi model (2,54x–2,87x).
- **Defi Saver (#3) rapuh**: TVL-nya berayun dari ~$210 jt (17 Nov) ke
  $412,9 jt (snapshot 10 Des), change_7d +93,34%. Kalau TVL kembali ke
  kisaran $210–235 jt, implied-nya jatuh keluar dari 10 besar. Cek ulang
  terakhir dijadwalkan 12 Des 2026 sebelum board dibekukan.
- **Stellar DeFi Hub (#13) juga rapuh** (+151,85% change_7d dari basis kecil),
  meski terverifikasi tanpa token.
- OnRe memakai TVL manual ~$279 jt (AlphaGrowth 7 Des) karena DefiLlama
  berhenti melaporkan TVL-nya; ini menentukan #11, bukan #10.
- Revenue bertanggal 24 Nov vs snapshot 10 Des (lag 16 hari); endpoint
  revenue langsung mengembalikan HTTP 500, jadi dipakai feed overview.
- Hanya baris teratas yang diverifikasi manual; sisanya
  `candidate_unverified` — rank model saja. Curvance misalnya dibiarkan
  unverified karena belum ada venue perdagangan tokennya yang terkonfirmasi.
- Gas di farm plan adalah estimasi rata-rata chain; nilai airdrop tidak
  diketahui dan tidak pernah dikarang.
- **Kit resmi tidak dipakai**: tarball kit yang diunduh hash-nya tidak cocok
  dengan `bundle_sha256` di `kit.json`, jadi tidak pernah diekstrak.
  Dashboard ini dibangun dari nol (HTML/CSS/JS sendiri) dan tidak memakai
  komponen vendor dari kit.
- Snapshot bertanggal 10 Des 2026; TVL bergerak harian — ini snapshot,
  bukan feed live.

## Lisensi

MIT — lihat `LICENSE`.
