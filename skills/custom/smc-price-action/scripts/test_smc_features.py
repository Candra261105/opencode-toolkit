#!/usr/bin/env python3
"""Unit tests for smc_features.py: causal behavior and core SMC labels."""
from __future__ import annotations

import csv
import json
import math
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import smc_features as smc  # noqa: E402


def bar(o: float, h: float, l: float, c: float, t: str = "") -> dict:
    return {"time": t, "open": o, "high": h, "low": l, "close": c}


class FeatureTests(unittest.TestCase):
    def test_fvg_creation_partial_and_full_fill(self):
        rows = [
            bar(10, 11, 9, 10),
            bar(10, 13, 10, 12),
            bar(12, 14, 11.5, 13),   # low[2] > high[0] -> bullish FVG 11.0..11.5
            bar(13, 13.5, 11.2, 12),  # fills 60%
            bar(12, 12.5, 11.0, 11.8),  # fully filled -> removed
        ]
        out, events = smc.compute(rows, smc.Params(pivot=1, atr=1))
        self.assertAlmostEqual(out[2]["fvg_bull_top"], 11.5)
        self.assertAlmostEqual(out[2]["fvg_bull_bottom"], 11.0)
        self.assertEqual(out[2]["fvg_bull_fill"], 0.0)
        self.assertAlmostEqual(out[3]["fvg_bull_fill"], 0.6)
        self.assertIsNone(out[4]["fvg_bull_top"])
        self.assertTrue(any(e["type"] == "FVG_BULL_FILLED" and e["bar"] == 4 for e in events))

        bear = [
            bar(10, 11, 9, 10),
            bar(10, 10, 8, 9),
            bar(9, 8.5, 7, 8),      # high[2] < low[0] -> bearish FVG 8.5..9.0
            bar(8, 8.8, 7.5, 8.2),
        ]
        out2, _ = smc.compute(bear, smc.Params(pivot=1, atr=1))
        self.assertAlmostEqual(out2[2]["fvg_bear_top"], 9.0)
        self.assertAlmostEqual(out2[2]["fvg_bear_bottom"], 8.5)
        self.assertAlmostEqual(out2[3]["fvg_bear_fill"], 0.6)

    def test_swing_confirms_only_after_right_bars(self):
        rows = [
            bar(9, 10, 8, 9),
            bar(9, 11, 8.5, 10),
            bar(10, 15, 9.5, 14),   # pivot high at index 2
            bar(13.5, 13.8, 12, 12.5),
            bar(12.5, 12.8, 11, 11.5),
        ]
        out, events = smc.compute(rows, smc.Params(pivot=2, atr=2))
        self.assertFalse(out[2]["swing_high_confirmed"])
        self.assertFalse(out[3]["swing_high_confirmed"])
        self.assertTrue(out[4]["swing_high_confirmed"])
        self.assertEqual(out[4]["swing_high_pivot_idx"], 2)
        self.assertAlmostEqual(out[4]["swing_high_level"], 15.0)
        ev = [e for e in events if e["type"] == "SWING_HIGH_CONFIRMED"]
        self.assertEqual((ev[0]["bar"], ev[0]["pivot_idx"]), (4, 2))

    def test_bos_choch_order_blocks_and_premium_discount(self):
        rows = [
            bar(10, 10.5, 9.5, 10),
            bar(11, 12, 9.8, 10.2),      # bearish candle, pivot high 12
            bar(10.2, 11, 9.9, 10.8),
            bar(12, 13, 11.5, 12.5),     # close > 12 -> BOS_BULL; OB = bar 1
            bar(12.5, 12.8, 11, 11.8),   # pivot low 11; touches bull OB
            bar(11.8, 12.5, 11.5, 12.2),  # confirms swing low 11; swing high 13 confirmed at bar 4
            bar(11.9, 12.1, 10.5, 10.8),  # close < 11 -> CHOCH_BEAR; OB = bar 5
        ]
        out, events = smc.compute(rows, smc.Params(pivot=1, atr=1))
        self.assertEqual(out[3]["structure_event"], "BOS_BULL")
        self.assertEqual(out[3]["trend"], 1)
        self.assertAlmostEqual(out[3]["ob_bull_top"], 12.0)
        self.assertAlmostEqual(out[3]["ob_bull_bottom"], 9.8)
        self.assertEqual(out[3]["ob_bull_state"], "fresh")
        self.assertEqual(out[4]["ob_bull_state"], "touched")
        self.assertTrue(any(e["type"] == "OB_TOUCHED_BULL" and e["bar"] == 4 for e in events))
        # premium/discount from confirmed swings at bar 5 (high 13, low 11)
        self.assertAlmostEqual(out[5]["range_high"], 13.0)
        self.assertAlmostEqual(out[5]["range_low"], 11.0)
        self.assertAlmostEqual(out[5]["equilibrium"], 12.0)
        self.assertEqual(out[5]["zone"], "premium")
        self.assertEqual(out[6]["structure_event"], "CHOCH_BEAR")
        self.assertEqual(out[6]["trend"], -1)
        self.assertAlmostEqual(out[6]["ob_bear_top"], 12.5)
        self.assertAlmostEqual(out[6]["ob_bear_bottom"], 11.5)
        types = [(e["bar"], e["type"]) for e in events if e["type"] in ("BOS_BULL", "CHOCH_BEAR")]
        self.assertEqual(types, [(3, "BOS_BULL"), (6, "CHOCH_BEAR")])

    def test_equal_highs_detected_at_second_confirmation(self):
        rows = [
            bar(9.8, 10, 9.5, 9.9),
            bar(10, 12, 9.9, 11.5),      # swing high 12 confirmed at bar 2
            bar(11, 11.2, 10.2, 10.5),
            bar(10.5, 11.9, 10.4, 11.5),
            bar(11.5, 12.02, 11.3, 11.8),  # swing high 12.02 confirmed at bar 5
            bar(11.6, 11.8, 11.1, 11.3),
        ]
        out, events = smc.compute(rows, smc.Params(pivot=1, atr=1, eq_atr=0.5))
        self.assertIsNone(out[2]["eqh_level"])
        self.assertAlmostEqual(out[5]["eqh_level"], 12.01)
        self.assertTrue(any(e["type"] == "EQH" and e["bar"] == 5 for e in events))

    def test_previous_day_high_low_close(self):
        rows = [
            bar(10, 12, 9, 11, "2024-01-01T00:00:00Z"),
            bar(11, 13, 10, 12.5, "2024-01-01T23:00:00Z"),
            bar(12.5, 14, 12, 13, "2024-01-02T00:00:00Z"),
            bar(13, 13.5, 8, 9, "2024-01-02T05:00:00Z"),
        ]
        out, _ = smc.compute(rows, smc.Params(pivot=2, atr=2))
        self.assertIsNone(out[0]["prev_day_high"])
        self.assertAlmostEqual(out[2]["prev_day_high"], 13.0)
        self.assertAlmostEqual(out[2]["prev_day_low"], 9.0)
        self.assertAlmostEqual(out[2]["prev_day_close"], 12.5)
        self.assertAlmostEqual(out[3]["prev_day_high"], 13.0)

    def test_prefix_equality_future_bars_do_not_change_past(self):
        rng = random.Random(7)
        rows = []
        price = 100.0
        for i in range(240):
            o = price
            c = max(1.0, o + rng.uniform(-1.2, 1.2) + math.sin(i / 9.0) * 0.4)
            h = max(o, c) + rng.uniform(0.05, 0.9)
            l = min(o, c) - rng.uniform(0.05, 0.9)
            day = 1 + i // 24
            hour = i % 24
            rows.append(bar(o, h, l, c, f"2024-01-{day:02d}T{hour:02d}:00:00Z"))
            price = c
        params = smc.Params(pivot=4, atr=10, eq_atr=0.3, ob_lookback=8)
        full, _ = smc.compute(rows, params)
        for cut in (40, 97, 160):
            part, _ = smc.compute(rows[:cut], params)
            self.assertEqual(part, full[:cut], f"prefix mismatch at {cut}")

    def test_cli_roundtrip_and_invalid_input(self):
        rows = [
            bar(10, 11, 9, 10, "2024-01-01T00:00:00Z"),
            bar(10, 13, 10, 12, "2024-01-01T01:00:00Z"),
            bar(12, 14, 11.5, 13, "2024-01-01T02:00:00Z"),
            bar(13, 14.5, 11.8, 13.5, "2024-01-01T03:00:00Z"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "in.csv")
            out = os.path.join(tmp, "out.csv")
            ev = os.path.join(tmp, "events.json")
            with open(src, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["time", "open", "high", "low", "close"])
                for r in rows:
                    w.writerow([r["time"], r["open"], r["high"], r["low"], r["close"]])
            self.assertEqual(smc.main([src, "--out", out, "--events", ev, "--pivot", "1"]), 0)
            with open(out, newline="", encoding="utf-8") as f:
                got = list(csv.reader(f))
            self.assertEqual(got[0], smc.OUT_COLUMNS)
            self.assertEqual(len(got), 5)
            with open(ev, encoding="utf-8") as f:
                events = json.load(f)
            self.assertTrue(any(e["type"] == "FVG_BULL_CREATED" for e in events))

            bad = os.path.join(tmp, "bad.csv")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("open,high,low,close\n10,9,11,10\n")
            self.assertEqual(smc.main([bad]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
