# Token Radar — hitung ulang top 10 (11 Des 2026, ~06:40 WITA)

Sumber: DefiLlama `api.llama.fi/protocols` (di-fetch 2026-12-10 22:39 UTC,
11 Des 06:39 WITA, 9.222 protokol) → `data/protocols-2026-12-10.json`,
plus TVL manual OnRe ~$279 jt (AlphaGrowth 7 Des). Board yang
dibandingkan: hitung ulang 10 Des di `freshness-check-2026-12-10.md`.
Tenggat submit: Senin 14 Des 2026 18:00 WITA — 3 hari lagi dari 11 Des.
Script hitung ulang (baru, bisa dipakai ulang): `recalc_top10.py`
— tervalidasi: dijalankan ke snapshot 9 Des menghasilkan persis tabel
10 Des (Sentora $51,6 jt … Galaxy $24,3 jt, Doppler satu-satunya flag
token, OnRe manual $22,5 jt vs estimasi 8 Des $21,9 jt).

## Metode: model beku, input segar (bukan re-fit, bukan rebuild penuh)

Sama seperti 8–10 Des: beta model v2 M3 yang sama
([2.9305, 0.5202, 0.2289, 0.1335, -0.1566]: log10 TVL + growth
change_7d ter-clip [-60%, +100%] + log10(umur+0,25) +
log10(jumlah chain)), TVL, change_7d, umur (ke 11 Des 00:00 UTC), dan
jumlah chain dari snapshot 11 Des pagi. Dari 237 kandidat bersih:
234 bisa dihitung (termasuk 7 baris exclude manual — dikeluarkan lagi
dari peringkat); 2 hilang dari snapshot (Project 0, marginfi LST);
2 TVL-nya null (OnRe, Theo Network thBill). Bukan pengganti rebuild
penuh (filter token + re-fit + build_board) sebelum submit.

## Hasil: #10 kini Upshift — keputusan OnRe tidak lagi menentukan #10

| # baru | # 10 Des | Protokol | Implied baru | Implied 10 Des | TVL kini | change_7d kini |
|---|---|---|---|---|---|---|
| 1 | 1 | Sentora Curator | $53,4 jt | $51,6 jt | $2.548,0 jt | −3,32% |
| 2 | 2 | Steakhouse Financial | $44,0 jt | $41,1 jt | $2.174,8 jt | −4,35% |
| 3 | 3 | Defi Saver Asset Management | $39,6 jt | $37,6 jt | $412,9 jt | +93,34% |
| 4 | 4 | Veda | $32,2 jt | $32,3 jt | $1.252,3 jt | −9,55% |
| 5 | 5 | Tydro | $31,2 jt | $31,8 jt | $539,3 jt | +0,78% |
| 6 | 6 | Unit | $30,4 jt | $31,2 jt | $850,0 jt | +2,84% |
| 7 | 8 | Gauntlet | $29,0 jt | $27,9 jt | $1.209,0 jt | −18,98% |
| 8 | 7 | Liquid Collective | $28,7 jt | $29,3 jt | $405,8 jt | −10,48% |
| 9 | 9 | Polymarket International | $27,0 jt | $25,9 jt | $297,9 jt | −1,88% |
| 10 | 10 | Galaxy Curation | $26,6 jt | $24,3 jt | $286,2 jt | +156,32% |
| 11 | 12 | Upshift | $22,9 jt | $20,4 jt | $550,7 jt | +8,20% |
| 12 | — | OnRe (TVL manual) | $22,6 jt | ~$21,9 jt | $279,0 jt | n/a |
| 13 | 11 | Nonce Capital | $20,6 jt | $20,6 jt | $432,7 jt | −6,45% |
| 14 | — | Stellar DeFi Hub | $18,7 jt | — | $92,7 jt | +151,85% |
| 15 | — | Symbiotic | $17,8 jt | — | $175,1 jt | −12,18% |

(7 baris exclude manual dikeluarkan dari peringkat, seperti sebelumnya.
Galaxy tetap di cadangan — lihat di bawah.)

## Yang paling penting

- **Upshift merebut #10 efektif, dan keputusan OnRe tidak lagi
  menentukan #10.** Dengan Galaxy ditahan di cadangan, #10 yang
  sebenarnya kini Upshift $22,9 jt (naik dari $20,4 jt; TVL $550,7 jt,
  change_7d +8,20%) — menyalip OnRe manual $22,6 jt dan Nonce $20,6 jt.
  Kemarin OnRe dipertahankan → OnRe #10, dikeluarkan → Nonce #10; hari
  ini Upshift #10 apa pun keputusan OnRe. Selisih Upshift vs OnRe
  hanya ~$0,3 jt — praktis seri, jadi keputusan OnRe kini menentukan
  #11, bukan #10. Tapi tekanan untuk menjawab OnRe berkurang: tidak ada
  lagi slot #10 yang dipertaruhkan.
- **Defi Saver #3 makin kuat — hari ke-4 di atas $400 jt.** TVL
  $412,9 jt (rangkaian $410,1 → $402,2 → $426,6 → $412,9 jt),
  change_7d masih +93,34%, implied $37,6 jt → $39,6 jt. Cek ulang
  12 Des 09:00 WITA (sudah terjadwal) tetap berlaku sebagai konfirmasi
  terakhir sebelum pembekuan board 13 Des.
- **Galaxy makin melonjak tapi tetap di cadangan.** $24,3 jt →
  $26,6 jt, TVL $286,2 jt, change_7d +156,32% (kemarin +91,27%) —
  pola lonjakan rapuh yang sama. Keputusan 8 Des tetap berlaku:
  jangan promosikan ke 10 besar karena induknya perusahaan listed.
- **Saturn ketahuan sudah bertoken — temuan baru kedua dari scan
  penuh.** Saturn (board #38, $10,4 jt hari ini) kini punya mcap
  ~$14,3 jt, simbol STRN — tidak ada di scan 8–10 Des, yang hanya
  menemukan Doppler. Ini bukti kedua bahwa filter token harus
  diulang untuk semua kandidat di rebuild penuh, bukan cuma top 10.
  Saturn wajib dikeluarkan di rebuild; Doppler tetap bertoken (XDP,
  mcap ~$12,8 jt).
- **Stellar DeFi Hub melonjak dari #102 board ke ~#16 ($18,7 jt).**
  TVL cuma $92,7 jt tapi change_7d +151,85% — pola lonjakan yang sama
  seperti Tydro dulu. Belum masuk 10 besar dan belum bertoken (mcap
  null), tapi masuk watchlist verifikasi manual rebuild: kalau
  lonjakannya bertahan sampai 13 Des, ia bisa mengetuk pintu #10.
- Sentora dan Steakhouse naik ($51,6→$53,4 jt; $41,1→$44,0 jt).
  Tydro stabil di kisaran $31–32 jt. Tidak ada perubahan lain di 5 besar.

## Yang masih harus dilakukan sebelum submit (14 Des 18:00 WITA)

1. **Rebuild penuh board dengan snapshot segar — DISETUJUI user
   10 Des 22:49 WITA ("Ya, rebuild penuh"), tapi BELUM dimulai
   sampai pagi ini 11 Des.** Snapshot segar sudah di-fetch pagi ini
   (`data/protocols-2026-12-10.json`) sebagai langkah pertama.
   Jendela rebuild menurut rencana 10 Des adalah Kam–Jum (11 Des);
   board sebelumnya makan ~1 hari kerja. Mulai hari ini, bekukan
   13 Des, submit 14 Des.
2. Keputusan OnRe: kini hanya menentukan #11 (pertahankan → OnRe
   #11; keluarkan → Nonce #11). Upshift #10 apa pun keputusannya.
3. Username GitHub user untuk submit — blocker yang sama sejak
   25 Nov. Tanpa itu, board segar pun tidak bisa disubmit.

## Batas hitung ulang ini

- Beta model dari 21 Nov (tidak di-fit ulang); umur Defi Saver masih
  imputasi median 2,874 th (listedAt tidak ada).
- Revenue 30 hari TIDAK dicek ulang; filter token TIDAK diulang
  penuh — hanya sinyal mcap/symbol DefiLlama yang dicek untuk semua
  kandidat bersih (dua nama bertoken: Doppler, Saturn).
- Angka implied adalah estimasi model (median error held-out ~2x);
  selisih kecil seperti Upshift vs OnRe (~$0,3 jt) tidak bermakna.
- Script hitung ulang: `recalc_top10.py`, hasil mentah:
  `/tmp/recalc-2026-12-11.json`.
