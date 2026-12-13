"""Official Economic Indicators worksheets. Only the monthly block of four tables."""

from datetime import date
import re
from urllib.error import HTTPError

from analytics import validate
from economy import lag
from sources import TABLES, table_url


class NotReleased(OSError):
    """No direct workbook available. Never follow a redirect."""


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LABEL = re.compile(r"(?:(20\d\d):\s*)?([A-Za-z]+)\.?(?:\s*[rp])?\.?")
# Job -> (title, units/population, data-column checks, range)
LAYOUT = {
    "cps": (
        "Status of the Labor Force",
        "Thousands of persons 16 years of age",
        {
            "unemp": (14, "Unemployment rate", 0, 100),
            "unemployed": (7, "Unemployment Total", 1, 100000),
            "participation": (12, "Labor force participation rate", 0, 100),
            "employment": (13, "Employment/ population ratio", 0, 100),
        },
    ),
    "ces": (
        "Nonagricultural Employment",
        "Thousands of wage and salary workers",
        {"payrolls": (1, "Total nonagricultural employment", 50000, 300000)},
    ),
    "hours": (
        "Average Weekly Hours, Hourly Earnings, and Weekly Earnings",
        "production or nonsupervisory workers",
        {
            "hours": (1, "Average weekly hours Total private nonagricultural", 10, 70),
            "wage": (
                4,
                "Average gross hourly earnings Total private nonagricultural 1 Current dollars",
                1,
                200,
            ),
        },
    ),
    "money": (
        "Money Stock and Debt Measures",
        "billions of dollars",
        {"m2": (2, "M2 M1 plus", 1000, 100000)},
    ),
}


def clean(x):
    return " ".join(str(x).split())


def parse(sheet, job, issue, today):
    title, unit, columns = LAYOUT[job]
    publisher = (
        "Board of Governors of the Federal Reserve System"
        if job == "money"
        else "Department of Labor (Bureau of Labor Statistics)"
    )
    units = clean(sheet.cell_value(1, 0))
    if (
        not clean(sheet.cell_value(0, 0)).startswith(title)
        or unit not in units
        or "seasonally adjusted" not in units
        or clean(sheet.cell_value(sheet.nrows - 1, 0)).rstrip(".")
        != "Source: " + publisher
    ):
        raise ValueError("Unexpected table, population or attribution")
    for col, expected, _, _ in columns.values():
        header = clean(
            " ".join(
                str(sheet.cell_value(i, col))
                for i in range(2, 4 if job == "cps" else 5)
            )
        )
        if expected not in header:
            raise ValueError("Unrecognized column")
    # Annual December levels can repeat the date of the first monthly row.
    # Require a labelled start followed by a contiguous monthly block.
    dates = []
    for i in range(4, sheet.nrows):
        label = clean(sheet.cell_value(i, 0))
        # Confirmed GPO typo, bounded by the adjacent months in this one edition.
        if (
            job == "ces"
            and issue == date(2025, 12, 1)
            and label == "Juily."
            and clean(sheet.cell_value(i - 1, 0)) == "June."
            and clean(sheet.cell_value(i + 1, 0)) == "Aug."
        ):
            label = "July."
        m = LABEL.fullmatch(label)
        if not m or m[2][:3] not in MONTHS:
            if dates:
                break
            continue
        if not dates and not m[1]:
            continue
        d = date(
            int(m[1]) if m[1] else dates[-1][1].year, MONTHS.index(m[2][:3]) + 1, 1
        )
        if dates and d != lag(dates[-1][1], -1):
            if job == "money" and len(dates) == 1 and dates[0][1].month == 12 and m[1]:
                dates.clear()  # annual December block
            else:
                raise ValueError("Nonconsecutive month")
        dates.append((i, d))
    if (
        not 12 <= len(dates) <= 15
        or dates[-1][1] > issue
        or dates[-1][1] < lag(issue, 2)
        or issue >= today.replace(day=1)
    ):
        raise ValueError("Unexpected issue or monthly range")
    out = {}
    for i, d in dates:
        row = {}
        for key, (col, _, lo, hi) in columns.items():
            value = sheet.cell_value(i, col)
            if isinstance(value, str) and not value.strip(" .…"):
                row[key] = None
                continue
            if type(value) not in (float, int) or not lo <= value <= hi:
                raise ValueError("Invalid unit or observation")
            row[key] = value
        out[d] = row
    return out


def series(fetch, job, today):
    import xlrd

    page, ids = TABLES[job]
    newest = lag(today, 1)
    values = {k: {} for k in ids}
    issues = [date(year, 12, 1) for year in range(newest.year - 6, newest.year)]
    for issue in [*issues, newest]:
        try:
            raw = fetch(table_url(issue.isoformat()[:7], page))
        except (NotReleased, HTTPError) as err:
            if isinstance(err, HTTPError) and err.code != 404:
                raise
            if issue != newest:
                raise
            issue = lag(issue, 1)
            if issue in issues:
                break
            raw = fetch(table_url(issue.isoformat()[:7], page))
        try:
            book = xlrd.open_workbook(file_contents=raw)
            rows = parse(book.sheet_by_index(0), job, issue, today)
        except Exception as e:
            raise ValueError(f"Bad ECONI table {page} {issue}") from e
        for d, row in rows.items():
            for key, value in row.items():
                if value is None:
                    values[key].pop(d, None)
                else:
                    values[key][d] = dict(
                        date=str(d), value=value, issue=str(issue)[:7]
                    )
    return {
        k: validate([v[d] for d in sorted(v)], today, 48) for k, v in values.items()
    }
