# Token Radar — verifikasi manual Defi Saver, Galaxy Curation, OnRe (8 Des 2026, ~09:40 WITA)

Sumber: pencarian web publik 8 Des 2026 + snapshot DefiLlama
`data/protocols-2026-12-08.json` (di-fetch 2026-12-08 00:40 UTC).
Tenggat submit: Senin 14 Des 2026 18:00 WITA.
Melengkapi `freshness-check-2026-12-08.md`, yang menandai ketiganya
sebagai wajib cek manual sebelum submit.

## 1. Defi Saver Asset Management — TOKENLESS terkonfirmasi, tapi #3 rapuh

Verdict token: **tidak ada token — lolos filter token.**
- OAK Research: "the protocol has never launched a token for fundraising"
  — https://oakresearch.io/en/reports/protocols/defi-saver-all-in-one-interface-for-defi-management
- DappsAtlas, diperbarui 4 Nov 2026: "No governance or platform token is
  listed" / "Does DeFi Saver have a token? No. DefiLlama lists token as
  none, and the project does not mention a DeFi Saver token."
  — https://dappsatlas.com/dapp/defi-saver-asset-management
- SkyBitcoins: "Token: No token listed"
  — https://skybitcoins.com/dapp/defi-saver-asset-management
- Blog resmi DeFi Saver, Sep 2021: "no DFS token is planned still"
  — https://blog.defisaver.com/defi-saver-newsletter-september-2021/
  (tua, tapi konsisten dengan sumber 2026 di atas; tidak ada pengumuman
  token sejak itu yang ditemukan).
- Snapshot 8 Des: mcap null, symbol "-", gecko_id null — konsisten.
- "DFS token" di Invezz 8 Jun 2026
  (https://invezz.com/news/2026/06/08/defi-saver-announces-reward-program-as-part-of-hyperliquid-integration/)
  tampaknya keliru: DFS adalah singkatan DeFi Saver sendiri (dipakai juga
  untuk "DFS Exchange" dan newsletter resmi), bukan token yang
  diperdagangkan. Tidak ada kontrak / listing DFS yang kredibel ditemukan.
  Hindenrank yang mengklaim ada "token holders" DeFi Saver tidak dipakai —
  situs itu tampak auto-generated dan bertentangan dengan sumber-sumber
  di atas.

Peringatan peringkat — **jangan percaya #3 begitu saja:**
- Riwayat TVL DefiLlama (halaman protocol, di-crawl 7–8 Des):
  8 Nov $343 jt → 17 Nov $210 jt → 30 Nov $234 jt → 5 Des $207 jt →
  6 Des $337 jt → 7 Des $410 jt (Defi Saver) / $399 jt (Asset Management).
  Jadi TVL melonjak ~2x dalam 2 hari (5→7 Des), setelah sebulan
  berayun $207–343 jt. $410 jt juga bukan rekor — Sep 2025 sudah $419 jt.
- Model v2 memakai change_7d ter-clip +100%, jadi lonjakan +76,26% inilah
  yang mendorong implied $12,7 jt → $36,1 jt. Kalau TVL kembali ke
  kisaran $210–235 jt seperti 17 Nov–5 Des, implied kembali ke ~$13 jt
  (#31). #3 ini adalah Tydro kedua: lonjakan mingguan, bukan pertumbuhan
  teruji.
- Rekomendasi: Defi Saver boleh masuk board sebagai tokenless, tapi
  JANGAN jadikan #3 final dari snapshot 8 Des saja — tunggu cek ringan
  mendekati submit (12–13 Des) dan lihat apakah TVL bertahan di atas
  ~$350 jt. Kalau turun lagi, ia jatuh keluar dari 10 besar dengan
  sendirinya.

## 2. Galaxy Curation — tokenless, tapi ada dua tanda tanya

Verdict token: **tidak ada token kripto native — lolos filter DefiLlama,
dengan caveat induk listed.**
- SkyBitcoins, 8 Nov 2026: "Token: None listed" / "No Galaxy Curation
  token is listed" — https://skybitcoins.com/dapp/galaxy-curation
- CryptoCoinBeat (cek 24 Nov 2026): vault-curation arm Galaxy Digital,
  diluncurkan publik Juli 2026, kurator vault Morpho — tidak ada token
  yang disebut — https://cryptocoinbeat.com/ratings/vault-curators/galaxy-curation
- PR Newswire 16 Jul 2026: Galaxy Digital Inc. (Nasdaq: GLXY) meluncurkan
  Galaxy Curator, layanan kurasi vault institusional di Morpho, via
  Fireblocks Earn — https://www.prnewswire.com/news/galaxy-digital-inc./
- Snapshot 8 Des: mcap null, symbol "-", gecko_id null — konsisten.
- Caveat 1 — induk listed: Galaxy Digital adalah perusahaan publik
  Nasdaq (GLXY); ada pula tokenized stock GLXY (Robinhood) dan token
  BNB Chain bernama GLXY yang tidak resmi. Itu BUKAN token protokol
  Galaxy Curation, tapi preseden di file ini perlu diperhatikan:
  `manual-verification-2026-11-25.json` MENGELUARKAN Forward Industries
  SOL dengan alasan "NASDAQ-listed public company... Its equity already
  trades... No protocol token launch thesis." Logika yang sama bisa
  diterapkan juri ke Galaxy Curation (lengan kurasi perusahaan listed).
  Perlu keputusan eksplisit: pertahankan dengan catatan ini, atau
  keluarkan mengikuti preseden Forward Industries. Rekomendasi peneliti:
  JANGAN promosikan ke 10 besar; simpan sebagai cadangan #11 dengan
  caveat ini ditulis di dossier.
- Caveat 2 — lonjakan kemungkinan perluasan cakupan, bukan deposit:
  DefiLlama 6 Des mencatat $136,35 jt (Arc $105,68 + Ethereum $28,62 +
  Base $2,05). 8 Des total $229 jt; halaman chain Stable 8 Des mencatat
  Galaxy $92,07 jt di Stable — $136 + $92 ≈ $228. CryptoCoinBeat 24 Nov
  sudah mencatat Morpho menunjukkan $194,5 jt "including a Stable-chain
  PYUSD vault DefiLlama does not count". Jadi +65,60% 7d kemungkinan
  besar karena DefiLlama baru menghitung chain Stable, bukan aliran
  deposit baru. Snapshot 8 Des juga mencatat 5 chain termasuk Robinhood
  Chain (sebelumnya 4). Implied $20,3 jt di #11 ikut terdongkrak oleh
  perubahan metodologi pencatatan ini.

## 3. OnRe — masih hidup, TVL manual ~$279 jt, #10 tipis

- DefiLlama berhenti melaporkan TVL OnRe (seri kosong, riwayat berhenti
  17 Nov di $295,6 jt); snapshot 8 Des: tvl null, change_7d null.
- AlphaGrowth: 6 Des $280,02 jt (−4,2% 7d); 7 Des $278,64 jt (−4,8% 7d,
  −9,7% 30d) — https://alphagrowth.io/highest-tvl-solana dan
  https://alphagrowth.io/projects/top-all-projects-on-solana-by-tvl
- DefiLlama RWA dashboard: Onchain AUM $277,57 jt, Active AUM $247,67 jt,
  DeFi Active TVL $226,87 jt — https://defillama.com/rwa/platform/onre
- DeFi Garden 7 Des: pool ONYC di Solana $248,63 jt, APY 11,02%
  — https://www.defi.garden/pools/onre-onyc-solana
  (angka $248,63 jt adalah pool ONYC saja, BUKAN total TVL OnRe —
  jangan pakai angka ini sebagai TVL total.)
- KlickAnalytics 4 Des: TVL $291,01 jt — tren turun pelan dari ~$296 jt
  (2 Des), konsisten dengan ~$279 jt pada 7 Des.
- Token: Solana Guides, ditinjau 27 Nov 2026: "OnRe has announced no
  token or airdrop and says points carry no right to one" — tokenless
  terkonfirmasi, dengan caveat ONyc adalah receipt/yield-bearing token
  (seperti caveat receipt-token pada Liquid Collective dkk. di board
  25 Nov) — https://solanaguides.com/onre-finance-airdrop
- Sensitivitas lama (model beku, TVL $280 jt, change_7d −4,8%):
  implied ~$21,9 jt, kira-kira #10 — tipis di atas Upshift $21,5 jt.
  Selisih ~$0,4 jt tidak bermakna (median error model ~2x). Keputusan
  pertahankan vs keluarkan tidak mengubah cerita besar, tapi
  mempertahankannya dengan TVL manual ~$279 jt + sumber AlphaGrowth
  adalah pilihan yang bisa dipertahankan dan terdokumentasi.

## Rekomendasi ringkas untuk rebuild penuh

1. Defi Saver: MASUK sebagai tokenless, tapi jangan kunci #3 dari
   snapshot 8 Des — cek ulang TVL 12–13 Des; kalau sudah turun ke
   ~$210–235 jt, ia keluar dari 10 besar.
2. Galaxy Curation: TAHAN di #11/cadangan, jangan promosikan ke 10 besar;
   tulis caveat induk listed (GLXY) + lonjakan karena pencatatan Stable
   di dossier; putuskan eksplisit soal preseden Forward Industries.
3. OnRe: PERTAHANKAN dengan TVL manual ~$279 jt (AlphaGrowth 7 Des) +
   caveat ONyc receipt token; terima bahwa #10 vs Upshift praktis seri.
4. Blocker tetap sama: username GitHub user — tanpa itu board segar pun
   tidak bisa disubmit; tenggat Senin 14 Des 2026 18:00 WITA.
