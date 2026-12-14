"""Provider-authored aggregates only. No fallback or implicit joins."""

import csv
import io
import json
import re
from datetime import date

from metrics import metric, obtain

ecb = {
    **{
        "fx" + c: ("EXR/D." + c + ".EUR.SP00.A", c + "/EUR")
        for c in ["USD", "JPY", "GBP", "CNY", "CHF"]
    },
    **{
        "M" + n: ("BSI/M.U2.Y.V.M" + n + "0.X.1.U2.2300.Z01.E", "EUR mn SA")
        for n in "123"
    },
    "assets": ("ILM/W.U2.C.T000000.Z5.Z01", "EUR mn"),
    "deposit": ("FM/D.U2.EUR.4F.KR.DFR.LEV", "% p.a."),
    "mro": ("FM/D.U2.EUR.4F.KR.MRR_FR.LEV", "% p.a."),
}
eu = {
    "output": ("sts_inpr_m", "s_adj=SCA&unit=I21&nace_r2=B-D&indic_bt=PRD", "2021=100"),
    "retail": (
        "sts_trtu_m",
        "s_adj=SCA&unit=I21&nace_r2=G47&indic_bt=VOL_SLS",
        "2021=100",
    ),
    "housing": ("prc_hpi_q", "purchase=TOTAL&unit=I15_Q", "2015=100"),
    "jobs": ("une_rt_m", "s_adj=SA&unit=PC_ACT&sex=T&age=TOTAL", "%"),
    "gdp": ("namq_10_gdp", "s_adj=SCA&unit=CLV_PCH_PRE&na_item=B1GQ", "% q/q"),
    "hicp": ("prc_hicp_midx", "coicop=CP00&unit=I15", "2015=100"),
    "hicp26": ("prc_hicp_minr", "coicop18=TOTAL&unit=I25", "2025=100"),
    "confidence": ("ei_bsco_m", "s_adj=SA&indic=BS-CSMCI&unit=BAL", "balance pp"),
    "industry": ("ei_bsin_m_r2", "s_adj=SA&indic=BS-ICI&unit=BAL", "balance pp"),
    **{
        name: ("ei_bsin_m_r2", f"s_adj=SA&indic={code}&unit=BAL", "balance pp")
        for name, code in [
            ("orders", "BS-IOB"),
            ("employmentOutlook", "BS-IEME"),
            ("pricesOutlook", "BS-ISPE"),
        ]
    },
    "construction": (
        "sts_copr_m",
        "s_adj=SCA&unit=I21&indic_bt=PRD&nace_r2=F",
        "2021=100",
    ),
}
urls = {
    k: "https://data-api.ecb.europa.eu/service/data/" + v[0] + "?format=csvdata"
    for k, v in ecb.items()
}
urls.update(
    {
        k: "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
        + v[0]
        + "?lang=EN&geo=EU27_2020&"
        + v[1]
        for k, v in eu.items()
    }
)


def stamp(t):
    if re.fullmatch(r"\d{4}-Q[1-4]", t):
        return f"{t[:4]}-{int(t[-1]) * 3 - 2:02d}-01"
    if "-W" in t:
        return str(date.fromisoformat(t + "-5"))
    return t + "-01" if len(t) == 7 else t


def collect():
    cross = {}
    for k, url in urls.items():
        name = "ECB_" + k if k in ecb else "EU_" + k
        unit = (ecb.get(k) or eu[k])[-1]
        f = "M"
        if k in ["housing", "gdp"]:
            f = "Q"
        if k in ecb:
            f = {"D": "B", "M": "M", "W": "W"}[ecb[k][0].split("/")[1][0]]
        if k in ("deposit", "mro"):
            f = "D"
        try:
            body = obtain(url, name)
            if k in ecb:
                rows = list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))
                if not rows or any(
                    r["KEY"] != ecb[k][0].replace("/", ".") for r in rows
                ):
                    raise ValueError
                pairs = [(stamp(r["TIME_PERIOD"]), r["OBS_VALUE"]) for r in rows]
                scale = rows[0].get("UNIT_MULT", "")
                if not re.fullmatch(r"-?\d{1,2}", scale):
                    scale = None
                if k in ("fxJPY", "fxUSD"):
                    cross[k] = dict(pairs)
                extra = {
                    "scale": scale,
                    "marked": sum(r.get("OBS_STATUS") not in ("A", None) for r in rows),
                }
            else:
                data = json.loads(body)
                if (
                    data["class"] != "dataset"
                    or data["id"][-1] != "time"
                    or any(n != 1 for n in data["size"][:-1])
                ):
                    raise ValueError
                values = data["value"]
                pairs = [
                    (stamp(t), values.get(str(i)))
                    for t, i in data["dimension"]["time"]["category"]["index"].items()
                ]
                extra = {"marked": len(data.get("status", {}))}
            bounds = (-100, 100) if "%" in unit or "balance" in unit else (0, 1e12)
            metric(name, pairs, f, unit, bounds, **extra)
        except (
            ValueError,
            KeyError,
            TypeError,
            IndexError,
            OSError,
            ArithmeticError,
            csv.Error,
        ) as e:
            metric(name, [], f, unit, error=type(e).__name__)
    a, b = cross.get("fxJPY", {}), cross.get("fxUSD", {})
    metric(
        "ECB_cross",
        [
            (d, float(a[d]) / float(b[d]))
            for d in a.keys() & b.keys()
            if a[d] and b[d] and float(b[d]) > 0
        ],
        "B",
        "JPY/USD",
        (0, 10000),
        group="derived",
    )
