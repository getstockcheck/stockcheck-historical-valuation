#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Causal quintile mean-reversion diagnostic across the StockCheck 20Y US & HK sample CSV.

Measures forward 52-week valuation-multiple change (%) and percentile drift by causal
20Y percentile quintile. Note: this evaluates MULTIPLE mean-reversion, NOT stock price
returns. Provided strictly for research and educational use — not investment advice.

Example:
  python examples/percentile_mean_reversion_study.py --metric pe --horizon-weeks 52
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

DEFAULT_CSV = Path("sample_data/valuation_percentile_sample_20y.csv")
QUINTILE_LABELS = ["0–20%", "20–40%", "40–60%", "60–80%", "80–100%"]


def run_quintile_study(
    csv_path: str | Path = DEFAULT_CSV,
    metric: str = "pe",
    horizon_weeks: int = 52,
) -> pd.DataFrame:
    """Group weekly causal percentile observations into quintiles and compute forward multiple drift."""
    metric = metric.lower()
    if metric not in {"pe", "pb", "ps"}:
        raise ValueError(f"Unsupported metric: {metric}. Choose from pe, pb, ps.")
    pct_col = f"{metric}_pct_20y"

    df = pd.read_csv(csv_path, parse_dates=["calc_date"]).sort_values(["code", "calc_date"]).copy()
    g = df.groupby("code", sort=False)
    df["fwd_date"] = g["calc_date"].shift(-horizon_weeks)
    df["fwd_val"] = g[metric].shift(-horizon_weeks)
    df["fwd_pct"] = g[pct_col].shift(-horizon_weeks)
    df["gap_days"] = (df["fwd_date"] - df["calc_date"]).dt.days

    # Keep clean ~1-year forward windows (scale tolerance proportionally for other horizons)
    expected_days = horizon_weeks * 7
    lo_days = expected_days - max(30, int(expected_days * 0.10))
    hi_days = expected_days + max(36, int(expected_days * 0.12))

    valid = df[
        df[pct_col].notna()
        & df["fwd_pct"].notna()
        & df[metric].notna()
        & df["fwd_val"].notna()
        & (df[metric] > 0)
        & (df["fwd_val"] > 0)
        & df["gap_days"].between(lo_days, hi_days)
    ].copy()

    valid["fwd_mult_chg_pct"] = (valid["fwd_val"] / valid[metric] - 1.0) * 100.0
    valid["fwd_pct_drift_pt"] = valid["fwd_pct"] - valid[pct_col]
    valid["quintile"] = pd.cut(
        valid[pct_col],
        bins=[-0.001, 20.0, 40.0, 60.0, 80.0, 100.001],
        labels=QUINTILE_LABELS,
    )

    summary = (
        valid.groupby("quintile", observed=False)
        .agg(
            observations=("code", "count"),
            tickers=("code", "nunique"),
            median_fwd_mult_chg_pct=("fwd_mult_chg_pct", "median"),
            median_fwd_pct_drift_pt=("fwd_pct_drift_pt", "median"),
            pct_expanded=("fwd_mult_chg_pct", lambda s: (s > 0).mean() * 100.0),
        )
        .reset_index()
    )
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="Causal 20Y percentile quintile mean-reversion study.")
    ap.add_argument("--csv", default=str(DEFAULT_CSV))
    ap.add_argument("--metric", choices=["pe", "pb", "ps"], default="pe")
    ap.add_argument("--horizon-weeks", type=int, default=52)
    args = ap.parse_args()

    res = run_quintile_study(csv_path=args.csv, metric=args.metric, horizon_weeks=args.horizon_weeks)
    print(f"Causal {args.metric.upper()} 20Y Percentile Quintile Study (Forward {args.horizon_weeks}W Multiple Drift)")
    disp = res.copy()
    disp["median_fwd_mult_chg_pct"] = disp["median_fwd_mult_chg_pct"].map(lambda v: f"{(0.0 if abs(v) < 0.05 else v):+.1f}%")
    disp["median_fwd_pct_drift_pt"] = disp["median_fwd_pct_drift_pt"].map(lambda v: f"{(0.0 if abs(v) < 0.05 else v):+.1f} pt")
    disp["pct_expanded"] = disp["pct_expanded"].map(lambda v: f"{v:.1f}%")
    print(disp.to_string(index=False))
    print("\nNote: Measures forward valuation-multiple mean-reversion, NOT total stock price return.")
    print("Source: StockCheck (https://www.getstockcheck.com/en/) · Research & educational only; not investment advice.")


if __name__ == "__main__":
    main()
