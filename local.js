// Runs only on local.html. No network providers, analytics or persistent storage.
const localSpecs = [
  [
    "smart",
    "Smart Money Confidence",
    "%",
    "SMART",
    "Konfidenz der als Smart Money klassifizierten Gruppen laut SentimenTrader.",
  ],
  [
    "dumb",
    "Dumb Money Confidence",
    "%",
    "DUMB",
    "Konfidenz der als Dumb Money klassifizierten Gruppen laut SentimenTrader.",
  ],
  [
    "vix",
    "VIX · 30 Tage",
    "Index",
    "VIXCLS",
    "Cboe · annualisierte implizite Volatilität des S&P 500 für 30 Tage.",
  ],
  [
    "vix3m",
    "VIX3M",
    "Index",
    "VIX3M",
    "Cboe · implizite Volatilität über drei Monate.",
  ],
  [
    "vixSlope",
    "VIX3M − VIX",
    "Punkte",
    "VIX3M VIXCLS",
    "Positive Werte zeigen höhere implizite Volatilität über drei Monate als über 30 Tage. Differenz der Indizes, keine Futures-Kurve.",
    (a, b) => a - b,
  ],
  [
    "pc",
    "Put/Call",
    "x",
    "PUTS CALLS",
    "Gehandeltes Put-Volumen geteilt durch Call-Volumen desselben Markts. Ein hoher Quotient kann auf Absicherung hindeuten.",
    (a, b) => (b > 0 ? a / b : null),
  ],
  [
    "aaii",
    "AAII Bull − Bear",
    "PP",
    "BULL BEAR",
    "Anteil optimistischer minus Anteil pessimistischer Befragter in Prozentpunkten. Positive Werte zeigen mehr Optimisten.",
    (a, b) => a - b,
  ],
  [
    "cnn",
    "CNN Fear & Greed",
    "Index",
    "CNN",
    "Aktienmarktsentiment auf der Skala von 0 bis 100. Hohe Werte stehen für Gier.",
  ],
  [
    "naaim",
    "NAAIM Exposure",
    "%",
    "NAAIM",
    "Durchschnittliche gemeldete US-Aktienquote der teilnehmenden Manager. Negative und gehebelte Positionen sind möglich.",
  ],
  [
    "hy",
    "High Yield OAS",
    "BP",
    "BAMLH0A0HYM2",
    "ICE BofA US High Yield. Höhere optionsbereinigte Spreads signalisieren höhere Risikoprämien.",
    (x) => x * 100,
  ],
  [
    "ig",
    "Investment Grade OAS",
    "BP",
    "BAMLC0A0CM",
    "ICE BofA US Corporate. Optionsbereinigter Spread in Basispunkten.",
    (x) => x * 100,
  ],
  [
    "ccc",
    "CCC & Lower − Single-B",
    "BP",
    "BAMLH0A3HYC BAMLH0A2HYB",
    "Differenz der beiden ICE-BofA-Spreads mal 100. Ein Anstieg deutet auf mehr Stress bei schwächeren Schuldnern hin.",
    (a, b) => (a - b) * 100,
  ],
  [
    "move",
    "MOVE",
    "Index",
    "MOVE",
    "ICE · höhere Werte zeigen höhere implizite US-Anleihevolatilität.",
  ],
  [
    "hylqd",
    "High Yield / IG",
    "x",
    "HYG LQD",
    "HYG geteilt durch LQD. Steigende Werte zeigen relative Stärke von High Yield. Duration und Ausschüttungen beachten.",
    (a, b) => a / b,
  ],
  [
    "above50",
    "S&P 500 über 50 Tagen",
    "%",
    "S5FI",
    "Anteil über dem gleitenden 50-Tage-Durchschnitt. Hohe Werte zeigen breite kurzfristige Teilnahme.",
  ],
  [
    "above200",
    "S&P 500 über 200 Tagen",
    "%",
    "S5TH",
    "Anteil über dem gleitenden 200-Tage-Durchschnitt. Hohe Werte zeigen breite langfristige Teilnahme.",
  ],
  [
    "ad",
    "Advance/Decline-Linie",
    "Titel",
    "ADV DEC",
    "Kumulierte Differenz aus gestiegenen und gefallenen Titeln derselben Grundgesamtheit. Ein Anstieg zeigt mehr Gewinner.",
    (a, b) => a - b,
    true,
  ],
  [
    "highlow",
    "Neue Hochs − Tiefs",
    "Titel",
    "HIGHS LOWS",
    "Zahl der neuen 52-Wochen-Hochs minus Tiefs. Positive Werte zeigen mehr neue Hochs.",
    (a, b) => a - b,
  ],
  [
    "equal",
    "Equal Weight / Cap Weight",
    "x",
    "RSP SPY",
    "RSP geteilt durch SPY. Ein Anstieg spricht für stärkere gleichgewichtete Aktien.",
    (a, b) => a / b,
  ],
  [
    "flow",
    "Bitcoin-Spot-ETFs · netto",
    "Mio. USD",
    "BTC_ETF_FLOW",
    "Täglicher Nettofluss aller erfassten Spot-ETFs. Positive Werte bedeuten Zuflüsse.",
  ],
  [
    "sumFlow",
    "Bitcoin-Spot-ETFs · kumuliert",
    "Mio. USD",
    "BTC_ETF_FLOW",
    "Summe der täglichen Nettoflüsse seit dem ersten gelieferten Tag. Enthält keine Kursgewinne.",
    (x) => x,
    true,
  ],
];
const knownFields = new Set(localSpecs.flatMap((s) => s[3].split(" ")));
for (const [id, title, unit, inputs, description] of localSpecs) {
  spec.push([
    id,
    title,
    "Lokal",
    unit,
    null,
    "Eigene CSV",
    description,
    null,
    inputs,
  ]);
}
function parseFiles(files) {
  const columns = new Map();
  for (const file of files) {
    const lines = file.trim().split(/\r?\n/);
    const [dateKey, ...names] = lines
      .shift()
      .toUpperCase()
      .split(",")
      .map((x) => x.trim());
    if (
      !["DATE", "OBSERVATION_DATE"].includes(dateKey) ||
      !names.length ||
      names.some((n) => !knownFields.has(n))
    )
      throw Error("Unbekannte Spalten. Bitte das Format prüfen.");
    const seen = new Set();
    for (const n of names) {
      if (columns.has(n)) throw Error("Spalte mehrfach ausgewählt.");
      columns.set(n, new Map());
    }
    for (const line of lines) {
      const [date, ...cells] = line.split(",").map((x) => x.trim());
      if (!validDate(date) || seen.has(date) || cells.length !== names.length)
        throw Error("Ungültiges oder doppeltes Datum oder fehlende Spalte.");
      seen.add(date);
      cells.forEach((v, i) => {
        const col = names[i],
          value = Number(v);
        if (!v || v === ".") {
          columns.get(col).set(date, null);
          return;
        }
        if (
          !/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(v) ||
          !Number.isFinite(value)
        )
          throw Error("Ungültige Zahl.");
        if (
          ["SMART", "DUMB", "BULL", "BEAR", "CNN", "S5FI", "S5TH"].includes(
            col,
          ) &&
          (value < 0 || value > 100)
        )
          throw Error("Wert außerhalb der Skala 0–100.");
        if (
          ["PUTS", "CALLS", "ADV", "DEC", "HIGHS", "LOWS"].includes(col) &&
          (!Number.isSafeInteger(value) || value < 0)
        )
          throw Error("Anzahl ungültig.");
        if (
          ["RSP", "SPY", "HYG", "LQD", "VIXCLS", "VIX3M", "MOVE"].includes(
            col,
          ) &&
          value <= 0
        )
          throw Error("Kurs oder Volatilität ungültig.");
        columns.get(col).set(date, value);
      });
    }
  }
  const result = {},
    missing = [];
  for (const [
    id,
    title,
    ,
    names,
    ,
    compute = (x) => x,
    cumulative,
  ] of localSpecs) {
    const sources = names.split(" ").map((n) => columns.get(n));
    if (!sources.some(Boolean)) continue;
    if (!sources.every(Boolean)) {
      missing.push(title);
      continue;
    }
    const dates = [
      ...new Set(sources.flatMap((col) => [...col.keys()])),
    ].sort();
    const rows = [];
    let sum = 0;
    for (const date of dates) {
      const args = sources.map((col) => col.get(date));
      if (id === "aaii" && args[0] + args[1] > 100.01)
        throw Error("Bull und Bear ergeben mehr als 100 %.");
      const v = args.every(Number.isFinite) ? compute(...args) : null;
      if (!Number.isFinite(v)) {
        if (cumulative) {
          rows.length = 0;
          break;
        }
        continue;
      }
      sum = cumulative ? sum + v : v;
      if (!Number.isFinite(sum)) throw Error("Summenwert ungültig.");
      rows.push({ date, value: sum });
    }
    if (rows.length) result[id] = rows;
    else missing.push(title);
  }
  return { result, missing };
}
const picker = document.querySelector("#files");
const message = document.querySelector("#status");
const container = document.querySelector("#content");
document.querySelector("#columns").innerHTML = localSpecs
  .map(
    ([, title, unit, names]) =>
      `<p><b>${title}</b> · ${names} · ${names.startsWith("BAML") ? "Spreads in Prozent" : names.includes(" ") && unit === "x" ? "beide Ausgangswerte" : unit === "PP" ? "Anteile in Prozent" : unit}</p>`,
  )
  .join("");
let revision = 0;
function reset() {
  revision++;
  series = {};
  container.replaceChildren();
  document.querySelector("#detailContent").replaceChildren();
  message.textContent = "Keine lokalen Daten geladen.";
}
document.querySelector("#clear").onclick = () => {
  picker.value = "";
  reset();
};
picker.onchange = async () => {
  reset();
  const current = revision;
  try {
    const files = [...picker.files];
    if (files.reduce((n, f) => n + f.size, 0) > 5_000_000)
      throw Error("Maximal 5 MB.");
    const texts = await Promise.all(files.map((f) => f.text()));
    if (current !== revision) return;
    const { result, missing } = parseFiles(texts);
    series = result;
    container.innerHTML = grid(Object.keys(series).map(find));
    message.textContent =
      Object.keys(series).length +
      " Reihen · eigene CSV · kein Live-Abruf" +
      (missing.length
        ? " · Unvollständig oder fehlend: " + missing.join(", ")
        : "");
  } catch (e) {
    if (current === revision)
      message.textContent = "Import fehlgeschlagen · " + e.message;
  }
};
