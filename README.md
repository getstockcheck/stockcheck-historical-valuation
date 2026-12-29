**English** | [简体中文](README_ZH.md)

# Historical Valuation Percentiles — 20-Year US & HK Sample Dataset

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25740349.svg)](https://doi.org/10.5281/zenodo.25740349)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](requirements.txt)
[![Dataset: 83,493 Rows](https://img.shields.io/badge/Rows-83%2C493_weekly-16A34A)](sample_data/valuation_percentile_sample_20y.csv)
[![Coverage: 100 US & HK Stocks](https://img.shields.io/badge/Coverage-50_US_%2B_50_HK-0F172A)](sample_data/README.md)
[![PyPI](https://img.shields.io/badge/PyPI-stockcheck--valuation-3775A9?logo=pypi&logoColor=white)](https://pypi.org/project/stockcheck-valuation/)
[![Hugging Face](https://img.shields.io/badge/Hugging_Face-Dataset-FFD21E?logo=huggingface&logoColor=000)](https://huggingface.co/datasets/stockcheck/stock-valuation-quantile-cn-hk-us)
[![Kaggle](https://img.shields.io/badge/Kaggle-Dataset-20BEFF?logo=kaggle&logoColor=white)](https://www.kaggle.com/datasets/getstockcheck/stock-valuation-quantile-cn-hk-us)

Open, ready-to-run **20-year weekly historical valuation dataset (`PE` / `PB` / `PS` + causal rolling percentiles)** for the **50 largest US stocks** and **50 largest HK stocks** (`83,493` rows, `2006-09-08` to `2026-09-04`), plus zero-DB Python scripts for screening, dual-panel charting, and mean-reversion research.

> 📊 Full continuously updated coverage (**~14,600 US, HK & China A-share stocks**, `3Y / 5Y / 10Y / 20Y` × market & industry percentiles, forensic red-flag checks, and 128 index thermometers): **[getstockcheck.com](https://www.getstockcheck.com/en/)**

![Tencent 0700.HK vs Apple AAPL.O 20-Year PE Valuation Percentile Bands](assets/valuation_bands_preview.png)

---

## 30-Second Zero-Setup Quick Start

No database, no API key, no signup — load the CSV straight from GitHub in 3 lines:

```python
import pandas as pd

url = "https://raw.githubusercontent.com/getstockcheck/stockcheck-historical-valuation/main/sample_data/valuation_percentile_sample_20y.csv"
df = pd.read_csv(url, parse_dates=["calc_date"])
latest = df.sort_values("calc_date").groupby("code").tail(1)
print(latest[latest["pe_pct_20y"] <= 20].sort_values("pe_pct_20y")[["market", "code", "name", "pe", "pe_pct_20y"]].head(10))
```

---

## Snapshot Highlights (`2026-09-04`)

Generated directly from `sample_data/valuation_percentile_sample_20y.csv` via `examples/screen_historical_lows.py`:

**Lowest Trailing PE 20Y Percentiles**

| Market | Code | Company | Trailing PE | PE 20Y Pct | Trailing PB | PB 20Y Pct |
|---|---|---|---:|---:|---:|---:|
| HK | `2628.HK` | CHINA LIFE | 3.09 | **0.3%** | 1.53 | 10.2% |
| US | `AMZN.O` | Amazon.com | 20.60 | **0.6%** | 5.10 | 0.3% |
| US | `GOOG.O` | Alphabet C | 16.80 | **0.8%** | 6.40 | 73.5% |
| US | `GOOGL.O` | Alphabet A | 17.00 | **1.0%** | 6.50 | 76.3% |
| HK | `2318.HK` | PING AN | 5.67 | **1.1%** | 0.96 | 13.3% |
| HK | `1276.HK` | HENGRUI PHARMA | 34.80 | **1.5%** | 4.72 | 1.5% |

**Highest Trailing PE 20Y Percentiles**

| Market | Code | Company | Trailing PE | PE 20Y Pct | Trailing PB | PB 20Y Pct |
|---|---|---|---:|---:|---:|---:|
| HK | `0992.HK` | LENOVO GROUP | 64.00 | **99.4%** | 7.10 | 99.8% |
| HK | `0300.HK` | MIDEA GROUP | 15.10 | **97.1%** | 3.14 | 99.0% |
| US | `ASML.O` | ASML Holding | 54.00 | **96.3%** | 26.50 | 94.7% |
| US | `DELL.N` | Dell Technologies | 29.90 | **96.0%** | -238.59 | NaN |
| US | `CSCO.O` | Cisco Systems | 32.50 | **95.9%** | 8.60 | 98.6% |
| US | `MRK.N` | Merck | 117.00 | **95.7%** | 8.80 | 97.4% |

---

## Causal Mean-Reversion Diagnostic (Forward 52W Multiple Drift)

Running `python examples/percentile_mean_reversion_study.py --metric pe --horizon-weeks 52` across all `100` tickers (zero look-ahead — each observation is bucketed strictly by its own trailing causal percentile):

| `pe_pct_20y` Quintile | Observations | Tickers | Median Fwd 52W PE Chg | Median Pct Drift | % Expanded |
|---|---:|---:|---:|---:|---:|
| `0–20%` | 19,473 | 90 | **+10.6%** | +12.1 pt | 62.0% |
| `20–40%` | 11,951 | 90 | **+3.9%** | +7.2 pt | 54.0% |
| `40–60%` | 10,686 | 90 | **+0.0%** | +0.0 pt | 49.9% |
| `60–80%` | 11,040 | 88 | **-5.1%** | -7.0 pt | 43.4% |
| `80–100%` | 14,193 | 83 | **-17.2%** | -14.6 pt | 32.0% |

*Note: This measures forward **valuation-multiple mean-reversion**, not total stock price return.*

---

## Runnable Examples & Repository Layout

```text
assets/
  valuation_bands_preview.png              ← generated dual-panel 20Y chart (0700.HK vs AAPL.O)
examples/
  screen_historical_lows.py                ← zero-DB CLI screener (low/high percentile extremes)
  plot_valuation_band.py                   ← publication-grade dual-panel valuation band plotter
  percentile_mean_reversion_study.py       ← causal quintile forward 52W multiple-drift study
sample_data/
  README.md                                ← complete CSV data dictionary
  valuation_percentile_sample_20y.csv      ← 83,493 weekly rows (50 US + 50 HK, 2006–2026)
scripts/
  read_stock_history.py                    ← minimal single-ticker reader (+ optional --plot)
  export_valuation_sample.py               ← Postgres exporter template (reads creds from env vars)
tests/
  test_examples.py                         ← unittest suite covering reader, screener, study & chart
  FAKE_TEST_DATA_not_real.csv              ← synthetic rows for isolated reader testing
```

```bash
pip install pandas numpy matplotlib

# 1. Inspect a single stock's trailing 20Y history
python scripts/read_stock_history.py 0700.HK

# 2. Screen US & HK stocks at historical valuation lows / highs
python examples/screen_historical_lows.py --market ALL --mode low --top 10
python examples/screen_historical_lows.py --market HK --metric pb --mode low --threshold 25

# 3. Generate a dual-panel valuation band chart for any tickers in the CSV
python examples/plot_valuation_band.py --codes 0700.HK AAPL.O --metric pe --out my_band.png

# 4. Run the causal 20Y percentile quintile mean-reversion diagnostic
python examples/percentile_mean_reversion_study.py --metric pe --horizon-weeks 52

# 5. Run unit tests
python -m unittest discover -s tests -v
```

### Regenerating from Your Own Postgres DB

`scripts/export_valuation_sample.py` documents the exact schema and reads credentials strictly from environment variables (or a gitignored `.env`):

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in STOCKCHECK_DB_USER / STOCKCHECK_DB_PASSWORD
python scripts/export_valuation_sample.py --top-n 50 --years 20
```

---

## CSV Schema & Methodology Notes

| Column | Meaning |
|---|---|
| `market` | `US` or `HK` |
| `code` | Ticker symbol, e.g., `AAPL.O`, `0700.HK` |
| `name` | Short company name |
| `calc_date` | Weekly Friday snapshot date (`2006-09-08` to `2026-09-04`) |
| `pe` / `pb` / `ps` | Trailing P/E, P/B, P/S multiples |
| `pe_pct_20y` / `pb_pct_20y` / `ps_pct_20y` | Causal trailing percentile rank (`0–100`) vs. the stock's own prior history (up to 20Y) |

- **Causal rolling window (no look-ahead):** Each week's percentile compares against only observations on or before that date.
- **Simplified sample calculation:** Full production scoring on [getstockcheck.com](https://www.getstockcheck.com/en/) additionally computes full-market & industry-relative percentiles, Altman Z-Score, Beneish M-Score, and dividend/buyback yields.
- **Exclusions:** Non-positive multiples (`<= 0`) are excluded from percentile pools; newer listings emit `NaN` until ~1 year of weekly history accumulates.
- **Disclaimer:** Historical data and scripts are provided strictly for **research and educational purposes only — not investment advice**, and are not guaranteed to be free of gaps or vendor data errors.

---

## Open Data Ecosystem & Related Guides

**Datasets & Packages**
- PyPI package: [`stockcheck-valuation`](https://pypi.org/project/stockcheck-valuation/)
- Hugging Face dataset: [`stockcheck/stock-valuation-quantile-cn-hk-us`](https://huggingface.co/datasets/stockcheck/stock-valuation-quantile-cn-hk-us)
- Kaggle datasets: [CN/HK/US Valuation Quantiles](https://www.kaggle.com/datasets/getstockcheck/stock-valuation-quantile-cn-hk-us) · [Global Index Percentiles (20Y)](https://www.kaggle.com/datasets/getstockcheck/global-index-valuation-percentiles-pepb-20y)

**Related Guides & Live Benchmarks**
- [Historical valuation percentile methodology (3Y / 5Y / 10Y / 20Y)](https://www.getstockcheck.com/en/guides/historical-valuation-percentile-explained/)
- [Major market index valuation percentiles (US, HK, China)](https://www.getstockcheck.com/en/index_valuation.html)
- [Altman Z-Score & Beneish M-Score for China & HK stocks](https://www.getstockcheck.com/en/guides/beneish-m-score-altman-z-score-china-hong-kong/)
- [Data sources & scoring methodology (CNINFO, HKEXnews, SEC EDGAR)](https://www.getstockcheck.com/en/guides/stockcheck-methodology-data-sources/)
- [StockCheck vs. Simply Wall St vs. GuruFocus](https://www.getstockcheck.com/en/guides/stockcheck-vs-simply-wall-st-vs-gurufocus/)

---

## Citation

If you use this dataset or causal percentile scripts in research, teaching, or publications, please cite the archived CERN Zenodo release (`v1.0.0`):

**APA**
> Weng, T. (2026). *StockCheck 20-Year Historical Valuation Percentiles Dataset (US & Hong Kong Top 100 Equities, 2006–2026)* (Version v1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25740349

**BibTeX**
```bibtex
@dataset{weng_2026_stockcheck_20y_valuation,
  author       = {Weng, Tianhang},
  title        = {{StockCheck 20-Year Historical Valuation Percentiles Dataset (US \& Hong Kong Top 100 Equities, 2006--2026)}},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {v1.0.0},
  doi          = {10.5281/zenodo.25740349},
  url          = {https://doi.org/10.5281/zenodo.25740349}
}
```

*Concept DOI (always resolves to the latest version): `10.5281/zenodo.25740348`.*

---

## License

Code is released under the [MIT License](LICENSE). Sample data is derived from public market data sources and provided as-is for illustrative and research use.

If this dataset or causal percentile code saves you time in your quantitative or value-investing research, a ⭐ helps others discover it.
