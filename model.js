const spec = [
  [
    "btc",
    "Bitcoin",
    "Crypto",
    "USD",
    null,
    "Kryptomarkt",
    "Hohe Volatilität; Preis allein zeigt keine Unterbewertung.",
  ],
  [
    "eurusd",
    "EUR/USD",
    "Markets",
    "USD",
    null,
    "Währung",
    "US-Dollar je Euro am Kassamarkt. Ein höherer Kurs bedeutet einen stärkeren Euro.",
    "DEXUSEU",
  ],
  [
    "nfci",
    "Chicago Fed NFCI",
    "Credit",
    "Index",
    null,
    "Finanzbedingungen",
    "Der National Financial Conditions Index der Chicago Fed erfasst die Finanzbedingungen bis Freitag. Positive Werte zeigen straffere Bedingungen als im historischen Durchschnitt.",
    "NFCI",
  ],
  [
    "nfcicredit",
    "Chicago Fed Credit Subindex",
    "Credit",
    "Index",
    null,
    "Kreditbedingungen",
    "Der Kredit-Teilindex des NFCI misst die Kreditbedingungen bis Freitag. Positive Werte zeigen straffere Bedingungen als im langfristigen Durchschnitt.",
    "NFCICREDIT",
  ],
  [
    "be5",
    "Breakeven-Inflation 5Y",
    "Macro",
    "%",
    null,
    "Inflationserwartung",
    "Marktbasierte Inflationskompensation inklusive Risikoprämien.",
  ],
  [
    "be10",
    "Breakeven-Inflation 10Y",
    "Macro",
    "%",
    null,
    "Inflationserwartung",
    "Marktbasierte Inflationskompensation inklusive Risikoprämien.",
  ],
  [
    "us30",
    "US Treasury 30Y",
    "Macro",
    "%",
    null,
    "Zinsen",
    "Nominale Rendite von US-Staatsanleihen mit konstanter Laufzeit von 30 Jahren.",
    "BC_30YEAR",
  ],
  [
    "sahm",
    "Sahm Rule (real time)",
    "Macro",
    "PP",
    null,
    "Arbeitsmarkt",
    "Anstieg des Dreimonatsmittels der US-Arbeitslosenquote gegenüber seinem Tief der vorangegangenen zwölf Monate. Ab 0,50 Prozentpunkten gilt die Rezessionsschwelle als erreicht.",
    "SAHMREALTIME",
  ],
  [
    "fed",
    "Fed Funds effektiv",
    "Macro",
    "%",
    null,
    "Geldpolitik",
    "Effektiver US-Tagesgeldsatz (Federal Funds), EFFR der New York Fed an Geschäftstagen.",
  ],
  [
    "us2",
    "US Treasury 2Y",
    "Macro",
    "%",
    null,
    "Zinsen",
    "Nominale US-Treasury-Rendite mit konstanter Laufzeit von zwei Jahren. Sie reagiert auf die erwartete Geldpolitik.",
    "BC_2YEAR",
  ],
  [
    "us10",
    "US Treasury 10Y",
    "Macro",
    "%",
    null,
    "Zinsen",
    "Nominale US-Treasury-Rendite mit konstanter Laufzeit von zehn Jahren.",
    "BC_10YEAR",
  ],
  [
    "real",
    "US Realzins 10Y",
    "Macro",
    "%",
    null,
    "Realzinsen",
    "Rendite inflationsindexierter US-Staatsanleihen (TIPS) mit konstanter Laufzeit von zehn Jahren.",
    "TC_10YEAR",
  ],
  [
    "curve",
    "10Y minus 2Y",
    "Macro",
    "PP",
    null,
    "Zinsstruktur",
    "Rendite zehnjähriger abzüglich zweijähriger US-Staatsanleihen in Prozentpunkten. Negative Werte zeigen eine inverse Zinsstruktur.",
  ],
  [
    "pce",
    "Core PCE YoY",
    "Macro",
    "%",
    null,
    "Inflation",
    "Veränderung des saisonbereinigten US-Preisindex für persönliche Konsumausgaben ohne Lebensmittel und Energie gegenüber dem Vorjahresmonat.",
    "DPCCRG",
  ],
  [
    "claims",
    "US-Erstanträge auf Arbeitslosenhilfe",
    "Macro",
    "Anträge",
    null,
    "Arbeitsmarkt",
    "Saisonbereinigte Zahl der Erstanträge auf US-Arbeitslosenhilfe für die Woche bis Samstag.",
    "InitialClaims/SA",
  ],
  [
    "unemp",
    "Arbeitslosenquote U3",
    "Macro",
    "%",
    null,
    "Arbeitsmarkt",
    "Saisonbereinigter Anteil der Arbeitslosen an den zivilen Erwerbspersonen in den USA.",
    "LNS14000000",
  ],
  [
    "liq",
    "Net Liquidity Proxy",
    "Liquidity",
    "Mrd. USD",
    null,
    "Liquidität",
    "Fed-Bilanz am Mittwoch abzüglich TGA-Schlussbestand und ON RRP. Die Stichtage müssen exakt übereinstimmen.",
  ],
  [
    "fedassets",
    "Fed-Bilanz",
    "Liquidity",
    "Mrd. USD",
    null,
    "Zentralbankbilanz",
    "Konsolidierte Bilanzsumme der Federal Reserve am Mittwoch in Milliarden US-Dollar.",
    "H.4.1",
  ],
  [
    "tga",
    "Treasury General Account",
    "Liquidity",
    "Mrd. USD",
    null,
    "Staatskonto",
    "Tagesendbestand des US-Finanzministeriums bei der Fed. DTS Tabelle I, Millionen USD durch 1.000. Ohne übrige Staatskonten.",
    "DTS-I",
  ],
  [
    "rrp",
    "Overnight Reverse Repo",
    "Liquidity",
    "Mrd. USD",
    null,
    "Geldmarkt",
    "Volumen der Übernacht-Reverse-Repos der Fed mit US-Staatsanleihen, in Milliarden US-Dollar.",
  ],
  [
    "usd",
    "Breiter USD-Index",
    "Liquidity",
    "Index",
    null,
    "Dollar",
    "Nominaler, breit handelsgewichteter US-Dollar-Index der Fed. Januar 2006 entspricht 100 Punkten.",
    "DTWEXBGS",
  ],
  [
    "mvrv",
    "MVRV Z-Score ∗",
    "Crypto",
    "Index",
    null,
    "On-Chain",
    "Eigene Näherung. Marktkapitalisierung minus abgeleitete Realized Cap, geteilt durch die laufende Standardabweichung der Marktkapitalisierung seit Datenbeginn (Population, mind. 365 Werte).",
  ],
];
let tab = "Overview",
  series = {},
  selected = "us10",
  range = "3M";
// Keep the existing view keys for charts and source metadata.
const sections = {
  Overview: ["Overview"],
  Calendar: ["Calendar"],
  "Global Macro": ["Macro", "Liquidity", "Credit", "Markets"],
  Equities: ["Internals", "Indices", "Volatility", "Fundamentals", "Rotation"],
  Crypto: ["Crypto"],
  Strategy: ["Strategy"],
  Theses: ["Theses"],
  Research: ["Research", "Data Quality"],
};
const viewNames = {
  Macro: "Konjunktur & Zinsen",
  Liquidity: "Liquidität",
  Credit: "Kredit & Refinanzierung",
  Markets: "Rohstoffe & Devisen",
  Internals: "Positionierung",
  Indices: "Indizes",
  Volatility: "Volatilität",
  Research: "Market Regime",
};
function sectionOf(view) {
  return Object.keys(sections).find((key) => sections[key].includes(view));
}
const fmt = (n, u) =>
  Number(n).toLocaleString("de-AT", {
    maximumFractionDigits:
      u === "Anträge"
        ? 0
        : u === "USD" && Math.abs(n) < 5
          ? 4
          : u === "Bio. USD"
            ? 3
            : 2,
    minimumFractionDigits: 0,
  }) + (u === "Punkte" || u === "Anträge" || u === "Index" ? "" : " " + u);
const esc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
function values(s) {
  return series[s[0]] || [];
}
function segment(a, r) {
  if (!a.length) return a;
  if (r === "Max") return a;
  let days = { "1M": 31, "3M": 93, "1Y": 366, "5Y": 1827 }[r];
  let end = Date.parse(a.at(-1).date);
  return a.filter((x) => Date.parse(x.date) >= end - days * 86400000);
}
function percentile(a, minimum = 30) {
  if (a.length < 2) return null;
  const last = a.at(-1),
    cut = new Date(last.date + "T00:00:00Z");
  cut.setUTCFullYear(cut.getUTCFullYear() - 5);
  const ref = a.slice(0, -1).filter((x) => Date.parse(x.date) >= +cut);
  if (ref.length < minimum) return null;
  let below = 0,
    equal = 0;
  for (const x of ref) {
    if (x.value < last.value) below++;
    else if (x.value === last.value) equal++;
  }
  return {
    p: (100 * (below + equal / 2)) / ref.length,
    n: ref.length,
    start: ref[0].date,
    end: ref.at(-1).date,
  };
}

// Descriptive only: these rankings are not return probabilities or calibrated signals.
const regimeDims = [
  ["credit", "Kreditmarkt", 25],
  ["liquidity", "Liquidität", 20],
  ["earnings", "Unternehmensgewinne", 20],
  ["rates", "Geldpolitik", 15],
  ["breadth", "Marktbreite", 10],
  ["sentiment", "Sentiment", 10],
];
function priorAt(a, t) {
  let lo = 0,
    hi = a.length;
  while (lo < hi) {
    const m = (lo + hi) >> 1;
    if (Date.parse(a[m].date) <= t) lo = m + 1;
    else hi = m;
  }
  return a[lo - 1];
}
function changes(a, days) {
  const ms = 86400000;
  return a.flatMap((x) => {
    const t = Date.parse(x.date) - days * ms,
      b = priorAt(a, t);
    return b && t - Date.parse(b.date) <= 10 * ms
      ? [{ date: x.date, value: x.value - b.value }]
      : [];
  });
}
function regimeModel() {
  const valid = !disabled("real") && receipt("real", snapshot);
  return evaluateRegime(valid ? { real: series.real } : {});
}
function evaluateRegime(inputs) {
  const liq = changes(inputs.liq || [], 91),
    real = inputs.real || [];
  const l = percentile(liq),
    r = percentile(real);
  const out = {};
  const cr = inputs.nfcicredit || [],
    q = percentile(cr);
  if (q && !stale("nfcicredit", cr.at(-1)))
    out.credit = {
      value: 100 - q.p,
      n: q.n,
      date: cr.at(-1).date,
      detail:
        "NFCI Credit (Proxy): " +
        fmt(cr.at(-1).value, "Index") +
        "; Rang P" +
        Math.round(q.p) +
        " (invertiert)",
    };
  if (l && !stale("liq", liq.at(-1)))
    out.liquidity = {
      value: l.p,
      n: l.n,
      date: liq.at(-1).date,
      detail:
        "13-Wochen-Veränderung: " +
        fmt(liq.at(-1).value, "Bio. USD") +
        "; Rang P" +
        Math.round(l.p),
    };
  if (r && !stale("real", real.at(-1)))
    out.rates = {
      value: 100 - r.p,
      n: r.n,
      date: real.at(-1).date,
      detail:
        "10Y-Realzins: " +
        fmt(real.at(-1).value, "%") +
        "; Rang P" +
        Math.round(r.p) +
        " (invertiert)",
    };
  let coverage = 0,
    sum = 0;
  for (const [id, , w] of regimeDims) {
    if (out[id]) {
      coverage += w;
      sum += out[id].value * w;
    }
  }
  return { out, coverage, partial: coverage ? sum / coverage : null };
}
spec.push(
  [
    "brent",
    "Brent Spot",
    "Markets",
    "USD/bbl",
    null,
    "Energie",
    "Europäischer Brent-Rohölpreis am Spotmarkt in US-Dollar je Barrel, zeitverzögert. Steigende Preise können die Inflation erhöhen.",
    "DCOILBRENTEU",
  ],
  [
    "profits",
    "US-Nachsteuergewinne YoY",
    "Fundamentals",
    "%",
    null,
    "Unternehmen",
    "US-Unternehmensgewinne nach Steuern ohne Anpassungen für Vorratsbewertung (IVA) und Kapitalverzehr (CCAdj). Prozentuale Veränderung gegenüber dem Vorjahresquartal. Die BEA-Ausgangswerte in Milliarden US-Dollar sind saisonbereinigt und auf Jahresrate hochgerechnet.",
    "A055RC",
  ],
  [
    "ratevol",
    "10Y-Volatilität",
    "Credit",
    "BP",
    null,
    "MOVE-Ersatz",
    "Realisierte Volatilität der 20 jüngsten Tagesänderungen der 10J-Rendite in Basispunkten, annualisiert (√252). Kein impliziter MOVE-Index.",
    "BC_10YEAR",
  ],
  [
    "ratio",
    "Bitcoin MVRV",
    "Crypto",
    "x",
    null,
    "On-Chain",
    "Marktkapitalisierung geteilt durch Realized Cap. Über 1 liegt der Marktwert über der Bewertung zum letzten Transfer.",
  ],
  [
    "realized",
    "Realized Price ∗",
    "Crypto",
    "USD",
    null,
    "On-Chain",
    "BTC-Kurs geteilt durch MVRV. Eigene Annäherung an die mittlere Kostenbasis der Coins.",
  ],
  [
    "ma200",
    "200-Wochen-Linie",
    "Crypto",
    "USD",
    null,
    "Trend",
    "Durchschnitt der letzten 200 lückenlosen Sonntagsschlusskurse in UTC. Langfristiger Trendfilter.",
  ],
  [
    "drawdown",
    "BTC Drawdown",
    "Crypto",
    "%",
    null,
    "Risiko",
    "Prozentualer Abstand vom höchsten Tagesschluss seit Beginn der verfügbaren Historie.",
  ],
);
const DAY = 86400000;
const frequency = (id) =>
  cotCodes[id] || id === "fear" || ["aaii", "naaim"].includes(id)
    ? "Woche"
    : [
          "profits",
          "tight",
          "late",
          "adjusted",
          "adjustedGrowth",
          "creditStress",
          "fdStress",
          "fdNC",
          "fdNCO",
          "fdCover",
          "fdCRE",
          "fdShort",
          "fdLoans",
          "fdGrowth",
          "fdBanks",
          "fdFail",
        ].includes(id)
      ? "Quartal"
      : [
            "sahm",
            "pce",
            "pceAll",
            ...monthlyMacro,
            "unemp",
            "payrolls",
            "unemployed",
            "participation",
            "u6",
            "m2",
          ].includes(id)
        ? "Monat"
        : [
              "cot",
              "ma200",
              "nfci",
              "nfcicredit",
              "liq",
              "fedassets",
              "claims4",
              "continued",
              "continued4",
              "claims",
            ].includes(id)
          ? "Woche"
          : "Tag";
function validDate(d) {
  return (
    typeof d === "string" &&
    /^\d{4}-\d\d-\d\d$/.test(d) &&
    Date.parse(d) <= Date.now() &&
    new Date(d).toISOString().slice(0, 10) === d
  );
}
function stale(id, row) {
  return (
    !row ||
    Math.floor(Date.now() / DAY) - Date.parse(row.date) / DAY >
      {
        Tag: 7,
        Woche: ["continued", "continued4"].includes(id) ? 21 : 14,
        Monat: 75,
        Quartal: 190,
      }[frequency(id)]
  );
}
function normalize(payload) {
  const result = {};
  for (const [id] of spec) {
    const rows = payload?.series?.[id];
    if (!Array.isArray(rows)) continue;
    const byDate = new Map();
    for (const r of rows)
      if (validDate(r?.date) && Number.isFinite(r.value)) byDate.set(r.date, r);
    if (byDate.size)
      result[id] = [...byDate.values()].sort((a, b) =>
        a.date.localeCompare(b.date),
      );
  }
  if (!Object.keys(result).length) throw Error("Keine gültigen Zeitreihen");
  return result;
}
function changeAt(rows, id, days) {
  const last = rows.at(-1);
  if (!last) return null;
  if (frequency(id) === "Monat") {
    const target = new Date(last.date);
    target.setUTCMonth(
      target.getUTCMonth() - ({ 0: 1, 90: 3, 181: 6, 365: 12 }[days] || 1),
    );
    const prev = rows.find((r) => r.date === target.toISOString().slice(0, 10));
    return prev ? last.value - prev.value : null;
  }
  const target = Date.parse(last.date) - days * DAY;
  if (id.startsWith("fd") && days) {
    const year = Number(last.date.slice(0, 4)) - Math.round(days / 365);
    const prev = rows.find((r) => r.date === year + last.date.slice(4));
    return prev ? last.value - prev.value : null;
  }
  const prev = days ? priorAt(rows, target) : rows.at(-2);
  if (
    !prev ||
    (id.startsWith("fd") &&
      Date.parse(last.date) - Date.parse(prev.date) > 93 * DAY) ||
    (["claims", "continued", "claims4", "continued4"].includes(id) &&
      Date.parse(last.date) - Date.parse(prev.date) !== (days || 7) * DAY) ||
    (cotCodes[id] &&
      Math.abs(target - Date.parse(prev.date) - (days ? 0 : 7 * DAY)) >
        3 * DAY) ||
    (days &&
      target - Date.parse(prev.date) >
        { Tag: 5, Woche: 7, Monat: 32, Quartal: 93 }[frequency(id)] * DAY)
  )
    return null;
  return last.value - prev.value;
}
