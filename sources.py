"""Reviewed scope, endpoints and indicator dependencies. No implicit grants."""

from urllib.parse import parse_qs, urlsplit

VERSION = "0.8.1"
CHECKED = "2026-12-12"
FRED = "https://api.stlouisfed.org/fred/series"
CFTC = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
ARCHIVE = "https://raw.githubusercontent.com/coinmetrics/data/master/csv/btc.csv"
API = "https://fred.stlouisfed.org/docs/api/terms_of_use.html"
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


for key, owner, url, terms, note in [
    (
        "board",
        "Federal Reserve Board",
        "https://www.federalreserve.gov/releases/",
        BOARD,
        "H.4.1, H.10 und CP. Nur amtliche Aggregate. Wochenmittel WTREGEN und Mittwochstand WALCL unterscheiden sich.",
    ),
    (
        "treasury",
        "US Treasury / Federal Reserve Board",
        "https://home.treasury.gov/resource-center/data-chart-center/interest-rates",
        BOARD,
        "H.15 Renditen konstanter Laufzeit. Geschäftstage, kein Total Return.",
    ),
    (
        "bea",
        "Bureau of Economic Analysis",
        "https://www.bea.gov/data/income-saving/corporate-profits",
        GOV,
        "NIPA und Core PCE, revidierbar. CP ohne IVA und CCAdj.",
    ),
    (
        "labor",
        "US Department of Labor / BLS",
        "https://www.bls.gov/cps/",
        "https://www.dol.gov/general/aboutdol/copyright",
        "Saisonbereinigte Arbeitslosenquote und Erstanträge, revidierbar.",
    ),
    (
        "vintage",
        "Federal Reserve Board",
        "https://www.federalreserve.gov/data.htm",
        BOARD,
        "SLOOS und Zahlungsverzug. Gültigkeit auf Tagesbasis, keine Uhrzeiten.",
    ),
    (
        "nipa",
        "Bureau of Economic Analysis",
        "https://www.bea.gov/data/income-saving/corporate-profits",
        GOV,
        "CPATAX mit IVA und CCAdj, saisonbereinigte Jahresrate, Gültigkeit in ALFRED.",
    ),
]:
    service = "ALFRED" if key in ("vintage", "nipa") else "FRED"
    register(
        key,
        service,
        owner,
        url,
        [terms, GOV, API, "https://fred.stlouisfed.org/legal/"],
        "US-Bundesstatistik · Public Domain / API Terms",
        note + " Nur benannte amtliche Reihen ohne Copyright-Vermerk.",
        "Restricted",
        ALL,
        "API-Key serverseitig · ≤ 90 Anfragen/min gesamt, bei 429 Stopp",
        owner + " via " + service + ", Federal Reserve Bank of St. Louis",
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
    "Socrata ohne Token, IP-Drosselung · maximal ein Bericht je 10 h plus ein technischer Retry",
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
        "https://fred.stlouisfed.org/series/DCOILBRENTEU",
        "https://www.eia.gov/about/copyrights_reuse.php",
        "Drittanbieterrechte für Brent nicht eindeutig ausgeschlossen.",
    ),
    (
        "sahm",
        "FRED · Sahm",
        "Claudia Sahm",
        "https://fred.stlouisfed.org/series/SAHMREALTIME",
        API,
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
        "https://fred.stlouisfed.org/series/BAMLH0A0HYM2",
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
        "Prohibited" if key in ("yardeni", "chicago") else "Unclear",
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
        p.get("status") in ("Approved", "Restricted")
        and p.get("checked")
        and p.get("credit")
        and p.get("terms")
        and p["permissions"].get(action) is True
    )


NY_PATHS = ("rates/unsecured/effr/search.json", "rp/results/search.json")

# id, series, rights group, provider frequency, original unit, scale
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
SOURCES = {k: [v["source"]] for k, v in FED.items()}
SOURCES.update({k: ["cot"] for k in COT_IDS})
SOURCES.update({k: ["coin"] for k in COIN_IDS})
SOURCES.update(
    fed=["ny"],
    rrp=["ny"],
    liq=["board", "ny"],
    cpRisk=["board"],
    creditStress=["vintage"],
    adjustedGrowth=["nipa"],
    nfci=["chicago"],
    nfcicredit=["chicago"],
    sahm=["sahm"],
    brent=["brent"],
)
SOURCES.update(
    {k: ["treasury"] for k in ["ratevol", "rateBasket", "be5", "be10", "curve"]}
)
VINTAGES = ("tight", "late", "adjusted")
BROWSER = {"tv": ["embed"], "alt": ["fetch", "display", "publish"]}


def permitted(name):
    return bool(SOURCES.get(name)) and all(
        allowed(k, a) for k in SOURCES[name] for a in ALL
    )


def authorize(url):
    u = urlsplit(url)
    base = u._replace(query="").geturl()
    if base in (FRED, FRED + "/observations"):
        sid = parse_qs(u.query).get("series_id")
        if any(sid == [v["code"]] and permitted(k) for k, v in FED.items()):
            return
    if base in [NY + p for p in NY_PATHS] and permitted("rrp"):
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
    "fear": dict(
        version=VERSION,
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
        version=VERSION,
        universe="DRTSCILM / DRBLACBS",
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
        eligible=["liquidity", "rates"],
    ),
}
