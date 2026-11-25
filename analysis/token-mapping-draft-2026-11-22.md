# Token-mapping draft — 22 Nov 2026 (pagi)

Dibuat dari snapshot DefiLlama 21 Nov yang sudah ada di disk
(`data/protocols-2026-11-21.json`, 9.086 protokol), TANPA mengekstrak kit.
Kit tetap tertahan menunggu persetujuan eksplisit pengguna.

## Hasil draf (aturan sederhana saja)

- Protokol TVL >= $5 jt: 720
- Tersingkir oleh aturan sederhana: 221
  - punya `mcap`/`gecko_id`: 143
  - kategori CEX: 45
  - Canonical Bridge: 23
  - nama wrapped/bridged: 10
- Tersisa sebagai draf: 499

## Temuan penting: aturan sederhana TIDAK cukup

Tiga teratas draf yang tersisa masih salah besar — semuanya sudah punya token:

1. LayerZero V2 — $17.859 jt (ZRO sudah diperdagangkan)
2. Aave V3 — $14.241 jt (AAVE)
3. Morpho Blue — $8.922 jt (MORPHO)

Disusul Uniswap V3/V4, PancakeSwap, Curve, Pendle, Jupiter, Kamino, Hyperliquid —
total 39 nama dalam draf yang cocok dengan proyek bertoken dan wajib dicek manual
(daftar lengkap di `token-mapping-draft-2026-11-22.json`, field `manual_review_names`).

Penyebabnya: field `mcap`/`gecko_id` di DefiLlama kosong untuk banyak baris
per-protokol, padahal tokennya ada di level induk/proyek. Jadi pemetaan token
harus dikerjakan per proyek (CoinGecko/daftar token), bukan dari field snapshot
saja. Inilah pekerjaan pertama Jalur A — dan draf ini membuktikannya dengan angka.

## Yang belum dikerjakan

- Pemetaan token per proyek (manual + daftar token eksternal)
- Model implied value yang di-fit dari comps bertoken
- Sensus penuh 758 protokol + farm plan per baris
- Semua itu menunggu keputusan kit: ekstrak kit resmi atau bangun dari snapshot
  + starter sendiri tanpa kit.

## Verifikasi kit (tanpa ekstrak, hanya daftar isi)

- `tar -tzf references/kit.tar.gz`: 22 entri, cocok dengan 21 file di
  `references/kit.json` + `kit.json` itu sendiri. Tidak ada file tersembunyi
  di daftar isi; yang berisiko eksekusi adalah `cli/makefun.mjs` (15,9 MB).
- Catatan yang belum terjawab: sha256 file tarball yang diunduh
  (`f050996228838e13f4032bd9b521ac3f0eb625402d237891028391eb0528dd56`)
  tidak sama dengan field `bundle_sha256` di `kit.json`
  (`ea1c9dccab78e6846655e81b921a79465c7267677ea2e0908624ddbc8a012d43`).
  Bisa jadi field itu bukan hash file tarball-nya, tapi ini perlu dikonfirmasi
  sebelum ekstrak — jangan anggap file terverifikasi hanya dari daftar isi.
