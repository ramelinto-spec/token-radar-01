# Token Radar — laporan rebuild penuh (11 Des 2026)

Disusun: 11 Des 2026, ~07:40 WITA. Persetujuan user: 10 Des 2026 22:49 WITA
("Ya, rebuild penuh"). Tenggat submit: Senin 14 Des 2026 18:00 WITA.
Board dibekukan 13 Des; submit 14 Des. Kit TIDAK dipakai (tidak diekstrak,
tidak dijalankan) — rebuild tanpa kit, seperti build 25 Nov.

## Hasil akhir

- **Board baru**: `board.json` — **212 baris diranking** + 11 excluded
  (10 bertoken + 1 cadangan), sensus 480 → 237 bertoken → 243 kandidat →
  21 trap → 222 bersih → 212 diranking + 11 dikeluarkan (+ OnRe manual,
  jadi 212 + 11 = 223 terhitung). Board lama: 230 + 7.
- **Dashboard offline** diperbarui (`dashboard/app.js`, `index.html`,
  `app.js.src`) — tanggal snapshot, sensus, metodologi, dan caveat baru.
- **3 screenshot baru** (`screenshots/1-board.png`, `2-detail.png`,
  `3-filtered.png`) dari board final via Chromium headless + CDP.
- **Dossier baru** (`dossier.json`) — metodologi, keputusan beta beku,
  log verifikasi, keterbatasan, provenance.
- **Deterministik**: build dijalankan 2x, `board.json` + `dashboard/app.js` +
  `dossier.json` byte-identik (sha256 board.json
  `3e1b11cc9b21019f796129883dd226f2d2f9c1bd1309002cc9573637425a9d57`).
- **Sandbox model** mereproduksi implied value untuk 212/212 baris.
- **Tidak push, tidak submit** — username GitHub user belum ada.

## Top 10 baru (snapshot 10 Des, model beku v2 M3)

| # | Protokol | Implied | TVL | 7d | Status |
|---|---|---|---|---|---|
| 1 | Sentora Curator | $53,4 jt | $2.548,0 jt | −3,32% | verified tokenless |
| 2 | Steakhouse Financial | $44,0 jt | $2.174,8 jt | −4,35% | verified tokenless |
| 3 | Defi Saver Asset Management | $39,6 jt | $412,9 jt | +93,34% | verified tokenless, FRAGILE |
| 4 | Veda | $32,2 jt | $1.252,3 jt | −9,55% | verified tokenless |
| 5 | Tydro | $31,2 jt | $539,3 jt | +0,78% | verified tokenless |
| 6 | Unit | $30,4 jt | $850,0 jt | +2,84% | verified tokenless |
| 7 | Gauntlet | $29,0 jt | $1.209,0 jt | −18,98% | verified tokenless |
| 8 | Liquid Collective | $28,7 jt | $405,8 jt | −10,48% | receipt token (LsETH) |
| 9 | Polymarket International | $27,0 jt | $297,9 jt | −1,88% | verified tokenless |
| 10 | Upshift | $22,9 jt | $550,7 jt | +8,20% | verified tokenless |
| 11 | OnRe (TVL manual) | $22,6 jt | $279,0 jt | n/a | receipt token (ONyc) |
| 12 | Nonce Capital | $20,6 jt | $432,7 jt | −6,45% | verified tokenless |

Anggota 10 besar sama seperti hitung ulang 11 Des; urutan sama persis.
Farm verdicts: 10 farm, 201 thin, 1 skip (Lightning Network).

## Filter token diulang penuh — yang dikeluarkan

Filter simbol+induk dijalankan ulang ke snapshot 10 Des
(`run_full_filter_2026_12_11.py`): universe 480 baris, 237 HAS_TOKEN,
243 kandidat, 21 trap, 222 bersih. Validasi 36/38 verdict 22 Nov
ter-reproduksi; 2 sisanya keluar dari universe (Balancer V3 TVL jatuh
di bawah $5 jt; marginfi LST hilang dari snapshot) — bukan kegagalan
metode.

**Baru ketahuan bertoken (wajib dikeluarkan — keduanya sudah dikeluarkan
otomatis oleh filter karena mcap kini terisi):**
- **Doppler Finance** — XDP, mcap ~$12,8 jt (dulu kandidat bersih).
- **Saturn** — STRN, mcap ~$14,3 jt (dulu kandidat bersih).

**Baru dikeluarkan lewat verifikasi manual (filter melewatkan karena
DefiLlama masih mcap null):**
- **BitFi Basis** — BFI meluncur dan diperdagangkan di Kraken 20 Nov 2026.
- **3Jane Lending** — USD3 adalah vault token yang diperdagangkan
  (mcap ~$112 jt) dan token insentif JANE juga ada.
- **Lofty** — tiap properti sudah dipecah jadi token ASA Algorand yang
  diperdagangkan di marketplace sekunder; nilai baris sudah berbentuk token.

**Dibawa dari 25 Nov (7):** Function FBTC, RocketSwap Anubis V2,
Bittensor dTAO, Nexus BTC, Hive Protocol, GTBTC, Forward Industries SOL.

**Galaxy Curation — cadangan, bukan excluded-token:** tidak ada token
native, tapi ditahan di cadangan dan TIDAK dipromosikan ke 10 besar
(induk Galaxy Digital listed Nasdaq GLXY — logika yang sama dengan
Forward Industries SOL). Implied mentah $26,6 jt akan menempati #10;
#10 efektif jatuh ke Upshift.

## Verifikasi manual nama baru (11 Des)

- **Stellar DeFi Hub (#13, $18,7 jt) — tokenless, FRAGILE.** Tidak ada
  token sendiri; parentProtocol parent#sentora (produk Sentora). BUKAN
  Aquarius/AQUA (proyek berbeda). TVL berayun $53–93 jt dalam hitungan
  hari; +151,85% change_7d adalah lonjakan dari basis ~$53 jt yang
  sudah sebagian berbalik (10 Des: $68,4 jt AlphaGrowth vs $92,7 jt
  intraday snapshot).
- **Figure Markets Exchange (#18, $14,8 jt) — tokenless.** Kandidat
  airdrop menurut 99Bitcoins; HASH adalah token chain Provenance.
- **R25 (#17, $15,5 jt) — dipertahankan, receipt-token** (rcUSD family).
- **stHYPE (#21, $14,2 jt) — dipertahankan, receipt-token** (LST Valantis
  untuk HYPE; ada points program).
- **Curvance — TIDAK diverifikasi, dibiarkan candidate_unverified.**
  Tokenomics CVE terdokumentasi tapi tidak ada venue perdagangan live
  yang terkonfirmasi; tidak dikeluarkan atas bukti yang belum pasti.
- **OnRe — dipertahankan sebagai default** dengan TVL manual ~$279 jt
  (AlphaGrowth 7 Des); DefiLlama masih TVL null. Keputusan OnRe kini
  hanya menentukan #11, bukan #10.

## Keputusan model: beta beku dipertahankan, re-fit TIDAK dipakai

Model v2 M3 di-fit ulang ke snapshot 10 Des (`fit_value_model_v2_2026_12_11.py`,
fitted n=87, median age 2,695 th). Hasilnya:
- Held-out (n=17): M0 2,54x, M1 2,69x, M2 2,82x, M3 2,87x — tidak bisa
  membedakan keempat spesifikasi (dalam noise).
- Koefisien growth berbalik tanda: +0,2289 (21 Nov) → −0,1487 (10 Des).
  Menerapkannya akan menghukum lonjakan yang justru ingin dideteksi
  radar: Defi Saver $39,6 jt → $16,1 jt, Galaxy $26,6 jt → $11,5 jt,
  Stellar $18,7 jt → $7,9 jt.
- **Keputusan: pakai beta beku 21 Nov [2.9305, 0.5202, 0.2289, 0.1335,
  −0.1566] + median age 2,874 th.** Alasan: ketidakstabilan koefisien
  pada fitted set kecil (n=87), kontinuitas dengan hitung ulang 8–11 Des
  yang jadi dasar persetujuan rebuild, dan keunggulan held-out M3 pada
  fit awal (2,00x vs 2,50x, n=18) lebih besar daripada keunggulan M0
  pada re-fit. Re-fit tercatat penuh di
  `analysis/implied-value-model-v2-2026-12-11.json` (termasuk field
  `beta_retention_decision`) — ini judgement call yang didokumentasikan,
  bukan langkah yang dilewati.

## Yang masih menghalangi submit

1. **Username GitHub user** — blocker absolut sejak 25 Nov. Tanpa itu
   repo publik dan submit tidak bisa jalan.
2. **Cek ulang Defi Saver 12 Des 09:00 WITA** (sudah terjadwal) — kalau
   TVL kembali ke ~$210–235 jt, #3 jatuh keluar dari 10 besar dan board
   harus dibekukan ulang 13 Des dengan angka itu.
3. API key make.fun habis 19 Des 2026 — urusan pasca-submit (hasil 28 Des).

## File yang dibuat/diubah rebuild ini

Baru: `run_full_filter_2026_12_11.py`, `fit_value_model_2026_12_11.py`,
`fit_value_model_v2_2026_12_11.py`, `build_board_2026_12_11.py`,
`analysis/token-mapping-full-filter-2026-12-11.json/.md`,
`analysis/implied-value-model-2026-12-11.json`,
`analysis/implied-value-model-v2-2026-12-11.json`,
`analysis/manual-verification-2026-12-11.json/.md`,
`rebuild-report-2026-12-11.md` (file ini).
Diubah: `board.json`, `dashboard/app.js`, `dashboard/app.js.src`,
`dashboard/index.html`, `dossier.json`, `screenshots/1-board.png`,
`2-detail.png`, `3-filtered.png`, `PLAN.md`.
Input yang dipakai: `data/protocols-2026-12-10.json` (9.222 protokol),
`data/revenue-overview-2026-11-24.json` (dipakai ulang; lag 16 hari).
