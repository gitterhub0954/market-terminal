"""Offline regression for the direct-source boundary and public artifacts."""

import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import build
import sources


class Compliance(unittest.TestCase):
    def test_denial_precedes_network_and_survives_accidental_grants(self):
        for key in ("fred", "alfred"):
            with patch.dict(
                sources.POLICY[key],
                status="Approved",
                permissions=dict.fromkeys(sources.ALL, True),
            ):
                for action in sources.ALL:
                    self.assertFalse(sources.allowed(key, action))
        with patch("urllib.request.build_opener") as client:
            for path in (
                "api.stlouisfed.org/fred/series?series_id=DGS2",
                "api.stlouisfed.org/fred/series/observations?realtime_start=2000-01-01",
                "alfred.stlouisfed.org/graph/alfredgraph.csv",
                "fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2",
                "fred.stlouisfed.org@home.treasury.gov/",
                "home.treasury.gov/resource-center/other",
            ):
                with self.assertRaises(PermissionError):
                    build.fetch("https://" + path)
            with self.assertRaises(PermissionError):
                build.NoRedirect().redirect_request(
                    None, None, 302, "", {}, sources.LEGAL
                )
            client.assert_not_called()

    def test_disabled_dependencies(self):
        for name in "eurusd usd liq fedassets cpaa cpa2 cpRisk u6 tight late creditStress nfcicredit".split():
            self.assertFalse(sources.permitted(name), name)
        for provider, ids in [
            (
                "ceaLabor",
                "unemp participation payrolls unemployed employment hours wage",
            ),
            ("ceaMoney", "m2 m2Real m2YoY"),
        ]:
            with patch.dict(sources.POLICY[provider], status="Unclear"):
                for name in ids.split():
                    self.assertFalse(sources.permitted(name), name)
        with patch.dict(sources.POLICY["treasury"], status="Unclear"):
            for name in "be10 real us10 rateBasket curve be5 ratevol".split():
                self.assertFalse(sources.permitted(name))
            with self.assertRaises(PermissionError):
                sources.authorize(sources.curve_url("real", 2026))
        self.assertEqual(sources.MODELS["regime"]["eligible"], ["rates"])
        self.assertFalse(sources.MODELS["creditStress"]["enabled"])

    def test_no_fallback_to_cache_or_old_credentials(self):
        with (
            patch("pathlib.Path.read_text", side_effect=AssertionError),
            patch("build.fetch", side_effect=OSError),
            patch("builtins.print"),
        ):
            data = build.collect()
        self.assertEqual(data["series"], {})
        self.assertNotIn("editions", data)
        self.assertEqual(set(data["errors"]), set(sources.JOBS))
        self.assertEqual(data["origins"], {})
        self.assertFalse(
            any(j.get("cached") or j["success"] for j in data["attempts"].values())
        )

    def test_artifacts(self):
        wf = Path(".github/workflows/update.yml").read_text()
        for text in (
            "FRED_API_KEY",
            "actions/cache",
            ".observations",
            "_site/",
            "audit.json",
            "data.json",
        ):
            self.assertNotIn(text, wf)
        self.assertIn("path: _site_direct", wf)
        for file in (*build.ASSETS, "build.py", "fundamentals.py", "positioning.py"):
            content = Path(file).read_text().lower()
            for word in (
                "fred:",
                "api.stlouisfed.org",
                "alfred.stlouisfed.org",
                "fred_api_key",
                "./data.json",
                "localstorage",
                "caches.open",
            ):
                self.assertNotIn(word, content, file)
        self.assertNotIn("fundamentals.js", build.ASSETS)

    def test_blocked_static_input_never_reaches_pages(self):
        data = dict(
            **build.permissions(),
            updated=build.now(),
            series={},
            errors=[],
            origins={},
            attempts={},
        )
        for token in ("FRED:HY", "https://alfred.stlouisfed.org/", "./data.json"):
            with (
                TemporaryDirectory() as root,
                patch("pathlib.Path.read_text", return_value=token),
            ):
                with self.assertRaises(PermissionError):
                    build.write_site(data, Path(root))
                self.assertFalse(list(Path(root).iterdir()))

    def test_publication_requires_job_and_origin(self):
        now = build.now()
        rows = [dict(date="2025-01-02", value=1), dict(date="2025-01-03", value=2)]
        base = dict(
            **build.permissions(),
            updated=now,
            series=dict(real=rows),
            errors=[],
            origins=dict(real="real"),
            attempts=dict(
                real=dict(ids=["real", "real5"], attempt=now, success=now, error=None)
            ),
        )
        with TemporaryDirectory() as root:
            site = Path(root)
            for extra in [
                dict(origins=dict(real="alfred")),
                dict(schema="legacy"),
                dict(attempts={}),
                dict(editions=dict(real=rows)),
                dict(cache={}),
                dict(errors=["fred"]),
                dict(origins=dict(real="derived")),
                dict(
                    series=dict(real=rows, liq=rows),
                    origins=dict(real="real", liq="derived"),
                ),
                dict(series=dict(be10=rows), origins=dict(be10="derived")),
                dict(series=dict(real=[dict(r, validFrom=r["date"]) for r in rows])),
            ]:
                with self.assertRaises((PermissionError, ValueError)):
                    build.write_site(dict(base, **extra), site)
            poisoned = build.permissions()
            poisoned["ids"]["real"] = ["fred"]
            with self.assertRaises(PermissionError):
                build.write_site(dict(base, **poisoned), site)
            self.assertEqual(sources.SOURCES["real"], ["treasury"])
            for key in ("cached", "vintage", "rows"):
                other = deepcopy(base)
                other["attempts"]["real"][key] = True
                with self.assertRaises(PermissionError):
                    build.write_site(other, site)
            self.assertEqual(list(site.iterdir()), [])
            build.write_site(base, site)
            self.assertTrue((site / "direct-v1.json").exists())
            (site / "data.json").touch()
            with self.assertRaises(PermissionError):
                build.write_site(base, site)


class DirectSources(unittest.TestCase):
    def test_treasury_fields(self):
        xml = '<feed xmlns="http://www.w3.org/2005/Atom"><entry><content><properties><NEW_DATE>2024-01-02T00:00:00</NEW_DATE><TC_5YEAR>0</TC_5YEAR><TC_10YEAR>-1.2</TC_10YEAR></properties></content></entry></feed>'
        r = build.treasury_year(xml, "real", 2024)
        self.assertEqual(r["real"][0]["value"], -1.2)
        self.assertEqual(r["real5"][0]["value"], 0)
        for bad in (
            xml.replace("TC_", "BC_"),
            xml.replace("2024", "2023"),
            xml.replace("-1.2", "NaN"),
            xml.replace("</feed>", '<link rel="next"/></feed>'),
            "<html>",
            "<feed/>",
        ):
            with self.assertRaises((KeyError, ValueError)):
                build.treasury_year(bad, "real", 2024)

    def test_nipa_separate_adjustments_scaling_and_dates(self):
        text = "%SeriesCode,Period,Value\n" + "\n".join(
            f'{code},{year}Q{q},"{x:,}"'
            for year in range(build.TODAY.year - 12, build.TODAY.year)
            for q in range(1, 5)
            for code, x in [
                ("A055RC", 1000 * (year - build.TODAY.year + 13)),
                ("A551RC", 5400),
            ]
        )
        with patch.object(build, "fetch", return_value=text):
            out = build.nipa("quarterly")
        self.assertEqual(out["profits"][0]["value"], 100)
        self.assertEqual(out["adjusted"][0]["value"], 5.4)
        self.assertTrue(out["profits"][0]["date"].endswith("-01-01"))
        self.assertEqual(set(out["adjusted"][0]), {"date", "value"})
        for bad in (
            text.replace("Q1", "Q5"),
            text.replace("A551RC", "A055RC"),
            text.replace("Value", "Other"),
            "<html>",
        ):
            with (
                patch.object(build, "fetch", return_value=bad),
                self.assertRaises(ValueError),
            ):
                build.nipa("quarterly")

    def test_core_pce_no_gap_filling(self):
        start = build.TODAY.year - 6
        text = "%SeriesCode,Period,Value\n" + "\n".join(
            f"DPCCRG,{start + i // 12}M{i % 12 + 1:02},{100 + i}"
            for i in range(60)
            if i != 1
        )
        with patch.object(build, "fetch", return_value=text):
            rows = build.nipa("monthly")["pce"]
        self.assertAlmostEqual(rows[0]["value"], 12)
        self.assertTrue(rows[1]["date"].endswith("-03-01"))
