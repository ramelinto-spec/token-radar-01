// Token Launch Radar — make.fun token-radar-01 entry (Node 22, standard library only).
//
// Reads the sealed DefiLlama snapshot (/input/snapshot.json, or --input <file|dir>),
// works out which protocols still record no token, ranks them by a fitted implied
// launch value, and writes:
//   /output/board.json      ranked rows (slug, rank, implied_value_usd, farm_steps, ...)
//   /output/data.js         the same board as window.RADAR for the dashboard
//   /output/dashboard/      copy of this repo's dashboard/ (static, no network)
//   /output/screenshots/    copy of this repo's screenshots/
//   /output/dossier.json    buildDossier from vendor/makefun-board.ts (written last)
//
// Outside the grader container:  MAKEFUN_OUTPUT_DIR=out node main.ts --input <snapshot.json>
// No network calls. No clock, no randomness: two runs on the same snapshot write
// byte-identical files (ages are measured from the snapshot's own as_of date).
//
// Method, in short:
//  1. Token mapping from the snapshot's own fields: a protocol that records a token
//     (gecko_id, symbol or mcap_usd present) is set aside, as are CEX and Canonical
//     Bridge rows and wrapped/bridged-name rows. Candidates whose name is itself a
//     known token/stablecoin, a staked/wrapped asset or a bridge are trap-flagged out.
//  2. A manual-verification overlay (web checks, Nov-Dec 2026, sources per row) marks
//     rows the snapshot alone cannot settle: verified tokenless, receipt-token issued,
//     or already tokenized / listed-parent. Overlay rows that sit on the house
//     watchlist stay on the board (coverage is a gate) but carry their status flag
//     and a skip verdict, so traded tokens are separated from pre-token rows, never
//     silently ranked as launches. Overlay rows off the watchlist are listed in the
//     excluded section instead of ranked.
//  3. Implied value: v2 M3 log-log OLS fitted on 91 traded tokens (21 Nov 2026),
//     frozen beta below. Features: log10(TVL), change_7d as a fraction clipped to
//     [-60%, +100%], log10(age_years + 0.25) from listed_at (median 2.874y imputed
//     where missing), log10(chain count). Held-out (train 73 / test 18): median
//     factor error 2.00x. A 10 Dec re-fit did not replace it: its held-out test
//     (n=17) could not distinguish the specs and the growth coefficient flipped
//     sign, so the frozen beta is retained (see analysis/ in this repo).
//  4. Farm plans: one costed plan per row, by category + primary chain: steps,
//     estimated gas (Nov 2026 chain averages), standard $5,000 test capital, 5% p.a.
//     opportunity cost over 6 months, break-even airdrop value, farm/thin/skip
//     verdict. No fee, APY or airdrop value is invented.

import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { buildDossier } from './vendor/makefun-board.ts';

const here = fileURLToPath(new URL('.', import.meta.url));

const TEXT_MAX_BYTES = 65_536;
const SCREENSHOT_CAPS = { max: 4, max_bytes: 524_288 };
const IMAGE_NAME = /^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$/;

// Frozen v2 M3 beta [intercept, size, growth, maturity, breadth], fitted 21 Nov 2026.
const BETA = [2.9305, 0.5202, 0.2289, 0.1335, -0.1566];
const MEDIAN_AGE_YEARS = 2.874; // fit-set median age, imputed where listed_at is null

interface Protocol {
  slug: string;
  name: string;
  category: string | null;
  chains: string[];
  tvl_usd: number;
  change_7d: number | null;
  mcap_usd: number | null;
  listed_at: string | null;
  gecko_id: string | null;
  symbol: string | null;
}

interface Snapshot {
  as_of: string;
  source: string;
  floor_usd: number;
  protocols: Protocol[];
  watchlist: string[];
}

type TokenStatus =
  | 'verified_tokenless'
  | 'candidate_receipt_token'
  | 'candidate_unverified'
  | 'excluded_has_token'
  | 'excluded_listed_parent_reserve';

interface Overlay {
  status: TokenStatus;
  token?: string;
  note: string;
  source: string;
  fragile?: boolean;
  points?: boolean;
}

// Manual verification overlay, keyed by slug. Web checks Nov-Dec 2026; the full
// log with sources is analysis/manual-verification-2026-12-11.json in this repo.
// Notes are shortened here; dates matter: Doppler (XDP), Saturn (STRN) and BitFi
// (BFI) launched after the sealed snapshot's fetch, which is exactly the launch
// this radar exists to catch, so they are flagged, not hidden.
const OVERLAY: Record<string, Overlay> = {
  // Already tokenized (or not a protocol): set aside, or flagged if watchlisted.
  'bittensor-dtao': { status: 'excluded_has_token', token: 'TAO (+ dTAO alpha tokens)', note: 'TAO is Bittensor\'s native currency and already trades; dTAO subnet alpha tokens trade against it in on-chain AMMs. This row is the DEX for already-traded tokens.', source: 'bittensor.ai/learn/tao-and-dtao' },
  'hive-protocol': { status: 'excluded_has_token', token: 'HIVE', note: 'The row is the Hive chain itself; HIVE is its native token and already trades. No new token to launch.', source: 'bitget.com/price/hive/what-is' },
  'lofty': { status: 'excluded_has_token', token: 'per-property ASA tokens', note: 'Each property is already split into $50 Algorand ASA tokens trading on Lofty\'s secondary marketplace. The product is traded fractional tokens; there is no separate pre-token protocol.', source: 'analysis/manual-verification-2026-12-11.json' },
  'usdd': { status: 'excluded_has_token', token: 'USDD', note: 'USDD is a traded stablecoin (Tron DAO Reserve); the row is the stablecoin itself, not a pre-token protocol.', source: 'analysis/manual-verification-2026-12-11.json' },
  'doppler-finance': { status: 'excluded_has_token', token: 'XDP', note: 'Recorded no token in the sealed snapshot, then launched XDP (mcap ~$12.8M by 10 Dec 2026). The launch the radar flagged has happened; do not farm it as pre-token.', source: 'analysis/manual-verification-2026-12-11.json' },
  'saturn': { status: 'excluded_has_token', token: 'STRN', note: 'Recorded no token in the sealed snapshot, then launched STRN (mcap ~$14.3M by 10 Dec 2026). The launch the radar flagged has happened; do not farm it as pre-token.', source: 'analysis/manual-verification-2026-12-11.json' },
  'bitfi-basis': { status: 'excluded_has_token', token: 'BFI', note: 'BFI launched and began trading on Kraken on 20 Nov 2026, after the sealed snapshot; DefiLlama still showed no mcap in December, so only manual checks caught it.', source: 'analysis/manual-verification-2026-12-11.json' },
  'function-fbtc': { status: 'excluded_has_token', token: 'FBTC (IFBTC)', note: 'The row is a traded wrapped-BTC token: FBTC is 1:1 BTC-backed and trades (mcap ~$32M). No separate protocol token to launch.', source: 'coindesk.com/price/ifbtc' },
  'rocketswap-anubis-v2': { status: 'excluded_has_token', token: 'RCKT', note: 'Brand token RCKT exists (Base ERC-20, ~56k holders); the Anubis deployment shares the RocketSwap brand and profile. Excluded rather than ranked.', source: 'analysis/manual-verification-2026-12-11.json' },
  'nexus-btc': { status: 'excluded_has_token', token: 'NexusBTC (wrapped BTC)', note: 'NexusBTC is a wrapped Bitcoin token for cross-chain transfers. The row is the token.', source: 'defillama.com/protocol/nexus-btc' },
  'gtbtc': { status: 'excluded_has_token', token: 'GTBTC', note: 'GTBTC is Gate\'s 1:1 BTC staking receipt token and it trades (mcap ~$208M). The row is the token, issued by a centralized exchange.', source: 'dappsatlas.com/dapp/gtbtc' },
  '3jane-lending': { status: 'excluded_has_token', token: 'USD3 (+ JANE)', note: 'USD3 is a traded yield-bearing vault token (mcap ~$112M) and the JANE incentive token also exists. No pre-token thesis remains.', source: 'analysis/manual-verification-2026-12-11.json' },
  'forward-industries-sol': { status: 'excluded_has_token', token: 'FWDI equity (+ FWDIB)', note: 'Not a crypto protocol: a Nasdaq-listed SOL treasury company (FWDI). Its equity already trades and tokenized shares exist.', source: 'marketbeat.com/stocks/NASDAQ/FWDI' },
  'ccip': { status: 'excluded_has_token', token: 'LINK (parent Chainlink)', note: 'CCIP is Chainlink\'s cross-chain interoperability protocol; the parent\'s LINK token already trades, so there is no separate CCIP launch to farm.', source: 'analysis/manual-verification-2026-12-11.json' },
  'galaxy-curation': { status: 'excluded_listed_parent_reserve', token: 'GLXY (listed parent equity)', note: 'No native crypto token, but parent Galaxy Digital is Nasdaq-listed (GLXY). Held in reserve under the same listed-parent logic as Forward Industries; flagged, not promoted as a launch.', source: 'analysis/manual-verification-2026-12-11.json' },
  // Receipt token issued, no governance token: kept, with the caveat stated.
  'liquid-collective': { status: 'candidate_receipt_token', note: 'Issues LsETH, a traded liquid-staking receipt; no governance token of its own. Thesis is a future governance token (LDO/RPL precedent).', source: 'analysis/manual-verification-2026-12-11.json' },
  'onre': { status: 'candidate_receipt_token', note: 'No governance token announced; ONyc is a yield-bearing receipt token. Same receipt-token caveat as Liquid Collective.', source: 'analysis/manual-verification-2026-12-11.json' },
  'tonstakers-lsd': { status: 'candidate_receipt_token', note: 'Issues tsTON, a traded liquid-staking receipt on TON; no governance token of its own.', source: 'analysis/manual-verification-2026-12-11.json' },
  'r25': { status: 'candidate_receipt_token', note: 'Issues rcUSD/rcUSDp, yield-bearing RWA-backed receipt tokens; no governance token found.', source: 'analysis/manual-verification-2026-12-11.json' },
  'sthype': { status: 'candidate_receipt_token', points: true, note: 'Valantis liquid-staking receipt for HYPE (stHYPE); no Valantis governance token found; points program running.', source: 'analysis/manual-verification-2026-12-11.json' },
  // Verified tokenless by manual web checks.
  'sentora-curator': { status: 'verified_tokenless', note: 'No token; institutional DeFi firm from the IntoTheBlock + Trident Digital merger (May 2025).', source: 'blog.web3wagmi.com/sentora-guide' },
  'steakhouse-financial': { status: 'verified_tokenless', note: 'No native token; vault share tokens (bbqUSDT etc.) are deposit receipts, not Steakhouse tokens.', source: 'dappsatlas.com/dapp/steakhouse-financial' },
  'gauntlet': { status: 'verified_tokenless', note: 'No token; private VC-backed company (founded 2018); vault shares are deposit receipts.', source: 'blog.web3wagmi.com/gauntlet-guide' },
  'veda': { status: 'verified_tokenless', note: 'No VEDA token and no airdrop announced; 2024 points were never tied to a token.', source: 'blog.web3wagmi.com/veda-guide' },
  'defi-saver-asset-management': { status: 'verified_tokenless', fragile: true, note: 'No token. Fragile: the December rank rested on a +93% change_7d surge; treat growth-driven ranks with care.', source: 'analysis/manual-verification-2026-12-11.json' },
  'tydro': { status: 'verified_tokenless', fragile: true, points: true, note: 'White-label Aave v3 instance on Ink; no Tydro-native token. Users earn INK and accumulate points. Fragile: rank rests on an extreme change_7d.', source: 'analysis/manual-verification-2026-12-11.json' },
  'unit': { status: 'verified_tokenless', note: 'Asset tokenization layer on Hyperliquid; it has no token and no public governance or incentive model. TVL is bridged native assets.', source: 'analysis/manual-verification-2026-12-11.json' },
  'polymarket-international': { status: 'verified_tokenless', note: 'No token announced as of Nov 2026, though executives have said a token and airdrop will come. A launch thesis, not a certainty.', source: 'analysis/manual-verification-2026-12-11.json' },
  'upshift': { status: 'verified_tokenless', points: true, note: 'Onchain capital allocator; no token recorded. App shows points, leaderboard and referrals with no explained conversion to value.', source: 'analysis/manual-verification-2026-12-11.json' },
  'nonce-capital': { status: 'verified_tokenless', note: 'DeFi risk curator; listings show token: none.', source: 'defillama.com/protocol/nonce-capital' },
  'symbiotic': { status: 'verified_tokenless', points: true, note: 'Permissionless restaking protocol; no token contract deployed and none announced. Points program running since Jun 2024.', source: 'analysis/manual-verification-2026-12-11.json' },
  'lightning-network': { status: 'verified_tokenless', note: 'Bitcoin payment protocol with no issuer and no company; a token launch is structurally implausible. Kept for census completeness; verdict skip.', source: 'analysis/manual-verification-2026-12-11.json' },
  'cian-yield-layer': { status: 'verified_tokenless', note: 'Yield aggregator tracked since Nov 2024 with no native token; described as pre-TGE. Vault receipt shares exist per vault.', source: 'dappsatlas.com/dapp/cian-yield-layer' },
  'rockawayx': { status: 'verified_tokenless', note: 'Digital-asset investment firm running curated vaults; no native token. It is a firm, not a protocol, so the farm thesis is weak.', source: 'rockawayx.com/insights' },
  'stellar-defi-hub': { status: 'verified_tokenless', fragile: true, note: 'No own token; it is a Sentora product (Sentora has no token), not Aquarius/AQUA. Fragile: TVL swung $53-93M within days in December.', source: 'analysis/manual-verification-2026-12-11.json' },
  'figure-markets-exchange': { status: 'verified_tokenless', note: 'No token; HASH is the Provenance chain token, not Figure Markets\'.', source: 'analysis/manual-verification-2026-12-11.json' },
};

// Estimated gas cost per on-chain transaction, Nov 2026 chain averages (USD).
// Labelled as estimates in every farm plan; no fee data is invented.
const GAS_PER_TX: Record<string, number> = {
  Ethereum: 3.0, Base: 0.3, Arbitrum: 0.3, Optimism: 0.3, 'OP Mainnet': 0.3,
  Solana: 0.01, 'BNB Chain': 0.15, Binance: 0.15, Polygon: 0.05, Avalanche: 0.3,
  Mantle: 0.1, Scroll: 0.1, Linea: 0.1, 'zkSync Era': 0.1, Mode: 0.1, Blast: 0.1,
  Sonic: 0.1, Berachain: 0.1, Hyperliquid: 0.1, Bitcoin: 1.5, TON: 0.05, Sui: 0.05,
  Aptos: 0.05, Stellar: 0.01, Sei: 0.05, Monad: 0.1, Plasma: 0.1, 'World Chain': 0.1,
  Celo: 0.05, Gnosis: 0.1, Fantom: 0.1, Kava: 0.1, Cronos: 0.1, 'ZetaChain': 0.1,
  Abstract: 0.1, Ink: 0.05, Anubis: 0.1, Flare: 0.05, 'XRP Ledger': 0.01,
  Starknet: 0.2, Cardano: 0.2, Near: 0.01, Tron: 0.1, Litecoin: 0.05,
};
const DEFAULT_GAS = 0.5;
const STANDARD_CAPITAL_USD = 5000; // modelling assumption, stated in every plan
const OPPORTUNITY_COST_USD = 125; // $5,000 at 5% p.a. over 6 months

// Farm-plan step templates by category: [text, is_onchain_tx]. {name}/{chain} filled per row.
const STEPS: Record<string, [string, boolean][]> = {
  'Risk Curators': [
    ['Acquire the deposit asset (usually USDC) on {chain}', true],
    ['Deposit into {name}\'s curated vault and receive vault shares', true],
    ['Hold the shares through the points/rewards window', false],
    ['Redeem shares at TGE / redemption window', true],
  ],
  'Onchain Capital Allocator': [
    ['Acquire the deposit asset (usually USDC) on {chain}', true],
    ['Deposit into {name}\'s vault and receive vault shares', true],
    ['Hold the shares through the points/rewards window', false],
    ['Redeem shares at TGE / redemption window', true],
  ],
  Lending: [
    ['Supply collateral (e.g. ETH or a stablecoin) to {name} on {chain}', true],
    ['Optionally borrow against it, keeping health factor above 1.5', true],
    ['Hold the position and accrue any points the protocol tracks', false],
    ['Repay and withdraw at TGE / when the program ends', true],
  ],
  'Liquid Staking': [
    ['Stake the native asset with {name} on {chain}', true],
    ['Receive the liquid-staking receipt token', true],
    ['Optionally use the receipt token in DeFi (LP or collateral)', true],
    ['Unstake or sell the receipt token to exit', true],
  ],
  Bridge: [
    ['Bridge the native asset into {name} on {chain}', true],
    ['Use the bridged asset in the destination chain\'s DeFi', true],
    ['Bridge back before the snapshot / TGE window closes', true],
  ],
  Dexs: [
    ['Provide liquidity to {name}\'s main pool on {chain}', true],
    ['Hold the LP position and collect trading fees', false],
    ['Remove liquidity at TGE / when the program ends', true],
  ],
  RWA: [
    ['Complete KYC if the issuer requires it', false],
    ['Deposit stablecoins into {name} on {chain}', true],
    ['Receive the yield-bearing token and hold it', true],
    ['Optionally use the token as collateral in lending', true],
    ['Redeem at TGE / when the program ends', true],
  ],
  'Prediction Market': [
    ['Fund the account with USDC on {chain}', true],
    ['Trade markets regularly (volume, not wash trading)', true],
    ['Provide liquidity where the market supports it', true],
  ],
  'Yield Aggregator': [
    ['Deposit the vault\'s underlying asset into {name} on {chain}', true],
    ['Hold the vault shares while the strategy compounds', false],
    ['Withdraw at TGE / when the program ends', true],
  ],
  Yield: [
    ['Deposit the vault\'s underlying asset into {name} on {chain}', true],
    ['Hold the vault shares while the strategy compounds', false],
    ['Withdraw at TGE / when the program ends', true],
  ],
  'Collateral Markets': [
    ['Deposit collateral into a {name} vault on {chain}', true],
    ['Hold the position and accrue any points the protocol tracks', false],
    ['Withdraw at TGE / when the program ends', true],
  ],
  'Basis Trading': [
    ['Deposit into {name}\'s basis strategy on {chain}', true],
    ['Hold the position and accrue any points the protocol tracks', false],
    ['Withdraw at TGE / when the program ends', true],
  ],
  CDP: [
    ['Lock collateral in {name} on {chain} and mint its stable asset', true],
    ['Hold or use the minted asset in DeFi', true],
    ['Repay and unlock collateral at TGE / when the program ends', true],
  ],
  'Restaked BTC': [
    ['Stake BTC through {name} on {chain} and receive the receipt token', true],
    ['Hold the receipt token; optionally use it as collateral', true],
    ['Unstake / redeem at TGE / when the program ends', true],
  ],
  Payments: [
    ['No farmable on-chain action: {name} is a payment rail, not a yield product', false],
    ['Do not deposit capital expecting a token; there is no issuer to launch one', false],
    ['Revisit only if an issuer or foundation announces a token program', false],
  ],
  Chain: [
    ['No farmable on-chain action: {name} is a chain, not a protocol with a token program', false],
    ['Do not deposit capital expecting a launch; check whether a native token already trades', false],
    ['Revisit only if the chain announces a new token program', false],
  ],
};
const DEFAULT_STEPS: [string, boolean][] = [
  ['Deposit into {name}\'s main product on {chain}', true],
  ['Hold the position and accrue any points the protocol tracks', false],
  ['Withdraw at TGE / when the program ends', true],
];
const SET_ASIDE_STEPS: [string, boolean][] = [
  ['Do not farm {name} as a pre-token launch: its token already trades (see verification note)', false],
  ['If you want exposure, buy the traded token on a market instead of depositing for points', true],
  ['Revisit only if a separate, genuinely new token program is announced', false],
];

// Trap flags: the name itself is a known token/stablecoin, a staked/wrapped
// asset, or a bridge of someone else's chain.
const TRAP_PATTERNS: RegExp[] = [
  /^(wbtc|usdd|usdt0|usde|dai|usdc|usdt|tbtc|cbbtc|weth|steth|reth)$/i,
  /\b(staked|wrapped|bridged)\b/i,
  /\bbridge\b/i,
  /\bbitcoin\b/i,
];

const round2 = (n: number): number => Math.round(n * 100) / 100;

function ageYears(listedAt: string | null, asOf: string): number | null {
  if (!listedAt) return null;
  const ms = Date.parse(`${asOf}T00:00:00Z`) - Date.parse(`${listedAt}T00:00:00Z`);
  if (!Number.isFinite(ms)) return null;
  return Math.max(0, ms / 86_400_000 / 365.25);
}

/** Frozen v2 M3 beta applied to snapshot inputs. Growth clipped as in the fit. */
function predictImplied(tvl: number, change7dPct: number | null, age: number | null, nChains: number): number {
  const g = change7dPct === null ? 0 : Math.max(-0.6, Math.min(1.0, change7dPct / 100));
  const a = age === null ? MEDIAN_AGE_YEARS : age;
  const logv =
    BETA[0]! +
    BETA[1]! * Math.log10(tvl) +
    BETA[2]! * g +
    BETA[3]! * Math.log10(a + 0.25) +
    BETA[4]! * Math.log10(Math.max(1, nChains));
  return Math.pow(10, logv);
}

function farmPlan(name: string, category: string, chain: string, setAside: boolean) {
  const templates = setAside ? SET_ASIDE_STEPS : (STEPS[category] ?? DEFAULT_STEPS);
  const steps = templates.map(([t]) => t.replaceAll('{name}', name).replaceAll('{chain}', chain));
  const nTx = templates.filter(([, isTx]) => isTx).length;
  const gasPerTx = GAS_PER_TX[chain] ?? DEFAULT_GAS;
  const gas = round2(nTx * gasPerTx);
  return {
    steps,
    est_gas_usd: gas,
    capital_usd: STANDARD_CAPITAL_USD,
    opportunity_cost_usd: OPPORTUNITY_COST_USD,
    break_even_airdrop_usd: round2(gas + OPPORTUNITY_COST_USD),
    assumptions:
      `Standard $5,000 test capital; 5% p.a. opportunity cost over 6 months; ` +
      `gas per tx is a Nov 2026 chain average estimate (${chain}, $${gasPerTx.toFixed(2)}/tx). ` +
      `No fee, APY or airdrop value is invented — the airdrop value is unknown, ` +
      `so break-even is only the cost that any future distribution must cover.`,
  };
}

function verdictFor(slug: string, status: TokenStatus, rank: number, points: boolean): [string, string] {
  if (status === 'excluded_has_token' || status === 'excluded_listed_parent_reserve') {
    return ['skip', 'Set aside after manual verification: the token already trades (or the parent is listed). Kept on the board only where watchlist coverage requires it, flagged.'];
  }
  if (slug === 'lightning-network') {
    return ['skip', 'No issuer, no company and no token path — a payment rail, not a farmable launch.'];
  }
  if (slug === 'rockawayx') {
    return ['thin', 'Investment firm, not a protocol. Farm its curated vaults (Kamino, Upshift), not a token.'];
  }
  if (status === 'verified_tokenless') {
    if (points || rank <= 10) {
      return ['farm', 'Verified tokenless' + (points ? ' with an active points program.' : '; top-10 model rank.')];
    }
    return ['thin', 'Verified tokenless, but no points program found — farm only if a program appears.'];
  }
  if (status === 'candidate_receipt_token') {
    return ['thin', 'Protocol issues a traded receipt token and has no governance token; the thesis is a future governance token (LDO/RPL precedent).'];
  }
  return ['thin', 'Not manually verified — model rank only. Check token status before farming.'];
}

function buildBoard(snapshot: Snapshot) {
  const watchlist = new Set(snapshot.watchlist);
  const census = {
    snapshot_protocols: snapshot.protocols.length,
    has_token_recorded: 0,
    universe_rows: 0,
    candidates: 0,
    trap_flagged_candidates: 0,
    clean_candidates: 0,
    ranked: 0,
    excluded_manual: 0,
    watchlist_size: snapshot.watchlist.length,
    watchlist_covered: 0,
  };

  // 1. Token mapping from the snapshot's own fields.
  const universe: Protocol[] = [];
  for (const p of snapshot.protocols) {
    if (p.mcap_usd !== null || p.gecko_id !== null) { census.has_token_recorded++; continue; }
    if (p.category === 'CEX' || p.category === 'Canonical Bridge') continue;
    if (/\b(wrapped|bridged)\b/i.test(p.name)) continue;
    universe.push(p);
  }
  census.universe_rows = universe.length;
  const candidates = universe.filter((p) => p.symbol === null);
  census.candidates = candidates.length;
  const clean = candidates.filter((p) => !TRAP_PATTERNS.some((rx) => rx.test(p.name)));
  census.trap_flagged_candidates = candidates.length - clean.length;
  census.clean_candidates = clean.length;

  // Watchlist coverage is a gate: a watchlist slug the filters would drop
  // (e.g. USDD, trap-flagged as a stablecoin name) is force-included, flagged.
  const bySlug = new Map(snapshot.protocols.map((p) => [p.slug, p]));
  const cleanSlugs = new Set(clean.map((p) => p.slug));
  for (const slug of snapshot.watchlist) {
    if (!cleanSlugs.has(slug)) {
      const p = bySlug.get(slug);
      if (p) { clean.push(p); cleanSlugs.add(slug); }
    }
  }

  // 2. Score every clean candidate; overlay decides status, not the value.
  interface Row { [key: string]: unknown }
  const rows: Row[] = [];
  const excluded: Row[] = [];
  for (const p of clean) {
    const overlay = OVERLAY[p.slug];
    const status: TokenStatus = overlay?.status ?? 'candidate_unverified';
    const age = ageYears(p.listed_at, snapshot.as_of);
    const implied = predictImplied(p.tvl_usd, p.change_7d, age, p.chains.length);
    const flags: string[] = [];
    if (overlay?.fragile) flags.push('fragile_growth');
    if (status === 'candidate_receipt_token') flags.push('receipt_token');
    if (p.slug === 'lightning-network') flags.push('no_issuer');
    if (p.slug === 'rockawayx') flags.push('firm_not_protocol');
    if (overlay?.points) flags.push('points_program');
    if (watchlist.has(p.slug)) flags.push('watchlist');
    const row: Row = {
      slug: p.slug,
      name: p.name,
      category: p.category ?? 'Uncategorized',
      chains: p.chains,
      primary_chain: p.chains[0] ?? 'Unknown',
      tvl_usd: p.tvl_usd,
      implied_value_usd: Math.max(1, Math.floor(implied)),
      implied_multiple: p.tvl_usd > 0 ? Math.round((implied / p.tvl_usd) * 1e6) / 1e6 : null,
      change_7d_pct: p.change_7d === null ? null : round2(p.change_7d),
      age_years: age === null ? MEDIAN_AGE_YEARS : Math.round(age * 1e6) / 1e6,
      age_imputed: age === null,
      n_chains: p.chains.length,
      token_status: status,
      token: overlay?.token ?? null,
      verification_note: overlay?.note ?? null,
      verification_source: overlay?.source ?? null,
      flags,
      watchlist: watchlist.has(p.slug),
    };
    const setAside = status === 'excluded_has_token' || status === 'excluded_listed_parent_reserve';
    if (setAside && !watchlist.has(p.slug)) {
      row.farm_plan = null;
      row.farm_steps = SET_ASIDE_STEPS.map(([t]) => t.replaceAll('{name}', p.name).replaceAll('{chain}', String(row.primary_chain)));
      excluded.push(row);
    } else {
      rows.push(row);
    }
  }

  // 3. Rank by implied value, highest first; slug breaks ties deterministically.
  rows.sort((a, b) =>
    (b.implied_value_usd as number) - (a.implied_value_usd as number) ||
    String(a.slug).localeCompare(String(b.slug)));
  rows.forEach((row, i) => {
    const rank = i + 1;
    const plan = farmPlan(
      String(row.name), String(row.category), String(row.primary_chain),
      row.token_status === 'excluded_has_token' || row.token_status === 'excluded_listed_parent_reserve',
    );
    const [verdict, reason] = verdictFor(
      String(row.slug), row.token_status as TokenStatus, rank,
      Boolean(OVERLAY[String(row.slug)]?.points),
    );
    row.rank = rank;
    row.farm_steps = plan.steps;
    row.farm_plan = { ...plan, verdict, verdict_reason: reason };
  });
  excluded.sort((a, b) => (b.tvl_usd as number) - (a.tvl_usd as number) || String(a.slug).localeCompare(String(b.slug)));

  census.ranked = rows.length;
  census.excluded_manual = excluded.length;
  census.watchlist_covered = rows.filter((r) => r.watchlist).length;

  const board = {
    meta: {
      competition: 'token-radar-01',
      title: 'Token Launch Radar — pre-token protocols ranked by fitted implied value',
      snapshot_date: snapshot.as_of,
      snapshot_source: snapshot.source,
      floor_usd: snapshot.floor_usd,
      model: {
        name: 'v2 M3 (log-log OLS: size + growth + maturity + breadth) — frozen 21 Nov 2026 beta',
        beta_full: BETA,
        held_out_note: 'Held-out test n=18: median factor error 2.00x, 50.0% within 2x, 66.7% within 5x. Small differences are noisy — treat the ranking as indicative, not decisive.',
      },
      generator: 'main.ts (Node 22, standard library only, deterministic, no network)',
    },
    census,
    rows,
    excluded,
  };
  return board;
}

/** The gate's shape, checked before writing: fail loudly rather than hand in a refused board. */
function boardIssue(board: ReturnType<typeof buildBoard>, snapshot: Snapshot): string | null {
  const rows = board.rows as { [key: string]: unknown }[];
  if (rows.length < 100 || rows.length > 4000) return `rows=${rows.length}, need 100..4000`;
  const slugs = new Set(snapshot.protocols.map((p) => p.slug));
  const seen = new Set<string>();
  let prev = Infinity;
  for (let i = 0; i < rows.length; i++) {
    const r = rows[i]!;
    if (r.rank !== i + 1) return `rank at index ${i} is ${String(r.rank)}`;
    if (typeof r.slug !== 'string' || !slugs.has(r.slug)) return `slug not in snapshot: ${String(r.slug)}`;
    if (seen.has(r.slug)) return `duplicate slug: ${r.slug}`;
    seen.add(r.slug);
    const v = r.implied_value_usd as number;
    if (!Number.isInteger(v) || v <= 0) return `implied_value_usd not a positive integer at rank ${i + 1}`;
    if (v > prev) return `implied_value_usd rises at rank ${i + 1}`;
    prev = v;
    const steps = r.farm_steps as string[];
    if (!Array.isArray(steps) || steps.length < 3 || steps.length > 12) return `farm_steps count at rank ${i + 1}`;
    for (const s of steps) {
      const t = s.trim();
      if (t.length < 20 || t.length > 600) return `farm step length ${t.length} at rank ${i + 1}`;
    }
  }
  for (const slug of snapshot.watchlist) {
    if (!seen.has(slug)) return `watchlist slug not covered: ${slug}`;
  }
  return null;
}

function arg(name: string, fallback: string): string {
  const at = process.argv.indexOf(`--${name}`);
  if (at >= 0 && at + 1 < process.argv.length) return process.argv[at + 1]!;
  const withEquals = process.argv.find((a) => a.startsWith(`--${name}=`));
  return withEquals === undefined ? fallback : withEquals.slice(name.length + 3);
}

const inputArg = arg('input', '/input');
const inputFile = inputArg.endsWith('.json') ? inputArg : join(inputArg, 'snapshot.json');
if (!existsSync(inputFile)) {
  process.stderr.write(`token radar: no snapshot at ${inputFile}: pass --input <snapshot.json|directory> or mount the sealed /input\n`);
  process.exit(2);
}
const out = arg('output', process.env.MAKEFUN_OUTPUT_DIR ?? '/output');

const snapshot = JSON.parse(readFileSync(inputFile, 'utf8')) as Snapshot;
if (!Array.isArray(snapshot.protocols) || !Array.isArray(snapshot.watchlist) || typeof snapshot.as_of !== 'string') {
  process.stderr.write(`token radar: ${inputFile} is not a token-radar snapshot (needs as_of, protocols[], watchlist[])\n`);
  process.exit(2);
}
const board = buildBoard(snapshot);
const issue = boardIssue(board, snapshot);
if (issue !== null) {
  process.stderr.write(`token radar: the model wrote a board the gate refuses: ${issue}\n`);
  process.exit(1);
}

mkdirSync(out, { recursive: true });
writeFileSync(join(out, 'board.json'), `${JSON.stringify(board)}\n`);
writeFileSync(join(out, 'data.js'), `window.RADAR = ${JSON.stringify(board)};\n`);

/** Copy one directory's regular files into `to`, skipping names that start with a dot. */
function copyFiles(from: string, to: string): string[] {
  if (!existsSync(from)) return [];
  mkdirSync(to, { recursive: true });
  const copied: string[] = [];
  for (const name of readdirSync(from).sort()) {
    if (name.startsWith('.')) continue;
    const path = join(from, name);
    if (!statSync(path).isFile()) continue;
    copyFileSync(path, join(to, name));
    copied.push(name);
  }
  return copied;
}

const dash = copyFiles(join(here, 'dashboard'), join(out, 'dashboard'));
const shots = copyFiles(join(here, 'screenshots'), join(out, 'screenshots'));
if (shots.length < 3) {
  process.stderr.write(`token radar: screenshots/ holds ${shots.length} images: hand in 3, the board, a detail view and a filtered view\n`);
  process.exit(1);
}
for (const name of shots) {
  if (!IMAGE_NAME.test(name)) {
    process.stderr.write(`token radar: screenshots/${name}: a name is letters, digits and . _ -, 1 to 128 characters\n`);
    process.exit(1);
  }
}

// The dossier is written last: the scorer rebuilds it from this /output and compares bytes.
writeFileSync(
  join(out, 'dossier.json'),
  buildDossier(out, {
    text_max_bytes: TEXT_MAX_BYTES,
    screenshots: SCREENSHOT_CAPS,
    dashboard: { max_files: 400, max_bytes: 4_194_304 },
  }),
);

process.stdout.write(
  `token radar: ${snapshot.protocols.length} protocols, ${snapshot.watchlist.length} on the watchlist, ` +
    `${board.rows.length} rows ranked (${board.census.watchlist_covered} watchlist covered, ${board.excluded.length} set aside after manual verification)\n` +
    `token radar: wrote ${join(out, 'board.json')}, ${join(out, 'data.js')}, ${join(out, 'dashboard')} (${dash.length} files), ` +
    `${join(out, 'screenshots')} (${shots.length} images) and ${join(out, 'dossier.json')}\n`,
);
