#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
export_valuation_sample.py
===========================================================
生成 StockCheck（https://www.getstockcheck.com）开源示例数据集：
市值最大的 N 只美股 + N 只港股，近 M 年 PE / PB / PS 及其历史分位数。

【运行前提】
  本机（或能访问同一 Postgres 实例的机器）已经跑过你现有的采集 / 计算脚本
  （data_collector/ 与 data_compute/ 目录），数据库里已经有下列表：
    raw.valuation_history_us      raw.company_info_us
    raw_hk.valuation_history_hk   raw_hk.company_info_hk
    result.usstock_valuation      result.hkstock_valuation
  （表名、字段名均取自你现有代码里的真实 schema，可直接对接；如果你后续
  改过表结构，对应改一下下面 SQL 里的表名/列名即可。）

【连接方式：环境变量，绝不要把账号密码写进代码或提交进仓库】
  STOCKCHECK_DB_HOST       默认 localhost
  STOCKCHECK_DB_PORT       默认 5432
  STOCKCHECK_DB_NAME       默认 raw_valuation
  STOCKCHECK_DB_USER       必填
  STOCKCHECK_DB_PASSWORD   必填
  STOCKCHECK_US_DB_URL     可选：完整 SQLAlchemy URL，优先级高于以上几项
  STOCKCHECK_HK_DB_URL     可选：如果 raw_hk 所在实例和 raw 不是同一个库，
                           用这个单独指定；不设置则默认和美股用同一个连接

【用法】
  export STOCKCHECK_DB_USER=你的用户名
  export STOCKCHECK_DB_PASSWORD=你的密码
  python export_valuation_sample.py \
      --top-n 50 \
      --years 20 \
      --out sample_data/valuation_percentile_sample_20y.csv

【输出 CSV 字段】
  market         US / HK
  code           股票代码（如 AAPL.O / 0700.HK）
  name           股票简称（优先英文简称，缺失则用中文简称）
  calc_date      估值计算日（每周五）
  pe / pb / ps   市盈率 / 市净率 / 市销率
  pe_pct_{N}y    PE 在自身近 N 年（不足 N 年则用实际可得历史）分布中的
  pb_pct_{N}y    历史分位数（0-100，越高代表相对自己历史越贵）
  ps_pct_{N}y

【⚠️ 关于"脱敏"和"示例"，请发布前务必确认】
  1. 本脚本只导出"市值最大的 N+N 只股票"，不会导出数据库里的全量股票池、
     行业分类细节、内部 ID（InnerCode / CompanyCode 等）——这些字段本来
     就没有出现在下面的 SELECT 里。
  2. 这里的分位数算法是站内 result.valuation_quantile 生产算法
     （quantile_calculator.py / valuation_quantile_calculator.py）的
     简化演示版：只做"单只股票、因果滚动窗口"的历史分位，不包含全市场
     截面分位 / 行业分位 / 分红回购的特殊规则。作为公开样例数据展示"这是
     什么样的数据"已经足够，但不等价于站内展示的完整算法。
  3. 生成后 CSV 落地前，脚本不会自动帮你检查内容——建议你自己用
     `head` / Excel 打开抽查几行，确认没有夹带任何账号、连接串、内部字段。
"""

from __future__ import annotations

import argparse
import os
import sys

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

try:
    # 可选依赖：如果装了 python-dotenv，自动从当前工作目录下的 .env 文件加载
    # 环境变量（不覆盖已经在 shell 里 export 过的同名变量）。没装也不影响脚本
    # 运行——那就只能靠 shell 里手动 export 环境变量了。
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


# ============================================================
# 数据库连接（全部走环境变量，代码里不出现任何真实账号密码）
# ============================================================
def _build_engine_from_env(user_env: str, pass_env: str,
                            host_env: str, port_env: str, name_env: str):
    host = os.environ.get(host_env, "localhost")
    port = os.environ.get(port_env, "5432")
    name = os.environ.get(name_env, "raw_valuation")
    user = os.environ.get(user_env)
    pwd = os.environ.get(pass_env)
    if not user or not pwd:
        sys.exit(
            f"❌ 请先设置环境变量 {user_env} 和 {pass_env} 再运行本脚本"
            f"（不要把密码写进代码/仓库里）。"
        )
    url = f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{name}"
    return create_engine(url, pool_pre_ping=True)


def get_us_engine():
    if os.environ.get("STOCKCHECK_US_DB_URL"):
        return create_engine(os.environ["STOCKCHECK_US_DB_URL"], pool_pre_ping=True)
    return _build_engine_from_env(
        "STOCKCHECK_DB_USER", "STOCKCHECK_DB_PASSWORD",
        "STOCKCHECK_DB_HOST", "STOCKCHECK_DB_PORT", "STOCKCHECK_DB_NAME",
    )


def get_hk_engine():
    if os.environ.get("STOCKCHECK_HK_DB_URL"):
        return create_engine(os.environ["STOCKCHECK_HK_DB_URL"], pool_pre_ping=True)
    # 默认假设 raw_hk 和 raw 是同一个 Postgres 实例下的两个 schema
    return get_us_engine()


# ============================================================
# 选出市值最大的 N 只股票
# ============================================================
def top_n_us_codes(engine, n: int) -> pd.DataFrame:
    sql = text("""
        SELECT v.code,
               COALESCE(c.en_short_name, c.short_name) AS name,
               v.market_value
        FROM raw.valuation_history_us v
        LEFT JOIN raw.company_info_us c ON c.code = v.code
        WHERE v.trade_date = (SELECT MAX(trade_date) FROM raw.valuation_history_us)
          AND v.market_value IS NOT NULL
        ORDER BY v.market_value DESC
        LIMIT :n
    """)
    return pd.read_sql(sql, engine, params={"n": n})


def top_n_hk_codes(engine, n: int) -> pd.DataFrame:
    sql = text("""
        SELECT v.code,
               COALESCE(c.en_short_name, c.short_name) AS name,
               v.market_value
        FROM raw_hk.valuation_history_hk v
        LEFT JOIN raw_hk.company_info_hk c ON c.code = v.code
        WHERE v.trade_date = (SELECT MAX(trade_date) FROM raw_hk.valuation_history_hk)
          AND v.market_value IS NOT NULL
        ORDER BY v.market_value DESC
        LIMIT :n
    """)
    return pd.read_sql(sql, engine, params={"n": n})


# ============================================================
# 拉取已清洗的估值历史（result.usstock_valuation / hkstock_valuation）
# ============================================================
def load_history(engine, table: str, codes: list[str], years: int) -> pd.DataFrame:
    if not codes:
        return pd.DataFrame(columns=["code", "calc_date", "pe", "pb", "ps"])
    sql = text(f"""
        SELECT code, calc_date, pe, pb, ps
        FROM {table}
        WHERE code = ANY(:codes)
          AND calc_date >= (CURRENT_DATE - (:years || ' years')::interval)
        ORDER BY code, calc_date
    """)
    return pd.read_sql(sql, engine, params={"codes": codes, "years": years})


# ============================================================
# 因果滚动历史分位数（简化演示版算法）
# ============================================================
def trailing_percentile(dates: np.ndarray, values: np.ndarray,
                         window_years: int, min_points: int = 52) -> np.ndarray:
    """
    pct[i] = 在 (dates[i] - window_years年, dates[i]] 区间内、且 j<=i 的样本中，
             value <= values[i] 的样本占比（0-100）。
    规则（与站内算法一致的两条负值处理规则的简化版）：
      - 样本池剔除 NaN 和负值再计算分位；
      - 若 values[i] 本身为负数，该点分位数记为 NaN；
      - 可用样本数 < min_points（默认 52，约一年周频数据）时记为 NaN，
        避免"上市没多久"时分位数没有统计意义。
    """
    n = len(values)
    pct = np.full(n, np.nan)
    if n == 0:
        return pct

    lower_bound = dates - np.timedelta64(int(round(window_years * 365.25)), "D")
    causal = np.tril(np.ones((n, n), dtype=bool))            # j <= i
    window = dates[None, :] >= lower_bound[:, None]           # 落在窗口内
    valid_sample = (~np.isnan(values)) & (values >= 0)        # 样本池剔除负值/缺失
    mask = causal & window & valid_sample[None, :]

    le = values[None, :] <= values[:, None]
    count_le = (mask & le).sum(axis=1)
    count_total = mask.sum(axis=1)

    enough = count_total >= min_points
    pct[enough] = (count_le[enough] / count_total[enough]) * 100
    pct[np.isnan(values) | (values < 0)] = np.nan
    return pct


def add_percentiles(df: pd.DataFrame, years: int) -> pd.DataFrame:
    if df.empty:
        for col in ("pe", "pb", "ps"):
            df[f"{col}_pct_{years}y"] = pd.Series(dtype=float)
        return df
    out = []
    for code, g in df.groupby("code", sort=False):
        g = g.sort_values("calc_date").reset_index(drop=True)
        dates = g["calc_date"].values.astype("datetime64[D]")
        for col in ("pe", "pb", "ps"):
            g[f"{col}_pct_{years}y"] = trailing_percentile(
                dates, g[col].astype(float).values, years
            )
        out.append(g)
    return pd.concat(out, ignore_index=True)


# ============================================================
# 主流程
# ============================================================
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--top-n", type=int, default=50, help="美股/港股各取多少只（按市值排序）")
    ap.add_argument("--years", type=int, default=20, help="回溯年数")
    ap.add_argument("--out", default="sample_data/valuation_percentile_sample_20y.csv")
    args = ap.parse_args()

    us_engine = get_us_engine()
    hk_engine = get_hk_engine()

    print(f"🔎 选取市值最大的 {args.top_n} 只美股 ...")
    us_meta = top_n_us_codes(us_engine, args.top_n)
    print(f"   → 拿到 {len(us_meta)} 只")

    print(f"🔎 选取市值最大的 {args.top_n} 只港股 ...")
    hk_meta = top_n_hk_codes(hk_engine, args.top_n)
    print(f"   → 拿到 {len(hk_meta)} 只")

    print(f"📥 拉取美股近 {args.years} 年估值历史（result.usstock_valuation）...")
    us_hist = load_history(us_engine, "result.usstock_valuation",
                            us_meta["code"].tolist(), args.years)

    print(f"📥 拉取港股近 {args.years} 年估值历史（result.hkstock_valuation）...")
    hk_hist = load_history(hk_engine, "result.hkstock_valuation",
                            hk_meta["code"].tolist(), args.years)

    print("🧮 计算滚动历史分位数（因果窗口，简化演示版算法，样本量较大，稍等）...")
    us_hist = add_percentiles(us_hist, args.years)
    hk_hist = add_percentiles(hk_hist, args.years)

    us_hist["market"] = "US"
    hk_hist["market"] = "HK"
    us_hist = us_hist.merge(us_meta[["code", "name"]], on="code", how="left")
    hk_hist = hk_hist.merge(hk_meta[["code", "name"]], on="code", how="left")

    pe_col, pb_col, ps_col = f"pe_pct_{args.years}y", f"pb_pct_{args.years}y", f"ps_pct_{args.years}y"
    cols = ["market", "code", "name", "calc_date", "pe", "pb", "ps", pe_col, pb_col, ps_col]
    combined = pd.concat([us_hist[cols], hk_hist[cols]], ignore_index=True)
    combined = combined.sort_values(["market", "code", "calc_date"])

    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    combined.to_csv(args.out, index=False, encoding="utf-8-sig")

    print(f"\n✅ 已写出 {len(combined):,} 行 → {args.out}")
    print("⚠️  发布到 GitHub 前，请自己打开 CSV 抽查几行，"
          "确认没有夹带任何内部 ID / 数据库连接串 / 非样例范围的股票。")


if __name__ == "__main__":
    main()
