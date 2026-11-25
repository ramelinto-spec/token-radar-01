# Fee / revenue DefiLlama untuk Token Radar — cek ketersediaan 24 Nov 2026

Cek cepat (bukan model v3): apakah basis valuasi fee/revenue yang disebut
hilang di v2 benar-benar bisa didapat dari luar snapshot 21 Nov?

## Sumber (diunduh 24 Nov 2026, disimpan di `data/`)

- `data/fees-overview-2026-11-24.json` — `https://api.llama.fi/overview/fees`
  (3.284 protokol, 24 Nov 2026).
- `data/revenue-overview-2026-11-24.json` —
  `https://api.llama.fi/overview/fees?dataType=dailyRevenue`
  (2.928 protokol, 24 Nov 2026).
- Endpoint revenue langsung (`/overview/revenue` dan
  `/summary/revenue/<slug>`) mengembalikan HTTP 500 "Internal Error"
  pada 24 Nov — jangan dipakai sampai dicek ulang.

## Cakupan (snapshot 21 Nov vs data 24 Nov — selisih 3 hari, dicatat)

- Kandidat bersih 237: fee ada 143, revenue ada 140, revenue 30d > 0 ada 110.
- Set fit v1/v2 (91 token diperdagangkan): fee ada 76, revenue ada 76,
  revenue 30d > 0 ada 60. Jadi ~1/3 set fit tidak punya revenue > 0 —
  v3 dengan revenue butuh penanganan nilai nol/hilang, bukan sekadar
  tambah kolom.

## 5 besar v2 — revenue 30d dan tahunan (30d x 12)

| Nama | Revenue 30d | Revenue/thn | Implied v2 | Implied / rev-thn |
|---|---|---|---|---|
| Sentora Curator | $712.961 | ~$8,6 jt | ~$54 jt | 6,3x |
| Steakhouse Financial | $601.836 | ~$7,2 jt | ~$48 jt | 6,6x |
| Tydro | $43.543 | ~$0,5 jt | ~$47 jt | 89,6x |
| Veda | $1.081.788 | ~$13,0 jt | ~$33 jt | 2,5x |
| Gauntlet | $66.837 | ~$0,8 jt | ~$32 jt | 40,5x |

## Peringatan — jangan pakai angka fee mentah

- "Fees" DefiLlama untuk kurator BUKAN pendapatan kurator. Contoh Sentora:
  Fees = total yield yang dihasilkan aset di vault yang dikurasi;
  Revenue = performance + management fee yang ditahan Sentora.
  Fee 30d Sentora $6,02 jt vs revenue 30d $0,71 jt (selisih ~8,5x).
- Revenue Gauntlet terlihat sangat rendah ($67 rb/30d vs fee $4,02 jt)
  dan kelipatan implied/revenue 5 besar menyebar 2,5x–89,6x — data
  revenue masih berisik / mungkin belum lengkap per protokol.
- Comps revenue untuk kategori teratas tetap tipis: Risk Curators hanya
  Api3 (mcap/rev-thn 222x), Onchain Capital Allocator hanya Concrete
  (41,5x) dan Grove Finance (revenue 30d = 0). Revenue tidak menyelesaikan
  masalah comps tipis itu dengan sendirinya.

## Kesimpulan untuk v3

Revenue bisa didapat (bukan mustahil seperti kesan di v2), tapi v3 yang
jujur harus: (1) pakai revenue, bukan fee mentah; (2) tangani 31/91
baris fit dan 127/237 kandidat tanpa revenue > 0; (3) uji held-out yang
sama seperti v2 sebelum mengklaim perbaikan. Perkiraan kelipatan
mcap/revenue dari comps yang ada masih terlalu menyebar untuk dipakai
sebagai harga — sama seperti TVL di v1/v2, revenue paling banter
meranking, bukan mematok harga.
