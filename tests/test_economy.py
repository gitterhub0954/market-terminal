"""Synthetic fixtures only. Production builds never import this module."""

import unittest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

import build
import economy as e
import feeds
import sources


def rows(start, values, step=1):
    return [
        dict(date=str(e.lag(start, -i * step)), value=v) for i, v in enumerate(values)
    ]


class Monthly(unittest.TestCase):
    today = date(2025, 5, 1)
    start = date(2024, 1, 1)

    def test_growth(self):
        for n in (3, 6, 12):
            self.assertAlmostEqual(e.growth(105, 100, n), 100 * (1.05 ** (12 / n) - 1))
        for bad in (0, -1, None, False, float("nan")):
            self.assertIsNone(e.growth(1, bad))
        data = rows(self.start, range(100, 114))
        self.assertAlmostEqual(
            e.trailing(data, 3, self.today, True)[0]["value"], 100 * (1.03**4 - 1)
        )
        self.assertAlmostEqual(e.trailing(data, 3, self.today)[0]["value"], 3)
        self.assertFalse(e.trailing(data[1:4], 3, self.today))

    def test_real_growth_exact_month(self):
        levels = rows(self.start, range(100, 113))
        prices = rows(self.start, [100] * 12 + [105])
        real = e.deflate(levels, prices, self.today)
        self.assertAlmostEqual(real[-1]["value"], 112 / 1.05)
        self.assertAlmostEqual(
            e.trailing(real, 12, self.today)[0]["value"], 100 * (1.12 / 1.05 - 1)
        )
        self.assertFalse(
            e.trailing(e.deflate(levels, prices[1:], self.today), 12, self.today)
        )

    def test_sahm_proxy_gap_pp_and_revision(self):
        rates = rows(self.start, [4] * 14 + [2.5])
        result = e.labour(rates, self.today)
        self.assertEqual(result["u3mean"][-1]["value"], 3.5)
        self.assertEqual(result["u3gap"][0]["value"], -0.5)
        for n in (3, 6, 12):
            self.assertEqual(result[f"u3change{n}"][-1]["value"], -1.5)
        rates[-1]["value"] = 7
        self.assertEqual(e.labour(rates, self.today)["u3gap"][0]["value"], 1)
        self.assertFalse(e.labour(rates[1:], self.today)["u3gap"])


class Official(unittest.TestCase):
    today = date(2026, 1, 20)

    def test_route_locks(self):
        for provider, url, key in [
            ("dts", sources.cash_url(sources.CASH[-1][0]), "tga4"),
            ("qbp", sources.QBP, "fdStress"),
            ("labor", sources.ETA, "claims4"),
            ("labor", sources.RELEASE, "continued4"),
            ("failures", sources.FAILURES, "fdFail"),
        ]:
            sources.authorize(url)
            self.assertTrue(sources.permitted(key))
            with patch.dict(sources.POLICY[provider], status="Unclear"):
                self.assertFalse(sources.permitted(key))
                with self.assertRaises(PermissionError):
                    sources.authorize(url)
        for url in (
            sources.QBP + "/other.xlsx",
            sources.cash_url("Total"),
            sources.ETA + "?state=NY",
            *(sources.POLICY[k]["url"] for k in ("bls", "h41", "h6", "ofr")),
        ):
            with self.assertRaises(PermissionError):
                sources.authorize(url)
        self.assertFalse(sources.permitted("liq"))

    def test_dts_field_and_scale(self):
        for band in sources.CASH:
            account, field, day, _ = band
            data = dict(
                meta={
                    "total-pages": 1,
                    "total-count": 1,
                    "dataFormats": {field: "$1,000,000"},
                },
                data=[dict(record_date=day, account_type=account, **{field: "1001"})],
            )
            self.assertEqual(
                e.treasury_balance(data, *band, self.today)[0]["value"], 1.001
            )
            data["data"][0]["account_type"] = "other"
            with self.assertRaises(ValueError):
                e.treasury_balance(data, *band, self.today)
            data["data"][0]["account_type"] = account
            data["meta"]["dataFormats"][field] = "dollars"
            with self.assertRaises(ValueError):
                e.treasury_balance(data, *band, self.today)

    def test_net_liquidity_exact_wednesday(self):
        start = date(2024, 1, 3)

        def weekly(scale):
            return [
                dict(date=str(start + timedelta(weeks=i)), value=scale * (i + 1))
                for i in [0, 39, 48, 52]
            ]

        a, b, c = map(weekly, [8, 2, 1])
        last = e.net_liquidity(a, b, c, self.today)[-1]
        self.assertEqual(last["value"], 265)
        for n in (4, 13, 52):
            self.assertEqual(
                last["changes"][n], dict(value=5 * n, parts=[8 * n, -2 * n, -n])
            )
        self.assertEqual(e.four_weeks(b, self.today)[0]["value"], 8)
        c[-1]["date"] = "2025-01-02"
        self.assertEqual(len(e.net_liquidity(a, b, c, self.today)), 3)

    def test_xml_and_consecutive_claims(self):
        xml = "<r539cyNational><week><weekEnded>01/04/2025</weekEnded><InitialClaims><SA>1,100</SA></InitialClaims><ContinuedClaims><SA>2,222</SA></ContinuedClaims></week></r539cyNational>"
        self.assertEqual(feeds.national(xml, self.today)["claims"][0]["value"], 1100)
        for bad in (
            xml.replace("National", "State"),
            xml.replace("01/04", "01/03"),
            xml.replace("2025", "2030"),
        ):
            with self.assertRaises(ValueError):
                feeds.national(bad, self.today)
        values = [dict(date=f"2025-01-{i * 7 + 4:02}", value=i) for i in range(4)]
        self.assertEqual(e.weekly_average(values, self.today)[0]["value"], 1.5)
        self.assertFalse(e.weekly_average(values[1:], self.today))

    def test_embargo_week_and_revisions(self):
        text = """EMBARGOED UNTIL 8:30 A.M. (Eastern) Thursday, January 15, 2026
        UNEMPLOYMENT INSURANCE DATA FOR REGULAR STATE PROGRAMS
        WEEK ENDING January 10 January 3 Change December 27 Prior Year1 Initial Claims (SA) 4,000 3,000 +1,000 2,000
        WEEK ENDING January 3 December 27 Change December 20 Prior Year1 Insured Unemployment (SA) 9,000 9,000 0 8,000"""
        data = {
            k: [dict(date="2025-12-27", value=400)] for k in ("claims", "continued")
        }
        r = feeds.release(
            data, text, self.today, datetime(2026, 1, 15, 14, tzinfo=timezone.utc)
        )
        self.assertEqual(
            r["claims"][-1], dict(date="2026-01-10", value=4000, published="2026-01-15")
        )
        self.assertEqual(r["continued"][-1]["date"], "2026-01-03")
        self.assertEqual(r["claims"][0]["value"], 2000)
        with self.assertRaises(ValueError):
            feeds.release(
                data, text, self.today, datetime(2026, 1, 15, 13, tzinfo=timezone.utc)
            )

    def test_failures_exclude_assistance_and_incomplete_quarters(self):
        batch = {
            "meta": {"total": 2, "index": {"createTimestamp": "2000-08-03T00:00:00Z"}},
            "data": [
                {"data": dict(FAILDATE="1/2/2000", FIN="123", RESTYPE=s)}
                for s in ("ASSISTANCE", "FAILURE")
            ],
        }
        self.assertEqual(
            [x["value"] for x in feeds.failures(batch, self.today)], [1, 0]
        )
        batch["data"][0]["data"]["RESTYPE"] = "FAILURE"
        with self.assertRaises(ValueError):
            feeds.failures(batch, self.today)
        batch["meta"]["total"] = 99
        with self.assertRaises(ValueError):
            feeds.failures(batch, self.today)

    def test_ofr_additivity(self):
        self.assertEqual(e.stress_categories(1, [2, -1, 0.1, -0.1, 0])[0], 2)
        for bad in ([2, -1], [2, 1, 0, 0, 0], [1, 0, None, 0, 0]):
            with self.assertRaises(ValueError):
                e.stress_categories(1, bad)

    def test_quarter_composite_complete_prior_history(self):
        def data(x):
            return rows(date(2000, 1, 1), x, 3)

        a, b = data(range(42)), data(range(42, 0, -1))
        result = e.structural(a, b, self.today)
        self.assertEqual(result[0]["parts"], [50, 50])
        self.assertEqual(result[0]["value"], 100)
        self.assertEqual(e.structural(b, a, self.today)[0]["value"], 0)
        self.assertEqual(e.structural(a, a, self.today)[0]["value"], 50)
        self.assertEqual(e.structural(a, b[:-1], self.today), result[:1])
        self.assertFalse(e.structural(a, b[:12] + b[13:], self.today))
        b[-1]["value"] = 300
        self.assertEqual(e.structural(a, b, self.today)[0], result[0])
        self.assertEqual(
            build.calculate("fdStress", {"fdNCO": a, "fdCover": b})[0], result[0]
        )

    def test_population_and_denominators(self):
        feeds.verify_balance(5000, 5000, 10000, 40, 60, 150, 1, 150)
        for args in (
            (5000, 4999, 10000, 40, 60, 150, 1, 150),
            (5000, 5000, 10000, 40, 60, 150, 0.01, 150),
            (5000, 5000, 10000, 40, 60, 150, 1, 1.5),
            (5000, 5000, 10000, 0, 0, 150, 0, 0),
        ):
            with self.assertRaises(ValueError):
                feeds.verify_balance(*args)

    def test_untrusted_edition_and_unapproved_workbook(self):
        for link in (
            "https://example.net/qbp-time-series-spreadsheets-first-quarter-2024.xlsx",
            "/quarterly-banking-profile/qbp-time-series-spreadsheets-first-quarter-2023.xlsx",
        ):
            pages = iter(
                [
                    '<a href="/quarterly-banking-profile/quarterly-banking-profile-q1-2024">',
                    f'<a href="{link}">',
                ]
            )
            with self.assertRaises(ValueError):
                feeds.qbp(lambda _: next(pages), self.today)
        with self.assertRaises(ValueError):
            feeds.quarterly(b"bad", self.today, "2024Q1")

    def test_bad_xml_discards_job_and_derivatives(self):
        with (
            patch.object(sources, "JOBS", {"eta": ["claims", "continued"]}),
            patch.object(build, "fetch", return_value="<html>unavailable</html>"),
            patch("builtins.print"),
        ):
            invalid = build.collect()
        self.assertEqual(invalid["errors"], ["eta"])
        self.assertFalse(invalid["attempts"]["eta"]["success"])
        self.assertEqual(invalid["series"], {})

    def test_claims_snapshot_published_date_only_on_last_point(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path

        data = {
            "claims": [
                dict(date="2024-01-06", value=10),
                dict(date="2024-01-13", value=12, published="2024-01-18"),
            ],
            "continued": [
                dict(date="2023-12-30", value=90),
                dict(date="2024-01-06", value=95, published="2024-01-18"),
            ],
        }
        with (
            patch.object(sources, "JOBS", {"eta": ["claims", "continued"]}),
            patch.object(feeds, "claims", return_value=data),
            TemporaryDirectory() as output,
        ):
            result = build.collect()
            build.write_site(result, Path(output))
            data["claims"][0]["published"] = "2024-01-18"
            with self.assertRaises(PermissionError):
                build.write_site(result, Path(output))
            del data["claims"][0]["published"]
            data["claims"][1]["published"] = "2080-01-18"
            with self.assertRaises(PermissionError):
                build.write_site(result, Path(output))
