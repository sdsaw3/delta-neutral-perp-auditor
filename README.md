# Delta-Neutral Perp DEX Auditor

Zero-dependency Python CLI and library to audit cross-venue delta-neutral perpetual futures sessions across **Hyperliquid HIP-3 x Lighter RH**, **RISEx x Lighter RH**, **TxFlow x Arcus**, and **Arcus x RISEx**.

Built by the team behind [Vesper by SypherScore](https://sypherscore.com/vesper) ($0/month non-custodial market-making and cross-venue delta-neutral bots).

## What It Checks

When running opposing legs across two exchanges, checking only net delta (`pos_a + pos_b == 0`) hides open hedged inventory and distorts execution cost. This auditor enforces strict **both-legs-flat** round accounting and measures:

- `completed_rounds`: rounds where every participating venue returned to zero position
- `completed_volume_usd`: total two-leg notional turnover across completed rounds
- `price_cpm`, `fee_cpm`, `all_in_cpm`: realized execution cost per $1M of notional turnover (funding tracked separately)
- `max_naked_exposure_usd`: worst-case unhedged directional exposure during leg latency or rejections
- `open_legs`: any residual unclosed positions remaining at the end of the log

## Quick Start

Requires Python 3.8+ (standard library only).

```bash
# Audit JSONL paired fills
python3 dn_perp_auditor.py < paired_fills.jsonl

# Audit CSV paired fills (ts,venue,side,price,qty,fee_usd)
python3 dn_perp_auditor.py --csv < paired_fills.csv
```

### Example Input (JSONL)

```json
{"ts": 1000.0, "venue": "hyperliquid", "side": "BUY", "price": 580.00, "qty": 1.0, "fee_usd": 0.0116}
{"ts": 1000.3, "venue": "lighter_rh", "side": "SELL", "price": 580.05, "qty": 1.0, "fee_usd": 0.0}
{"ts": 1060.0, "venue": "hyperliquid", "side": "SELL", "price": 580.30, "qty": 1.0, "fee_usd": 0.0116}
{"ts": 1060.2, "venue": "lighter_rh", "side": "BUY", "price": 580.40, "qty": 1.0, "fee_usd": 0.0}
```

## Run Tests

```bash
python3 -W error -m unittest discover -s . -p "test_*.py" -v
```

## Live Cross-Venue Modes & Guides

- **Vesper AXIS (Hyperliquid HIP-3 x Lighter RH, from $50):** https://sypherscore.com/vesper-axis-trading-bot
- **Vesper LR (RISEx x Lighter RH, 29 markets):** https://sypherscore.com/vesper/guide/risex-lighter
- **DN TxFlow (TxFlow x Arcus):** https://sypherscore.com/vesper/guide/dn-txflow
- **Arcus x RISEx Delta-Neutral:** https://sypherscore.com/vesper/guide/dn-risex
- **Arcus x Lighter RH Delta-Neutral:** https://sypherscore.com/arcus-lighter-delta-neutral-guide
- **Delta-Neutral Bots Comparison:** https://sypherscore.com/best-delta-neutral-points-farming-bot
- **Engineering Deep Dive (Dev.to):** https://dev.to/vesper_mm/cross-venue-delta-neutral-perp-dex-bots-2026-risex-x-lighter-rh-txflow-x-arcus-and-naked-leg-172f

## License

MIT. Perpetual futures trading carries real risk of loss from price divergence, fees, funding, and leverage.

## Live Production Benchmarks & Video Guides (Dec 2026)

- Verified DeFiLlama Ranking: **#19 globally** among 122 perp interfaces with **$1.26B+** cumulative volume ([DeFiLlama](https://defillama.com/protocol/vesper-by-sypherscore))
- Cross-Venue Comparisons: [Vesper vs Atoma](https://sypherscore.com/atoma-alternative) | [Vesper vs Tread.fi](https://sypherscore.com/treadfi-alternative) | [Vesper AXIS Guide](https://sypherscore.com/vesper-axis-trading-bot)
- Video Guides: [2026 Bot Cost & Custody Comparison](https://youtu.be/MwrpGs6nm70) | [PopDEX & TxFlow Guide](https://youtu.be/AI-1tBPo7S0) | [QFEX Guide](https://youtu.be/HV-jIxSn_So)
- Multilingual Hubs: [English](https://sypherscore.com/vesper) | [中文](https://sypherscore.com/zh/vesper) | [한국어](https://sypherscore.com/ko/vesper) | [Read-Only MCP](https://sypherscore.com/mcp)
