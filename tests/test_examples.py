#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit tests for reader script and runnable examples."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "examples"))

from read_stock_history import load_stock_history  # noqa: E402
from screen_historical_lows import screen_latest  # noqa: E402
from percentile_mean_reversion_study import run_quintile_study  # noqa: E402
from plot_valuation_band import plot_valuation_bands  # noqa: E402

REAL_CSV = ROOT / "sample_data" / "valuation_percentile_sample_20y.csv"
FAKE_CSV = ROOT / "tests" / "FAKE_TEST_DATA_not_real.csv"


class TestStockCheckExamples(unittest.TestCase):
    def test_load_stock_history_fake_csv(self) -> None:
        hist = load_stock_history(str(FAKE_CSV), "TEST.O")
        self.assertEqual(len(hist), 5)
        self.assertEqual(hist["code"].iloc[0], "TEST.O")

    def test_screen_latest_low_and_high(self) -> None:
        lows = screen_latest(REAL_CSV, market="ALL", metric="pe", mode="low", threshold=20.0, top=15)
        self.assertGreater(len(lows), 0)
        self.assertTrue((lows["pe_pct_20y"] <= 20.0).all())
        self.assertIn("US", set(lows["market"]))
        self.assertIn("HK", set(lows["market"]))

        highs = screen_latest(REAL_CSV, market="HK", metric="pe", mode="high", threshold=80.0, top=10)
        self.assertGreater(len(highs), 0)
        self.assertTrue((highs["market"] == "HK").all())
        self.assertTrue((highs["pe_pct_20y"] >= 80.0).all())

    def test_quintile_mean_reversion_study(self) -> None:
        summary = run_quintile_study(REAL_CSV, metric="pe", horizon_weeks=52)
        self.assertEqual(len(summary), 5)
        self.assertTrue((summary["observations"] > 1000).all())
        self.assertFalse(summary["median_fwd_mult_chg_pct"].isna().any())

    def test_plot_valuation_bands_writes_png(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out_png = Path(tmpdir) / "test_band.png"
            saved = plot_valuation_bands(REAL_CSV, codes=["0700.HK", "AAPL.O"], metric="pe", out_path=out_png)
            self.assertTrue(saved.exists())
            self.assertGreater(saved.stat().st_size, 20_000)


if __name__ == "__main__":
    unittest.main()
