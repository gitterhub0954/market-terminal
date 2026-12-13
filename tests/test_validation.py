"""Synthetic edge cases and one offline replay of the fixed research vintage."""

import csv
import json
import unittest
from dataclasses import replace
from datetime import date
from unittest.mock import patch

from research.v084 import evaluate as ev, prepare as prep


class Validation(unittest.TestCase):
    def test_denied_dependency_blocks_collection_and_replay(self):
        with (
            patch.object(
                prep.sources, "permitted", side_effect=lambda key: key != "fdStress"
            ),
            patch.object(prep.build, "fetch") as fetch,
        ):
            with self.assertRaises(PermissionError):
                prep.collect()
            with self.assertRaises(PermissionError):
                ev.evaluate(b"")
            fetch.assert_not_called()

    def test_frozen_sample_replays_without_network(self):
        raw = prep.PANEL.read_bytes()
        with patch.object(prep.build, "fetch", side_effect=AssertionError):
            text = ev.evaluate(raw)
        self.assertEqual(text, ev.RESULTS.read_text())
        rows = list(csv.DictReader(text.splitlines()))
        self.assertEqual(len(rows), 99)
        primary = next(
            r
            for r in rows
            if (r["signal"], r["target"], r["months"]) == ("CFTC_14", "BTC", "3")
        )
        self.assertEqual((primary["n"], primary["disjoint"]), ("94", "33"))
        with self.assertRaises(ValueError):
            ev.evaluate(raw + b" ")

    def test_month_ends_and_drawdown_path(self):
        d = date(2024, 1, 31)
        self.assertEqual(
            [prep.month_end(d, h).day for h in prep.HORIZONS], [29, 30, 31, 31]
        )
        prices = {d + i * prep.DAY: p for i, p in enumerate([8, 20, 10, 12])}
        end = d + 3 * prep.DAY
        self.assertEqual(prep.btc_target(prices, d, end), (50, 50))
        for day in prices:
            self.assertIsNone(prep.btc_target({**prices, day: 0}, d, end))
        del prices[d + prep.DAY]
        self.assertIsNone(prep.btc_target(prices, d, end))

    def test_cot_and_quarter_dates(self):
        d = date(2024, 6, 30)
        q = date(2023, 12, 31)
        report = d - 20 * prep.DAY
        week = {"value": 6, "parts": [1, 2, 3]}
        cot = {report: week, d - 13 * prep.DAY: {"value": 7, "parts": [1, 2, 4]}}
        x = prep.features(d, cot, {}, {q: 51, d: 72})
        self.assertEqual(x["FDIC"], [str(q), 51])
        self.assertEqual(x["CFTC_14"], [str(report), 6])
        self.assertNotIn("CFTC_91", x)
        self.assertFalse(
            prep.features(date(2023, 2, 28), {date(2023, 2, 14): week}, {}, {})
        )
        x["VIX_14"][0] = str(d - 19 * prep.DAY)
        with self.assertRaises(ValueError):
            ev.groups(
                dict(
                    credit=prep.CREDIT,
                    end=str(prep.END),
                    records=[[str(d), 3, None, x, {"BTC": 2}]],
                )
            )

    def test_real_rank_ties_and_cutoff(self):
        d = date(2024, 2, 29)
        earlier = {d - i * prep.DAY: 1 for i in range(1, 30)}
        self.assertIsNone(prep.real_score({**earlier, d: 1, date(2019, 2, 28): 9}, d))
        self.assertEqual(
            prep.real_score({**earlier, d: 1, d + prep.DAY: 9, date(2019, 3, 1): 1}, d),
            50,
        )
        self.assertFalse(
            prep.features(d, {}, {d - prep.DAY: 1, d - 8 * prep.DAY: 2}, {})
        )

    def test_phase_and_yield_units(self):
        d = date(2024, 6, 30)
        end = prep.month_end(d, 1)
        lo = prep.month_end(d, -6)
        prices = {lo + i * prep.DAY: 10 for i in range((end - lo).days + 1)}
        prices[d] = 11
        prices[end] = 4
        panel = prep.make_panel(
            {}, {d - 2 * prep.DAY: 2}, {d: 4, end: 4.25}, {}, {}, prices
        )
        self.assertEqual(len(panel), 1)
        self.assertEqual(panel[0][2], "up")
        self.assertEqual(panel[0][-1]["YieldBP"], 25)

    def test_credit_label_waits_two_full_quarters(self):
        record = [
            "2022-12-31",
            3,
            None,
            {"FDIC": ["2022-06-30", 30]},
            {"CreditPP": 0.2},
        ]
        data = dict(credit=prep.CREDIT, end=str(prep.END), records=[record])
        row = ev.groups(data)["FDIC", "CreditPP", 3][0]
        self.assertEqual(row.available, date(2023, 9, 30))
        data["records"].append(record)
        with self.assertRaises(ValueError):
            ev.groups(data)
        with self.assertRaises(ValueError):
            ev.check_observation("FDIC", row.start, date(2022, 9, 30), 30)

    def test_strict_training_cutoff_and_future_perturbation(self):
        cases = []
        for i in range(40):
            d = prep.month_end(date(2016, 1, 31), i)
            cases.append(
                ev.Case(
                    d, prep.month_end(d, 3), prep.month_end(d, 3), None, i, 2 * i + 1
                )
            )
        first = ev.walk(cases, "CFTC_14", "BTC")[0]
        self.assertEqual(first.n_train, 24)
        self.assertEqual((first.estimate, first.mean, first.naive), (55, 24, 0))
        changed = cases[:24] + [replace(c, y=-50) for c in cases[24:]]
        second = ev.walk(changed, "CFTC_14", "BTC")[0]
        self.assertEqual(first.estimate, second.estimate)
        self.assertEqual(first.mean, second.mean)
        self.assertEqual(ev.walk(cases[:28], "CFTC_14", "MDD")[0].naive, 24)
        self.assertFalse(ev.walk([replace(c, x=1) for c in cases], "CFTC_14", "BTC"))

    def test_uncertainty_requires_enough_blocks(self):
        rows = []
        for i in range(24):
            d = prep.month_end(date(2021, 1, 31), i)
            end = prep.month_end(d, 3)
            rows.append(ev.Prediction(ev.Case(d, end, end, "up", 1, 3), 24, 2, 5, 0))
        self.assertEqual(ev.disjoint(rows), 8)
        self.assertEqual(ev.interval(rows[:-1], 3), (None, None))
        self.assertEqual(ev.interval(rows, 3), (1, 1))
        self.assertEqual(ev.interval(rows, 6), (None, None))
