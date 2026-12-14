"""Verify the frozen audit locally, optionally against GitHub check metadata."""

import csv
import re
import sys
from collections import Counter
from pathlib import Path

from read_run import read

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import sources


def table(name):
    with (here / (name + ".csv")).open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    assert all(None not in row and None not in row.values() for row in rows)
    out = {row["id"]: row for row in rows}
    assert len(out) == len(rows)
    return out


def verify(github=False):
    inventory = table("SOURCE_REGISTRY")
    coverage = table("DATA_COVERAGE")
    quality = table("QUALITY_REPORT")
    assert inventory.keys() == coverage.keys()
    assert sources.SOURCES.keys() <= inventory.keys()
    assert sources.ORIGINS.keys() <= quality.keys()
    profiles = {p for row in inventory.values() for p in row["source"].split("|") if p}
    assert sources.POLICY.keys() <= profiles
    assert {
        k
        for k, r in inventory.items()
        if r["technical"] not in ("skipped", "display only")
    } == quality.keys()
    for k, row in inventory.items():
        assert row["status"] == coverage[k]["status"]
        if k not in quality:
            continue
        assert row["automated"] in ("yes", "terms") and row["statistics_backtest"] in (
            "yes",
            "terms",
        )
        assert row["terms"] and row["credit"] and "stlouisfed" not in row["route"]
        assert coverage[k]["observations"] == quality[k]["observations"]
        if int(coverage[k]["observations"]):
            assert coverage[k]["first"] <= coverage[k]["last"]
            assert row["status"] in ("APPROVED", "RESTRICTED")
        else:
            assert row["status"] in ("TECHNICALLY_BLOCKED", "UNAVAILABLE")
    for doc in here.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
            if not link.startswith("https://"):
                assert (here / link.split("#")[0]).exists(), link
    if github:
        checked = set()
        for run in {row["run"] for row in quality.values()}:
            for job in read(run.rsplit("/", 1)[1]):
                for k, r in job["results"].items():
                    if quality[k]["run"] != run:
                        continue
                    assert k not in checked
                    checked.add(k)
                    for col, key in [
                        ("observations", "n"),
                        ("first", "first"),
                        ("last", "last"),
                        ("frequency", "f"),
                        ("unit", "u"),
                    ]:
                        assert coverage[k][col] == str(r.get(key, "")), (k, col)
                    for col in [
                        "dup",
                        "gaps",
                        "bad",
                        "invalid",
                        "flags",
                        "null",
                        "revisions",
                        "ohlc_bad",
                        "bars",
                    ]:
                        assert quality[k][col] == str(r.get(col, "")), (k, col)
        assert checked == quality.keys()
    print(
        len(profiles),
        len(inventory),
        len(quality),
        Counter(r["status"] for r in inventory.values()),
    )


if __name__ == "__main__":
    verify("--github" in sys.argv)
