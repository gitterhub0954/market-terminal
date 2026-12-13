"""Reviewed scope, endpoints and indicator dependencies. No implicit grants."""

import re
from calendar import month_abbr
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import parse_qs, urlsplit, urlencode

VERSION = "0.8.8"
CHECKED = "2026-12-12"
CFTC = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
ARCHIVE = "https://raw.githubusercontent.com/coinmetrics/data/master/csv/btc.csv"
GOV = "https://www.law.cornell.edu/uscode/text/17/105"
BOARD = "https://www.federalreserve.gov/disclaimer.htm"
POLICY = {}
ALL = ("fetch", "store", "process", "derive", "publish")


def register(
    key,
    provider,
    owner,
    url,
    terms,
    license,
    note,
    status="Unclear",
    scope=(),
    limit="Kein Abruf",
    credit=None,
):
    POLICY[key] = dict(
        provider=provider,
        owner=owner,
        url=url,
        terms=terms,
        license=license,
        status=status,
        checked=CHECKED,
        credit=credit or owner,
        permissions={action: action in scope for action in (*ALL, "embed", "display")},
        limits=limit,
        cost=0,
        note=note,
    )


LEGAL = "https://fred.stlouisfed.org/legal/"
DENIED_ASSET_TOKENS = ("stlouisfed.org", "fred:", "fred_api_key", "./data.json")
for key in ("fred", "alfred"):
    register(
        key,
        key.upper(),
        "Federal Reserve Bank of St. Louis und jeweilige Datenlieferanten",
        LEGAL,
        [LEGAL],
        "Additional Terms of Use for the FRED API (l)",
        "Sämtliche Wege gesperrt. Keine Speicherung, Zwischenspeicherung, Archivierung, Integration oder Weitergabe.",
        "Prohibited",
    )

UST = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml"
CURVES = {
    "nominal": dict(us2="BC_2YEAR", us5="BC_5YEAR", us10="BC_10YEAR", us30="BC_30YEAR"),
    "real": dict(real="TC_10YEAR", real5="TC_5YEAR"),
}


def curve_url(job, year):
    prefix = "real_" if job == "real" else ""
    return f"{UST}?data=daily_treasury_{prefix}yield_curve&field_tdr_date_value={year}"


register(
    "treasury",
    "US Treasury · XML",
    "US Department of the Treasury",
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve",
    [
        GOV,
        "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_real_yield_curve",
    ],
    "17 USC §105 · amtliche Zinskurven",
    "Nur eigene Par-Yield- und Real-Par-Yield-Reihen des Treasury aus dem XML-Dienst. Prozent p. a., Geschäftstage. Kein Total Return, keine Empfehlung.",
    "Approved",
    ALL,
    "7 Jahresdateien pro Kurve je Lauf, sequenziell, höchstens ein Retry",
)

BEA = "https://apps.bea.gov/national/Release/TXT/NipaData"
NIPA = {"monthly": BEA + "M.txt", "quarterly": BEA + "Q.txt"}
register(
    "bea",
    "BEA · NIPA",
    "U.S. Bureau of Economic Analysis",
    "https://www.bea.gov/open-data",
    [
        GOV,
        "https://www.bea.gov/help/guidelines-for-citing-bea",
        "https://www.bea.gov/about/policies-and-information/data-dissemination",
    ],
    "17 USC §105 · amtliche NIPA-Aggregate",
    "PCE-Gesamtpreisindex und Kernrate monatlich mit etwa einem Monat Nachlauf. Revidierbar, keine historischen Erststände. Nur amtliche NIPA-Statistik aus dem öffentlichen Textdownload. Eigene Wachstumsraten, keine Billigung durch BEA.",
    "Approved",
    ALL,
    "Je eine Monats- und Quartalsdatei pro Lauf, ein technischer Retry",
)
register(
    "board",
    "Federal Reserve Board",
    "Board of Governors",
    "https://www.federalreserve.gov/releases/",
    [BOARD, GOV],
    "Direktweg ungeklärt",
    "H.4.1, H.10 und CP. Downloadprüfung gescheitert. Keine Ersatzquelle.",
)
register(
    "vintage",
    "Board · historische Veröffentlichungen",
    "Board of Governors",
    "https://www.federalreserve.gov/data.htm",
    [BOARD, GOV],
    "Archiv ungeklärt",
    "SLOOS und Zahlungsverzug. Keine verifizierten ursprünglichen Veröffentlichungsstände.",
)
# Direct government publications, V0.8.3


DTS = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance"
CASH = [
    ("Federal Reserve Account", "close_today_bal", "2005-10-03", "2021-09-30"),
    ("Treasury General Account (TGA)", "close_today_bal", "2021-10-01", "2022-04-15"),
    (
        "Treasury General Account (TGA) Closing Balance",
        "open_today_bal",
        "2022-04-18",
        "9999-12-31",
    ),
]


def cash_url(account):
    return (
        DTS
        + "?"
        + urlencode(
            {
                "filter": "account_type:eq:" + account,
                "fields": "record_date,account_type,open_today_bal,close_today_bal",
                "sort": "record_date",
                "page[size]": 10000,
            }
        )
    )


ETA = "https://oui.doleta.gov/unemploy/wkclaims/report.asp"
RELEASE = "https://www.dol.gov/ui/data.pdf"
FAILURES = "https://api.fdic.gov/banks/failures?filters=FAILDATE%3A%5B2000-01-01%20TO%20%2A%5D&fields=FAILDATE,RESTYPE,FIN&limit=10000"
QBP = "https://www.fdic.gov/quarterly-banking-profile"
QBP_PAGE = r"quarterly-banking-profile-(?:q[1-4]|[1-4]q)-20[0-9]{2}"
QBP_BOOK = r"qbp-time-series-spreadsheets-(?:first|second|third|fourth)-quarter-20[0-9]{2}\.xlsx"


def direct_job(url):
    if url in {cash_url(a[0]) for a in CASH}:
        return "dts"
    if url in (ETA, RELEASE):
        return "eta"
    if url == FAILURES:
        return "failures"
    if url == QBP or (
        url.startswith(QBP + "/")
        and re.fullmatch(QBP_PAGE + "|" + QBP_BOOK, url[len(QBP) + 1 :])
    ):
        return "qbp"


register(
    "dts",
    "FiscalData · DTS",
    "Bureau of the Fiscal Service, U.S. Treasury",
    "https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/operating-cash-balance/",
    ["https://fiscaldata.treasury.gov/api-documentation/"],
    "License and Authorization · freie Weiterverwendung",
    "Nur TGA-Tagesendbestand. Geschäftstäglich, in der Regel am folgenden Geschäftstag. Änderungen und Korrekturen möglich. Keine historische Veröffentlichungsgarantie.",
    "Approved",
    ALL,
    "Drei Abfragen je Lauf, je höchstens ein Retry",
)
register(
    "labor",
    "DOL · ETA-539",
    "U.S. Department of Labor, ETA",
    "https://oui.doleta.gov/unemploy/claims.asp",
    ["https://www.dol.gov/general/aboutdol/copyright", GOV],
    "Public Domain · amtliche Bundesstatistik",
    "Nationale saisonbereinigte Wochenzahlen über XML und amtlichen Wochenbericht (dol.gov/ui/data.pdf). Bei XML-Ausfall nur drei Wochen aus dem Bericht. Erstanträge meist am folgenden Donnerstag, fortlaufende Anträge eine Woche später. Saisonfaktoren und Werte revidierbar. Keine Billigung durch DOL.",
    "Approved",
    ALL,
    "Ein nationaler XML-Bericht und eine Pressemitteilung pro Lauf plus höchstens ein Retry",
)
FDIC_TERMS = [
    "https://www.fdic.gov/about/website-policies",
    "https://www.fdic.gov/data.json",
    GOV,
]
register(
    "qbp",
    "FDIC · Quarterly Banking Profile",
    "Federal Deposit Insurance Corporation",
    QBP,
    FDIC_TERMS,
    "17 USC §105 · amtliche QBP-Aggregate",
    "Nur FDIC-eigene Time Series Spreadsheets. Alle jeweils versicherten Institute, wechselnde Population. Mehrwöchiger Veröffentlichungslag, Quartalswerte revidierbar. Keine Drittgrafiken.",
    "Approved",
    ALL,
    "Zwei Verzeichnisse und eine XLSX pro Lauf, Abstand ≥ 1 s, maximal ein Retry",
)
register(
    "failures",
    "FDIC · BankFind",
    "Federal Deposit Insurance Corporation",
    "https://api.fdic.gov/banks/docs/",
    FDIC_TERMS + ["https://api.fdic.gov/banks/docs/swagger.yaml"],
    "Public Domain · FDIC-Katalog, Bank Failures and Assistance Data",
    "Quartalszählung der Ereignisse ab 2000, ohne Assistance. Ereignismeldungen können nachgetragen werden. Kein genauer historischer Publikationszeitpunkt.",
    "Approved",
    ALL,
    "Eine Abfrage ohne Schlüssel plus maximal ein Retry",
)
register(
    "ofr",
    "OFR Financial Stress Index",
    "Office of Financial Research und kommerzielle Datenlieferanten",
    "https://www.financialresearch.gov/financial-stress-index/",
    ["https://www.financialresearch.gov/legal-notices/"],
    "Status der Weiterverteilung offen",
    "Täglich mit zwei Geschäftstagen Verzögerung, Revisionen möglich. Keine eindeutige gesonderte Freigabe zur Übernahme der aus kommerziellen Daten gebildeten Werte und Beiträge gefunden.",
)
register(
    "h6",
    "Federal Reserve · H.6",
    "Board of Governors",
    "https://www.federalreserve.gov/releases/h6/current/",
    [BOARD, GOV],
    "Direktweg ungeklärt",
    "Monatlich, nach Periodenende. Saisonrevisionen und Umgruppierungen 2020. Direktformate und Bedingungen nicht verifizierbar.",
)
register(
    "h41",
    "Federal Reserve · H.4.1",
    "Board of Governors",
    "https://www.federalreserve.gov/releases/h41/",
    [BOARD, GOV],
    "Direktweg ungeklärt",
    "Mittwochsbestand, üblicherweise Donnerstag veröffentlicht. Direkter Abruf und Bedingungen nicht verifiziert. Korrekturen möglich.",
)


register(
    "bls",
    "BLS · CPS und CES",
    "Bureau of Labor Statistics",
    "https://www.bls.gov/cps/",
    [
        "https://www.bls.gov/developers/termsOfService.htm",
        "https://www.dol.gov/general/aboutdol/copyright",
    ],
    "API-Bedingungen ungeklärt",
    "Monatlich, mit Veröffentlichungslag und Revisionen. Bedingungen der Public Data API nicht verifizierbar. Kein Betrieb.",
)

register(
    "cot",
    "CFTC Public Reporting API",
    "US Commodity Futures Trading Commission",
    CFTC,
    [GOV, "https://dev.socrata.com/docs/app-tokens.html"],
    "US-Bundesstatistik · 17 USC §105",
    "TFF Futures Only. Nur aggregierte amtliche Positionszahlen. Berichtstag vor Veröffentlichung, nachträglich korrigierbar.",
    "Approved",
    ALL,
    "Socrata ohne Token, IP-Drosselung · ein Bericht je Lauf plus ein technischer Retry",
)
register(
    "coin",
    "Coin Metrics Community Archiv",
    "Coin Metrics",
    "https://github.com/coinmetrics/data",
    [
        "https://github.com/coinmetrics/data#license",
        "https://creativecommons.org/licenses/by-nc/4.0/",
    ],
    "CC BY-NC 4.0",
    "Nur nichtkommerziell. BTC, UTC-Tage, gefiltert und um eigene Kennzahlen ergänzt. Archiv kann nachlaufen.",
    "Restricted",
    ALL,
    "1 CSV je Lauf plus maximal ein Retry",
)
register(
    "alt",
    "Alternative.me",
    "Alternative.me",
    "https://api.alternative.me/fng/?limit=0&format=json",
    ["https://alternative.me/crypto/fear-and-greed-index/#api"],
    "API Rules",
    "Direkte Anzeige im Browser, unmittelbar mit Quelle. Keine Speicherung, keine Modellnutzung. Kein CNN-Index.",
    "Restricted",
    ("fetch", "display", "publish"),
    "1 Sitzungscache, 5 min, keine automatische Wiederholung",
)
register(
    "tv",
    "TradingView",
    "TradingView und Datenpartner u. a. Cboe, ICE, Nasdaq, S&P DJI, Börsen und CFD-Anbieter",
    "https://www.tradingview.com/widget/",
    ["https://www.tradingview.com/policies/"],
    "Widget · Attribution §4",
    "Nur offizielle Originaleinbettung mit unveränderter Attribution. Anbieter steuert Symbolfreigabe. Keine Extraktion, Speicherung oder Auswertung.",
    "Restricted",
    ("embed",),
    "Nur Anbieteranzeige je Auswahl",
    "TradingView mit Originalverlinkung",
)

for key, provider, owner, url, terms, reason in [
    (
        "chicago",
        "FRED · NFCI",
        "Federal Reserve Bank of Chicago",
        "https://www.chicagofed.org/research/data/nfci/current-data",
        "https://www.chicagofed.org/utilities/legal-notices",
        "Schriftliche Erlaubnis zur Weiterverteilung fehlt. Einbezogene Drittquellen ungeklärt.",
    ),
    (
        "shiller",
        "DataHub · Shiller",
        "Robert Shiller, S&P DJI und weitere",
        "https://www.econ.yale.edu/~shiller/data.htm",
        "https://github.com/datasets/s-and-p-500#license",
        "ODC-PDDL für Zusammenstellung. Keine eindeutige Freigabe der Ursprungsdaten.",
    ),
    (
        "nyu",
        "NYU Stern",
        "Aswath Damodaran und kommerzielle Datenlieferanten",
        "https://pages.stern.nyu.edu/adamodar/New_Home_Page/datacurrent.html",
        "https://pages.stern.nyu.edu/adamodar/New_Home_Page/datahistory.html#rules",
        "Usage Rules für Analysen klären automatisches Archivieren und Weiterverteilung der Drittinhalte nicht.",
    ),
    (
        "spf",
        "SPF",
        "Philadelphia Fed und Umfrageteilnehmer",
        "https://www.philadelphiafed.org/surveys-and-data/cprof",
        "https://www.philadelphiafed.org/about-us/privacy-notice",
        "Appropriate Use für Forschung klärt automatischen Weitervertrieb nicht.",
    ),
    (
        "brent",
        "FRED · EIA",
        "EIA und Preislieferanten",
        LEGAL,
        "https://www.eia.gov/about/copyrights_reuse.php",
        "Drittanbieterrechte für Brent nicht eindeutig ausgeschlossen.",
    ),
    (
        "sahm",
        "FRED · Sahm",
        "Claudia Sahm",
        LEGAL,
        LEGAL,
        "Keine gesicherte Weiterveröffentlichung fremder Echtzeitstände.",
    ),
    (
        "french",
        "Dartmouth",
        "Fama, French und CRSP",
        "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html",
        None,
        "Copyright-Vermerk und CRSP-Daten, keine Freigabe der öffentlichen historischen Portfolios.",
    ),
    (
        "ice",
        "FRED · ICE",
        "ICE Data Indices / BofA",
        LEGAL,
        "https://www.ice.com/terms-of-use",
        "Keine Rechte zur eigenen Weiterveröffentlichung.",
    ),
    (
        "cboe",
        "Cboe",
        "Cboe Global Markets",
        "https://www.cboe.com/tradable_products/vix/",
        "https://www.cboe.com/terms/",
        "Keine Lizenz zur eigenen Datenübernahme.",
    ),
    (
        "sec",
        "EDGAR",
        "SEC und einreichende Unternehmen",
        "https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets",
        "https://www.sec.gov/privacy",
        "Zugriff blockiert. Einreichungen sind keine pauschal freien Regierungswerke.",
    ),
    (
        "etf",
        "ETF-Anbieter",
        "BlackRock, Fidelity und weitere Emittenten",
        "https://www.ishares.com/us/",
        "https://www.ishares.com/us/terms-and-conditions",
        "Kein freigegebenes, vollständiges NAV- und Anteilspanel mit Splits und historischen Fonds.",
    ),
    (
        "factset",
        "Earnings Insight",
        "FactSet",
        "https://insight.factset.com/",
        "https://www.factset.com/legal",
        "Keine freie Lizenz für Konsenshistorien.",
    ),
    (
        "sp",
        "S&P Global",
        "S&P Dow Jones Indices",
        "https://www.spglobal.com/spdji/en/indices/equity/sp-500/",
        "https://www.spglobal.com/en/terms-of-use",
        "Keine freie Indexlizenz belegt.",
    ),
    (
        "yardeni",
        "Yardeni Research",
        "Yardeni Research",
        "https://yardeni.com/",
        "https://yardeni.com/copyright",
        "Weiterveröffentlichung ohne Zustimmung untersagt.",
    ),
    (
        "ebp",
        "Federal Reserve Research",
        "Gilchrist, Zakrajšek und Bond-Datenanbieter",
        "https://www.federalreserve.gov/econres/notes/feds-notes/updates-to-the-recession-risk-and-the-excess-bond-premium-20161006.html",
        BOARD,
        "Drittinhalte und historische Vintages nicht eindeutig geklärt.",
    ),
    (
        "aaii",
        "AAII",
        "AAII",
        "https://www.aaii.com/sentiment-survey",
        None,
        "Keine Weitergabefreigabe belegt.",
    ),
    (
        "naaim",
        "NAAIM",
        "NAAIM",
        "https://naaim.org/programs/naaim-exposure-index/",
        None,
        "Keine Weitergabefreigabe belegt.",
    ),
    (
        "confidence",
        "SentimenTrader",
        "SentimenTrader",
        "https://sentimentrader.com/dumb-money",
        None,
        "Proprietäre Confidence-Reihe.",
    ),
    (
        "cnn",
        "CNN",
        "CNN und Datenpartner",
        "https://www.cnn.com/markets/fear-and-greed",
        None,
        "Keine freie Weitergabefreigabe belegt.",
    ),
]:
    register(
        key,
        provider,
        owner,
        url,
        [terms] if terms else [],
        "Keine Projektfreigabe",
        reason,
        "Prohibited"
        if key in ("yardeni", "chicago", "brent", "ice", "sahm")
        else "Unclear",
    )

NY = "https://markets.newyorkfed.org/api/"
register(
    "ny",
    "Markets API",
    "Federal Reserve Bank of New York",
    "https://markets.newyorkfed.org/static/docs/markets-api.html",
    ["https://www.newyorkfed.org/privacy/termsofuse"],
    "NY Fed Terms · Permissible Use",
    "Unveränderte amtliche Ergebnisse, Ableitungen ausdrücklich eigene Berechnungen. Bedingungen gelten unverändert, keine Empfehlung.",
    "Restricted",
    ALL,
    "Maximal 1 Anfrage pro Sekunde, maximal 1 technischer Retry",
    "© 2026 Federal Reserve Bank of New York. Content from the New York Fed subject to the Terms of Use at newyorkfed.org.",
)


def allowed(key, action):
    p = POLICY.get(key, {})
    return bool(
        key not in {"fred", "alfred"}
        and "fred" not in p.get("provider", "").lower()
        and "stlouisfed.org" not in p.get("url", "").lower()
        and p.get("status") in ("Approved", "Restricted")
        and p.get("checked")
        and p.get("credit")
        and p.get("terms")
        and p["permissions"].get(action) is True
    )


# GPO distributes individual tables from the CEA's Economic Indicators.
# The publication is a distinct source. No permissions for BLS or Board URLs.
GPO = "https://www.govinfo.gov/content/pkg/"
TABLES = {
    "cps": (11, ["unemp", "unemployed", "participation", "employment"]),
    "ces": (14, ["payrolls"]),
    "hours": (15, ["hours", "wage"]),
    "money": (26, ["m2"]),
}
for key, owner, pages, note in [
    (
        "ceaLabor",
        "U.S. Bureau of Labor Statistics",
        "11, 14, 15",
        "CPS und CES, saisonbereinigt. Stunden und Lohn nur Produktion bzw. ohne Aufsicht. Bevölkerungs- und Benchmarkrevisionen.",
    ),
    (
        "ceaMoney",
        "Board of Governors of the Federal Reserve System",
        "26",
        "M2, saisonbereinigter Monatsdurchschnitt. H.6-Umgruppierung ab Mai 2020. Saisonrevisionen.",
    ),
]:
    register(
        key,
        "GPO · Economic Indicators · S. " + pages,
        owner,
        "https://www.govinfo.gov/help/econi",
        [
            "https://www.govinfo.gov/about/policies",
            "https://www.govinfo.gov/developers",
            "https://www.govinfo.gov/help/econi",
            GOV,
        ],
        "Amtliche US-Statistik · GPO Public Domain & Copyright Notice",
        note
        + " Nur bundeseigene Werte aus CEA-Tabellen. Monatswerte mit Nachlauf, Ausgabe meist im Folgemonat verfügbar. Gemischte Ausgaben, keine Erststände.",
        "Restricted",
        ALL,
        "Kostenfrei. Je Tabelle bis acht Einzel-XLS je Lauf, sequenziell ≥1 s, ein technischer Retry. Keine zugesicherte Quote.",
        owner
        + " via Council of Economic Advisers, Economic Indicators, Joint Economic Committee / U.S. Government Publishing Office. Eigene Verarbeitung.",
    )


def table_url(issue, page):
    package = "ECONI-" + issue
    return f"{GPO}{package}/xls/{package}-Pg{page}.xls"


NY_NOTICE = (
    "The Effective Federal Funds Rate and Secured Overnight Financing Rate data are subject to the Terms of Use posted at newyorkfed.org. "
    "The New York Fed is not responsible for publication of the EFFR and SOFR data by Market Intelligence Terminal, does not sanction or endorse any particular republication, and has no liability for your use. "
    "Market Intelligence Terminal is not affiliated with the New York Fed. The New York Fed does not sanction, endorse, or recommend any products or services offered by Market Intelligence Terminal."
)
POLICY["ny"]["credit"] += " " + NY_NOTICE
POLICY["ny"]["terms"].extend(
    [
        "https://www.newyorkfed.org/markets/reference-rates/sofr",
        "https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates",
    ]
)
POLICY["ny"]["note"] += (
    " EFFR und SOFR mit Verteilung nur als veröffentlichte Referenzdaten. Folgender Geschäftstag, Korrekturen am Veröffentlichungstag möglich. Keine Transaktionseinzelwerte."
)
for key in ("ceaLabor", "ceaMoney", "ny", "bls", "h41", "h6", "board"):
    POLICY[key]["checked"] = "2026-12-13"
for key in ("bls", "board", "h41", "h6"):
    POLICY[key]["note"] += (
        " HTTP 403 im Prüfzugang. Vertragsprüfung des Direktwegs offen. Eigene GPO-Veröffentlichungen separat bewertet."
    )
POLICY["bls"]["terms"].append("https://www.bls.gov/bls/linksite.htm")


NY_PATHS = (
    "rates/unsecured/effr/search.json",
    "rp/results/search.json",
    "rates/secured/sofr/search.json",
)

# id, series, rights group, provider frequency, original unit, scale
DEFINITIONS = {}
for group, frequency, unit, factor, mapping in [
    (
        "treasury",
        "D",
        "Percent",
        1,
        " ".join(f"{k}:{v}" for curve in CURVES.values() for k, v in curve.items()),
    ),
    ("board", "D", "U.S. Dollars to One Euro", 1, "eurusd:DEXUSEU"),
    ("board", "D", "Index Jan 2006=100", 1, "usd:DTWEXBGS"),
    ("board", "D", "Percent", 1, "cpaa:DCPN30 cpa2:RIFSPPNA2P2D30NB"),
    ("h41", "W", "Millions of U.S. Dollars", 0.001, "fedassets:H.4.1"),
    ("dts", "D", "Millions of U.S. Dollars", 0.001, "tga:DTS-I"),
    ("labor", "W", "Number", 1, "claims:InitialClaims/SA continued:ContinuedClaims/SA"),
    ("bls", "M", "Percent", 1, "u6:LNS13327709"),
    (
        "ceaLabor",
        "M",
        "Percent",
        1,
        "unemp:LNS14000000 participation:LNS11300000 employment:LNS12300000",
    ),
    ("ceaLabor", "M", "Thousands", 1, "payrolls:CES0000000001 unemployed:LNS13000000"),
    ("ceaLabor", "M", "Hours", 1, "hours:CES0500000007"),
    ("ceaLabor", "M", "USD/hour", 1, "wage:CES0500000008"),
    ("ceaMoney", "M", "Billions USD", 1, "m2:ECONI-Pg26-M2"),
    ("ny", "D", "Percent", 1, "sofr:SOFR sofr25:SOFR-P25 sofr75:SOFR-P75"),
    ("ny", "D", "Billions USD", 1, "sofrVolume:SOFR-Volume"),
    (
        "qbp",
        "Q",
        "Percent",
        1,
        "fdNC:Noncurrent fdNCO:Net-Charge-Off fdCover:Coverage fdShort:30-89",
    ),
    ("qbp", "Q", "Fraction", 100, "fdCRE:Nonfarm-Nonresidential"),
    ("qbp", "Q", "Millions USD", 0.001, "fdLoans:Total-Loans"),
    ("qbp", "Q", "Institutions", 1, "fdBanks:All-Insured"),
    ("failures", "Q", "Events", 1, "fdFail:FAILURE"),
    ("bea", "M", "Index", 1, "pce:DPCCRG pceAll:DPCERG"),
    ("bea", "Q", "Millions of Dollars SAAR", 0.001, "profits:A055RC adjusted:A551RC"),
    ("vintage", "Q", "Percent", 1, "tight:DRTSCILM late:DRBLACBS"),
]:
    for pair in mapping.split():
        name, code = pair.split(":")
        DEFINITIONS[name] = dict(
            source=group, code=code, freq=frequency, unit=unit, factor=factor
        )

COT_IDS = [
    "cotGap",
    "cotManagers",
    "cotSmall",
    "vixFunds",
    "btcManagers",
    "posAbove10",
    "posAbove40",
    "posNet",
    "posExtremes",
    "tech",
    "financials",
    "industry",
    "energy",
    "health",
    "staples",
    "utilities",
    "positioning",
    "fear",
    "spFunds",
]
COIN_IDS = ["btc", "ratio", "realized", "ma200", "drawdown", "mvrv"]
SOURCES = {k: [v["source"]] for k, v in DEFINITIONS.items()}
SOURCES.update({k: ["cot"] for k in COT_IDS})
SOURCES.update({k: ["coin"] for k in COIN_IDS})
SOURCES.update(
    fed=["ny"],
    rrp=["ny"],
    liq=["h41", "dts", "ny"],
    cpRisk=["board"],
    creditStress=["vintage"],
    adjustedGrowth=["bea"],
    nfci=["chicago"],
    nfcicredit=["chicago"],
    sahm=["sahm"],
    brent=["brent"],
)
SOURCES.update(
    {k: ["treasury"] for k in ["ratevol", "rateBasket", "be5", "be10", "curve"]}
)
JOBS = {
    **{k: list(v) for k, v in CURVES.items()},
    "monthly": ["pce", "pceAll"],
    "quarterly": ["profits", "adjusted"],
    "fed": ["fed"],
    "sofr": ["sofr", "sofr25", "sofr75", "sofrVolume"],
    **{job: ids for job, (_, ids) in TABLES.items()},
    "rrp": ["rrp"],
    "cot": [i for i in COT_IDS if i != "fear"],
    "coin": COIN_IDS,
    "dts": ["tga"],
    "eta": ["claims", "continued"],
    "qbp": ["fdNC", "fdNCO", "fdCover", "fdShort", "fdCRE", "fdLoans", "fdBanks"],
    "failures": ["fdFail"],
}
DERIVED = dict(
    ratevol=["us10"],
    rateBasket=["us2", "us5", "us10", "us30"],
    be10=["us10", "real"],
    be5=["us5", "real5"],
    curve=["us10", "us2"],
    adjustedGrowth=["adjusted"],
    fear=["cotManagers", "vixFunds"],
    claims4=["claims"],
    continued4=["continued"],
    fdGrowth=["fdLoans"],
    fdStress=["fdNCO", "fdCover"],
    tga4=["tga"],
)
for k in ("claims4", "continued4", "fdGrowth", "fdStress", "tga4"):
    SOURCES[k] = SOURCES[DERIVED[k][0]]
MACRO = {
    **{
        k: ["unemp"]
        for k in ("u3mean", "u3gap", "u3change3", "u3change6", "u3change12")
    },
    **{k: ["payrolls"] for k in ("pay1", "pay3", "pay12", "payGain", "payMomentum")},
    "wageYoY": ["wage"],
    "funding": ["sofr", "fed"],
    "dispersion": ["sofr75", "sofr25"],
    "m2Real": ["m2", "pceAll"],
    "m2RealYoY": ["m2", "pceAll"],
    **{k: ["m2"] for k in ("m2YoY", "m2a3", "m2a6", "m2Accel")},
}
DERIVED.update(MACRO)
for key, deps in MACRO.items():
    SOURCES[key] = list(dict.fromkeys(p for d in deps for p in SOURCES[d]))
ORIGINS = {i: j for j, ids in JOBS.items() for i in ids}
ORIGINS.update({i: "derived" for i in DERIVED})

BROWSER = {"tv": ["embed"], "alt": ["fetch", "display", "publish"]}


def permitted(name):
    return (
        name in ORIGINS
        and bool(SOURCES.get(name))
        and all(permitted(i) for i in DERIVED.get(name, ()))
        and all(allowed(k, a) for k in SOURCES[name] for a in ALL)
    )


# Calendar rights cover only the listed release facts. They grant no access
# to other data products from these institutions.
ECB_DATES = "https://www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html"
ECB_TIME = "https://www.ecb.europa.eu/press/govcdec/mopo/html/index.en.html"
BEA_DATES = "https://www.bea.gov/news/schedule/ics/online-calendar-subscription.ics"
register(
    "ecbDates",
    "EZB · Sitzungskalender",
    "European Central Bank",
    ECB_DATES,
    ["https://www.ecb.europa.eu/services/disclaimer/html/index.en.html", ECB_TIME],
    "ECB Copyright · freie Nutzung mit Quelle und Änderungsvermerk",
    "Nur amtlicher zweiter Sitzungstag und dokumentierte Veröffentlichungszeit. Eigene Auswahl und Umrechnung auf Wiener Zeit. Keine Autorenbeiträge oder Logos.",
    "Restricted",
    ALL,
    "Zwei offizielle Seiten pro Lauf, je höchstens ein technischer Retry",
)
register(
    "beaDates",
    "BEA · Release Schedule",
    "U.S. Bureau of Economic Analysis",
    BEA_DATES,
    [
        GOV,
        "https://www.bea.gov/news/schedule",
        "https://www.bea.gov/help/guidelines-for-citing-bea",
    ],
    "17 USC §105 · ausdrücklich angebotenes Kalenderabonnement",
    "Nur Terminangaben eigener nationaler BEA-Veröffentlichungen zu BIP und Personal Income and Outlays. Eigene Auswahl und Zeitzonenumrechnung.",
    "Restricted",
    ALL,
    "Ein ICS-Abruf pro Lauf, höchstens ein technischer Retry",
)

NY_DATES = "https://www.newyorkfed.org/research/calendars/"
EU_DATES = "https://ec.europa.eu/eurostat/o/calendars/eventsJson"
register(
    "nyDates",
    "New York Fed · Economic Indicators Calendar",
    "Federal Reserve Bank of New York",
    NY_DATES + "nationalecon_cal",
    ["https://www.newyorkfed.org/privacy/termsofuse"],
    "New York Fed Terms of Use · automatischer Abruf und Weitergabe unter gleichen Bedingungen",
    "Nur amtliche US-Termine aus dem Kalender, keine verlinkten Drittinhalte. Titel unverändert. Auswahl, Zeitzonenumrechnung und Einordnung durch das Terminal. Vorläufig und jederzeit änderbar.",
    "Restricted",
    ALL,
    "Ein Kalender je benötigtem Monat, maximal drei pro Lauf und je ein technischer Retry",
    "© 2026 Federal Reserve Bank of New York. Content from the New York Fed subject to the Terms of Use at newyorkfed.org.",
)
register(
    "euDates",
    "Eurostat · Release calendar",
    "Europäische Union / Eurostat",
    "https://ec.europa.eu/eurostat/news/release-calendar",
    [
        "https://ec.europa.eu/eurostat/help/copyright-notice",
        "https://creativecommons.org/licenses/by/4.0/",
    ],
    "EU-Wiederverwendung · Eurostat Copyright notice, redaktionelle Inhalte CC BY 4.0",
    "Nur eigene Euroindikatoren (estat). Eigene Auswahl und deutsche Bezeichnungen. Eurostat trägt keine Verantwortung für diese Bearbeitung.",
    "Restricted",
    ALL,
    "Ein JSON-Abruf pro Lauf, höchstens ein technischer Retry",
)
CALENDAR_TYPES = {
    "ecbDates": {"ecb"},
    "beaDates": {"gdp", "pce"},
    "nyDates": {"cpi", "ppi", "jobs", "jolts", "claims"},
    "euDates": {"hicp", "flash", "euJobs", "euGDP"},
}
for key in CALENDAR_TYPES:
    POLICY[key]["checked"] = "2026-12-13"


def calendar_urls(day):
    def midnight(d):
        return datetime.combine(
            d, time.min, tzinfo=ZoneInfo("Europe/Luxembourg")
        ).isoformat()

    end = day + timedelta(days=34)
    months = sorted({(d.year, d.month) for d in (day, day + timedelta(days=15), end)})
    return {
        "ecbDates": [ECB_DATES, ECB_TIME],
        "beaDates": [BEA_DATES],
        "nyDates": [
            NY_DATES + f"i-{month_abbr[m].lower()}{y % 100:02}.html" for y, m in months
        ],
        "euDates": [
            EU_DATES
            + "?"
            + urlencode(
                dict(
                    start=midnight(day), end=midnight(end), timeZone="Europe/Luxembourg"
                )
            )
        ],
    }


def calendar_allowed(key):
    return key in CALENDAR_TYPES and all(allowed(key, action) for action in ALL)


def authorize(url):
    u = urlsplit(url)
    base = u._replace(query="").geturl()
    if (
        "stlouisfed.org" in url.lower()
        or u.scheme != "https"
        or u.fragment
        or u.username
    ):
        raise PermissionError("Blocked route")
    if u.netloc in (
        "www.ecb.europa.eu",
        "www.bea.gov",
        "www.newyorkfed.org",
        "ec.europa.eu",
    ):
        for key, urls in calendar_urls(datetime.now(UTC).date()).items():
            if url in urls and calendar_allowed(key):
                return
    job = direct_job(url)
    if job and all(permitted(i) for i in JOBS[job]):
        return
    for job, link in NIPA.items():
        if url == link and all(permitted(i) for i in JOBS[job]):
            return
    if base == UST:
        year = parse_qs(u.query).get("field_tdr_date_value", [""])[0]
        if (
            len(year) == 4
            and year.isdigit()
            and any(
                url == curve_url(job, year) and all(permitted(i) for i in JOBS[job])
                for job in CURVES
            )
        ):
            return
    if url.startswith(GPO):
        issue = url.removeprefix(GPO + "ECONI-")[:7]
        for page, ids in TABLES.values():
            if (
                re.fullmatch(r"20[2-9]\d-(0[1-9]|1[0-2])", issue)
                and url == table_url(issue, page)
                and all(permitted(i) for i in ids)
            ):
                return
        raise PermissionError("Unreviewed table")
    for i, job in enumerate(("fed", "rrp", "sofr")):
        if base == NY + NY_PATHS[i] and all(permitted(k) for k in JOBS[job]):
            if job == "sofr" and not re.fullmatch(
                r"startDate=20[0-9]{2}-[0-9]{2}-[0-9]{2}&endDate=20[0-9]{2}-[0-9]{2}-[0-9]{2}",
                u.query,
            ):
                raise PermissionError("Unexpected SOFR request")
            return
    if (
        base == COMMUNITY
        and permitted("btc")
        and parse_qs(u.query).get("assets") == ["btc"]
    ):
        return
    if url == ARCHIVE and permitted("btc"):
        return
    if (
        base == CFTC
        or url == "https://publicreporting.cftc.gov/api/views/gpe5-46if.json"
    ) and permitted("cotManagers"):
        return
    raise PermissionError("Unreviewed source or operation")


COMMUNITY = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
register(
    "cmapi",
    "Coin Metrics Community API",
    "Coin Metrics",
    COMMUNITY,
    [
        "https://docs.coinmetrics.io/packages/coin-metrics-community-data",
        "https://creativecommons.org/licenses/by-nc/4.0/",
    ],
    "CC BY-NC 4.0",
    "Nur nichtkommerziell. Lückenergänzung nach dem BTC-Archiv, abgeschlossene UTC-Tage.",
    "Restricted",
    ALL,
    "10 je 6 Sekunden je IP, Projekt höchstens 1 je 0,75 s",
)
for name in COIN_IDS:
    SOURCES[name].append("cmapi")

# Operational metadata of this public repository, no market data or user profiles.
register(
    "actions",
    "GitHub Actions",
    "gitterhub0954 / GitHub",
    "https://api.github.com/repos/gitterhub0954/market-terminal/actions/",
    [
        "https://docs.github.com/en/site-policy/github-terms/github-terms-of-service",
        "https://docs.github.com/en/rest/actions/workflow-jobs",
    ],
    "GitHub REST · öffentliche Workflow-Metadaten",
    "Nur Laufstatus dieses Projekts. Keine Archivierung im Browser.",
    "Restricted",
    ("fetch", "process", "display"),
    "Zwei GET je 15 Minuten und Sitzung, ohne Token. IP-Limit 60/h.",
)
BROWSER["actions"] = ["fetch", "process", "display"]


MODELS = {
    "fdStress": dict(
        version="0.8.3",
        universe="FDIC All Insured Institutions",
        weights=[0.5, 0.5],
        directions=[1, -1],
        frequency="Q",
        priorYears=10,
        minimum=40,
        horizon=None,
        unit="0–100",
    ),
    "fear": dict(
        version="0.8.3",
        universe="TFF 13874A AM / 1170E1 leveraged",
        weights=[0.5, 0.5],
        directions=[1, -1],
        frequency="W",
        priorYears=5,
        minimum=250,
        horizon=None,
        unit="0–100",
    ),
    "creditStress": dict(
        version="0.8.3",
        enabled=False,
        universe="SLOOS / Geschäftskredite · strukturell",
        weights=[0.5, 0.5],
        directions=[1, 1],
        frequency="Q",
        priorYears=10,
        minimum=32,
        horizon=None,
        unit="0–100",
    ),
    "positioning": dict(
        version="0.7.2",
        universe="13874A / 1170E1",
        formula="0.8*(A-B)+0.2*(100-2*V)",
        frequency="W",
        priorYears=5,
        minimum=250,
        horizon=None,
        unit="−100–100",
    ),
    "regime": dict(
        version="0.8.1",
        weights=dict(
            credit=25, liquidity=20, earnings=20, rates=15, breadth=10, sentiment=10
        ),
        horizon=None,
        unit="0–100",
        eligible=["rates"],
    ),
}
