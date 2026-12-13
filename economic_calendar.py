"""Isolated release metadata. Never import provider text, forecasts or quotes."""

import json
import re
from datetime import UTC, datetime, timedelta
from html import unescape
from http.client import HTTPException
from zoneinfo import ZoneInfo

import sources

VIENNA = ZoneInfo("Europe/Vienna")
WINDOW = timedelta(days=33)  # 30 days plus a buffer for the next builds.


def ecb(schedule, publication):
    time = re.search(
        r"monetary policy decisions are published in a press release at (\d\d:\d\d) (?:CET|CEST) on the day of the Governing Council monetary policy meeting",
        plain(publication),
    )
    if not time:
        raise ValueError("Unconfirmed ECB announcement time")
    meetings = re.findall(
        r"<dt>\s*(\d\d/\d\d/\d{4})\s*</dt>\s*<dd>\s*Governing Council of the ECB: monetary policy meeting[^<]*?\(Day 2\)",
        schedule,
    )
    for date in meetings:
        event = datetime.strptime(date + " " + time[1], "%d/%m/%Y %H:%M")
        yield "ecb", event.replace(tzinfo=ZoneInfo("Europe/Berlin"))


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]*>", " ", html)).split())


def bea(ics):
    # BEA publishes absolute UTC times. Never assume a fixed US offset.
    lines = re.sub(r"\r?\n[ \t]", "", ics).replace("\r", "")
    if "BEGIN:VCALENDAR" not in lines or "END:VCALENDAR" not in lines:
        raise ValueError("Invalid calendar")
    for item in re.findall(r"BEGIN:VEVENT\n(.*?)\nEND:VEVENT", lines, re.S):
        if re.search(r"^STATUS:(?:CANCELLED|TENTATIVE)$", item, re.M | re.I):
            continue
        name = re.search(r"^SUMMARY:(.+)$", item, re.M)
        if not name:
            continue
        title = name[1].replace("\\,", ",")
        if title.startswith("Personal Income and Outlays,"):
            code = "pce"
        elif re.match(r"^(?:GDP|Gross Domestic Product)(?:,| \()", title):
            code = "gdp"
        else:
            continue
        stamp = re.search(r"^DTSTART(?:;VALUE=DATE-TIME)?:(\d{8}T\d{6}Z)$", item, re.M)
        if not stamp or re.search(r"^(?:RRULE|RECURRENCE-ID)[:;]", item, re.M):
            raise ValueError("Unsupported BEA date")
        yield code, datetime.strptime(stamp[1], "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)


US = {
    "Employment Situation": "jobs",
    "Consumer Price Index": "cpi",
    "JOLTS": "jolts",
    "Initial Claims": "claims",
    "Producer Price Index (PPI)": "ppi",
}
EU = {
    "Inflation (HICP)": "hicp",
    "Flash estimate inflation euro area": "flash",
    "Unemployment": "euJobs",
    "Preliminary flash estimate GDP - EU and euro area": "euGDP",
    "Flash estimate GDP and employment - EU and euro area": "euGDP",
    "GDP main aggregates and employment - update": "euGDP",
}


def new_york(html, url):
    text = plain(html)
    month = re.search(r"PREVIOUS MONTH (\w+ \d{4}) NEXT MONTH", text)
    if (
        not month
        or "(all Eastern Time)" not in text
        or "Economic Indicators Calendar" not in text
    ):
        raise ValueError("Invalid NY calendar")
    base = datetime.strptime(month[1], "%B %Y").replace(
        tzinfo=ZoneInfo("America/New_York")
    )
    if not url.endswith(base.strftime("i-%b%y.html").lower()):
        raise ValueError("Unexpected month")
    pattern = r"\b(" + "|".join(map(re.escape, US)) + r") \(((?:08|09|10|11):\d\d)\)"
    for cell in re.findall(r"<td\b[^>]*>(.*?)</td>", html, re.I | re.S):
        value = plain(cell)
        day = re.match(r"^(\d\d)\b", value)
        if day:
            for title, clock in re.findall(pattern, value):
                h, m = map(int, clock.split(":"))
                yield US[title], base.replace(day=int(day[1]), hour=h, minute=m)


def eurostat(payload):
    rows = json.loads(payload)
    if not isinstance(rows, list) or not any(
        r.get("euroindAuthor") == "estat" for r in rows
    ):
        raise ValueError("Invalid release calendar")
    for row in rows:
        code = EU.get(row.get("title"))
        if (
            code
            and row.get("euroind") is True
            and row.get("euroindAuthor") == "estat"
            and row.get("preliminary") is False
        ):
            # An all-day start is a date marker, not a confirmed release time.
            if row.get("allDay") is True:
                yield code, datetime.strptime(row["start"], "%Y-%m-%dT%H:%MZ").date()


def in_window(stamp, now):
    if len(stamp) == 10:
        return (
            now.astimezone(VIENNA).date()
            < datetime.strptime(stamp, "%Y-%m-%d").date()
            <= (now + WINDOW).astimezone(VIENNA).date()
        )
    return (
        now
        < datetime.strptime(stamp, "%Y-%m-%dT%H:%MZ").replace(tzinfo=UTC)
        <= now + WINDOW
    )


def collect(fetch, now):
    result = {}
    for key, urls in sources.calendar_urls(now.date()).items():
        if not sources.calendar_allowed(key):
            continue
        events = set()
        failures = 0
        groups = [[url] for url in urls] if key == "nyDates" else [urls]
        for group in groups:
            try:
                payload = fetch(group[0])
                if key == "nyDates":
                    rows = list(new_york(payload, group[0]))
                elif key == "ecbDates":
                    rows = list(ecb(payload, fetch(group[1])))
                elif key == "beaDates":
                    rows = list(bea(payload))
                elif key == "euDates":
                    rows = list(eurostat(payload))
                else:
                    raise PermissionError("Unknown provider")
                if key != "euDates" and not rows:
                    raise ValueError("Missing announcements")
                if key in ("ecbDates", "beaDates") and not any(
                    dt > now for _, dt in rows
                ):
                    raise ValueError("Outdated calendar")
                for code, dt in rows:
                    stamp = (
                        dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%MZ")
                        if isinstance(dt, datetime)
                        else dt.isoformat()
                    )
                    if in_window(stamp, now):
                        events.add((stamp, code))
            except (
                OSError,
                HTTPException,
                ValueError,
                TypeError,
                KeyError,
                AttributeError,
            ) as exc:
                print(f"Calendar {key}: {type(exc).__name__}")
                failures += 1
        state = "error" if failures == len(groups) else "partial" if failures else "ok"
        result[key] = dict(
            state=state, events=[[code, stamp] for stamp, code in sorted(events)]
        )
    return result


def validate(result, now):
    if set(result) != {
        k for k in sources.CALENDAR_TYPES if sources.calendar_allowed(k)
    }:
        raise PermissionError("Unregistered calendar")
    for key, feed in result.items():
        state = feed.get("state")
        if (
            set(feed) != {"state", "events"}
            or not isinstance(feed["events"], list)
            or state not in ("ok", "partial", "error")
            or (state == "partial" and key != "nyDates")
            or (state == "error" and feed["events"])
        ):
            raise ValueError("Invalid calendar receipt")
        seen = set()
        for code, stamp in feed["events"]:
            fmt = r"\d{4}-\d\d-\d\d" + ("" if key == "euDates" else r"T\d\d:\d\dZ")
            if (
                code not in sources.CALENDAR_TYPES[key]
                or not re.fullmatch(fmt, stamp)
                or not in_window(stamp, now)
                or (code, stamp) in seen
            ):
                raise ValueError("Invalid release")
            seen.add((code, stamp))
