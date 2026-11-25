# Token Launch Radar — token-radar-01

Entri untuk kompetisi make.fun **"Build the best token launch radar"**
(total hadiah $1.325, juara 1 $1.000; deadline **Senin, 14 Des 2026, 18:00 WITA**).

Dashboard web yang meranking protokol **tanpa token** dari snapshot DefiLlama
berdasarkan **implied value yang di-fit dari token yang sudah diperdagangkan**,
lengkap dengan farm plan berk biaya di tiap baris.

## Hasil utama

- **230 protokol diranking** + 7 baris dikeluarkan setelah verifikasi manual
  (sensus penuh: 507 baris → 248 sudah bertoken → 259 kandidat → 22 trap
  → 237 bersih → 230 diranking + 7 dikeluarkan).
- **Top 5:** Sentora Curator (~$54,3 jt), Steakhouse Financial (~$47,7 jt),
  Tydro (~$46,8 jt — **rapuh**, lihat caveat), Veda (~$32,9 jt),
  Gauntlet (~$32,5 jt). Keempat teratas sudah terverifikasi tanpa token dari
  sumber web independen.
- **Model nilai v2 (M3):** log-log OLS dari 91 token yang diperdagangkan —
  ukuran + pertumbuhan + maturitas + breadth. Held-out (n=18): median factor
  error **2,00x**. Revenue (v3) dicoba dan **tidak** memperbaiki ranking
  (2,09–2,26x), jadi v2 yang dipakai.
- Dashboard **statis dan offline**: tanpa network, tanpa CDN, tanpa font/gambar
  eksternal. Data board di-embed inline di `dashboard/app.js`.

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
python3 build_board.py
```

Stdlib Python saja, deterministik: dijalankan dua kali menghasilkan
`board.json`, `dashboard/app.js`, dan `dossier.json` yang **byte-identik**
(verifikasi sha256 ada di akhir output). Tanggal build dibuat tetap
(`2026-11-25`) supaya output stabil.

## Struktur

| File / folder | Isi |
|---|---|
| `board.json` | 230 baris ranking + 7 baris excluded + sensus + meta model |
| `dashboard/` | `index.html`, `app.css`, `app.js` (data ter-embed), `app.js.src` (template) |
| `screenshots/` | `1-board.png`, `2-detail.png`, `3-filtered.png` (Chromium headless, dari dashboard asli) |
| `dossier.json` | Metodologi, sensus, log verifikasi manual, keterbatasan, provenance |
| `build_board.py` | Generator deterministik (stdlib-only) |
| `take_screenshots.py` | Pengambil screenshot via Chrome DevTools Protocol (stdlib-only) |
| `data/` | Snapshot DefiLlama 21 Nov 2026 (9.086 protokol) + overview revenue 24 Nov 2026 |
| `analysis/` | Token mapping, model v1/v2/v3, ketersediaan revenue, verifikasi manual 25 Nov 2026 |
| `references/` | Screenshot dashboard top-10 + `top10.json` (referensi publik). `kit.tar.gz` **tidak dipakai** |
| `fetch_snapshot.py` | Pengambil snapshot DefiLlama (stdlib-only) |

## Metodologi singkat

1. **Token mapping** — filter symbol + parent atas 507 baris draft: baris
   dianggap bertoken kalau simbolnya sendiri token yang diperdagangkan atau
   ada saudara di bawah parent protocol yang sama yang punya token.
   Metode ini mereproduksi 38/38 verdict verifikasi manual 22 Nov 2026.
2. **Trap removal** — 22 kandidat adalah jebakan (nama itu sendiri token /
   stablecoin, aset staked/wrapped, atau bridge) dan dibuang sebelum ranking:
   mereka memegang $28.834M dari $50.790M TVL kandidat.
3. **Model nilai v2** — di-fit dari 91 token yang diperdagangkan; growth dan
   maturity tidak membantu, breadth sedikit membantu (M3 2,00x vs M0 2,50x).
4. **Verifikasi manual 25 Nov 2026** — 20 besar bersih dicek satu per satu
   lewat pencarian web. 7 baris dikeluarkan (FBTC, RCKT, TAO, NexusBTC, HIVE,
   GTBTC, saham FWDI); 13 dikonfirmasi tanpa token; 3 dipertahankan dengan
   caveat receipt-token (Liquid Collective, OnRe, Tonstakers LSD).
5. **Farm plan** — per baris: langkah, estimasi gas (rata-rata chain Nov 2026),
   modal standar $5.000, opportunity cost 5% p.a. × 6 bulan ($125),
   break-even airdrop, verdict farm / thin / skip. Tidak ada fee, APY, atau
   nilai airdrop yang dikarang.

## Caveat — baca sebelum percaya ranking

- Held-out test hanya **n=18**: selisih kecil antar varian model itu noisy.
- Risk Curators (33 kandidat bersih, termasuk top 3 menurut TVL) hanya punya
  **1 traded comp** (Api3, oracle, bukan curator); Onchain Capital Allocator
  hanya 2 (Concrete 0,024, Grove 0,006). Nilai di puncak board lemah
  jangkarnya ke comps se-kategori.
- **Tydro (#3) rapuh**: rank-nya bertumpu pada satu nilai change_7d ekstrem
  (+293%, di-clip ke +100%). Tanpa itu nilainya ~$24 jt, bukan ~$47 jt.
- Revenue bertanggal 24 Nov vs snapshot 21 Nov (lag 3 hari); endpoint revenue
  langsung mengembalikan HTTP 500 pada 24 Nov, jadi dipakai feed overview.
- Hanya ~23 baris teratas yang diverifikasi manual; ~210 baris sisanya
  `candidate_unverified` — rank model saja.
- Gas di farm plan adalah estimasi rata-rata chain; nilai airdrop tidak
  diketahui dan tidak pernah dikarang.
- **Kit resmi tidak dipakai**: tarball kit yang diunduh hash-nya tidak cocok
  dengan `bundle_sha256` di `kit.json`, jadi tidak pernah diekstrak.
  Dashboard ini dibangun dari nol (HTML/CSS/JS sendiri) dan tidak memakai
  komponen vendor dari kit.
- Snapshot bertanggal 21 Nov 2026; TVL bergerak harian — ini snapshot,
  bukan feed live.

## Lisensi

MIT — lihat `LICENSE`.
