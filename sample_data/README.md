This folder is intentionally empty in the repo skeleton.

Run `python scripts/export_valuation_sample.py` (against your own database — see
its docstring) to generate `valuation_percentile_sample_20y.csv` here before
you commit and push.

Before pushing: open the generated CSV and spot-check a few rows to confirm it
only contains the intended ~100 tickers and the columns listed in the top-level
README — nothing else from your internal database.
