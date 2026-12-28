#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Publication-grade dual-panel valuation band chart generator for the StockCheck sample CSV.

Example:
  python examples/plot_valuation_band.py --codes 0700.HK AAPL.O --metric pe \
      --out assets/valuation_bands_preview.png
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DEFAULT_CSV = Path("sample_data/valuation_percentile_sample_20y.csv")
DEFAULT_OUT = Path("assets/valuation_bands_preview.png")


def plot_valuation_bands(
    csv_path: str | Path = DEFAULT_CSV,
    codes: list[str] | None = None,
    metric: str = "pe",
    out_path: str | Path = DEFAULT_OUT,
) -> Path:
    """Render side-by-side multiple + causal 20Y percentile charts and save as PNG."""
    metric = metric.lower()
    if metric not in {"pe", "pb", "ps"}:
        raise ValueError(f"Unsupported metric: {metric}. Choose from pe, pb, ps.")
    if not codes:
        codes = ["0700.HK", "AAPL.O"]

    pct_col = f"{metric}_pct_20y"
    df = pd.read_csv(csv_path, parse_dates=["calc_date"])
    n = len(codes)

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "axes.facecolor": "#FFFFFF",
        "figure.facecolor": "#F8FAFC",
    })

    fig, axes = plt.subplots(
        nrows=2,
        ncols=n,
        figsize=(6.8 * n, 6.2),
        squeeze=False,
        sharex="col",
        gridspec_kw={"height_ratios": [1.35, 1.0], "hspace": 0.14, "wspace": 0.18},
    )

    color_line = "#1D4ED8"
    color_median = "#64748B"
    color_low = "#16A34A"
    color_high = "#DC2626"
    color_pct = "#0F172A"

    for col_idx, raw_code in enumerate(codes):
        code = raw_code.upper()
        sub = df[df["code"].str.upper() == code].sort_values("calc_date").copy()
        if sub.empty:
            raise ValueError(f"Ticker {code} not found in {csv_path}")

        # Keep positive multiples for clean linear chart scaling; clip extreme >99.5% spikes only for y-lim
        valid_val = sub[sub[metric].notna() & (sub[metric] > 0)].copy()
        valid_pct = sub[sub[pct_col].notna()].copy()
        name = str(sub["name"].iloc[-1])
        market = str(sub["market"].iloc[-1])

        ax_top = axes[0, col_idx]
        ax_bot = axes[1, col_idx]

        # --- Top panel: Trailing valuation multiple ---
        median_val = float(valid_val[metric].median())
        q20_val = float(valid_val[metric].quantile(0.20))
        q80_val = float(valid_val[metric].quantile(0.80))

        ax_top.fill_between(
            valid_val["calc_date"], q20_val, q80_val,
            color="#DBEAFE", alpha=0.45, label="20th–80th pct band"
        )
        ax_top.plot(valid_val["calc_date"], valid_val[metric], color=color_line, linewidth=1.65, label=f"Trailing {metric.upper()}")
        ax_top.axhline(median_val, color=color_median, linestyle="--", linewidth=1.1, label=f"Median ({median_val:.1f}x)")

        latest_row = valid_pct.iloc[-1] if not valid_pct.empty else valid_val.iloc[-1]
        latest_date = latest_row["calc_date"]
        latest_val = float(latest_row[metric])
        latest_pct = float(latest_row[pct_col]) if pd.notna(latest_row.get(pct_col)) else np.nan

        badge_color = color_low if (pd.notna(latest_pct) and latest_pct <= 20) else (color_high if (pd.notna(latest_pct) and latest_pct >= 80) else "#D97706")
        ax_top.scatter([latest_date], [latest_val], color=badge_color, s=46, zorder=5, edgecolor="#FFFFFF", linewidth=1.1)

        y_upper = float(np.nanpercentile(valid_val[metric], 99)) * 1.18
        ax_top.set_ylim(0, max(y_upper, latest_val * 1.18))
        ax_top.set_title(
            f"{code} · {name} ({market})",
            fontsize=12.5, fontweight="bold", color="#0F172A", pad=12, loc="left",
        )
        status_tag = f"Latest: {latest_val:.1f}x ({latest_pct:.1f}% pct)" if pd.notna(latest_pct) else f"Latest: {latest_val:.1f}x"
        ax_top.text(
            0.99, 0.94, status_tag,
            transform=ax_top.transAxes, ha="right", va="top",
            fontsize=8.8, fontweight="bold", color=badge_color,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFFFF", edgecolor=badge_color, alpha=0.92, linewidth=0.9),
        )
        ax_top.set_ylabel(f"Trailing {metric.upper()} (x)", fontsize=9.5, color="#334155")
        ax_top.grid(axis="y", color="#E2E8F0", linewidth=0.7, linestyle="-")
        ax_top.spines["top"].set_visible(False)
        ax_top.spines["right"].set_visible(False)
        ax_top.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=8.0)

        # --- Bottom panel: Causal 20Y percentile ---
        ax_bot.axhspan(0, 20, color="#DCFCE7", alpha=0.75, label="Low zone (<=20%)")
        ax_bot.axhspan(80, 100, color="#FEE2E2", alpha=0.75, label="High zone (>=80%)")
        ax_bot.plot(valid_pct["calc_date"], valid_pct[pct_col], color=color_pct, linewidth=1.35)
        ax_bot.axhline(50, color="#94A3B8", linestyle=":", linewidth=0.9)
        if pd.notna(latest_pct):
            ax_bot.scatter([latest_date], [latest_pct], color=badge_color, s=42, zorder=5, edgecolor="#FFFFFF", linewidth=1.1)

        ax_bot.set_ylim(-2, 104)
        ax_bot.set_yticks([0, 20, 50, 80, 100])
        ax_bot.set_ylabel("Causal 20Y Pct (%)", fontsize=9.5, color="#334155")
        ax_bot.grid(axis="y", color="#E2E8F0", linewidth=0.6)
        ax_bot.spines["top"].set_visible(False)
        ax_bot.spines["right"].set_visible(False)
        ax_bot.xaxis.set_major_locator(mdates.YearLocator(4))
        ax_bot.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax_bot.tick_params(axis="x", labelsize=8.8, colors="#475569")
        ax_bot.tick_params(axis="y", labelsize=8.6, colors="#475569")
        if col_idx == 0:
            ax_bot.legend(loc="upper left", ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=7.6)

    fig.suptitle(
        f"20-Year Trailing {metric.upper()} & Causal Historical Percentile Bands",
        fontsize=14.5, fontweight="bold", color="#0F172A", y=0.975,
    )
    fig.text(
        0.5, 0.015,
        "Source: StockCheck (getstockcheck.com) · 20Y Weekly Sample CSV (through 2026-09-04) · Causal rolling percentile (no look-ahead) · Research & educational only",
        ha="center", va="bottom", fontsize=8.0, color="#64748B",
    )
    fig.subplots_adjust(left=0.065, right=0.975, top=0.885, bottom=0.105)

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_p, dpi=160)
    plt.close(fig)
    return out_p


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate dual-panel 20Y valuation band chart PNG.")
    ap.add_argument("--csv", default=str(DEFAULT_CSV), help="Path to valuation_percentile_sample_20y.csv")
    ap.add_argument("--codes", nargs="+", default=["0700.HK", "AAPL.O"], help="One or more ticker codes")
    ap.add_argument("--metric", choices=["pe", "pb", "ps"], default="pe")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="Output PNG path")
    args = ap.parse_args()

    out = plot_valuation_bands(csv_path=args.csv, codes=args.codes, metric=args.metric, out_path=args.out)
    print(f"Saved valuation band chart -> {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
