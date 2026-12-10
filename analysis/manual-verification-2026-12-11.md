# Token Radar — verifikasi manual rebuild (11 Des 2026)

Sumber: pencarian web publik 11 Des 2026 + snapshot DefiLlama
`data/protocols-2026-12-10.json` (di-fetch 10 Des 22:39 UTC, 9.222 protokol).
Tenggat submit: Senin 14 Des 2026 18:00 WITA.
File mesin: `analysis/manual-verification-2026-12-11.json`.

## Yang dibawa dari verifikasi lama

- 7 excluded 25 Nov tetap berlaku (semuanya masih CANDIDATE di filter baru):
  Function FBTC, RocketSwap Anubis V2, Bittensor dTAO, Nexus BTC,
  Hive Protocol, GTBTC, Forward Industries SOL.
- 16 nama terverifikasi tokenless dibawa (4 prior + 12 dari 25 Nov),
  ditambah Defi Saver (8 Des) dan OnRe (8 Des, TVL manual ~$279 jt).
- Doppler Finance (XDP) dan Saturn (STRN) TIDAK perlu masuk daftar
  manual — filter baru sudah mengeluarkan keduanya sebagai HAS_TOKEN
  (mcap $12,8 jt / $14,3 jt di snapshot 10 Des).

## Baru dikeluarkan (3)

- **3Jane Lending** — USD3 adalah vault token ERC-4626 yang diperdagangkan
  (mcap ~$112 jt, CoinGecko #214) dan token insentif JANE juga ada.
  Baris ini IS produk token yang sudah diperdagangkan.
- **BitFi Basis** — BFI meluncur dan mulai diperdagangkan di Kraken
  20 Nov 2026 (ERC-20, 1 miliar max supply). DefiLlama masih mcap null
  untuk baris ini, jadi filter melewatkannya — pola yang sama seperti
  Doppler/Saturn sebelum mcap-nya terisi.
- **Lofty** — tiap properti sudah dipecah jadi token ASA Algorand $50
  yang diperdagangkan di marketplace sekunder Lofty. Nilai baris ini
  sudah berbentuk token; tidak ada tesis token-launch yang tersisa.

## Galaxy Curation — cadangan, bukan excluded-token

Tidak ada token native, tapi DITAHAN di cadangan dan tidak dipromosikan
ke 10 besar: induknya Galaxy Digital adalah perusahaan listed Nasdaq
(GLXY) — logika yang sama dengan Forward Industries SOL. Implied
model beku $26,6 jt akan menempati #10 mentah; #10 efektif jatuh ke
Upshift. Lonjakan +156,32% kemungkinan karena DefiLlama baru menghitung
chain Stable, bukan deposit baru.

## Baru diverifikasi (4)

- **Stellar DeFi Hub — tokenless, FRAGILE.** Tidak ada token sendiri;
  parentProtocol parent#sentora — produk Sentora (yang juga tanpa token).
  BUKAN Aquarius/AQUA (proyek berbeda yang memakai sebutan "Stellar's
  DeFi Hub"). TVL berayun $53–93 jt dalam hitungan hari; +151,85%
  change_7d adalah lonjakan dari basis ~$53 jt yang sudah sebagian
  berbalik (10 Des: $68,4 jt AlphaGrowth vs $92,7 jt intraday snapshot).
- **Figure Markets Exchange — tokenless.** Tercatat 99Bitcoins sebagai
  kandidat airdrop ("protocols... that have not launched a token").
  HASH adalah token chain Provenance, bukan token Figure.
- **R25 — dipertahankan dengan caveat receipt-token.** Tidak ada token
  governance; produknya rcUSD/rcUSDp/rcUSD+ (token dolar yield-bearing
  berbasis RWA). Preseden sama seperti Liquid Collective dan OnRe.
- **stHYPE — dipertahankan dengan caveat receipt-token.** LST Valantis
  untuk HYPE; tidak ada token governance Valantis (ada points program).
  Preseden sama seperti Tonstakers LSD.

## Tidak diverifikasi — dibiarkan candidate_unverified

- **Curvance** — tokenomics CVE terdokumentasi, tapi tidak ada venue
  perdagangan live atau listing CoinGecko yang terkonfirmasi 11 Des
  (hasil pencarian tercemar saham Cenovus Energy dan memecoin Base).
  Tidak dikeluarkan atas bukti yang belum terkonfirmasi.

## OnRe — default pertahankan

DefiLlama masih TVL null. TVL manual ~$279 jt (AlphaGrowth 7 Des,
$278,64 jt; DefiLlama RWA onchain AUM $277,57 jt). Implied model beku
~$22,6 jt → #11 efektif (di bawah Upshift $22,9 jt, di atas Nonce
$20,6 jt). Keputusan OnRe kini hanya menentukan #11, bukan #10.
