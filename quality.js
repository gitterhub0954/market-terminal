// One row per economic series or distinct comparison. Repeated cards are not feeds.
let snapshot = {};
const OK = "Aktuell",
  OLD = "Veraltet",
  FAIL = "Abruffehler",
  PART = "Unvollständig",
  OFF = "Aufgrund von Nutzungsrechten deaktiviert",
  OPEN = "Nicht angebunden",
  EXTERNAL = "Externe Anzeige nicht verifiziert",
  STATIC = "Statische Arbeitshypothese";
function licensed(key, rights, data = snapshot) {
  const p = data.sources?.[key];
  return (
    !!p?.checked &&
    !!p.credit &&
    ["Restricted", "Approved"].includes(p.status) &&
    rights.every((k) => p.permissions[k] === true)
  );
}
function browserAllowed(key) {
  const ops = snapshot.browser?.[key];
  return (
    !!ops?.length &&
    licensed(key, ops) &&
    (key !== "alt" ||
      snapshot.sources.alt.url ===
        "https://api.alternative.me/fng/?limit=0&format=json")
  );
}
// Independent client allowlist. A legacy registry cannot authorize itself.
const directJobs = {
  dts: ["tga"],
  eta: ["claims", "continued"],
  failures: ["fdFail"],
  qbp: ["fdNC", "fdNCO", "fdCover", "fdShort", "fdCRE", "fdLoans", "fdBanks"],
  nominal: ["us2", "us5", "us10", "us30"],
  real: ["real", "real5"],
  monthly: ["pce", "pceAll"],
  quarterly: ["profits", "adjusted"],
  cps: ["unemp", "unemployed", "participation", "employment"],
  ces: ["payrolls"],
  hours: ["hours", "wage"],
  money: ["m2"],
  sofr: ["sofr", "sofr25", "sofr75", "sofrVolume"],
  fed: ["fed"],
  rrp: ["rrp"],
  cot: [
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
    "spFunds",
  ],
  coin: ["btc", "ratio", "realized", "ma200", "drawdown", "mvrv"],
};
const jobProviders = {
  dts: "dts",
  eta: "labor",
  qbp: "qbp",
  failures: "failures",
  nominal: "treasury",
  real: "treasury",
  monthly: "bea",
  quarterly: "bea",
  cps: "ceaLabor",
  ces: "ceaLabor",
  hours: "ceaLabor",
  money: "ceaMoney",
  sofr: "ny",
  fed: "ny",
  rrp: "ny",
  cot: "cot",
  coin: "coin",
};
function jobFor(id) {
  return Object.keys(directJobs).find((k) => directJobs[k].includes(id));
}
function disabled(id, data = snapshot) {
  if (data.schema !== "direct-v1") return true;
  const inputs = derived[id],
    job = jobFor(id);
  if (inputs && inputs.some((i) => disabled(i, data))) return true;
  const provider = jobProviders[inputs ? jobFor(inputs[0]) : job];
  const expected = inputs
    ? [...new Set(inputs.flatMap((k) => data.ids[k]))]
    : provider === "coin"
      ? ["coin", "cmapi"]
      : [provider];
  return (
    !provider ||
    JSON.stringify(data.ids?.[id]) !== JSON.stringify(expected) ||
    expected.some(
      (k) =>
        !licensed(
          k,
          ["fetch", "store", "process", "derive", "publish"],
          data,
        ) ||
        /fred|stlouisfed/i.test(
          data.sources[k].provider + " " + data.sources[k].url,
        ),
    )
  );
}
function receipt(id, data) {
  if (disabled(id, data) || !data.series?.[id]?.length) return false;
  const job = jobFor(id),
    a = data.attempts?.[job];
  return derived[id]
    ? data.origins?.[id] === "derived" &&
        derived[id].every((i) => receipt(i, data))
    : data.origins?.[id] === job &&
        !!a?.success &&
        !a.error &&
        !a.cached &&
        a.ids.includes(id);
}
function verifiedSnapshot(data) {
  return (
    data?.schema === "direct-v1" &&
    Object.keys(data).every((k) =>
      [
        "schema",
        "calendar",
        "series",
        "sources",
        "ids",
        "definitions",
        "release",
        "models",
        "version",
        "browser",
        "updated",
        "origins",
        "attempts",
        "errors",
      ].includes(k),
    ) &&
    Object.keys(data.origins).length === Object.keys(data.series).length &&
    data.models.regime.eligible.length === 1 &&
    data.models.regime.eligible[0] === "rates" &&
    data.models.creditStress.enabled === false &&
    ["fred", "alfred"].every(
      (k) =>
        data.sources[k]?.status === "Prohibited" &&
        !Object.values(data.sources[k].permissions).some(Boolean),
    ) &&
    Object.keys(data.attempts).every(
      (j) =>
        Object.hasOwn(directJobs, j) &&
        JSON.stringify(data.attempts[j].ids) ===
          JSON.stringify(directJobs[j]) &&
        Object.keys(data.attempts[j]).every((key) =>
          ["ids", "success", "error", "attempt"].includes(key),
        ),
    ) &&
    Object.keys(data.series).every(
      (id) =>
        receipt(id, data) &&
        data.series[id].every(
          (r) =>
            (!["cps", "ces", "hours", "money"].includes(jobFor(id)) ||
              (typeof r.issue === "string" && /^\d{4}-\d{2}$/.test(r.issue))) &&
            Object.keys(r).every(
              (k) =>
                (k === "issue" &&
                  ["cps", "ces", "hours", "money"].includes(jobFor(id)) &&
                  validDate(r.issue + "-01") &&
                  r.date.endsWith("-01") &&
                  r.date <= r.issue + "-01" &&
                  r.issue < data.updated.slice(0, 7)) ||
                k === "date" ||
                (k === "published" &&
                  jobFor(id) === "eta" &&
                  r === data.series[id].at(-1) &&
                  validDate(r.published) &&
                  r.published > r.date) ||
                k === "value" ||
                (["fear", "fdStress"].includes(id)
                  ? ["parts", "ranks", "readings", "available"]
                  : id === "positioning"
                    ? ["parts", "managers", "small", "vix"]
                    : id === "cotGap"
                      ? ["managers", "small", "funds"]
                      : []
                ).includes(k),
            ) &&
            r.available == null,
        ),
    )
  );
}
const derived = {
  ...Object.fromEntries(
    ["u3mean", "u3gap", "u3change3", "u3change6", "u3change12"].map((k) => [
      k,
      ["unemp"],
    ]),
  ),
  ...Object.fromEntries(
    ["pay1", "pay3", "pay12", "payGain", "payMomentum"].map((k) => [
      k,
      ["payrolls"],
    ]),
  ),
  ...Object.fromEntries(
    ["m2YoY", "m2a3", "m2a6", "m2Accel"].map((k) => [k, ["m2"]]),
  ),
  m2Real: ["m2", "pceAll"],
  m2RealYoY: ["m2", "pceAll"],
  wageYoY: ["wage"],
  funding: ["sofr", "fed"],
  dispersion: ["sofr75", "sofr25"],
  claims4: ["claims"],
  continued4: ["continued"],
  tga4: ["tga"],
  fdGrowth: ["fdLoans"],
  fdStress: ["fdNCO", "fdCover"],
  liq: ["fedassets", "tga", "rrp"],
  ratevol: ["us10"],
  rateBasket: ["us2", "us5", "us10", "us30"],
  cpRisk: ["cpa2", "cpaa"],
  curve: ["us10", "us2"],
  be5: ["us5", "real5"],
  be10: ["us10", "real"],
  adjustedGrowth: ["adjusted"],
  creditStress: ["tight", "late"],
  fear: ["cotManagers", "vixFunds"],
};
const blockedIndicators = {
  shiller: [
    "S&P 500 · KGV TTM",
    "Shiller CAPE",
    "S&P 500 · EPS TTM",
    "EPS-Wachstum",
    "Gewinnrendite",
    "Gewinnrendite / US-10Y",
    "TTM minus US-10Y",
    "Excess CAPE Yield",
    "KGV-Medianabweichung",
    "CAPE-Medianabweichung",
    "KGV-Perzentil",
    "CAPE-Perzentil",
  ],
  nyu: [
    "Implizite US-ERP",
    "US-Markt · KGV NTM",
    "US-Markt · KGV TTM",
    "US-Markt · NTM minus US-10Y",
    "Nettomarge",
    "Umsatzwachstum",
    "Gewinnwachstum",
    "Gewinn minus Umsatz",
    "Erwartetes EPS-Wachstum",
  ],
  spf: [
    "Gewinnprognose laufendes Jahr",
    "Gewinnprognose Folgejahr",
    "Prognosewachstum",
    "Änderung 3M",
    "Änderung 12M",
    "Anhebungen",
    "Senkungen",
    "Revisionsbreite",
    "Quartalsprognosen",
  ],
};
const openIndicators = [
  ...[
    "Gesamtindex",
    "Credit",
    "Funding",
    "Equity Valuation",
    "Safe Assets",
    "Volatility",
    "USA",
    "Sonstige Industrieländer",
    "Schwellenländer",
  ].map((n) => ["Credit", "OFR FSI · " + n, "ofr"]),
  ...[
    "High Yield OAS",
    "Investment Grade OAS",
    "CCC und niedriger OAS",
    "B OAS",
  ].map((n) => ["Credit", n, "ice"]),
  ["Credit", "CCC-minus-B Spread", "ice"],
  ["Credit", "Excess Bond Premium", "ebp"],
  ["Crypto", "Bitcoin ETF-Nettoflüsse", "etf"],
  ["Crypto", "Kumulierte ETF-Nettoflüsse", "etf"],
  ["Internals", "AAII Bull/Bear", "aaii"],
  ["Internals", "NAAIM Exposure", "naaim"],
  ["Internals", "Smart/Dumb Money Confidence", "confidence"],
  ["Internals", "CNN Fear & Greed", "cnn"],
  ["Internals", "VIX-Futures-Kurve", "cboe"],
  ...[
    "Branchen über MA50",
    "Branchen über MA200",
    "Positive Branchen 1M",
    "Positive Branchen 3M",
    "Branchen A/D",
    "Relative Branchenrendite",
    "Small minus Large",
    "Equal Weight",
    "Konzentration",
    "Divergenz",
  ].map((n) => ["Rotation", n, "french"]),
  ...["Aktien A/D", "52W-Hochs minus Tiefs"].map((n) => ["Internals", n, "sp"]),
  ...[
    "Forward-KGV S&P 500",
    "Forward-KGV Nasdaq 100",
    "Trailing-KGV Nasdaq 100",
    "Forward-EPS",
    "Index-NTM minus US-10Y",
    "EPS-Revisionen 1M",
    "EPS-Revisionen 3M",
    "EPS-Revisionen 12M",
    "Analystenbreite",
    "Gewinnüberraschungen",
    "Sektor-EPS",
  ].map((n) => ["Fundamentals", n, "factset"]),
];
const stamp = (s) =>
  s ? new Date(s).toISOString().slice(0, 16).replace("T", " ") : "—";
function missing(rows, id) {
  if (rows.length < 2) return null;
  const f = frequency(id),
    a = Date.parse(rows[0].date),
    b = Date.parse(rows.at(-1).date);
  if (
    f === "Tag" &&
    !["btc", "ratio", "mvrv", "drawdown", "realized", "fng"].includes(id)
  )
    return null;
  const month = (t) =>
    new Date(t).getUTCFullYear() * 12 + new Date(t).getUTCMonth();
  const intervals =
    f === "Tag"
      ? (b - a) / DAY
      : f === "Woche"
        ? Math.round((b - a) / DAY / 7)
        : (month(b) - month(a)) / (f === "Quartal" ? 3 : 1);
  return Math.max(0, Math.round(intervals) + 1 - rows.length);
}
function directory() {
  const result = [],
    sources = snapshot.sources || {},
    attempts = Object.values(snapshot.attempts || {});
  function row(id, name, area, keys, type, state, opts = {}) {
    const ps = keys.map((k) => sources[k]).filter(Boolean);
    const section = sectionOf(area);
    result.push({
      id,
      name,
      area:
        section && section !== area
          ? section + " · " + (viewNames[area] || area)
          : area,
      keys,
      type,
      state,
      provider:
        [...new Set(ps.map((p) => p.provider))].join(" + ") || "Projekt",
      license: [...new Set(ps.map((p) => p.status))].join(" + ") || "—",
      back: "Deskriptiv",
      ...opts,
    });
  }
  for (const [id, name, area, unit] of spec) {
    const keys = snapshot.ids?.[id] || [],
      rows = series[id] || [],
      last = rows.at(-1),
      jobs = attempts.filter((a) =>
        a.ids.some((k) => (derived[id] || [id]).includes(k)),
      );
    const type = ["positioning", "fear", "fdStress", "creditStress"].includes(
      id,
    )
      ? "Composite"
      : [
            "liq",
            "cotGap",
            "posNet",
            "posExtremes",
            "posAbove10",
            "posAbove40",
            "cpRisk",
            "rateBasket",
            "mvrv",
            "realized",
            ...Object.keys(sectors),
          ].includes(id)
        ? "Proxy"
        : derived[id] ||
            cotCodes[id] ||
            ["drawdown", "ma200", "pce", "profits", "fdFail"].includes(id)
          ? "Berechnung"
          : "Original";
    const shortRelease =
      ["claims", "continued"].includes(id) && rows.length === 3;
    const state = disabled(id)
      ? OFF
      : jobs.some((a) => a.error)
        ? FAIL
        : !last
          ? PART
          : shortRelease || incompleteMacro(id, last)
            ? PART
            : stale(id, last)
              ? OLD
              : (id === "cotGap" && !latestPair(last)) ||
                  (id === "positioning" && !currentPositioning(last, series)) ||
                  (["creditStress", "fdStress", "fear"].includes(id) &&
                    !completePair(id, last))
                ? PART
                : OK;
    const code = snapshot.definitions?.[id]?.code;
    row(id, name, area, keys, type, state, {
      provider: code
        ? keys.map((k) => sources[k].provider).join(" + ") + " · " + code
        : keys.map((k) => sources[k]?.provider).join(" + "),
      freq: frequency(id),
      unit,
      attempt: stamp(
        jobs
          .map((j) => j.attempt)
          .sort()
          .at(-1),
      ),
      success:
        jobs.length && jobs.every((j) => j.success)
          ? stamp(jobs.map((j) => j.success).sort()[0])
          : "—",
      last: last?.date,
      published: last?.published,
      first: rows[0]?.date,
      n: rows.length,
      gaps: missing(rows, id),
      vintage: last?.issue || "—",
      back: shortRelease
        ? "Nur DOL-Wochenmeldung · XML fehlt"
        : last?.issue
          ? "CEA-Ausgabe " + last.issue + " · revidierbar"
          : !last
            ? "—"
            : last.published
              ? "Aktuelle Ausgabe · revidierbar"
              : cotCodes[id] || id === "fear"
                ? "Berichtslag · revidierbar"
                : "Revidierbar · Zeitpunkt offen",
    });
  }
  const fg = fngRows || [];
  row(
    "fng",
    "Crypto Fear & Greed",
    "Crypto",
    ["alt"],
    "Original",
    !browserAllowed("alt")
      ? OFF
      : fngError
        ? FAIL
        : !fg.length
          ? PART
          : stale("fng", fg.at(-1))
            ? OLD
            : OK,
    {
      attempt: stamp(fngAttempt),
      success: stamp(fngFetched),
      first: fg[0]?.date,
      last: fg.at(-1)?.date,
      n: fg.length,
      freq: "Tag",
      gaps: missing(fg, "fng"),
      unit: "Punkte",
    },
  );
  const widgets = new Map();
  for (const [area, items] of Object.entries(panels))
    for (const [label, symbol] of items) widgets.set(symbol, [label, area]);
  for (const [area, items] of Object.entries(watchlists))
    for (const [symbol, label] of items)
      if (!widgets.has(symbol))
        widgets.set(symbol, [
          label,
          area === "risk"
            ? "Volatility"
            : area[0].toUpperCase() + area.slice(1),
        ]);
  rotationPairs.forEach(([label, a, b], i) =>
    widgets.set(a + "/" + b, [label, i === creditPair ? "Credit" : "Rotation"]),
  );
  for (const [id, [name, area]] of widgets)
    row(
      id,
      name + " · " + id,
      area,
      ["tv"],
      "Widget",
      browserAllowed("tv") ? EXTERNAL : OFF,
    );
  for (const [key, names] of Object.entries(blockedIndicators))
    names.forEach((name, i) =>
      row(
        key + i,
        name,
        "Fundamentals",
        [key],
        key === "spf" ? "Berechnung" : "Historische Kennzahl",
        OFF,
        {
          freq:
            key === "spf" ? "Quartal" : key === "nyu" && i ? "Jahr" : "Monat",
        },
      ),
    );
  for (const sector of [
    "Energie",
    "Materialien",
    "Industrie",
    "Zyklischer Konsum",
    "Basiskonsum",
    "Gesundheit",
    "Finanzen",
    "Technologie",
    "Kommunikation",
    "Versorger",
    "Immobilien",
  ])
    for (const field of [
      "KGV NTM",
      "KGV TTM",
      "EPS 5J",
      "Nettomarge",
      "TTM-Rang",
      "PEG",
    ])
      row(
        sector + field,
        sector + " · " + field,
        "Fundamentals",
        ["nyu"],
        "Proxy",
        OFF,
        { freq: "Jahr" },
      );
  for (const [area, name, k] of openIndicators)
    row(
      "open" + name,
      name,
      area,
      [k],
      OPEN,
      ["ice", "ofr"].includes(k) ? OFF : OPEN,
      k === "ofr"
        ? {
            freq: "Tag",
            unit: name.endsWith("Gesamtindex") ? "Index" : "Beitrag",
            back: "Gesperrt",
          }
        : {},
    );
  for (const name of ["Bitcoin Ende 2027", "S&P 500 Ende 2027"])
    row(name, name, "Research", [], STATIC, STATIC, { back: "Ausgeschlossen" });
  const m = regimeModel();
  row(
    "regime",
    "Market Regime Score",
    "Research",
    ["treasury"],
    "Composite",
    PART,
    { back: "Teilscore · " + m.coverage + " %" },
  );
  return result;
}
function totals(rows) {
  const count = (test) => rows.filter(test).length;
  return {
    Registriert: rows.length,
    Angebunden: count((r) => r.n > 0 && [OK, OLD].includes(r.state)),
    Aktuell: count((r) => r.state === OK),
    Veraltet: count((r) => r.state === OLD),
    Abruffehler:
      Object.values(snapshot.attempts || {}).filter((a) => a.error).length +
      Number(fngError),
    Berechnungen: count((r) => r.type === "Berechnung"),
    Proxys: count((r) => r.type === "Proxy"),
    Composites: count((r) => r.type === "Composite"),
    Widgets: count((r) => r.type === "Widget"),
    Offen: count((r) => r.state === OPEN),
    Unvollständig: count((r) => r.state === PART),
    "Gesperrte Indikatoren": count((r) => r.state === OFF),
    "Gesperrte Quellen": Object.values(snapshot.sources || {}).filter((p) =>
      ["Prohibited", "Unclear"].includes(p.status),
    ).length,
    Hypothesen: count((r) => r.type === STATIC),
    Modellabdeckung: regimeModel().coverage + " %",
    "Zusatzkosten / Monat":
      Object.values(snapshot.sources || {}).reduce((a, p) => a + p.cost, 0) +
      " €",
  };
}
function updateStrip() {
  const el = document.querySelector("#quality-summary");
  if (!el) return;
  el.hidden = tab !== "Overview";
  if (el.hidden || !snapshot.updated) return;
  const t = totals(directory());
  el.innerHTML = `<button data-tab="Data Quality">Data Quality →</button><span>Veröffentlichter Snapshot vom ${stamp(snapshot.updated)} UTC · ${t.Veraltet} veraltet · ${t.Offen} offen · ${t.Unvollständig} unvollständig · ${t["Gesperrte Indikatoren"]} gesperrt · ${t.Abruffehler} Abruffehler</span>
 <small>${esc(workflowInfo || "Veröffentlichungszeit nicht bestätigt.")} Spätere Datenabrufe außerhalb dieses Snapshots sind unbekannt. <a href="https://github.com/gitterhub0954/market-terminal/actions">Workflow prüfen</a></small>`;
}

const columns = {
  name: "Indikator",
  state: "Status",
  area: "Bereich",
  provider: "Quelle",
  type: "Typ",
  license: "Lizenz",
  last: "Letzter Wert",
  attempt: "Letzter Versuch",
  success: "Letzter Erfolg",
  published: "Veröffentlicht",
  vintage: "Ausgabemonat",
  freq: "Takt",
  unit: "Einheit",
  first: "Beginn",
  n: "Werte",
  gaps: "Lücken",
  back: "Backtesting",
};
function qualityView() {
  if (!snapshot.updated) return '<p class="warn">Kein gültiger Snapshot.</p>';
  const rows = directory();
  const choices = (key, label) =>
    `<select aria-label="${label}" data-q="${key}"><option value="">${label}</option>${[
      ...new Set(rows.map((r) => r[key])),
    ]
      .sort()
      .map((v) => `<option>${esc(v)}</option>`)
      .join("")}</select>`;
  return `<section id="quality"><div class="proxy-head"><h2>Data Quality</h2><small>Snapshot · ${stamp(snapshot.updated)} UTC</small></div>
 <div id="counts"></div>
 <details class="panel"><summary>Zählweise, Aktualität und Grenzen</summary>
 <p>Jede registrierte Reihe zählt einmal, auch wenn sie in mehreren Charts steht. Je Branche und Kennzahl zählt eine Reihe. Typen umfassen auch gesperrte Einträge. Widgets zählen pro Symbol bzw. Vergleichspaar. Angebunden sind aktuelle und veraltete Reihen mit Beobachtungen. Fehlversuche zählen je Abrufauftrag, unabhängig von betroffenen Reihen.</p>
 <p>Altersgrenzen ab Beobachtungsdatum in Tagen · täglich 7, wöchentlich 14 (fortlaufende Anträge 21), monatlich 75, quartalsweise 190. Lücken zählen fehlende Perioden zwischen erstem und letztem Wert. Bei Geschäftstagen ohne verifizierten Kalender, fehlender Historie und unbekannten Zeitpunkten steht —. Alle Zeiten UTC. Vintage ist ein Datenbankstand. Der tatsächliche Veröffentlichungszeitpunkt kann abweichen.</p>
 <p>Der Snapshot kennt keine Folgeversuche außerhalb dieses Builds. Browserabrufe gelten für die Sitzung. Bei Ableitungen stehen letzter Versuch und ältester erfolgreicher Eingangsabruf. Ein Erfolg bestätigt keine lückenlose Historie.</p></details>
 <div class="q-filters"><input type="search" aria-label="Suchen" placeholder="Indikator oder Quelle …">
 ${choices("state", "Alle Status")}${choices("area", "Alle Bereiche")}${choices("type", "Alle Typen")}${choices("license", "Alle Lizenzen")}</div>
 <div class="row"><small id="found"></small><small>Weitere Spalten →</small></div>
 <div class="q-scroll" tabindex="0"><table><thead><tr>${Object.entries(columns)
   .map(([k, v]) => `<th><button data-sort="${k}">${v}</button></th>`)
   .join("")}</tr></thead><tbody></tbody></table></div>
 <h2>Quellen und Rechte</h2>
 <div id="rights"></div></section>`;
}
let order = "name",
  direction = 1;
function refreshDirectory() {
  const el = document.querySelector("#quality");
  if (!el) return;
  const rows = directory(),
    counts = totals(rows);
  el.querySelector("#counts").innerHTML = Object.entries(counts)
    .map(
      ([label, n]) =>
        `<div class="panel"><small>${label}</small><b>${n}</b></div>`,
    )
    .join("");
  const query = el.querySelector("input").value.toLowerCase(),
    filters = [...el.querySelectorAll("[data-q]")];
  const subset = rows.filter(
    (r) =>
      filters.every((f) => !f.value || r[f.dataset.q] === f.value) &&
      [
        r.name,
        r.provider,
        r.id,
        ...r.keys.map((k) => snapshot.sources[k]?.owner),
      ]
        .join(" ")
        .toLowerCase()
        .includes(query),
  );
  subset.sort(
    (a, b) =>
      direction *
      String(a[order] ?? "").localeCompare(String(b[order] ?? ""), "de", {
        numeric: true,
      }),
  );
  el.querySelector("#found").textContent =
    `${subset.length} von ${rows.length} Einträgen`;
  el.querySelectorAll("th button").forEach((b) =>
    b.parentElement.setAttribute(
      "aria-sort",
      b.dataset.sort !== order
        ? "none"
        : direction === 1
          ? "ascending"
          : "descending",
    ),
  );
  el.querySelector("tbody").innerHTML = subset
    .map(
      (r) =>
        `<tr>${Object.keys(columns)
          .map(
            (k) =>
              `<td class="${k === "state" ? (r.state === OK ? "good" : [FAIL, OLD, PART].includes(r.state) ? "warn" : "muted") : ""}">${esc(r[k] ?? "—")}</td>`,
          )
          .join("")}</tr>`,
    )
    .join("");
}
function sourceDetails(rows) {
  return Object.entries(snapshot.sources)
    .map(([k, p]) => {
      const deps = rows.filter((r) => r.keys.includes(k));
      const used = deps.filter((r) => r.n);
      const operations = {
        fetch: "Abruf",
        store: "Speicherung",
        process: "Verarbeitung",
        derive: "Ableitungen",
        publish: "Anzeige",
        embed: "Originalwidget",
        display: "Direktanzeige",
      };
      const attempts = Object.entries(snapshot.attempts).filter(([, v]) =>
        v.ids.some((id) => snapshot.ids[id]?.includes(k)),
      );
      const calendar = snapshot.calendar?.[k];
      const stats = calendar
        ? "Calendar · " +
          ({ ok: "OK", partial: "Unvollständig", error: "Abruffehler" }[
            calendar.state
          ] || "Unbekannt") +
          " · Snapshot " +
          stamp(snapshot.updated)
        : attempts
            .map(
              ([id, v]) =>
                id + " · " + (v.error || "OK") + " " + stamp(v.attempt),
            )
            .join(" / ");
      return `<details class="panel"><summary>${esc(p.provider + " · " + p.owner)} · ${p.status}</summary>
 <p>${esc(p.license)} · geprüft ${p.checked} · ${p.cost} € zusätzlich · ${esc(p.limits)}</p>
 <p><a href="${esc(p.url)}" rel="noreferrer">Originalquelle</a> ${p.terms.map((u, i) => ` · <a href="${esc(u)}" rel="noreferrer">Bedingungen ${i + 1}</a>`).join("")}</p>
 <p>${Object.entries(p.permissions)
   .map(([k, v]) => operations[k] + " " + (v ? "✓" : "–"))
   .join(" · ")}</p>
 <p>${esc(p.note)} Quellenangabe · ${esc(p.credit)}</p><p>${esc(stats || (k === "tv" ? EXTERNAL : k === "alt" ? deps[0]?.state : k === "actions" ? workflowInfo || "Kein bestätigter Deploy-Status" : "Keine Abrufe"))}</p>
 <p>${
   used.length
     ? used.map((r) => r.first).sort()[0] +
       " bis " +
       used
         .map((r) => r.last)
         .sort()
         .at(-1)
     : "Keine eigene Historie"
 }</p>
 <small>${esc(deps.map((r) => r.name).join(" · ") || "Keine abhängigen Indikatoren")}</small></details>`;
    })
    .join("");
}
function bindQuality() {
  const el = document.querySelector("#quality");
  if (!el) return;
  el.oninput = refreshDirectory;
  el.onchange = refreshDirectory;
  el.onclick = (e) => {
    const k = e.target.dataset.sort;
    if (!k) return;
    direction = order === k ? -direction : 1;
    order = k;
    refreshDirectory();
  };
  refreshDirectory();
  el.querySelector("#rights").innerHTML = sourceDetails(directory());
}
function earningsView() {
  const text = ["profits", "adjustedGrowth"].map((k) => {
    const rows = series[k] || [],
      last = rows.at(-1),
      prev = rows.at(-2);
    if (stale(k, last)) return "Keine aktuelle Aussage.";
    const delta =
      prev && Date.parse(last.date) - Date.parse(prev.date) < 110 * DAY
        ? last.value - prev.value
        : null;
    return `${last.date} · ${last.value === 0 ? "Unverändert" : last.value > 0 ? "Anstieg" : "Rückgang"} um ${fmt(Math.abs(last.value), "%")} zum Vorjahr. ${delta === null ? "" : "Änderung der Wachstumsrate zum Vorquartal " + deltaText(delta, "%") + "."}`;
  });
  return `<div id="fundamentals"><h2>Earnings Momentum Monitor</h2>
 <div class="fund-summary"><div class="panel"><div class="tag">Indexgewinne</div><p>S&amp;P 500 EPS offen. Keine bestätigte Freigabe der Ursprungshistorie.</p></div>
 <div class="panel"><div class="tag">US-Nachsteuergewinne</div><p>Ohne Anpassungen · ${text[0]}</p><p>Mit IVA und CCAdj · ${text[1]}</p></div>
 <div class="panel"><div class="tag">Erwartungen</div><p>SPF und Analystenrevisionen offen. Keine belastbare Aussage zur Prognosedynamik.</p></div></div>
 ${grid(["profits", "adjustedGrowth", "adjusted"].map(find))}
 <details class="panel"><summary>BEA · NIPA-Direktdownload</summary><p>Quartalsbeginn kennzeichnet das Beobachtungsquartal. A055RC ohne und A551RC mit IVA und CCAdj, saisonbereinigte Jahresraten. Veränderungen beziehen sich auf das Vorjahresquartal. Der aktuelle Datenstand enthält Revisionen und keine historischen Erstveröffentlichungen. Keine Gewichtung im Regime-Modell.</p></details>
 <h2>Bewertung und Sektoren</h2><p class="muted">Die V0.8-Quellen für Bewertungsreihen und Branchenkennzahlen sind gesperrt. Die betroffenen Kennzahlen und Gründe stehen im Verzeichnis.</p><button data-tab="Data Quality">Data Quality →</button></div>`;
}

let workflowInfo = "",
  checkedActions = 0;
function publication(jobs, run, attempt) {
  const job = jobs.find(
    (j) =>
      j.name === "deploy" &&
      j.run_id === run &&
      j.run_attempt === attempt &&
      j.conclusion === "success",
  );
  const step = job?.steps.find(
    (s) => s.name === "Publish dashboard" && s.conclusion === "success",
  );
  return step?.completed_at
    ? "Erfolgreich veröffentlicht am " + stamp(step.completed_at) + " UTC."
    : "";
}
async function checkWorkflow() {
  const { run, attempt } = snapshot.release || {};
  const base =
    "https://api.github.com/repos/gitterhub0954/market-terminal/actions/";
  if (
    location.hostname !== "gitterhub0954.github.io" ||
    !browserAllowed("actions") ||
    snapshot.sources.actions.url !== base ||
    !Number.isSafeInteger(run) ||
    run <= 0 ||
    !Number.isSafeInteger(attempt) ||
    attempt <= 0 ||
    Date.now() - checkedActions < 900000
  )
    return;
  checkedActions = Date.now();
  const read = async (path) => {
    const res = await fetch(base + path, {
      referrerPolicy: "no-referrer",
      redirect: "error",
      cache: "no-store",
      signal: AbortSignal.timeout(6000),
    });
    if (!res.ok) throw Error();
    return res.json();
  };
  let message = "";
  try {
    const jobs = await read("runs/" + run + "/attempts/" + attempt + "/jobs");
    message = publication(jobs.jobs, run, attempt);
    const runs = await read("workflows/update.yml/runs?branch=main&per_page=5");
    const latest = runs.workflow_runs.find((r) =>
      ["schedule", "push", "workflow_dispatch"].includes(r.event),
    );
    if (
      latest &&
      (latest.id > run || (latest.id === run && latest.run_attempt > attempt))
    ) {
      message +=
        " Neuerer Workflow gestartet am " +
        stamp(latest.run_started_at) +
        " UTC, Status " +
        (latest.conclusion || latest.status) +
        ".";
    }
  } catch {
    /* The snapshot itself never proves deployment time or freshness. */
  }
  if (snapshot.release?.run === run && snapshot.release?.attempt === attempt) {
    workflowInfo = message;
    updateStrip();
  }
}
