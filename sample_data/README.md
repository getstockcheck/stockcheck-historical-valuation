# Sample Data Dictionary

This folder contains a ready-to-use, open historical valuation sample exported from [StockCheck](https://www.getstockcheck.com/en/) for research and educational use (**not investment advice**).

## File: `valuation_percentile_sample_20y.csv`

- **Rows:** `83,493` weekly observations
- **Coverage:** Top `50` US + top `50` HK equities by market cap (`100` tickers total)
- **Date Range:** `2006-09-08` to `2026-09-04` (weekly Friday snapshots; shorter history for newer listings such as `9988.HK` or `1276.HK`)

### Columns

| Column | Type | Description |
|---|---|---|
| `market` | string | `US` or `HK` |
| `code` | string | Ticker symbol (e.g., `AAPL.O`, `0700.HK`) |
| `name` | string | Short English company name |
| `calc_date` | date (`YYYY-MM-DD`) | Weekly valuation snapshot date |
| `pe` | float | Trailing P/E ratio |
| `pb` | float | Trailing P/B ratio |
| `ps` | float | Trailing P/S ratio |
| `pe_pct_20y` | float (`0–100`) | Causal trailing percentile rank of `pe` vs. the stock's own prior history (up to 20Y) |
| `pb_pct_20y` | float (`0–100`) | Causal trailing percentile rank of `pb` vs. the stock's own prior history (up to 20Y) |
| `ps_pct_20y` | float (`0–100`) | Causal trailing percentile rank of `ps` vs. the stock's own prior history (up to 20Y) |

### Methodology Notes

- Percentiles are computed with a **causal rolling window** (only using prior observations up to `calc_date`, zero look-ahead bias).
- Non-positive multiples (`<= 0`, e.g., loss-making quarters or negative book equity) are excluded from percentile pools, so `pe_pct_20y` / `pb_pct_20y` / `ps_pct_20y` may be `NaN`.
- Newer listings emit `NaN` percentiles until ~1 year of valid weekly points accumulate.
- To regenerate from your own Postgres database, see `../scripts/export_valuation_sample.py`.

## 3-Line Quick Load

```python
import pandas as pd

df = pd.read_csv("sample_data/valuation_percentile_sample_20y.csv", parse_dates=["calc_date"])
print(df.groupby("market")["code"].nunique(), df["calc_date"].min().date(), "→", df["calc_date"].max().date())
```
