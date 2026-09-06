#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
read_stock_history.py
===========================================================
最简单的读取工具：给定一个股票代码，从示例 CSV 里读出它近 N 年的
PE / PB / PS 走势及历史分位数时间序列。

只依赖 pandas（可选 matplotlib 画图），不需要数据库、不需要任何账号。

用法：
  python read_stock_history.py AAPL.O
  python read_stock_history.py 0700.HK --csv ../sample_data/valuation_percentile_sample_20y.csv
  python read_stock_history.py AAPL.O --plot pe        # 需要 matplotlib

数据来源与完整工具：
  这份示例数据由 StockCheck（https://www.getstockcheck.com）开源，
  完整版覆盖 A股 / 美股 / 港股全市场，估值分位数每周更新，
  并支持 3Y / 5Y / 10Y / 20Y 多周期、全市场 & 行业内双重分位对比。
"""
from __future__ import annotations

import argparse
import sys

import pandas as pd


def load_stock_history(csv_path: str, code: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path, parse_dates=["calc_date"])
    sub = df[df["code"].str.upper() == code.upper()].sort_values("calc_date")
    if sub.empty:
        available = sorted(df["code"].unique())
        preview = ", ".join(available[:20])
        raise ValueError(
            f"在 {csv_path} 里没找到股票代码 {code}。\n"
            f"这份示例数据只包含市值最大的 50 只美股 + 50 只港股，"
            f"里面有的代码举例（前 20 个）：{preview} ..."
        )
    return sub.reset_index(drop=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("code", help="股票代码，如 AAPL.O 或 0700.HK")
    ap.add_argument("--csv", default="sample_data/valuation_percentile_sample_20y.csv")
    ap.add_argument("--plot", choices=["pe", "pb", "ps"], default=None,
                     help="可选：画出该指标近 N 年走势 + 历史分位数（需要 pip install matplotlib）")
    args = ap.parse_args()

    try:
        hist = load_stock_history(args.csv, args.code)
    except FileNotFoundError:
        sys.exit(f"❌ 找不到 {args.csv}，请先运行 export_valuation_sample.py 生成示例数据。")
    except ValueError as e:
        sys.exit(str(e))

    print(f"📈 {args.code}（{hist['name'].iloc[0]}，{hist['market'].iloc[0]}）"
          f"共 {len(hist)} 个历史交易周，"
          f"{hist['calc_date'].min().date()} ~ {hist['calc_date'].max().date()}")
    print(hist.tail(10).to_string(index=False))

    if args.plot:
        try:
            import matplotlib.pyplot as plt
        except ImportError:
            sys.exit("需要先安装 matplotlib：pip install matplotlib")

        col = args.plot
        pct_col = next((c for c in hist.columns if c.startswith(f"{col}_pct_")), None)

        fig, ax1 = plt.subplots(figsize=(10, 4))
        ax1.plot(hist["calc_date"], hist[col], label=col.upper())
        ax1.set_ylabel(col.upper())

        if pct_col:
            ax2 = ax1.twinx()
            ax2.plot(hist["calc_date"], hist[pct_col], color="orange", alpha=0.5,
                      label=f"{pct_col}")
            ax2.set_ylabel("percentile (0-100)")

        fig.suptitle(f"{args.code} — {col.upper()} & its historical percentile")
        fig.tight_layout()
        out_png = f"{args.code.replace('.', '_')}_{col}.png"
        fig.savefig(out_png, dpi=150)
        print(f"🖼  已保存图表 → {out_png}")


if __name__ == "__main__":
    main()
