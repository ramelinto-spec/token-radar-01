#!/usr/bin/env python3
"""Fetch a DefiLlama protocols snapshot for the Token Radar bounty.

Stdlib only, no credentials. Writes:
  data/protocols-YYYY-MM-DD.json  - raw /protocols response
  data/summary-YYYY-MM-DD.json    - counts that describe the universe

Honest caveat (verified 2026-11-21): a naive "no token" test on this
response does NOT work. `mcap is None and no gecko_id` flags 577 of the
720 protocols with TVL >= $5M as tokenless, but its top rows include
Binance CEX, Bybit, Bitfinex, Aave V3 and LayerZero V2 -- all of which
either are centralised exchanges or already have a token. Token
detection plus the exclusion rules (wrapped / staked / bridged products
of tokens that already trade, CEXs) are the first real modelling work;
without them the board ranks Binance CEX #1, which is meaningless.
The radar-2 skill's field-mapping notes cover the correct mapping.
"""
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

API = "https://api.llama.fi/protocols"
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def main() -> int:
    DATA.mkdir(exist_ok=True)
    today = date.today().isoformat()
    req = urllib.request.Request(API, headers={"User-Agent": "makefun-token-radar/0.1"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
    protocols = json.loads(raw)

    raw_path = DATA / f"protocols-{today}.json"
    raw_path.write_bytes(raw)

    ge5 = [p for p in protocols if (p.get("tvl") or 0) >= 5_000_000]
    summary = {
        "date": today,
        "source": API,
        "total_protocols": len(protocols),
        "tvl_ge_5m": len(ge5),
        "tvl_ge_5m_mcap_none": sum(1 for p in ge5 if p.get("mcap") is None),
        "categories_ge_5m": len({p.get("category") for p in ge5}),
        "with_change_7d_ge_5m": sum(1 for p in ge5 if p.get("change_7d") is not None),
        "note": "no-token proxy (mcap None + no gecko_id) is unreliable; see docstring.",
    }
    (DATA / f"summary-{today}.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print(f"raw snapshot: {raw_path} ({len(raw)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
