# Historical Valuation Percentiles — Sample Dataset (US & HK, Top 50 by Market Cap)

> 📊 Full dataset (US + HK + A-shares, whole market, weekly updates, 3Y/5Y/10Y/20Y ×
> market/industry percentiles) and interactive charts: **[https://www.getstockcheck.com](https://www.getstockcheck.com)**
> 📝 Stock case studies built on this data: **[StockCheck Research on Substack](https://stockcheck.substack.com/)**

This repo contains a small, open sample of historical valuation data — PE / PB / PS
and their trailing historical percentiles — for the **50 largest US stocks** and
**50 largest HK stocks** by market cap, going back up to **20 years**. It's meant to
show the shape of the data behind [StockCheck](https://www.getstockcheck.com) and to
give people a minimal, dependency-light script to explore it.

## Research & Case Studies

These long-form write-ups use historical valuation percentiles (the same methodology
as this dataset) to analyze individual stocks and business models. They are published
on the **[StockCheck Research](https://stockcheck.substack.com/)** Substack:

- [A HK$13.5bn Plot of Land, Priced by the Market at HK$366m](https://stockcheck.substack.com/p/a-hk135bn-plot-of-land-priced-by)
  — Dynamic Holdings (00029.HK) FY2026 results: a single Shenzhen land parcel versus a deep P/B discount.
- [P/E in the 16th Percentile, P/B in the 90th: Is Harbin Electric Cheap or Expensive?](https://stockcheck.substack.com/p/pe-in-the-16th-percentile-pb-in-the)
  — Harbin Electric (1133.HK) and how to read conflicting P/E and P/B historical percentiles.
- [Guangdong Yueyun Transportation (03399.HK) 1H 2026 Interim Report: Operating Profit +60%, but Only One Business Is Really Making Money](https://stockcheck.substack.com/p/guangdong-yueyun-transportation-03399hk)
  — A one-off Hong Kong land resumption gain flatters the P&L while service-area operating profit falls 18.2%; PE 3.3x, PB 0.36x, and what those valuation percentiles do and don't say.
- [Can Futu Become the Interactive Brokers of the Global Diaspora?](https://stockcheck.substack.com/p/can-futu-become-the-interactive-brokers)
  — Futu (FUTU) at a 6.5x ex-cash multiple: its engineering-driven moat and the ceiling separating it from IBKR.
- [The Toll Bridge Business: What Newspapers Were, and Where That Model Lives Now](https://stockcheck.substack.com/p/the-toll-bridge-business-what-newspapers)
  — The mechanics of local monopolies, the myth of news content, and where unregulated tollbooths hide in modern markets.

Subscribe to [StockCheck Research](https://stockcheck.substack.com/) for new analyses.

## What's in here

```
sample_data/
  valuation_percentile_sample_20y.csv   ← generated sample (see below)
scripts/
  export_valuation_sample.py            ← regenerates the CSV from a Postgres DB
  read_stock_history.py                 ← minimal reader: look up one stock's history
tests/
  FAKE_TEST_DATA_not_real.csv           ← fabricated numbers, for testing the reader only
```

## CSV schema

| column         | meaning                                                        |
|----------------|-----------------------------------------------------------------|
| `market`       | `US` or `HK`                                                    |
| `code`         | ticker, e.g. `AAPL.O`, `0700.HK`                                 |
| `name`         | short company name                                               |
| `calc_date`    | weekly valuation date (Fridays)                                  |
| `pe` / `pb` / `ps` | trailing P/E, P/B, P/S                                       |
| `pe_pct_20y` / `pb_pct_20y` / `ps_pct_20y` | that week's value's percentile rank (0–100) within the stock's own trailing history (up to 20y, less for newer listings) |

A percentile of `85` for `pe_pct_20y` means: at that date, the stock's PE was higher
than 85% of its own historical PE readings over the trailing window — i.e.
richly valued *relative to its own history*, not relative to the market.

## Regenerating the sample

`scripts/export_valuation_sample.py` pulls the top-N-by-market-cap tickers and their
cleaned valuation history from a Postgres database and computes the percentiles
locally (see the script's docstring for the exact tables it expects and the
environment variables it reads for DB credentials — **no credentials are ever
hard-coded**). It's meant to be run against your own data pipeline, not against
this repo's data alone.

```bash
pip install -r requirements.txt

# option A: export env vars directly in your shell
export STOCKCHECK_DB_USER=...
export STOCKCHECK_DB_PASSWORD=...

# option B: copy .env.example → .env in the repo root, fill in real values,
# and just run the script from the repo root — it auto-loads .env for you
# (requires python-dotenv, already in requirements.txt). .env is gitignored.
cp .env.example .env   # then edit .env

python scripts/export_valuation_sample.py --top-n 50 --years 20
```

## Using the sample

```bash
pip install pandas
python scripts/read_stock_history.py AAPL.O
python scripts/read_stock_history.py 0700.HK --plot pe   # optional, needs matplotlib
```

## Methodology notes / limitations

- The percentile here is a **simplified, causal rolling-window** calculation
  (percentile of each week's value against that stock's own trailing history up to
  that week), implemented in `export_valuation_sample.py`. It is *not* the full
  production engine behind getstockcheck.com, which also computes full-market
  cross-sectional percentiles, industry-relative percentiles, and special handling
  for dividend/buyback yields. Treat this as a representative sample, not a
  1:1 reproduction of the site's methodology.
- Negative PE/PB/PS values are excluded from the percentile sample pool (loss-making
  periods), consistent with how the metric is normally interpreted.
- Newer listings will have `NaN` percentiles until enough history accumulates
  (fewer than ~1 year of weekly points).
- This is historical data for research/education purposes — **not investment
  advice**, and not guaranteed to be free of gaps or vendor data errors.

## Related Guides & Live Benchmarks

- [Historical valuation percentile methodology (3Y / 5Y / 10Y / 20Y)](https://www.getstockcheck.com/en/guides/historical-valuation-percentile-explained/)
- [Major market index valuation percentiles (US, HK, China)](https://www.getstockcheck.com/en/index_valuation.html)
- [Altman Z-Score & Beneish M-Score for China & HK stocks](https://www.getstockcheck.com/en/guides/beneish-m-score-altman-z-score-china-hong-kong/)
- [Data sources & scoring methodology (CNINFO, HKEXnews, SEC EDGAR)](https://www.getstockcheck.com/en/guides/stockcheck-methodology-data-sources/)
- [StockCheck vs. Simply Wall St vs. GuruFocus](https://www.getstockcheck.com/en/guides/stockcheck-vs-simply-wall-st-vs-gurufocus/)

## License

Code in this repo is released under the [MIT License](LICENSE). The sample data
itself is derived from third-party market data sources and is provided as-is for
illustrative purposes.

## More

For the full, continuously-updated dataset across US / HK / A-share markets, with
3Y / 5Y / 10Y / 20Y × market/industry percentile matrices and interactive charts,
see **[getstockcheck.com](https://www.getstockcheck.com)**.

Research write-ups: **[stockcheck.substack.com](https://stockcheck.substack.com/)**
