import csv
import io
import re
import zipfile

from europe import stamp
from metrics import metric, obtain, requests, results

flows = ["DSR", "GLI", "TC", "CBTA", "EER", "CBPOL", "SPP"]


def url(flow):
    return "https://data.bis.org/static/bulk/WS_" + flow + "_csv_col.zip"


def archive(flow):
    data = obtain(url(flow), "WS_" + flow)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        files = [f for f in z.infolist() if f.filename.endswith(".csv")]
        if len(files) != 1 or files[0].file_size > 190000000:
            raise ValueError
        with z.open(files[0]) as stream:
            yield from csv.reader(io.TextIOWrapper(stream, encoding="utf-8-sig"))


areas = {"US", "XM", "JP", "CN", "GB"}


def select(flow, r):
    area = r.get("REF_AREA", r.get("BORROWERS_CTY"))
    freq = r["FREQ"]
    if flow == "GLI":
        return (
            r["CURR_DENOM"] in ("USD", "JPY", "EUR")
            and area in ("3P", "4T", "5J")
            and r["BORROWERS_SECTOR"] == "N"
            and r["L_INSTR"] == "B"
            and r["LENDERS_SECTOR"] == "A"
        )
    if area not in areas:
        return False
    if flow == "TC":
        return (
            r["TC_LENDERS"] == "A"
            and r["TC_BORROWERS"] in ("P", "H", "N")
            and r["TC_ADJUST"] == "A"
            and r["UNIT_TYPE"] in ("770", "XDC")
        )
    if flow == "CBTA":
        return freq == "M" and r["UNIT_MEASURE"] in ("XDC", "USD")
    if flow == "EER":
        return freq == "M" and r["EER_BASKET"] == "B"
    if flow == "CBPOL":
        return freq == "M"
    if flow == "SPP":
        return r["UNIT_MEASURE"] == "771"
    return flow == "DSR"


def collect():
    for flow in flows:
        job = "WS_" + flow
        try:
            stream = archive(flow)
            head = next(stream)
            stop = head.index("Series") + 1
            for line in stream:
                row = dict(zip(head[:stop], line))
                if not select(flow, row):
                    continue
                if re.search(r"\b(?:AL)?FRED\b|stlouisfed", str(row), re.IGNORECASE):
                    requests[job]["excluded"] = requests[job].get("excluded", 0) + 1
                    continue
                code = row["Series"]
                if not re.fullmatch(r"[A-Z0-9:_.-]{2,100}", code):
                    raise ValueError
                freq = row["FREQ"]
                pairs = [
                    (stamp(d), v)
                    for d, v in zip(head[stop:], line[stop:])
                    if v.strip()
                    and re.fullmatch({"Q": r"\d{4}-Q\d", "M": r"\d{4}-\d\d"}[freq], d)
                ]
                if not pairs:
                    continue
                unit = {
                    "DSR": "% income",
                    "CBPOL": "% p.a.",
                    "SPP": "% YoY",
                    "EER": "index",
                }.get(flow, row.get("UNIT_MEASURE", ""))
                unit = {
                    "367": "% GDP",
                    "770": "% GDP",
                    "771": "% YoY",
                    "XDC": row.get("CURRENCY"),
                }.get(unit, unit)
                if not re.fullmatch("[A-Za-z% .]{2,16}", unit):
                    raise ValueError
                unit += {"6": " mn", "9": " bn"}.get(row.get("UNIT_MULT"), "")
                bounds = (-100, 10000) if unit in ("% p.a.", "% YoY") else (0, 1e14)
                key = job + "_" + code
                if key in results:
                    raise ValueError
                metric(
                    key,
                    pairs,
                    freq,
                    unit,
                    bounds,
                    group=job,
                    break_info=bool(row.get("BREAKS") or row.get("SUPP_INFO_BREAKS")),
                )
                if flow == "TC" and row["UNIT_TYPE"] == "XDC":
                    values = {d: float(v) for d, v in pairs}
                    rates = []
                    for d, v in values.items():
                        prior = values.get(str(int(d[:4]) - 1) + d[4:])
                        if prior and prior > 0:
                            rates.append((d, 100 * (v / prior - 1)))
                    metric(key + "_YoY", rates, freq, "% YoY", (-100, 10000), group=job)
        except (
            ValueError,
            KeyError,
            TypeError,
            IndexError,
            OSError,
            ArithmeticError,
            csv.Error,
            zipfile.BadZipFile,
            StopIteration,
        ) as e:
            requests[job]["error"] = type(e).__name__
            if getattr(e, "code", None) in (401, 403, 429):
                break
