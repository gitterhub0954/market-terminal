"""Synthetic fixtures only. No external services or dashboard files used."""

import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import build
import economy
import feeds
import economic_tables as tables
import sources


TODAY = date(2026, 12, 13)


def monthly(values):
    return [
        dict(date=str(economy.lag(date(2024, 1, 1), -i)), value=v)
        for i, v in enumerate(values)
    ]


class Sheet:
    def __init__(self):
        self.rows = [
            ["Nonagricultural Employment", ""],
            [
                "[Thousands of wage and salary workers; 1 monthly data seasonally adjusted]",
                "",
            ],
            ["Period", "Total nonagricultural employment"],
            ["", ""],
            ["", ""],
            ["2025 p.", 99999],
            ["2024: Dec.", 100000],
            *[
                [month, 100000 + i]
                for i, month in enumerate(
                    "2025: Jan.|Feb.|Mar.|Apr.|May.|June.|Juily.|Aug.|Sept.|Oct r.|Nov r.|Dec p.".split(
                        "|"
                    ),
                    1,
                )
            ],
            ["Source: Department of Labor (Bureau of Labor Statistics).", ""],
        ]
        self.nrows = len(self.rows)

    def cell_value(self, i, j):
        return self.rows[i][j]


class Tables(unittest.TestCase):
    def test_scoped_files_only(self):
        for job, (page, ids) in sources.TABLES.items():
            url = sources.table_url("2026-10", page)
            sources.authorize(url)
            for bad in [
                url + "?other",
                url.replace("Pg", "Pg30"),
                url.replace("2026-10", "2026-19"),
                url.replace("www.govinfo.gov", "example.com"),
                url + ".html",
            ]:
                with self.assertRaises(PermissionError):
                    sources.authorize(bad)
            with patch.dict(
                sources.POLICY[sources.SOURCES[ids[0]][0]], status="Unclear"
            ):
                with self.assertRaises(PermissionError):
                    sources.authorize(url)
        for k in ("bls", "h6", "h41", "fred", "alfred", "ofr"):
            self.assertFalse(sources.allowed(k, "fetch"))

    def test_attribution_and_shared_dependencies(self):
        self.assertIn(sources.NY_NOTICE, Path("index.html").read_text())
        self.assertEqual(sources.SOURCES["m2RealYoY"], ["ceaMoney", "bea"])
        self.assertEqual(sources.MODELS["regime"]["eligible"], ["rates"])
        for k in ("bea", "ceaMoney"):
            with patch.dict(sources.POLICY[k], credit=""):
                self.assertFalse(sources.permitted("m2Real"))
                self.assertFalse(sources.permitted("m2RealYoY"))
        with patch.dict(sources.POLICY["ny"], status="Unclear"):
            self.assertFalse(sources.permitted("funding"))
            with self.assertRaises(PermissionError):
                sources.authorize(sources.NY + sources.NY_PATHS[2])

    def test_annual_rows_excluded_and_exact_typo_guard(self):
        s = Sheet()
        data = tables.parse(s, "ces", date(2025, 12, 1), TODAY)
        self.assertEqual(len(data), 13)
        self.assertEqual(data[date(2025, 7, 1)]["payrolls"], 100007)
        s.rows[12][0] = "June r."
        with self.assertRaises(ValueError):
            tables.parse(s, "ces", date(2025, 12, 1), TODAY)

    def test_deny_wrong_edition_unit_column_owner_or_duplicates(self):
        for i, j, bad in [
            (1, 0, "millions"),
            (2, 1, "Private"),
            (-1, 0, "Private owner"),
            (9, 0, "Feb."),
            (11, 1, float("inf")),
            (11, 1, True),
        ]:
            s = Sheet()
            s.rows[i][j] = bad
            with self.assertRaises(ValueError):
                tables.parse(s, "ces", date(2025, 12, 1), TODAY)
        with self.assertRaises(ValueError):
            tables.parse(Sheet(), "ces", date(2025, 12, 1), date(2025, 12, 31))

    def test_no_follow_of_unpublished_issue(self):
        from urllib.request import Request

        with self.assertRaises(tables.NotReleased):
            build.NoRedirect().redirect_request(
                Request(sources.table_url("2026-11", 26)),
                None,
                302,
                "",
                {},
                "https://example.com",
            )

    def test_monthly_gap_disables_sahm_not_independent_series(self):
        s = Sheet()
        s.rows[16][1] = "......"
        self.assertIsNone(
            tables.parse(s, "ces", date(2025, 12, 1), TODAY)[date(2025, 10, 1)][
                "payrolls"
            ]
        )
        u3 = monthly([4.1] * 18)
        del u3[6]
        self.assertFalse(economy.macro("u3gap", [u3], TODAY))
        self.assertEqual(
            economy.macro("u3mean", [u3], TODAY)[-1]["date"], u3[-1]["date"]
        )

    def test_independent_publication_block(self):
        from tempfile import TemporaryDirectory

        now = build.now()
        key = "money"
        series = {"m2": [dict(date="2025-01-01", value=10000, issue="2025-02")]}
        payload = dict(
            **build.permissions(),
            updated=now,
            series=series,
            origins=dict(m2=key),
            errors=[],
            attempts={key: dict(ids=["m2"], attempt=now, success=now, error=None)},
        )
        with TemporaryDirectory() as folder:
            site = Path(folder)
            for issue in ("2024-12", "2099-12"):
                series["m2"][0]["issue"] = issue
                with self.assertRaises(PermissionError):
                    build.write_site(payload, site)
            self.assertFalse(list(site.iterdir()))
            series["m2"][0]["issue"] = "2025-02"
            build.write_site(payload, site)
            self.assertTrue((site / "direct-v1.json").exists())

    def test_same_month_only_and_future_rate_lock(self):
        url = sources.NY + sources.NY_PATHS[2]
        sources.authorize(url + "?startDate=2025-01-01&endDate=2025-12-31")
        for suffix in (
            "?type=other",
            "?startDate=2025-01-01&endDate=2025-12-31&next=other",
        ):
            with self.assertRaises(PermissionError):
                sources.authorize(url + suffix)
        self.assertFalse(
            economy.macro("m2Real", [monthly([1]), monthly([1, 2])[1:]], TODAY)
        )

    def test_independent_dol_report_never_creates_fourth_week(self):
        from unittest.mock import Mock

        text = """EMBARGOED UNTIL 8:30 A.M. (Eastern) Thursday, January 15, 2026
        UNEMPLOYMENT INSURANCE DATA FOR REGULAR STATE PROGRAMS
        WEEK ENDING January 10 January 3 Change December 27 Prior Year1 Initial Claims (SA) 4,000 3,000 +1,000 2,000
        WEEK ENDING January 3 December 27 Change December 20 Prior Year1 Insured Unemployment (SA) 9,000 9,000 0 8,000"""
        fetch = Mock(side_effect=["<broken", b"fixture"])
        with patch("pypdf.PdfReader") as reader, patch("builtins.print"):
            reader.return_value.pages = [Mock()]
            reader.return_value.pages[0].extract_text.return_value = text
            rows = feeds.claims(fetch, TODAY)
        self.assertEqual(fetch.call_args_list[-1].args, (sources.RELEASE,))
        for values in rows.values():
            self.assertEqual(len(values), 3)
            self.assertFalse(economy.weekly_average(values, TODAY))
            self.assertEqual(values[-1]["published"], "2026-01-15")

    def test_monthly_price_index_is_level(self):
        start = build.TODAY.year - 6
        txt = "%SeriesCode,Period,Value\n" + "\n".join(
            f"{code},{start + i // 12}M{i % 12 + 1:02},{100 + i}"
            for code in ("DPCCRG", "DPCERG")
            for i in range(60)
        )
        with patch.object(build, "fetch", return_value=txt):
            data = build.nipa("monthly")
        self.assertEqual(data["pceAll"][-1]["value"], 159)
        self.assertEqual(len(data["pce"]), 48)

    def test_real_growth_acceleration_and_horizons(self):
        m = monthly([100] * 15 + [110])
        p = monthly([100] * 15 + [105])
        for key, want in {
            "m2YoY": 10,
            "m2Accel": 10,
            "m2a3": 46.41,
            "m2a6": 21,
            "wageYoY": 10,
            "pay1": 10,
            "pay3": 10,
            "pay12": 10,
        }.items():
            self.assertAlmostEqual(economy.macro(key, [m], TODAY)[-1]["value"], want)
        self.assertAlmostEqual(
            economy.macro("m2RealYoY", [m, p], TODAY)[-1]["value"],
            100 * (110 / 105 - 1),
        )
        self.assertNotEqual(
            economy.macro("m2Real", [m, p[:-1]], TODAY)[-1]["date"], m[-1]["date"]
        )
        self.assertEqual(economy.macro("m2RealYoY", [m, p[12:]], TODAY), [])

    def test_payroll_change_momentum_and_revisions(self):
        m = monthly([100, 101, 102, 103, 105, 107, 109])
        self.assertEqual(economy.macro("payGain", [m], TODAY)[-1]["value"], 2)
        self.assertEqual(economy.macro("payMomentum", [m], TODAY)[-1]["value"], 1)
        m[-1]["value"] = 106
        self.assertEqual(economy.macro("payMomentum", [m], TODAY)[-1]["value"], 0)
        del m[3]
        self.assertFalse(economy.macro("payMomentum", [m], TODAY))

    def test_funding_calendar_and_basis_points(self):
        a, b = monthly([4.15, 4, 4]), monthly([4.14, 3, 4.2])
        self.assertEqual(
            [x["value"] for x in economy.macro("funding", [a, b[::2]], TODAY)], [1, -20]
        )
        self.assertEqual(economy.macro("dispersion", [a, b[:1]], TODAY)[0]["value"], 1)

    def test_sofr_missing_percentiles_and_rejections(self):
        start = date(2024, 1, 1)
        batch = [
            dict(
                type="SOFR",
                effectiveDate=str(start + timedelta(days=i)),
                percentRate=3,
                percentPercentile25=2.99,
                percentPercentile75=3.1,
                volumeInBillions=2000,
            )
            for i in range(200)
        ]
        batch[0]["percentPercentile25"] = "NA"
        result = build.secured_batch(batch, start, TODAY)
        self.assertEqual(len(result["sofr25"]), 199)
        self.assertEqual(len(result["sofr"]), 200)
        for change in (
            dict(percentRate=None),
            dict(percentPercentile75=2),
            dict(type="EFFR"),
            dict(volumeInBillions=1e12),
            dict(effectiveDate=str(build.TODAY)),
            dict(effectiveDate=batch[-1]["effectiveDate"]),
        ):
            with self.assertRaises(ValueError):
                build.secured_batch(
                    [dict(batch[0], **change)] + batch[1:], start, build.TODAY
                )
