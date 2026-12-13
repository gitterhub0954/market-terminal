"""Narrow parsers for national UI claims and FDIC publications."""

import io
from zoneinfo import ZoneInfo
import re
from collections import Counter
from datetime import date, datetime, timedelta
from urllib.parse import urljoin

import sources
from analytics import validate
from economy import lag


def national(xml, today):
    from defusedxml.ElementTree import fromstring, ParseError

    try:
        root = fromstring(xml)
    except ParseError as error:
        raise ValueError("Invalid ETA XML") from error
    if not root.findall("week"):
        raise ValueError("Empty national report")
    if root.tag != "r539cyNational":
        raise ValueError("Wrong geography")
    result = {}
    for key in sources.JOBS["eta"]:
        rows = []
        for week in root.findall("week"):
            d = datetime.strptime(week.findtext("weekEnded"), "%m/%d/%Y").date()
            text = week.findtext(sources.DEFINITIONS[key]["code"]).strip()
            if not text:
                continue
            if d.weekday() != 5 or not re.fullmatch(r"\d{1,3}(?:,\d{3})+", text):
                raise ValueError("Invalid national claims")
            rows.append(dict(date=str(d), value=int(text.replace(",", ""))))
        result[key] = validate(rows, today, 1, (1, 40000000))
    return result


def release(rows, text, today, clock=None):
    """Use only the three dated SA cells in each weekly national table."""
    text = " ".join(text.split())
    stamp = re.search(
        r"EMBARGOED UNTIL 8:30 A\.M\. \(Eastern\) \w+, (\w+ \d+, \d{4})", text
    )
    if not stamp:
        raise ValueError("Unrecognised release stamp")
    pub = datetime.strptime(stamp[1], "%B %d, %Y").date()
    eastern = ZoneInfo("America/New_York")
    if (clock or datetime.now(eastern)) < datetime(
        pub.year, pub.month, pub.day, 8, 30, tzinfo=eastern
    ):
        raise ValueError("Embargoed")
    if pub > today:
        raise ValueError("Future release")
    table = text.split("UNEMPLOYMENT INSURANCE DATA FOR REGULAR STATE PROGRAMS")[1]
    result = {}
    for key, label in (
        ("claims", "Initial Claims"),
        ("continued", "Insured Unemployment"),
    ):
        m = re.search(
            r"WEEK ENDING (\w+ \d+) (\w+ \d+) Change (\w+ \d+) Prior Year\d* "
            + label
            + r" \(SA\) ([\d,]+) ([\d,]+) [+-]?[\d,]+ ([\d,]+)",
            table,
        )
        if not m:
            raise ValueError("Missing weekly release table")
        latest = {r["date"]: r["value"] for r in rows[key]}
        saturday = pub - timedelta(
            days=(pub.weekday() - 5) % 7 + (7 if key == "continued" else 0)
        )
        if latest and max(latest) > str(saturday):
            raise ValueError("Older release")
        for i in range(3):
            day = saturday - timedelta(weeks=i)
            if day.strftime("%B %-d") != m[1 + i]:
                raise ValueError("Unexpected reporting week")
            latest[str(day)] = int(m[i + 4].replace(",", ""))
        result[key] = validate(
            [dict(date=d, value=v) for d, v in sorted(latest.items())],
            today,
            1,
            (1, 40000000),
        )
        result[key][-1]["published"] = str(pub)
    return result


def claims(fetch, today):
    try:
        rows = national(fetch(sources.ETA), today)
    except (ValueError, OSError, AttributeError, TypeError) as error:
        # The independent national weekly release is already explicitly approved.
        print("::warning::ETA history unavailable " + type(error).__name__)
        rows = {"claims": [], "continued": []}
    from pypdf import PdfReader

    try:
        pages = PdfReader(io.BytesIO(fetch(sources.RELEASE))).pages
        text = " ".join(page.extract_text() for page in pages[:5])
        return release(rows, text, today)
    except Exception as e:
        if not rows["claims"]:
            raise ValueError("Both national sources unavailable") from e
        print("::warning::DOL weekly release unavailable, XML only " + type(e).__name__)
        return rows


def failures(data, today):
    if not data["data"] or data["meta"]["total"] != len(data["data"]):
        raise ValueError("Incomplete failure history")
    start = date(2000, 1, 1)
    events = Counter()
    seen = set()
    for item in data["data"]:
        r = item["data"]
        if r["RESTYPE"] == "ASSISTANCE":
            continue
        d = datetime.strptime(r["FAILDATE"], "%m/%d/%Y").date()
        if (
            r["RESTYPE"] != "FAILURE"
            or not start <= d <= today
            or not r["FIN"]
            or r["FIN"] in seen
        ):
            raise ValueError("Invalid failure or duplicate")
        seen.add(r["FIN"])
        events[lag(d, (d.month - 1) % 3)] += 1
    if not events or min(events).year != start.year:
        raise ValueError("Missing historical baseline")
    out = []
    indexed = datetime.fromisoformat(data["meta"]["index"]["createTimestamp"]).date()
    if indexed > today:
        raise ValueError("Future index")
    while lag(start, -3) <= indexed:
        out.append(dict(date=str(start), value=events[start]))
        start = lag(start, -3)
    return out


def qbp(fetch, today):
    pages = {}
    for link in re.findall(r'href="([^"#]+)"', fetch(sources.QBP)):
        url = urljoin(sources.QBP, link)
        if sources.direct_job(url) != "qbp":
            continue
        name = url.split("/")[-1]
        if re.fullmatch(sources.QBP_PAGE, name):
            pages[int(name[-4:]), int(name.split("-")[-2].strip("q"))] = url
    year, q = max(pages)
    page = pages[year, q]
    word = ("first", "second", "third", "fourth")[q - 1]
    book = f"{sources.QBP}/qbp-time-series-spreadsheets-{word}-quarter-{year}.xlsx"
    if book not in {
        urljoin(page, h) for h in re.findall(r'href="([^"]+)"', fetch(page))
    }:
        raise ValueError("No matching official workbook")
    return quarterly(fetch(book), today, f"{year}Q{q}")


def quarterly(raw, today, latest):
    from openpyxl import load_workbook

    try:
        with io.BytesIO(raw) as stream:
            wb = load_workbook(stream, data_only=True, read_only=True, keep_links=False)

            def sheet(key, n):
                return [None, *wb[key].iter_rows(max_row=n, values_only=True)]

            ratios = sheet("Ratios by CB vs. NCB", 152)
            balance = sheet("Balance Sheet", 90)
            loans = sheet("Loan Performance", 183)
            wb.close()
    except Exception as e:
        raise ValueError("Invalid banking profile") from e
    groups = {
        "fdBanks": (7, "Number of Institutions Reporting"),
        "fdNCO": (112, "Quarterly Annualized Net Charge-Off Rate"),
        "fdNC": (128, "Percent of Loans and Leases Noncurrent"),
        "fdShort": (136, "Percent of Loans and Leases 30-89 Days Past Due"),
        "fdCover": (
            152,
            "Loss Allowance to Noncurrent Loans and Leases (Coverage Ratio)",
        ),
    }
    for n, label in groups.values():
        if (
            ratios[n][1].strip() != "All Insured Institutions"
            or ratios[n - 5][1].strip() != label
        ):
            raise ValueError("Unexpected population or metric")
    for row, label in [
        (balance[5], "(Amounts in $ Millions)"),
        (balance[34], "Total loans and leases"),
        (loans[177], "Real Estate Loans Secured by Nonfarm Nonresidential Properties"),
        (loans[183], "Noncurrent rate"),
    ]:
        if row[1].strip() != label:
            raise ValueError("Wrong QBP row")
    out = {k: [] for k in sources.JOBS["qbp"]}
    for col, period in enumerate(balance[6]):
        if not period or col < 2:
            continue
        if not re.fullmatch(r"\d{4}Q[1-4]", period):
            raise ValueError("Invalid quarter")
        if period < "2000Q1":
            continue
        d = date(int(period[:4]), int(period[-1]) * 3 - 2, 1)
        if lag(d, -3) > today or any(
            row[col] != period
            for row in [loans[5], *(ratios[n - 3] for n, _ in groups.values())]
        ):
            raise ValueError("Period mismatch")
        if period == latest:
            verify_balance(
                balance[8][col],
                ratios[7][col],
                balance[34][col],
                balance[89][col],
                balance[90][col],
                balance[35][col],
                ratios[128][col],
                ratios[152][col],
            )
        values = {key: ratios[n][col] for key, (n, _) in groups.items()}
        values.update(fdCRE=loans[183][col], fdLoans=balance[34][col])
        for key, v in values.items():
            if v in ("N/A", None):
                continue
            out[key].append(
                dict(date=str(d), value=v * sources.DEFINITIONS[key]["factor"])
            )
    if latest != max(filter(None, balance[6][2:])):
        raise ValueError("Wrong edition")
    for k, rows in out.items():
        validate(
            rows,
            today,
            40,
            {
                "fdBanks": (1, 50000),
                "fdCover": (0, 2000),
                "fdLoans": (1, 100000),
                "fdNCO": (-100, 100),
            }.get(k, (0, 100)),
        )
    return out


def verify_balance(
    count, reporters, total, past_due, nonaccrual, reserves, noncurrent, coverage
):
    """Check latest industry percentages against same-edition aggregate dollar amounts."""
    nc = past_due + nonaccrual
    if (
        count != reporters
        or min(total, nc, reporters) <= 0
        or min(past_due, nonaccrual, reserves) < 0
        or abs(100 * nc / total - noncurrent) > 0.001
        or abs(100 * reserves / nc - coverage) > 0.01
    ):
        raise ValueError("Denominator mismatch")
