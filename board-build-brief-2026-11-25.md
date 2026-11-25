# Token Radar — Board build brief (tanpa kit)
Disusun: 2026-11-25 18:39 WITA, sesaat setelah user memutuskan
"Bangun board sekarang tanpa kit" (chat utama, 2026-11-25 18:37–18:38 WITA).
Agen utama sudah menyampaikan board sedang dibangun di latar belakang.
File ini HANYA acuan build — bukan board-nya, dan bukan pengingat baru
untuk user. Jangan kirim pesan proaktif soal ini selama build masih
berjalan di percakapan aktif; pakai saat build selesai / macet.

## Keputusan yang sudah final
- Jalur A (kompetitif, target 10 besar), dipilih 2026-11-21 22:27 WITA.
- Kit resmi TIDAK dipakai: tarball sha256 tidak cocok dengan bundle_sha256
  di kit.json (dicek 2026-11-22, belum terkonfirmasi). Keputusan user
  2026-11-25: bangun dari snapshot + starter sendiri, tanpa kit.
- Model: v2 (M3) — revenue (v3) terbukti TIDAK memperbaiki ranking
  (2,09–2,26x vs 2,00x held-out), top 25 v3 identik dengan v2.

## Input yang terverifikasi siap dipakai (dicek 2026-11-25 18:39 WITA)
- Snapshot: `data/protocols-2026-11-21.json` (9.086 protokol, 21 Nov 2026).
  CATATAN: snapshot sudah 4 hari — TVL bergerak harian. Board harus
  mencantumkan tanggal snapshot (21 Nov) atau di-refresh sebelum submit.
- Filter penuh: `analysis/token-mapping-full-filter-2026-11-22.json`
  — 507 baris, 248 HAS_TOKEN, 259 kandidat, 237 bersih dari jebakan.
  Reproduksi 38/38 verdict manual tanpa selisih.
- Model v2: `analysis/implied-value-model-v2-2026-11-23.json`
  — best M3 (ukuran + growth + maturitas + jumlah chain), median
  held-out error 2,00x (test n=18 — kecil, jangan over-klaim),
  diterapkan ke 237 kandidat bersih.
- Top 5 v2 (implied value): Sentora Curator ~$54 jt (TVL $2.566 jt),
  Steakhouse Financial ~$48 jt ($2.557 jt), Tydro ~$47 jt ($434 jt TVL,
  HATI-HATI: naik karena change_7d +293% — satu outlier),
  Veda ~$33 jt, Gauntlet ~$32 jt.
- Jebakan yang WAJIB tetap dieksklusi dari puncak: WBTC, Binance staked
  ETH, Coinbase Bridge, Binance Bitcoin, USDT0 (aset diperdagangkan,
  bukan protokol tanpa token).
- Node v24.22.1 tersedia (syarat Node 22.18+ terpenuhi).

## Yang HARUS ada di board (standar top-10, PLAN.md)
1. Model nilai di-fit dari token diperdagangkan + diuji held-out
   (v2 sudah memenuhi; tampilkan error 2,00x dan n=18 secara jujur).
2. Sensus penuh — semua protokol dipertanggungjawabkan, bukan hanya
   yang diranking (target 758/758 ala top-10; universe snapshot 720
   TVL >= $5 jt / 507 baris filter — jelaskan denominator yang dipakai).
3. Farm plan berk biaya per baris (langkah, gas, modal, break-even,
   putusan farm/thin/skip) — BELUM DIBUAT, ini pekerjaan terbesar
   yang tersisa setelah dashboard.
4. Dashboard offline: sortable/filterable, drawer detail, sandbox model;
   screenshot nyata; tes deterministik (run 2x = output identik).

## Yang TIDAK diselesaikan oleh board (tetap butuh user, jangan diulang
## sebagai pengingat hari ini — sudah sering disampaikan)
- Username GitHub: dibutuhkan saat submit (repo publik atas nama user).
  Belum pernah diterima.
- Merge make.fun: user harus login GitHub/Google lalu laporkan handle
  baru supaya @rinka5115 bisa di-merge (menunggu sejak 21 Nov).
- API key make.fun habis 19 Des 2026 — sebelum hasil 28 Des; kalau
  menang, key harus diperbarui dulu sebelum klaim.

## Deadline & hadiah
- Submit: Senin 14 Des 2026 18:00 WITA (10:00 UTC). Hadiah $1.325,
  juara 1 $1.000. Hasil 28 Des 2026.

## GTA 6 — jangan sentuh di pesan ini
- Episode 1 (46 dtk, 18 MB) belum ada konfirmasi upload dari HP;
  pengingatnya SUDAH disampaikan hari ini 10:47 WITA dan file
  upload-pack menegaskan jangan ulangi pengingat yang sama hari ini.
- Video final Ep4–6 (skrip + voiceover siap) masih menunggu jawaban
  user atas pertanyaan 10:47 WITA; user lalu beralih ke Token Radar.
  Jangan dorong topik ini selagi fokus user di board.
