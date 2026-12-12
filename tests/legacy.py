"""Historical format regression fixtures. No network or storage."""
import json
import urllib.parse
from datetime import timedelta
from build import TODAY, day, number, point

def fetch(_):
    raise AssertionError("Synthetic fixtures only")

FED = {}
for group, frequency, unit, factor, mapping in [
    (
        "treasury",
        "D",
        "Percent",
        1,
        "us2:DGS2 us5:DGS5 us10:DGS10 us30:DGS30 real:DFII10 real5:DFII5",
    ),
    ("board", "D", "U.S. Dollars to One Euro", 1, "eurusd:DEXUSEU"),
    ("board", "D", "Index Jan 2006=100", 1, "usd:DTWEXBGS"),
    ("board", "D", "Percent", 1, "cpaa:DCPN30 cpa2:RIFSPPNA2P2D30NB"),
    ("board", "W", "Millions of U.S. Dollars", 1e-6, "fedassets:WALCL"),
    ("board", "W", "Millions of U.S. Dollars", 0.001, "tga:WTREGEN"),
    ("labor", "W", "Number", 1, "claims:ICSA"),
    ("labor", "M", "Percent", 1, "unemp:UNRATE"),
    ("bea", "M", "Index 2017=100", 1, "pce:PCEPILFE"),
    ("bea", "Q", "Billions of Dollars", 1, "profits:CP"),
    ("vintage", "Q", "Percent", 1, "tight:DRTSCILM late:DRBLACBS"),
    ("nipa", "Q", "Billions of Dollars", 1, "adjusted:CPATAX"),
]:
    for pair in mapping.split():
        name, code = pair.split(":")
        FED[name] = dict(
            source=group, code=code, freq=frequency, unit=unit, factor=factor
        )

FRED = {k: (r["code"], r["factor"]) for k, r in FED.items()}
FRED["rrp"] = ("RRPONTSYD", 1)
def fred(name, key):
    sid, factor = FRED[name]
    query = urllib.parse.urlencode(
        dict(
            series_id=sid,
            api_key=key,
            file_type="json",
            observation_start=(
                TODAY - timedelta(days=3653 if name == "profits" else 2200)
            ).isoformat(),
            units="pc1" if name in ("pce", "profits") else "lin",
        )
    )
    data = json.loads(
        fetch("fixture?" + query)
    )
    if data.get("count", len(data["observations"])) != len(data["observations"]):
        raise ValueError("Truncated response")
    if "units" in data and data["units"] != (
        "pc1" if name in ("pce", "profits") else "lin"
    ):
        raise ValueError("Unexpected transformation")
    rows = {}
    for row in data["observations"]:
        d, v = day(row["date"]), number(row["value"])
        if d and v is not None:
            if d in rows:
                raise ValueError("Duplicate observation")
            rows[d] = v * factor
        elif "count" in data and (not d or row["value"] != "."):
            raise ValueError("Invalid data")
    if len(rows) < 30:
        raise ValueError("Insufficient history")
    return [point(d, rows[d]) for d in sorted(rows)]


def metadata(name, key):
    entry = FED[name]
    query = urllib.parse.urlencode(
        dict(series_id=entry["code"], api_key=key, file_type="json")
    )
    (row,) = json.loads(fetch("fixture" + "?" + query))["seriess"]
    if (row["id"], row["frequency_short"], row["units"]) != (
        entry["code"],
        entry["freq"],
        entry["unit"],
    ):
        raise ValueError("Unexpected definition")
    if "copyright" in row.get("notes", "").lower():
        raise PermissionError("Terms require review")
    return row["title"]


