#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Zero-DB CLI screener for the StockCheck 20Y US & HK sample CSV.

Examples:
  python examples/screen_historical_lows.py --market ALL --mode low --top 10
  python examples/screen_historical_lows.py --market US --metric pb --mode low --threshold 25
  python examples/screen_historical_lows.py --market HK --metric pe --mode high --threshold 80
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

DEFAULT_CSV = Path("sample_data/valuation_percentile_sample_20y.csv")


def screen_latest(
    csv_path: str | Path = DEFAULT_CSV,
    market: str = "ALL",
    metric: str = "pe",
    mode: str = "low",
    threshold: float | None = None,
    top: int = 15,
) -> pd.DataFrame:
    """Return latest-snapshot tickers ranked by causal 20Y valuation percentile."""
    metric = metric.lower()
    market = market.upper()
    mode = mode.lower()
    if metric not in {"pe", "pb", "ps"}:
        raise ValueError(f"Unsupported metric: {metric}. Choose from pe, pb, ps.")
    if market not in {"ALL", "US", "HK"}:
        raise ValueError(f"Unsupported market: {market}. Choose from ALL, US, HK.")
    if mode not in {"low", "high"}:
        raise ValueError(f"Unsupported mode: {mode}. Choose from low, high.")

    if threshold is None:
        threshold = 20.0 if mode == "low" else 80.0

    pct_col = f"{metric}_pct_20y"
    df = pd.read_csv(csv_path, parse_dates=["calc_date"])
    if market != "ALL":
        df = df[df["market"].str.upper() == market]

    latest = (
        df.sort_values(["code", "calc_date"])
        .groupby("code", as_index=False)
        .tail(1)
        .dropna(subset=[metric, pct_col])
        .copy()
    )

    if mode == "low":
        filtered = latest[latest[pct_col] <= threshold].sort_values(pct_col, ascending=True)
    else:
        filtered = latest[latest[pct_col] >= threshold].sort_values(pct_col, ascending=False)

    cols = ["market", "code", "name", "calc_date", metric, pct_col, "pb", "pb_pct_20y"]
    cols = [c for c in cols if c in filtered.columns]
    # Avoid duplicate columns when metric == "pb"
    dedup_cols = list(dict.fromkeys(cols))
    return filtered[dedup_cols].head(top).reset_index(drop=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Screen latest US/HK stocks by causal 20Y valuation percentile.")
    ap.add_argument("--csv", default=str(DEFAULT_CSV), help="Path to valuation_percentile_sample_20y.csv")
    ap.add_argument("--market", choices=["ALL", "US", "HK"], default="ALL")
    ap.add_argument("--metric", choices=["pe", "pb", "ps"], default="pe")
    ap.add_argument("--mode", choices=["low", "high"], default="low")
    ap.add_argument("--threshold", type=float, default=None, help="Percentile cutoff (default: 20 low / 80 high)")
    ap.add_argument("--top", type=int, default=15)
    args = ap.parse_args()

    cutoff = args.threshold if args.threshold is not None else (20.0 if args.mode == "low" else 80.0)
    res = screen_latest(
        csv_path=args.csv,
        market=args.market,
        metric=args.metric,
        mode=args.mode,
        threshold=cutoff,
        top=args.top,
    )

    op = "<=" if args.mode == "low" else ">="
    print(f"StockCheck 20Y Sample Screener | market={args.market} | {args.metric.upper()}_pct_20y {op} {cutoff:.1f}%")
    if res.empty:
        print("No tickers matched the criteria.")
    else:
        disp = res.copy()
        disp["calc_date"] = disp["calc_date"].dt.strftime("%Y-%m-%d")
        for c in disp.columns:
            if c.endswith("_pct_20y"):
                disp[c] = disp[c].map(lambda v: f"{v:.1f}%" if pd.notna(v) else "NaN")
            elif c in {"pe", "pb", "ps"}:
                disp[c] = disp[c].map(lambda v: f"{v:.2f}" if pd.notna(v) else "NaN")
        print(disp.to_string(index=False))
    print(f"\nMatched shown: {len(res)} | Source: StockCheck (https://www.getstockcheck.com/en/)")
    print("Disclaimer: Historical data for research & educational purposes only; not investment advice.")


if __name__ == "__main__":
    main()
