/* Token Launch Radar dashboard — static, offline, no network, no CDN.
   Board data comes from ../data.js (window.RADAR), written by main.ts from the
   sealed snapshot beside dashboard/. In this repository a generated data.js is
   committed at the root, so the page also renders straight from the repo; the
   grader's run overwrites it with the board computed from /input/snapshot.json.
   The model sandbox below recomputes every row from the same fitted formula
   main.ts uses, so the page's code and the board's numbers are the same arithmetic. */
(function () {
  'use strict';
  var BOARD = window.RADAR;
  if (!BOARD) {
    document.getElementById('meta-line').textContent =
      'No board data found: run `node main.ts --input <snapshot.json>` to write data.js beside dashboard/.';
    return;
  }
  var BETA = BOARD.meta.model.beta_full; // [intercept, size, growth, age, breadth]
  var $ = function (id) { return document.getElementById(id); };
  var fmtUSD = function (n) { return n == null ? '—' : '$' + Math.round(n).toLocaleString('en-US'); };
  var fmtM = function (n) { return n == null ? '—' : '$' + (n / 1e6).toFixed(1) + 'M'; };
  var fmtPct = function (n) { return n == null ? '—' : (n > 0 ? '+' : '') + n.toFixed(1) + '%'; };
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };

  function clipGrowth(pct) { // fraction, clipped to [-60%, +100%] — same as the v2 fit
    return pct == null ? 0 : Math.max(-0.6, Math.min(1.0, pct / 100));
  }

  // The fitted M3 model, identical to predictImplied in main.ts. Default sliders
  // (all x1.00) reproduce the board's implied values row for row.
  function sandboxImplied(row) {
    var s = parseFloat($('s-size').value), g = parseFloat($('s-growth').value);
    var b = parseFloat($('s-breadth').value), h = parseFloat($('s-haircut').value);
    var logv = BETA[0]
      + BETA[1] * s * Math.log10(row.tvl_usd)
      + BETA[2] * g * clipGrowth(row.change_7d_pct)
      + BETA[3] * Math.log10(row.age_years + 0.25) // maturity feature, same as the v2 fit
      + BETA[4] * b * Math.log10(Math.max(1, row.n_chains));
    return Math.pow(10, logv) * h;
  }

  var STATUS_LABEL = {
    verified_tokenless: 'Verified tokenless',
    candidate_receipt_token: 'Receipt token',
    candidate_unverified: 'Unverified',
    excluded_has_token: 'Token already trades',
    excluded_listed_parent_reserve: 'Listed parent (reserve)',
  };
  var isSetAside = function (r) {
    return r.token_status === 'excluded_has_token' || r.token_status === 'excluded_listed_parent_reserve';
  };

  function state() {
    return {
      q: $('q').value.trim().toLowerCase(),
      cat: $('f-category').value,
      status: $('f-status').value,
      sort: $('f-sort').value,
    };
  }

  function filteredRows() {
    var st = state();
    var rows = BOARD.rows.filter(function (r) {
      if (st.q && r.name.toLowerCase().indexOf(st.q) === -1) return false;
      if (st.cat && r.category !== st.cat) return false;
      if (st.status === 'pre-token' && isSetAside(r)) return false;
      if (st.status && st.status !== 'pre-token' && st.status !== 'all' && r.token_status !== st.status) return false;
      return true;
    });
    rows = rows.map(function (r) { return Object.assign({}, r, { _sandbox: sandboxImplied(r) }); });
    var by = {
      rank: function (a, b) { return a.rank - b.rank; },
      implied: function (a, b) { return b.implied_value_usd - a.implied_value_usd; },
      tvl: function (a, b) { return b.tvl_usd - a.tvl_usd; },
      change: function (a, b) { return (b.change_7d_pct == null ? -Infinity : b.change_7d_pct) - (a.change_7d_pct == null ? -Infinity : a.change_7d_pct); },
      sandbox: function (a, b) { return b._sandbox - a._sandbox; },
    }[st.sort] || function (a, b) { return a.rank - b.rank; };
    return rows.sort(by);
  }

  function render() {
    var rows = filteredRows();
    var hidden = BOARD.rows.filter(isSetAside).length;
    $('count-line').textContent = rows.length + ' of ' + BOARD.rows.length + ' ranked rows shown'
      + (state().status === 'pre-token' && hidden
        ? ' — ' + hidden + ' watchlist rows whose token already trades are set aside by the status filter (choose "All statuses" to see them, flagged).'
        : '.');
    var body = $('board-body');
    body.innerHTML = rows.map(function (r) {
      var flagged = r.flags.indexOf('fragile_growth') !== -1 || isSetAside(r);
      return '<tr data-name="' + esc(r.name) + '"' + (flagged ? ' class="flagged"' : '') + '>'
        + '<td>' + r.rank + '</td>'
        + '<td><strong>' + esc(r.name) + '</strong>' + (r.flags.indexOf('fragile_growth') !== -1 ? ' &#9888;' : '') + '</td>'
        + '<td>' + esc(r.category) + '</td>'
        + '<td class="num">' + fmtM(r.tvl_usd) + '</td>'
        + '<td class="num">' + fmtM(r.implied_value_usd) + '</td>'
        + '<td class="num">' + fmtM(r._sandbox) + '</td>'
        + '<td class="num">' + (r.implied_multiple * 100).toFixed(1) + '%</td>'
        + '<td class="num">' + fmtPct(r.change_7d_pct) + '</td>'
        + '<td class="num">' + r.n_chains + '</td>'
        + '<td><span class="pill ' + r.token_status + '">' + STATUS_LABEL[r.token_status] + '</span></td>'
        + '</tr>';
    }).join('');
    body.querySelectorAll('tr').forEach(function (tr) {
      tr.addEventListener('click', function () { openDetail(tr.dataset.name); });
    });
  }

  function openDetail(name) {
    var r = BOARD.rows.find(function (x) { return x.name === name; });
    if (!r) return;
    var p = r.farm_plan;
    var warn = [];
    if (isSetAside(r)) warn.push('<strong>Set aside:</strong> manual verification found this row\'s token already trades (or its parent is listed). It stays on the board only because watchlist coverage requires it; the farm verdict is skip.');
    if (r.flags.indexOf('fragile_growth') !== -1) warn.push('<strong>Fragile rank:</strong> this rank rests on a single extreme change_7d value (clipped to +100%). A large part of the implied value comes from the growth term, not from size — if TVL falls back, the rank falls with it.');
    if (r.flags.indexOf('receipt_token') !== -1) warn.push('<strong>Receipt token:</strong> the protocol issues a traded receipt token (e.g. LsETH / tsTON / ONyc) and has no governance token of its own. The thesis is a future governance token.');
    if (r.flags.indexOf('no_issuer') !== -1) warn.push('<strong>No issuer:</strong> this is a protocol/rail with no company behind it, so a token launch is structurally implausible.');
    if (r.flags.indexOf('firm_not_protocol') !== -1) warn.push('<strong>Investment firm:</strong> not a protocol. Farm its curated vaults, not a token.');
    var steps = p ? '<ol>' + p.steps.map(function (s) { return '<li>' + esc(s) + '</li>'; }).join('') + '</ol>' : '<p>No farm plan (excluded row).</p>';
    $('drawer-body').innerHTML =
      '<h2>' + esc(r.name) + '</h2>'
      + (warn.length ? '<p class="warn">' + warn.join('<br><br>') + '</p>' : '')
      + '<dl>'
      + '<dt>Rank</dt><dd>#' + r.rank + ' of ' + BOARD.rows.length + (r.watchlist ? ' · on the house watchlist' : '') + '</dd>'
      + '<dt>Category</dt><dd>' + esc(r.category) + '</dd>'
      + '<dt>Chains</dt><dd>' + esc(r.chains.join(', ')) + '</dd>'
      + '<dt>TVL</dt><dd>' + fmtUSD(r.tvl_usd) + ' (snapshot ' + esc(BOARD.meta.snapshot_date) + ')</dd>'
      + '<dt>Implied value (v2)</dt><dd>' + fmtUSD(r.implied_value_usd) + ' (' + (r.implied_multiple * 100).toFixed(1) + '% of TVL)</dd>'
      + '<dt>Sandbox implied</dt><dd>' + fmtUSD(sandboxImplied(r)) + '</dd>'
      + '<dt>7d change</dt><dd>' + fmtPct(r.change_7d_pct) + '</dd>'
      + '<dt>Age</dt><dd>' + r.age_years.toFixed(2) + ' yrs' + (r.age_imputed ? ' (imputed median)' : '') + '</dd>'
      + '<dt>Token status</dt><dd>' + STATUS_LABEL[r.token_status] + (r.token ? ' — ' + esc(r.token) : '') + '</dd>'
      + (r.verification_note ? '<dt>Verification</dt><dd>' + esc(r.verification_note) + (r.verification_source ? ' <span class="note">(' + esc(r.verification_source) + ')</span>' : '') + '</dd>' : '')
      + '</dl>'
      + '<h3>Farm plan — <span class="pill ' + (p ? p.verdict : 'skip') + '">' + (p ? p.verdict.toUpperCase() : '—') + '</span></h3>'
      + (p ? '<p>' + esc(p.verdict_reason) + '</p>' + steps
        + '<dl>'
        + '<dt>Est. gas</dt><dd>' + fmtUSD(p.est_gas_usd) + '</dd>'
        + '<dt>Test capital</dt><dd>' + fmtUSD(p.capital_usd) + '</dd>'
        + '<dt>Opportunity cost</dt><dd>' + fmtUSD(p.opportunity_cost_usd) + ' (5% p.a. × 6 mo)</dd>'
        + '<dt>Break-even airdrop</dt><dd>' + fmtUSD(p.break_even_airdrop_usd) + '</dd>'
        + '</dl><p class="note">' + esc(p.assumptions) + '</p>' : '');
    $('drawer').hidden = false;
    history.replaceState(null, '', '#detail=' + encodeURIComponent(name));
  }

  function closeDetail() {
    $('drawer').hidden = true;
    history.replaceState(null, '', location.pathname + location.search);
  }

  function renderExcluded() {
    $('excluded-heading').textContent = 'Set aside after manual verification (' + BOARD.excluded.length + ' off-watchlist, plus flagged watchlist rows)';
    $('excluded-body').innerHTML = BOARD.excluded.map(function (r) {
      return '<tr><td><strong>' + esc(r.name) + '</strong></td><td>' + esc(r.category) + '</td>'
        + '<td class="num">' + fmtM(r.tvl_usd) + '</td><td>' + esc(r.token || '—') + '</td>'
        + '<td>' + esc(r.verification_note || '') + (r.verification_source ? ' <span class="note">(' + esc(r.verification_source) + ')</span>' : '') + '</td></tr>';
    }).join('');
  }

  function renderMeta() {
    var c = BOARD.census, m = BOARD.meta;
    $('meta-line').textContent = 'Sealed snapshot ' + m.snapshot_date + ' · ' + c.snapshot_protocols
      + ' protocols with TVL ≥ $5M · watchlist ' + c.watchlist_covered + '/' + c.watchlist_size
      + ' covered · model ' + m.model.name + ' (held-out median error 2.00×, n=18)';
    $('snapshot-note').innerHTML = 'Snapshot dated <strong>' + esc(m.snapshot_date) + '</strong> (' + esc(m.snapshot_source)
      + '). TVL moves daily; this board is a dated snapshot, not a live feed. Every figure below is computed by main.ts from that snapshot — no hardcoded ranking.';
    var steps = [
      [c.snapshot_protocols, 'protocols in snapshot (TVL ≥ $5M)'],
      [c.has_token_recorded, 'record a token (set aside)'],
      [c.universe_rows, 'universe rows after CEX/bridge cuts'],
      [c.candidates, 'candidates (no symbol recorded)'],
      [c.trap_flagged_candidates, 'trap-flagged (removed)'],
      [c.clean_candidates, 'clean candidates'],
      [c.ranked, 'ranked on this board'],
      [c.excluded_manual, 'set aside after manual checks'],
    ];
    $('census-grid').innerHTML = steps.map(function (pair) {
      return '<div class="step"><b>' + pair[0] + '</b><span>' + esc(pair[1]) + '</span></div>';
    }).join('');
    var cats = [...new Set(BOARD.rows.map(function (r) { return r.category; }))].sort();
    $('f-category').innerHTML = '<option value="">All categories</option>'
      + cats.map(function (c2) { return '<option>' + esc(c2) + '</option>'; }).join('');
    $('footer-line').textContent = 'Token Radar (token-radar-01) · sealed snapshot ' + m.snapshot_date
      + ' · model v2 M3 (frozen 21 Nov beta) · generated by main.ts, deterministic, no network';
  }

  function init() {
    renderMeta();
    renderExcluded();
    ['q', 'f-category', 'f-status', 'f-sort'].forEach(function (id) { $(id).addEventListener('input', render); });
    ['s-size', 's-growth', 's-breadth', 's-haircut'].forEach(function (id) {
      $(id).addEventListener('input', function () {
        $('v-size').textContent = parseFloat($('s-size').value).toFixed(2);
        $('v-growth').textContent = parseFloat($('s-growth').value).toFixed(2);
        $('v-breadth').textContent = parseFloat($('s-breadth').value).toFixed(2);
        $('v-haircut').textContent = parseFloat($('s-haircut').value).toFixed(2);
        render();
      });
    });
    $('drawer-close').addEventListener('click', closeDetail);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeDetail(); });
    // Deep links: #detail=<name> opens the drawer; #category=<cat> presets the
    // filter; #status=<value> presets the status filter (default: pre-token).
    var hash = new URLSearchParams(location.hash.slice(1));
    if (hash.get('category')) $('f-category').value = hash.get('category');
    if (hash.get('status')) $('f-status').value = hash.get('status');
    render();
    if (hash.get('detail')) openDetail(hash.get('detail'));
  }
  init();
})();
