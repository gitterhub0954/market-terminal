import json
import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import analytics
import build, legacy
import sources


class Rights(unittest.TestCase):
    def test_denied_before_network(self):
        for url in (
            "https://unreviewed.example/",
            "https://api.stlouisfed.org/fred/series" + "?series_id=NFCI",
            "https://api.stlouisfed.org/fred/series" + "/observations?series_id=VIXCLS",
            sources.ARCHIVE + "?x=1",
            sources.COMMUNITY + "?assets=eth",
            sources.POLICY["alt"]["url"],
        ):
            with (
                patch("urllib.request.build_opener") as opener,
                self.assertRaises(PermissionError),
            ):
                build.fetch(url)
            opener.assert_not_called()
        self.assertFalse(sources.permitted("unknown"))
        self.assertFalse(sources.permitted("nfcicredit"))
        self.assertTrue(sources.allowed("tv", "embed"))
        self.assertFalse(sources.allowed("tv", "fetch"))
        self.assertFalse(sources.allowed("alt", "store"))
        self.assertFalse(sources.allowed("alt", "derive"))

    def test_attribution_and_restrictions(self):
        for key, p in sources.POLICY.items():
            self.assertIn(
                p["status"], ("Approved", "Restricted", "Prohibited", "Unclear")
            )
            self.assertEqual(p["cost"], 0)
            self.assertTrue(
                p["owner"] and p["provider"] and p["checked"] and p["credit"]
            )
            if p["status"] in ("Unclear", "Prohibited"):
                self.assertFalse(any(sources.allowed(key, a) for a in p["permissions"]))
        html = Path("index.html").read_text()
        for text in (
            "US Treasury",
            "Coin Metrics",
            "CC BY-NC",
            "Terms of Use at newyorkfed.org",
            "CFTC",
        ):
            self.assertIn(text, html)
        with patch.dict(sources.POLICY["treasury"], credit=""):
            self.assertFalse(sources.permitted("real"))

    def test_public_allowlist(self):
        data = dict(
            series={},
            updated=build.now(),
            attempts={},
            origins={},
            errors=[],
            **build.permissions(),
        )
        with TemporaryDirectory() as root:
            site = Path(root)
            for k in ("unknown", "brent", "nfci", "spf"):
                with self.assertRaises(PermissionError):
                    build.write_site(dict(data, series={k: []}), site)
            with self.assertRaises(ValueError):
                build.write_site(dict(data, editions={"nyu": []}), site)
            with self.assertRaises(ValueError):
                build.write_site(dict(data, fundamentals={}), site)
            self.assertFalse((site / "direct-v1.json").exists())
            build.write_site(data, site)
            self.assertEqual(
                {p.name for p in site.iterdir()}, set(build.ASSETS) | {"direct-v1.json"}
            )
            (site / "unreviewed.csv").touch()
            with self.assertRaises(PermissionError):
                build.write_site(data, site)

    def test_definition_change_and_third_party_rights(self):
        original = dict(
            id="DFII10", frequency_short="D", units="Percent", title="Yield"
        )
        for change in (
            dict(units="Basis points"),
            dict(frequency_short="M"),
            dict(id="DGS10"),
            dict(notes="Copyright owner"),
        ):
            with (
                patch.object(
                    legacy,
                    "fetch",
                    return_value=json.dumps({"seriess": [dict(original, **change)]}),
                ),
                self.assertRaises((ValueError, PermissionError)),
            ):
                legacy.metadata("real", "key")

    def test_outage_and_last_success(self):
        prior = "2026-01-01T10:00:00+00:00"
        with (
            patch.object(build, "fetch", side_effect=OSError("secret")),
            patch("builtins.print") as log,
        ):
            with self.assertRaises(TypeError):
                build.collect("secret", {"real": dict(success=prior)})
            payload = build.collect()
        self.assertIsNone(payload["attempts"]["real"]["success"])
        self.assertNotIn("secret", str(log.call_args_list))
        self.assertIn("real", payload["errors"])
        self.assertFalse(payload["series"])


class Analytics(unittest.TestCase):
    def test_dates_and_finite_values(self):
        today = date(2026, 1, 1)
        good = dict(date=str(today), value=5)
        for rows in (
            [good, good],
            [dict(good, date="2025-02-29")],
            [dict(good, date="2026-01-02")],
            [dict(good, value=float("inf"))],
            [dict(good, value=True)],
            [],
        ):
            with self.assertRaises(ValueError):
                analytics.validate(rows, today)

    def test_pair_bounds_and_exact_sum(self):
        for a, b in [(0, 0), (0, 100), (100, 100), (50, 20), (60.1, 81.7)]:
            row = analytics.pair(date.today(), [a, b], [0, 0])
            self.assertEqual(row["value"], sum(row["parts"]))
            self.assertEqual(row["value"], 0.5 * (a + b))
        for ranks in ([10], [None, 40], [-1, 0], [0, 101]):
            with self.assertRaises(ValueError):
                analytics.pair(date.today(), ranks, [])

    def test_cftc_signal_direction_and_no_future(self):
        data = [
            dict(date=str(date(2010, 1, 1) + timedelta(weeks=i)), value=i)
            for i in range(252)
        ]
        falling = [dict(r, value=-r["value"]) for r in data]
        self.assertEqual(analytics.fear(data, falling)[0]["value"], 100)
        self.assertEqual(analytics.fear(falling, data)[0]["value"], 0)
        self.assertEqual(analytics.fear(data, data)[0]["value"], 50)
        self.assertEqual(
            analytics.fear(data, falling[:-1]), analytics.fear(data, falling)[:1]
        )
        self.assertFalse(analytics.fear(data, falling[:-2]))

    def test_stress_release_dates_revisions_and_common_history(self):
        def quarter(i, lag):
            d = date(2010 + i // 4, 1 + i % 4 * 3, 1)
            return dict(date=str(d), value=i, validFrom=str(d + timedelta(days=lag)))

        a = [quarter(i, 40) for i in range(34)]
        b = [quarter(i, 150) for i in range(34)]
        first, second = analytics.stress(a, b)
        self.assertEqual(first["value"], 100)
        self.assertEqual(first["available"], [a[32]["validFrom"], b[32]["validFrom"]])
        self.assertEqual(analytics.stress(a, b[:-1]), [first])
        self.assertEqual(
            analytics.stress(a + [dict(quarter(32, 90), value=-3)], b), [first, second]
        )
        self.assertFalse(analytics.stress(a, b[:-2]))
        self.assertEqual(analytics.stress(a, b[:-1] + [quarter(33, 200)]), [first])
        with self.assertRaises(ValueError):
            analytics.first_editions([a[0], a[0]])

    def test_growth_no_imputation(self):
        rows = [
            dict(date=d, value=v)
            for d, v in [
                ("2020-01-01", 10),
                ("2020-04-01", 0),
                ("2021-01-01", 20),
                ("2021-04-01", 22),
                ("2021-07-01", 24),
            ]
        ]
        self.assertEqual(
            analytics.annual_change(rows), [dict(date="2021-01-01", value=100)]
        )

    def test_fund_flow_guards_and_split(self):
        before = dict(
            fund="X", currency="USD", date="2026-04-01", active=True, shares=100
        )
        after = dict(
            before,
            date="2026-04-02",
            previousTradingDay=before["date"],
            navDate="2026-04-02",
            nav=25,
            shares=200,
            split=2,
        )
        self.assertEqual(analytics.estimated_flow(before, after), 0)
        self.assertEqual(analytics.estimated_flow(before, dict(after, shares=205)), 125)
        for change in (
            dict(fund="Y"),
            dict(currency="JPY"),
            dict(active=False),
            dict(navDate=before["date"]),
            dict(split=None),
            dict(previousTradingDay=None),
        ):
            self.assertIsNone(analytics.estimated_flow(before, dict(after, **change)))


class ClosedInputs(unittest.TestCase):
    def test_public_payload_rejects_unregistered_field(self):
        item = {"date": "2025-01-01", "value": 2, "foreign": 17}
        data = dict(
            series={"real": [item]},
            updated=build.now(),
            attempts={},
            origins={},
            errors=[],
            **build.permissions(),
        )
        with TemporaryDirectory() as dest, self.assertRaises(PermissionError):
            build.write_site(data, Path(dest))

    def test_empty_dependency_list_never_authorizes(self):
        with patch.dict(sources.SOURCES, {"new": []}):
            self.assertFalse(sources.permitted("new"))

    def test_ny_and_market_scope(self):
        sources.authorize(sources.NY + sources.NY_PATHS[1])
        sources.authorize(sources.ARCHIVE)
        with patch.dict(sources.POLICY["ny"], status="Unclear"):
            self.assertFalse(sources.permitted("liq"))
            with self.assertRaises(PermissionError):
                sources.authorize(sources.NY + sources.NY_PATHS[0])

    def test_trailing_archive_day_without_price_and_genuine_duplicate(self):
        csv = "time,PriceUSD\n2020-05-23,12\n2020-05-24,\n"
        extra = [dict(time="2020-05-24T00:00:00Z", PriceUSD="13")]
        with (
            patch.object(build, "fetch", return_value=csv),
            patch.object(build, "coin_extension", return_value=extra),
        ):
            self.assertEqual([r["value"] for r in build.coin_data()["btc"]], [12, 13])
        with self.assertRaises(ValueError):
            build.price_days(extra * 2)
