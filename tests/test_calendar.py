"""Offline calendar and production asset checks. No external requests."""

import base64
import hashlib
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import json
from datetime import UTC, datetime, date
from unittest.mock import patch
import economic_calendar as cal
import sources
import build


class AssetVersions(unittest.TestCase):
    def test_both_entry_points_match_published_bytes(self):
        with TemporaryDirectory() as root:
            site = Path(root)
            build.write_site(
                dict(
                    build.permissions(),
                    updated=build.now(),
                    series={},
                    attempts={},
                    errors=[],
                    origins={},
                ),
                site,
            )
            for name in ("index.html", "local.html"):
                html = (site / name).read_text()
                refs = re.findall(
                    r'(?:src|href)="([^"]+\.(?:js|css))"', Path(name).read_text()
                )
                self.assertIn("style.css", refs)
                self.assertIn("app.js", refs)
                for asset in refs:
                    digest = hashlib.sha256((site / asset).read_bytes()).digest()
                    self.assertIn(
                        f'"{asset}?v={digest.hex()[:20]}" integrity="sha256-{base64.b64encode(digest).decode()}"',
                        html,
                    )
                self.assertEqual(
                    html, build.version_assets(Path(name).read_text(), site)
                )
            original = (site / "index.html").read_text()
            (site / "app.js").write_text("/* changed */")
            self.assertNotEqual(
                original, build.version_assets(Path("index.html").read_text(), site)
            )
            with self.assertRaises(PermissionError):
                build.version_assets('<script src="unknown.js"></script>', site)


class ReleaseMetadata(unittest.TestCase):
    now = datetime(2026, 3, 7, 12, tzinfo=UTC)
    ny = """Economic Indicators Calendar (all Eastern Time)
    PREVIOUS MONTH March 2026 NEXT MONTH
    <td>06<br>Employment Situation (08:30)</td>
    <td>11 <a>Consumer Price Index</a><br/>(08:30) Other (11:00)</td>
    <td>31 <b>JOLTS</b> (10:00)</td>"""
    schedule = """<dt>18/03/2026</dt><dd>Governing Council of the ECB: monetary policy meeting (Day 1)</dd>
    <dt>19/03/2026</dt><dd>Governing Council of the ECB: monetary policy meeting (Day 2)</dd>"""
    rule = "monetary policy decisions are published in a press release at 14:15 CET on the day of the Governing Council monetary policy meeting"
    event = "BEGIN:VEVENT\nSUMMARY:Personal Income and Out\n lays\\, March\nDTSTART;VALUE=DATE-TIME:20260323T123000Z\nEND:VEVENT\n"

    def test_decision_day_and_clock_required(self):
        rows = list(cal.ecb(self.schedule, self.rule))
        self.assertEqual(len(rows), 1)
        self.assertEqual(
            rows[0][1].astimezone(UTC).isoformat(), "2026-03-19T13:15:00+00:00"
        )
        with self.assertRaises(ValueError):
            list(cal.ecb(self.schedule, "press conference 14:45"))

    def test_bea_utc_folding_and_cancellations(self):
        cancelled = self.event.replace("SUMMARY:", "STATUS:CANCELLED\nSUMMARY:")
        state = self.event.replace("Personal Income and Out\n lays", "GDP by State")
        ics = "BEGIN:VCALENDAR\n" + self.event + cancelled + state + "END:VCALENDAR"
        self.assertEqual(
            list(cal.bea(ics)), [("pce", datetime(2026, 3, 23, 12, 30, tzinfo=UTC))]
        )
        with self.assertRaises(ValueError):
            list(cal.bea(ics.replace("123000Z", "123000")))

    def test_us_eu_dst_and_wrong_month(self):
        rows = list(cal.new_york(self.ny, "i-mar26.html"))
        self.assertEqual(
            [dt.astimezone(cal.VIENNA).strftime("%H:%M") for _, dt in rows],
            ["14:30", "13:30", "16:00"],
        )
        with self.assertRaises(ValueError):
            list(cal.new_york(self.ny, "i-apr26.html"))

    def test_eurostat_no_inferred_time_or_third_party(self):
        row = dict(
            title="Inflation (HICP)",
            euroind=True,
            allDay=True,
            euroindAuthor="estat",
            preliminary=False,
            start="2026-03-17T11:00Z",
        )
        data = [
            row,
            dict(row, preliminary=True),
            dict(row, euroindAuthor="other"),
            dict(row, allDay=False),
        ]
        self.assertEqual(
            list(cal.eurostat(json.dumps(data))), [("hicp", date(2026, 3, 17))]
        )

    def test_partial_month_duplicate_failure_and_window(self):
        def fetch(url):
            if url.endswith("i-mar26.html"):
                return self.ny
            if url == sources.BEA_DATES:
                return "BEGIN:VCALENDAR\n" + self.event * 2 + "END:VCALENDAR"
            if url == sources.ECB_DATES:
                return self.schedule
            if url == sources.ECB_TIME:
                return self.rule
            raise OSError()

        data = cal.collect(fetch, self.now)
        cal.validate(data, self.now)
        self.assertEqual(
            data["nyDates"],
            dict(
                state="partial",
                events=[["cpi", "2026-03-11T12:30Z"], ["jolts", "2026-03-31T14:00Z"]],
            ),
        )
        self.assertEqual(data["euDates"], dict(state="error", events=[]))
        self.assertEqual(len(data["beaDates"]["events"]), 1)
        for event in (
            ["ecb", "2026-03-23T12:30Z"],
            ["pce", "2026-03-23T12:30Z"],
            ["gdp", "2026-03-07T12:00Z"],
            ["pce", "2026-05-01T10:00Z"],
            ["gdp", "bad"],
        ):
            data["beaDates"]["events"].append(event)
            with self.assertRaises(ValueError):
                cal.validate(data, self.now)
            data["beaDates"]["events"].pop()

    def test_restricted_routes_and_publication(self):
        urls = sources.calendar_urls(datetime.now(UTC).date())
        for key, links in urls.items():
            for url in links:
                sources.authorize(url)
                with self.assertRaises(PermissionError):
                    sources.authorize(url + "?other=1")
            with patch.dict(sources.POLICY[key]["permissions"], publish=False):
                with self.assertRaises(PermissionError):
                    sources.authorize(links[0])
                calls = []
                data = cal.collect(
                    lambda url: calls.append(url) or "", datetime.now(UTC)
                )
                self.assertNotIn(key, data)
                self.assertNotIn(links[0], calls)
        with TemporaryDirectory() as root:
            with self.assertRaises(PermissionError):
                build.write_site(
                    dict(
                        build.permissions(),
                        updated=build.now(),
                        series={},
                        attempts={},
                        errors=[],
                        origins={},
                        calendar={"fred": {}},
                    ),
                    Path(root),
                )
