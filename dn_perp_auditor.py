#!/usr/bin/env python3
"""Zero-dependency cross-venue delta-neutral perpetual DEX session auditor.

Reads paired fills from two venues (e.g., Hyperliquid HIP-3 + Lighter RH,
RISEx + Lighter RH, TxFlow + Arcus, Arcus + RISEx) in JSONL or CSV format
and computes:
  - completed flat-to-flat rounds (requires BOTH legs back to zero)
  - completed notional volume across both legs
  - net realized PnL, fees, price_cpm, fee_cpm, and all_in_cpm
  - peak naked-leg unhedged exposure in USD and open residual size per leg
"""
import argparse
import csv
import json
import sys
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional


@dataclass
class LegFill:
    ts: float
    venue: str
    side: str
    price: float
    qty: float
    fee_usd: float = 0.0


def _side_sign(raw: str) -> float:
    s = str(raw or "").strip().upper()
    if s == "BUY":
        return 1.0
    if s == "SELL":
        return -1.0
    raise ValueError(f"Unsupported side {raw!r}; expected 'BUY' or 'SELL'")


def audit_paired_fills(
    fills: Iterable[LegFill],
    eps: float = 1e-8,
) -> Dict[str, object]:
    ordered: List[LegFill] = sorted(fills, key=lambda f: f.ts)
    pos: Dict[str, float] = {}
    round_cash = 0.0
    round_fees = 0.0
    round_vol = 0.0

    done_rounds = 0
    done_cash = 0.0
    done_fees = 0.0
    done_vol = 0.0
    max_naked_usd = 0.0

    for f in ordered:
        venue = str(f.venue or "").strip()
        if not venue:
            raise ValueError("Each fill must have a non-empty venue")
        sign = _side_sign(f.side)
        if f.price <= 0 or f.qty <= 0:
            raise ValueError("price and qty must be positive")
        notional = f.price * f.qty
        pos[venue] = round(pos.get(venue, 0.0) + sign * f.qty, 10)
        round_cash += -sign * notional
        round_fees += f.fee_usd
        round_vol += notional

        net_qty = sum(pos.values())
        naked_usd = abs(net_qty) * f.price
        if naked_usd > max_naked_usd:
            max_naked_usd = naked_usd

        if round_vol > 0 and all(abs(q) <= eps for q in pos.values()):
            done_rounds += 1
            done_cash += round_cash
            done_fees += round_fees
            done_vol += round_vol
            for k in list(pos.keys()):
                pos[k] = 0.0
            round_cash = 0.0
            round_fees = 0.0
            round_vol = 0.0

    price_cpm: Optional[float] = None
    fee_cpm: Optional[float] = None
    all_in_cpm: Optional[float] = None
    if done_rounds > 0 and done_vol > 0:
        price_cpm = round(-done_cash / done_vol * 1_000_000.0, 2) + 0.0
        fee_cpm = round(done_fees / done_vol * 1_000_000.0, 2) + 0.0
        all_in_cpm = round(price_cpm + fee_cpm, 2) + 0.0

    open_legs = {k: round(v, 8) for k, v in sorted(pos.items()) if abs(v) > eps}
    return {
        "completed_rounds": done_rounds,
        "completed_volume_usd": round(done_vol, 2),
        "realized_price_pnl_usd": round(done_cash, 4),
        "realized_fees_usd": round(done_fees, 4),
        "net_pnl_usd": round(done_cash - done_fees, 4),
        "price_cpm": price_cpm,
        "fee_cpm": fee_cpm,
        "all_in_cpm": all_in_cpm,
        "max_naked_exposure_usd": round(max_naked_usd, 2),
        "open_legs": open_legs,
    }


def _load_fills(stream, is_csv: bool) -> List[LegFill]:
    rows = []
    if is_csv:
        for r in csv.DictReader(stream):
            rows.append(
                LegFill(
                    ts=float(r["ts"]),
                    venue=r["venue"],
                    side=r["side"],
                    price=float(r["price"]),
                    qty=float(r["qty"]),
                    fee_usd=float(r.get("fee_usd") or 0.0),
                )
            )
    else:
        for line in stream:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            rows.append(
                LegFill(
                    ts=float(r["ts"]),
                    venue=r["venue"],
                    side=r["side"],
                    price=float(r["price"]),
                    qty=float(r["qty"]),
                    fee_usd=float(r.get("fee_usd") or 0.0),
                )
            )
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Audit cross-venue delta-neutral perpetual DEX fills")
    ap.add_argument("--csv", action="store_true", help="Read CSV input (columns: ts,venue,side,price,qty,fee_usd)")
    args = ap.parse_args(argv)
    fills = _load_fills(sys.stdin, is_csv=args.csv)
    print(json.dumps(audit_paired_fills(fills), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
