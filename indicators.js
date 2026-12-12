// Adapt provider metadata to the shared spec, cards and historical charts.
const cotCodes = {
  cotManagers: "13874A",
  cotSmall: "13874A",
  positioning: "13874A, 1170E1",
  cotGap: "13874A",
  vixFunds: "1170E1",
  btcManagers: "133741",
  staples: "138748",
  energy: "138749",
  financials: "13874C",
  utilities: "13874J",
  tech: "13874I",
  health: "13874E",
  industry: "13874F",
};
const positionBasket = ["posAbove10", "posAbove40", "posNet", "posExtremes"];
for (const key of positionBasket)
  cotCodes[key] = "13874A, 209742, 124603, 33874A";
const sectors = {
  tech: "Technologie",
  financials: "Finanzen",
  industry: "Industrie",
  energy: "Energie",
  health: "Gesundheit",
  staples: "Basiskonsum",
  utilities: "Versorger",
};
const proxyText =
  "Grundlage sind die Nettoanteile der Asset Manager am Open Interest in vier Futures (S&P 500, Nasdaq 100, DJIA und S&P MidCap 400). Alle vier Berichte müssen vorliegen. Keine Messung einzelner Aktien.";
const netText =
  "Long minus Short in Prozent des gesamten Open Interest. Sicherungsgeschäfte können das Vorzeichen beeinflussen.";
spec.push(
  [
    "us5",
    "US Treasury 5Y",
    "Macro",
    "%",
    null,
    "Zinsen",
    "Nominale US-Treasury-Rendite mit konstanter Laufzeit von fünf Jahren.",
    "DGS5",
  ],
  [
    "cpaa",
    "Commercial Paper · AA",
    "Credit",
    "%",
    null,
    "30 Tage",
    "Zinssatz für unbesicherte Geldmarktpapiere von Nichtfinanzunternehmen mit hoher kurzfristiger Bonität.",
    "DCPN30",
  ],
  [
    "cpa2",
    "Commercial Paper · A2/P2",
    "Credit",
    "%",
    null,
    "30 Tage",
    "Zinssatz für 30-tägige Geldmarktpapiere von Nichtfinanzunternehmen der zweiten kurzfristigen Bonitätsstufe.",
    "RIFSPPNA2P2D30NB",
  ],
  [
    "cpRisk",
    "Kreditproxy · A2/P2 − AA",
    "Credit",
    "BP",
    null,
    "Kreditproxy",
    "30-Tage-Commercial-Paper von US-Nichtfinanzunternehmen. Zins A2/P2 minus AA am selben Tag, mal 100. Höhere Werte deuten auf mehr kurzfristigen Kreditstress hin. Andere Laufzeit und Bonität als bei HY-, IG- oder CCC-Anleihen, ohne Optionsbereinigung.",
  ],
  [
    "rateBasket",
    "Zinsvolatilität · 4 Laufzeiten",
    "Credit",
    "BP",
    null,
    "MOVE-Proxy",
    "Mittel der realisierten, annualisierten Schwankungen der US-Renditen für 2, 5, 10 und 30 Jahre. Jeweils Stichprobenstreuung der letzten 20 Tagesänderungen in BP × √252 an gemeinsamen Beobachtungstagen. Höher bedeutet mehr realisierte Schwankung. MOVE verwendet Optionspreise und andere Gewichte.",
  ],
  [
    "positioning",
    "Positioning Composite",
    "Internals",
    "Punkte",
    null,
    "Experimentell",
    "Fünfjahresränge der CFTC-Nettoanteile für E-mini S&P 500 und VIX-Futures. Kein Bestandteil des Regime-Scores.",
  ],
  [
    "cotGap",
    "CFTC · Rangdifferenz",
    "Internals",
    "Rangpkt.",
    null,
    "Positionierungsproxy",
    "E-mini S&P 500. Rang der Asset Manager minus Rang der nicht meldepflichtigen Positionen. Jeweils Nettoanteil am Open Interest im Vergleich zu den vorherigen fünf Jahren, mindestens 250 gemeinsame Werte, Gleichstände zählen halb. Positive Werte bedeuten relativ stärkere Positionierung der Asset Manager gegenüber der eigenen Historie. Kein SentimenTrader-Index.",
  ],
  [
    "cotManagers",
    "Asset Manager · S&P 500",
    "Internals",
    "%",
    null,
    "Exposure-Proxy",
    "Asset Manager und institutionelle Anleger im E-mini S&P 500. " +
      netText +
      " Misst Futures statt der in NAAIM befragten Portfolioquoten.",
  ],
  [
    "cotSmall",
    "Nicht meldepflichtig · S&P 500",
    "Internals",
    "%",
    null,
    "Sentiment-Proxy",
    "Restpositionen im E-mini S&P 500 unterhalb der Meldegrenzen. " +
      netText +
      " Diese Gruppe ist keine Stichprobe von AAII-Privatanlegern.",
  ],
  [
    "vixFunds",
    "VIX-Futures · Leveraged Funds",
    "Internals",
    "%",
    null,
    "Volatilitätspositionen",
    "Positionierung der Leveraged Funds über VIX-Futures-Laufzeiten hinweg. " +
      netText +
      " Ein Anstieg zeigt mehr Netto-Long-Positionierung. Daraus lässt sich weder ein VIX-Stand noch eine Terminkurve ablesen.",
  ],
  [
    "btcManagers",
    "CME Bitcoin · Asset Manager",
    "Crypto",
    "%",
    null,
    "Futures-Positionierung",
    "Asset Manager in regulären CME-Bitcoin-Futures, ohne Micro-Kontrakte. " +
      netText +
      " Auch Basisgeschäfte sind enthalten. Aus Positionen lassen sich keine Spot-ETF-Zuflüsse ableiten.",
  ],
  ...[10, 40].map((n) => [
    "posAbove" + n,
    "Über " + n + " Wochen · Positionen",
    "Internals",
    "%",
    null,
    "Positionsbreite",
    "Anteil der vier Kontrakte über ihrem eigenen " +
      n +
      "-Wochen-Mittel einschließlich der Berichtswoche. Ein hoher Anteil zeigt breite institutionelle Positionierung. " +
      proxyText,
  ]),
  [
    "posNet",
    "Zunahmen − Abnahmen",
    "Internals",
    "Kontrakte",
    null,
    "Positionsbreite",
    "Anzahl der Indexfutures mit steigendem abzüglich jener mit sinkendem Nettoanteil über vier Wochen. Positive Werte zeigen breitere Zunahmen. Keine kumulierte Advance/Decline-Linie. " +
      proxyText,
  ],
  [
    "posExtremes",
    "Neue Hochs − Tiefs",
    "Internals",
    "Kontrakte",
    null,
    "Positionsbreite",
    "Neue Hochs minus neue Tiefs der Positionierung gegenüber 52 vorangehenden Wochen. Gleichstände zählen nicht. Positive Werte zeigen mehr neue Hochs. " +
      proxyText,
  ],
  ...Object.entries(sectors).map(([id, name]) => [
    id,
    name + " · 4W",
    "Rotation",
    "PP",
    null,
    "CFTC · Sektorproxy",
    "Veränderung des Nettoanteils der Asset Manager (Long minus Short relativ zum Open Interest) im S&P-Sektorfuture über vier Wochen. Positiv bedeutet eine Verschiebung in Richtung Long. Erfordert fünf aufeinanderfolgende Wochenberichte. Misst Positionierung, keine Kursrendite.",
  ]),
);
function newSource(id) {
  if (["fed", "rrp"].includes(id))
    return (
      '<a href="https://markets.newyorkfed.org/static/docs/markets-api.html">New York Fed · ' +
      (id === "fed"
        ? "Effective Federal Funds Rate"
        : "Reverse Repo Operations · Overnight") +
      "</a>"
    );
  if (["curve", "be5", "be10"].includes(id))
    return (
      "Eigene Differenz · H.15 via FRED · " +
      { curve: "DGS10 − DGS2", be5: "DGS5 − DFII5", be10: "DGS10 − DFII10" }[id]
    );
  if (id === "adjustedGrowth")
    return "BEA · CPATAX via ALFRED, eigene Berechnung";

  if (cotCodes[id])
    return `<a href="https://publicreporting.cftc.gov/d/gpe5-46if">CFTC · TFF Futures Only</a> · ${cotCodes[id]} · Positionsstichtag, Veröffentlichung später. Ausfälle bleiben Lücken.`;
  if (id === "cpRisk")
    return "Federal Reserve Board via FRED · RIFSPPNA2P2D30NB und DCPN30";
  if (id === "rateBasket")
    return "Federal Reserve Board via FRED · DGS2, DGS5, DGS10 und DGS30";
}
function sectorGrid() {
  const ids = Object.keys(sectors);
  const recent = ids.map((id) => series[id]?.at(-1)).filter(Boolean);
  const latest = recent
    .map((r) => r.date)
    .sort()
    .at(-1);
  function score(id) {
    const row = series[id]?.at(-1);
    return row && row.date === latest ? row.value : -Infinity;
  }
  ids.sort((a, b) => score(b) - score(a));
  return `<h2>Sektorrotation · CFTC-Proxy</h2><p class="muted">Veränderung der Positionierung über vier Wochen, keine Renditen. ${latest ? latest + " · " + recent.filter((r) => r.date === latest).length + "/7 Sektoren mit gleichem Stichtag. Abweichende Stände folgen am Ende." : "Keine Daten."}</p>${grid(ids.map(find))}`;
}

cotCodes.spFunds = "13874A";
spec.push(
  [
    "spFunds",
    "Leveraged Funds · S&P 500",
    "Internals",
    "%",
    null,
    "CFTC",
    netText,
  ],
  [
    "real5",
    "US Realzins 5Y",
    "Macro",
    "%",
    null,
    "Zinsen",
    "Inflationsindexierte US-Staatsanleihen, fünf Jahre konstante Laufzeit.",
    "DFII5",
  ],
  [
    "tight",
    "Straffere Kreditstandards",
    "Credit",
    "%",
    null,
    "SLOOS",
    "Nettoprozent der US-Banken mit strengeren Standards für Unternehmenskredite an mittlere und große Firmen. Negative Werte zeigen Lockerungen.",
    "DRTSCILM",
  ],
  [
    "late",
    "Zahlungsverzug · Geschäftskredite",
    "Credit",
    "%",
    null,
    "Banken",
    "Anteil überfälliger Geschäftskredite aller US-Geschäftsbanken. Saisonbereinigt.",
    "DRBLACBS",
  ],
  [
    "adjusted",
    "Nachsteuergewinne mit IVA und CCAdj",
    "Fundamentals",
    "Mrd. USD",
    null,
    "BEA",
    "US-Unternehmensgewinne nach Steuern mit Vorratsbewertungs- und Kapitalverzehranpassung. Saisonbereinigte Jahresrate.",
    "CPATAX",
  ],
  [
    "adjustedGrowth",
    "Gewinnwachstum mit Anpassungen",
    "Fundamentals",
    "%",
    null,
    "BEA",
    "CPATAX im Vergleich zum Vorjahresquartal, aktueller Datenstand.",
  ],
  [
    "fear",
    "Market Fear & Greed",
    "Internals",
    "Punkte",
    null,
    "Experiment",
    "Risikobereitschaft aus zwei CFTC-Märkten.",
  ],
  [
    "creditStress",
    "Credit Stress Composite",
    "Credit",
    "Punkte",
    null,
    "Experiment",
    "Erste gemeinsame ALFRED-Stände je Quartal.",
  ],
);
