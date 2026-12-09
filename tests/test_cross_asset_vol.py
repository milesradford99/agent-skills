"""Tests for the cross-asset-regime-lens volatility tool. Run with: python3 -m unittest discover -s tests"""

import datetime as dt
import math
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "cross-asset-regime-lens" / "references"))

import vol_study  # noqa: E402


def make_days(n, start=dt.date(2020, 1, 1)):
    return [start + dt.timedelta(days=i) for i in range(n)]


def series(values, start=dt.date(2020, 1, 1)):
    return dict(zip(make_days(len(values), start), values))


class ParseTest(unittest.TestCase):
    def test_close_is_the_last_column(self):
        text = "DATE,OPEN,HIGH,LOW,CLOSE\n01/02/2026,20,22,19,21.5\n01/05/2026,21,23,20,22.25\n"
        parsed = vol_study.parse_cboe_csv(text)
        self.assertEqual(parsed[dt.date(2026, 1, 2)], 21.5)
        self.assertEqual(parsed[dt.date(2026, 1, 5)], 22.25)

    def test_two_column_files_parse(self):
        parsed = vol_study.parse_cboe_csv("DATE,OVX\n09/18/2009,41.67\n")
        self.assertEqual(parsed, {dt.date(2009, 9, 18): 41.67})

    def test_bad_rows_are_skipped(self):
        parsed = vol_study.parse_cboe_csv("DATE,CLOSE\nnot a date,1\n01/02/2026,x\n01/05/2026,3\n")
        self.assertEqual(parsed, {dt.date(2026, 1, 5): 3.0})

    def test_empty_text_gives_nothing(self):
        self.assertEqual(vol_study.parse_cboe_csv(""), {})


class HelperTest(unittest.TestCase):
    def test_percentile_counts_values_strictly_below(self):
        self.assertEqual(vol_study.percentile_rank([10, 20, 30, 40], 30), 50.0)
        self.assertEqual(vol_study.percentile_rank([10, 20, 30, 40], 5), 0.0)

    def test_episodes_split_on_gaps_longer_than_the_limit(self):
        self.assertEqual(vol_study.episodes([1, 2, 3, 30, 31, 52, 80], gap=21), [1, 30, 80])

    def test_a_gap_equal_to_the_limit_stays_in_the_episode(self):
        self.assertEqual(vol_study.episodes([0, 21], gap=21), [0])

    def test_realized_vol_of_flat_prices_is_zero(self):
        self.assertEqual(vol_study.realized_vol([100.0] * 30, 29, 20), 0.0)

    def test_realized_vol_does_not_subtract_the_mean(self):
        # Zero-mean convention: a steady 1% daily rise still counts as volatility.
        prices = [100 * 1.01 ** i for i in range(30)]
        self.assertAlmostEqual(vol_study.realized_vol(prices, 29, 20), math.log(1.01) * math.sqrt(252) * 100, places=6)

    def test_realized_vol_of_alternating_moves(self):
        prices = [100.0]
        for i in range(21):
            prices.append(prices[-1] * (1.01 if i % 2 == 0 else 1 / 1.01))
        expected = math.log(1.01) * math.sqrt(252) * 100
        self.assertAlmostEqual(vol_study.realized_vol(prices, 21, 21), expected, places=6)

    def test_realized_vol_needs_enough_history(self):
        self.assertIsNone(vol_study.realized_vol([100, 101, 102], 2, 20))


class SnapshotTest(unittest.TestCase):
    def test_term_structure_inversion_and_short_end(self):
        data = {
            "VIX": series([20.0] * 10 + [30.0]),
            "VIX9D": series([20.0] * 10 + [35.0]),
            "VIX3M": series([22.0] * 10 + [25.0]),
        }
        ts = vol_study.snapshot(data)["term_structure"]
        self.assertTrue(ts["inverted"])
        self.assertTrue(ts["short_end_above_30d"])
        self.assertEqual(ts["vix_over_vix3m"], 1.2)

    def test_index_percentiles_use_full_and_last_year_history(self):
        values = list(range(1, 501)) + [250]
        snap = vol_study.snapshot({"VIX": series(values)})["indices"]["VIX"]
        self.assertEqual(snap["close"], 250)
        self.assertAlmostEqual(snap["pct_since_start"], 249 / 501 * 100, places=1)
        self.assertEqual(snap["pct_1y"], 0.0)

    def test_realized_against_implied(self):
        snap = vol_study.snapshot({"VIX": series([18.0] * 40), "SPX": series([100.0] * 40)})
        self.assertEqual(snap["realized_vs_implied"]["spx_realized_20d"], 0.0)
        self.assertEqual(snap["realized_vs_implied"]["implied_minus_realized"], 18.0)


class StudyTest(unittest.TestCase):
    def setUp(self):
        n = 700
        # VIX spikes above 40 on two separate stretches; prices rise steadily.
        vix = [15.0] * n
        for i in list(range(100, 105)) + list(range(500, 503)):
            vix[i] = 45.0
        self.data = {
            "VIX": series(vix),
            "VIX3M": series([vix[i] / 1.10 if vix[i] > 40 else 17.0 for i in range(n)]),
            "SPX": series([100 * 1.0005 ** i for i in range(n)]),
        }

    def test_buckets_count_days_and_episodes(self):
        result = vol_study.study(self.data)
        extreme = result["buckets"]["VIX >= 40"]
        self.assertEqual(extreme["days"], 8)
        self.assertEqual(extreme["episodes"], 2)
        self.assertIsNone(result["all_days"]["episodes"])

    def test_forward_returns_on_a_rising_series_are_positive(self):
        extreme = vol_study.study(self.data)["buckets"]["VIX >= 40"]
        self.assertEqual(extreme["12M"]["positive_pct"], 100)
        self.assertAlmostEqual(extreme["12M"]["median_pct"], (1.0005 ** 252 - 1) * 100, places=1)
        self.assertEqual(extreme["max_drawdown_3m"]["worst_pct"], 0.0)

    def test_term_inversion_finds_the_spike_days(self):
        result = vol_study.study(self.data)
        self.assertEqual(result["term_inversion"]["days"], 8)
        self.assertEqual(result["term_inversion"]["episodes"], 2)

    def test_extreme_episodes_list_first_days(self):
        rows = vol_study.study(self.data)["extreme_episodes"]
        self.assertEqual([r["vix"] for r in rows], [45.0, 45.0])
        self.assertIsNone(rows[1]["ret_12M_pct"])  # not enough history after day 500 of 700

    def test_missing_inputs_give_empty_study(self):
        self.assertEqual(vol_study.study({"VIX": self.data["VIX"]}), {})


class LoadTest(unittest.TestCase):
    def test_data_dir_is_read_and_missing_files_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "VIX.csv").write_text("DATE,CLOSE\n01/02/2026,20\n", encoding="utf-8")
            loaded, missing = vol_study.load_series(["VIX", "SPX"], Path(tmp), None)
        self.assertEqual(list(loaded), ["VIX"])
        self.assertEqual(len(missing), 1)
        self.assertTrue(missing[0].startswith("SPX"))

    def test_report_runs_on_a_full_result(self):
        n = 400
        data = {"VIX": series([20.0] * n), "VIX3M": series([21.0] * n), "SPX": series([100.0 + i for i in range(n)])}
        text = vol_study.report({"snapshot": vol_study.snapshot(data), "study": vol_study.study(data), "missing": ["X: test"]})
        self.assertIn("期限结构", text)
        self.assertIn("Missing: X: test", text)


if __name__ == "__main__":
    unittest.main()
