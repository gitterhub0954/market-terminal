function regimeView(full = false) {
  const m = regimeModel();
  const band = m.coverage ? "Nur Geldpolitik" : "Keine aktuelle Dimension";
  return `<div class="panel regime"><div class="tag">MARKET REGIME · EXPERIMENTELL</div><div class="regime-top"><div><small>Modellabdeckung</small><div class="regime-score">${m.coverage} %</div><small>${band}</small></div><div style="text-align:right"><small>Teilscore</small><div class="value">${m.partial === null ? "—" : Math.round(m.partial) + " / 100"}</div><small>Gesamtscore: —</small></div></div><div class="bar" aria-label="Abdeckung ${m.coverage} Prozent"><i style="width:${m.coverage}%"></i></div>${
    full
      ? ""
      : `<div class="dimensions">${regimeDims
          .filter(([id]) => m.out[id])
          .map(
            ([id, label]) =>
              `<div class="row"><small>${label}</small><div class="bar"><i style="width:${m.out[id].value}%"></i></div><strong>${Math.round(m.out[id].value)}</strong></div>`,
          )
          .join("")}</div>`
  }<details ${full ? "open" : ""}><summary>Sechs Dimensionen und Gewichte</summary><div class="regime-grid">${regimeDims
    .map(([id, n, w]) => {
      const d = m.out[id];
      return `<div class="regime-item ${d ? "" : "regime-missing"}"><div class="row"><small>${n} · ${w}%</small><strong>${d ? Math.round(d.value) : "—"}</strong></div>${d ? `<div class="bar"><i style="width:${d.value}%"></i></div><p>${esc(d.detail)}</p><p>${esc(d.date)} · n=${d.n}</p>` : "<p>Kein aktueller, geeigneter Wert.</p>"}</div>`;
    })
    .join(
      "",
    )}</div></details><p class="regime-note">Teilscore aus vorhandenen Dimensionen, kein vollständiges Markturteil. Kein Handelsindikator.</p><details ${full ? "open" : ""}><summary>Methodik und Grenzen</summary><p>Nur der direkte US-Treasury-Realzins kann derzeit zur Abdeckung beitragen (15 %). Kredit und Liquidität sind gesperrt. Der Teilscore entspricht 100 abzüglich des Perzentils des zehnjährigen Realzinses gegenüber bis zu fünf Jahren mit mindestens 30 früheren Beobachtungen. Gleichstände zählen halb. Bei veralteten oder fehlenden Werten entfällt die Abdeckung.</p><p>BEA-Gewinne sind revidierbare Istwerte. Gewinnrevisionen fehlen. Die experimentellen Positions- und Kreditmodelle bleiben außerhalb des Regime-Modells.</p></details></div>`;
}

function percentileView(a, full = false, id) {
  const minimum = frequency(id) === "Quartal" ? 16 : 30;
  const q = percentile(a, minimum);
  if (!q)
    return full
      ? `<p class="muted">Für einen Rang sind mindestens ${minimum} frühere Beobachtungen nötig.</p>`
      : "";
  const v = Math.round(q.p);
  const label =
    v >= 90
      ? "Historisch sehr hoch"
      : v >= 75
        ? "Historisch hoch"
        : v <= 10
          ? "Historisch sehr niedrig"
          : v <= 25
            ? "Historisch niedrig"
            : "Mittlerer Bereich";
  return `<div class="pct"><div class="pcthead"><span>Rang · bis 5J</span><strong>P${v}</strong></div><div class="pctbar" role="img" aria-label="Perzentil ${v} von 100"><i style="left:${q.p}%"></i></div>${full ? `<div class="row"><small>Historisch niedrig</small><small>Historisch hoch</small></div><p>${label} · ${q.n} Vergleichswerte (${q.start} bis ${q.end}).</p><p class="muted">Anteil niedrigerer Werte plus halber Anteil gleicher Werte in den vorangegangenen fünf Jahren. Ein hohes Perzentil ist kein automatisches Kaufsignal oder Verkaufssignal.</p>` : ""}</div>`;
}
function freshness(id, row) {
  return incompleteMacro(id, row)
    ? '<span class="warn"> · unvollständig</span>'
    : stale(id, row)
      ? '<span class="warn"> · veraltet</span>'
      : "";
}
const find = (id) => spec.find((s) => s[0] === id);
const deltaText = (v, u) =>
  v === null ? "—" : (v > 0 ? "+" : "") + fmt(v, u === "%" ? "PP" : u);
function plot(rows, large, id) {
  if (rows.length < 2) return '<p class="muted">Zu wenig Daten im Zeitraum</p>';
  const w = large ? 600 : 180,
    h = large ? 155 : 42,
    p = 4;
  const vals = rows.map((r) => r.value),
    lo = Math.min(...vals),
    hi = Math.max(...vals);
  const t0 = Date.parse(rows[0].date),
    span = Date.parse(rows.at(-1).date) - t0;
  const points = rows.map((r) => [
    (p + ((Date.parse(r.date) - t0) * (w - 2 * p)) / span).toFixed(2),
    (hi === lo
      ? h / 2
      : p + ((hi - r.value) * (h - 2 * p)) / (hi - lo)
    ).toFixed(2),
  ]);
  const chunks = [[]];
  const gap =
    { Tag: 5, Woche: 10, Monat: 45, Quartal: 110 }[frequency(id)] * DAY;
  points.forEach((point, i) => {
    if (i && Date.parse(rows[i].date) - Date.parse(rows[i - 1].date) > gap)
      chunks.push([]);
    chunks.at(-1).push(point);
  });
  return `<svg class="${large ? "chart" : "spark"}" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" role="img" aria-label="Zeitreihe von ${rows[0].date} bis ${rows.at(-1).date}">
 ${large ? [0.1, 0.35, 0.6, 0.85].map((y) => `<path d="M0 ${h * y}H${w}" stroke="var(--line)" stroke-dasharray="4 5"/>`).join("") : ""}
 ${large ? `<polyline points="${points.join(" ")}" visibility="hidden"/>` : ""}
 ${chunks
   .map((chunk) =>
     chunk.length === 1
       ? `<circle cx="${chunk[0][0]}" cy="${chunk[0][1]}" r="2" fill="currentColor"/>`
       : `
 <polygon points="${chunk[0][0]},${h} ${chunk.join(" ")} ${chunk.at(-1)[0]},${h}" fill="currentColor" opacity=".07"/>
 <polyline points="${chunk.join(" ")}" fill="none" stroke="currentColor" stroke-width="${large ? 2 : 1.55}" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>`,
   )
   .join("")}
 ${large ? `<line class="cross" x1="${w - p}" x2="${w - p}" y1="0" y2="${h}" stroke="currentColor" stroke-dasharray="3 3"/><circle class="marker" cx="${w - p}" cy="${points.at(-1)[1]}" r="4" fill="currentColor"/>` : ""}</svg>`;
}
function card(s) {
  const [id, name, , u] = s,
    rows = values(s),
    last = rows.at(-1),
    delta = changeAt(rows, id, 0);
  const r = { Tag: "3M", Woche: "1Y", Monat: "5Y", Quartal: "Max" }[
    frequency(id)
  ];
  return `<button class="panel metric" ${id === "cotGap" ? 'data-tab="Internals"' : `data-id="${id}"`}>
 <div class="metric-head">${name}<svg aria-hidden="true" width="14" height="14" viewBox="0 0 16 16" stroke="var(--muted)" stroke-width="1.5" fill="none"><path d="M3 13 13 3M4 3h9v9"/></svg></div>
 ${
   last
     ? `<div class="value">${incompleteMacro(id, last) ? "—" : fmt(id === "m2Real" ? Math.round(last.value * 10) / 10 : last.value, u)}</div>
 ${incompleteMacro(id, last) ? `<small>Historisch · ${fmt(last.value, u)}</small>` : `<small class="${delta > 0 ? "good" : delta < 0 ? "bad" : ""}">Δ ${deltaText(delta, u)}</small>`}
 ${plot(segment(rows, r), false, id)}
 <small>${last.date} · ${frequency(id)}${freshness(id, last)}</small>
 ${incompleteMacro(id, last) ? "" : percentileView(rows, false, id)}`
     : '<div class="value">—</div><small>Keine Daten verfügbar</small>'
 }</button>`;
}
function source(s) {
  if (s[2] === "Lokal") return "Eigene CSV · " + s[8];
  const extra = newSource(s[0]);
  if (extra) return extra;
  if (s[7]) return "Kein freigegebener Abrufweg.";
  return '<a href="https://github.com/coinmetrics/data">Coin Metrics Community</a> · <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a> · eigene Aufbereitung';
}
function chart(s, full = false) {
  const [id, name, , u] = s,
    rows = values(s),
    a = segment(rows, range),
    last = a.at(-1);
  const periods = {
    Tag: [
      ["7T", 7],
      ["30T", 30],
      ["1J", 365],
    ],
    Woche: [
      ["4W", 28],
      ["13W", 91],
      ["52W", 364],
    ],
    Monat: [
      ["3M", 90],
      ["6M", 181],
      ["1J", 365],
    ],
    Quartal: [
      ["1J", 365],
      ["3J", 1095],
      ["5J", 1826],
    ],
  }[frequency(id)];
  return `<section class="panel focus" data-series="${id}">
 <div class="tag">${s[5]} · ${frequency(id)}${last ? freshness(id, last) : ""}</div>
 <div class="row plot-heading"><h2>${name}</h2><div class="ranges">${["1M", "3M", "1Y", "5Y", "Max"].map((r) => `<button data-range="${r}" class="${r === range ? "active" : ""}">${r}</button>`).join("")}</div></div>
 ${
   last
     ? `<output>${last.date} · ${fmt(last.value, u)}</output>${plot(a, true, id)}
 ${
   a.length > 1
     ? `<input type="range" min="0" max="${a.length - 1}" value="${a.length - 1}" aria-label="Historischen Datenpunkt wählen">
 <div class="row scale"><small>${a[0].date}</small><small>${last.date}</small></div>`
     : ""
 }
 <div class="deltas">${[["Vorwert", 0], ...periods].map(([label, days]) => `<div><small>Δ ${label}</small><div>${deltaText(changeAt(rows, id, days), u)}</div></div>`).join("")}</div>
 ${full ? `<div class="row"><small>Min. ${fmt(Math.min(...a.map((x) => x.value)), u)}</small><small>Max. ${fmt(Math.max(...a.map((x) => x.value)), u)}</small></div>${percentileView(rows, true, id)}` : ""}`
     : '<p class="warn">Keine Zeitreihe verfügbar</p>'
 }
 <details ${full ? "open" : ""}><summary>Einordnung und Quelle</summary><p>${s[6]}</p><small>${source(s)}</small></details></section>`;
}
function inspectPoint(input) {
  const root = input.closest(".focus"),
    s = find(root.dataset.series),
    r = segment(values(s), range)[+input.value];
  root.querySelector("output").textContent =
    r.date +
    " · " +
    fmt(r.value, s[3]) +
    (r.issue ? " · Ausgabe " + r.issue : "");
  const svg = root.querySelector("svg"),
    point = svg.querySelector("polyline").points.getItem(+input.value);
  for (const attr of ["x1", "x2"])
    svg.querySelector(".cross").setAttribute(attr, point.x);
  svg.querySelector(".marker").setAttribute("cx", point.x);
  svg.querySelector(".marker").setAttribute("cy", point.y);
}
document.addEventListener("input", (e) => {
  if (e.target.matches(".focus input")) inspectPoint(e.target);
});
function scrub(e) {
  const svg = e.target.closest(".chart");
  if (!svg) return;
  const root = svg.closest(".focus"),
    input = root.querySelector("input"),
    rect = svg.getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * 600,
    points = svg.querySelector("polyline").points;
  let lo = 0,
    hi = points.length - 1;
  while (lo < hi) {
    const m = (lo + hi) >> 1;
    if (x > (points.getItem(m).x + points.getItem(m + 1).x) / 2) lo = m + 1;
    else hi = m;
  }
  input.value = lo;
  inspectPoint(input);
}
document.addEventListener("pointermove", scrub);
document.addEventListener("pointerdown", scrub);
const grid = (items) => `<div class="grid">${items.map(card).join("")}</div>`;
// Decision summaries use only the last verified snapshot. No widget values.
function weeklyFact(id) {
  const rows = series[id] || [],
    last = currentReading(id);
  if (
    !last ||
    !receipt(id, snapshot) ||
    (id === "cotGap" && !latestPair(last)) ||
    (id === "btc" && last.value <= 0)
  )
    return null;
  let delta = null;
  if (id === "cotGap") delta = spreadChange(rows);
  else if (cotCodes[id]) delta = changeAt(rows, id, 0);
  else {
    const target = Date.parse(last.date) - 7 * DAY;
    const base = rows.find((r) => Date.parse(r.date) === target);
    if (id === "btc") {
      if (base?.value > 0) delta = 100 * (last.value / base.value - 1);
    } else if (base) delta = last.value - base.value;
  }
  return { ...last, delta, previous: rows.at(-2) };
}

function comparison(id, fact) {
  if (fact?.delta == null) return "Kein Wochenvergleich";
  const delta = Number(fact.delta.toFixed(id === "cotGap" ? 1 : 2));
  const unit = id === "btc" ? "%" : find(id)[3] === "%" ? "PP" : find(id)[3];
  return (
    (delta > 0 ? "+" : "") +
    fmt(delta, unit) +
    (cotCodes[id] ? " zur Vorwoche" : " in 7 Tagen")
  );
}

function explainSpread(fact) {
  const ranks = `Asset Manager ${rankLabel("managers", fact.managers)}, nicht meldepflichtige Teilnehmer ${rankLabel("small", fact.small)}.`;
  if (fact.delta === null || !fact.previous) return ranks;
  if (Math.round(fact.delta * 10) === 0)
    return ranks + " Der Spread blieb gerundet stabil.";
  const prior = fact.previous;
  const a = fact.managers - prior.managers,
    b = fact.small - prior.small;
  // Contributions to the change in A − B are ΔA and −ΔB.
  const source =
    Math.abs(Math.abs(a) - Math.abs(b)) < 1e-8
      ? "Beide Gruppen trugen gleich stark dazu bei."
      : Math.abs(a) > Math.abs(b)
        ? `Ausschlaggebend war der ${a > 0 ? "höhere" : "niedrigere"} Rang der Asset Manager.`
        : `Ausschlaggebend war der ${b > 0 ? "höhere" : "niedrigere"} Rang der nicht meldepflichtigen Teilnehmer.`;
  return `${ranks} Der Spread ${fact.delta > 0 ? "stieg" : "sank"}. ${source}`;
}

function explainBitcoin(fact, positions) {
  if (fact.delta === null)
    return "Der Vergleichskurs vor sieben Tagen fehlt. Die Wochenrichtung bleibt offen.";
  const previous = fact.previous;
  const daily =
    previous?.value > 0 &&
    Date.parse(fact.date) - Date.parse(previous.date) === DAY
      ? Number((100 * (fact.value / previous.value - 1)).toFixed(2))
      : null;
  const week = Number(fact.delta.toFixed(2));
  let text =
    week === 0
      ? "Bitcoin blieb auf Wochensicht gerundet stabil."
      : `Bitcoin liegt im Wochenvergleich im ${week > 0 ? "Plus" : "Minus"}.`;
  if (daily !== null) {
    text +=
      ` Zum Vortag ${daily > 0 ? "+" : ""}${fmt(daily, "%")}` +
      (daily * week < 0 ? " gegen die Wochenrichtung." : ".");
  }
  if (positions?.delta != null) {
    const move = Number(positions.delta.toFixed(2));
    text += ` Der Nettoanteil der Asset Manager ${move > 0 ? "stieg" : move < 0 ? "sank" : "blieb gerundet gleich"} laut CFTC. Auch Absicherungen beeinflussen ihn.`;
  }
  return text;
}

function assetBrief(equity) {
  const id = equity ? "cotGap" : "btc",
    extraId = equity ? "posAbove40" : "btcManagers";
  const fact = weeklyFact(id),
    extra = weeklyFact(extraId);
  const title = equity ? "Equities" : "Crypto";
  const label = equity ? "S&P 500 · CFTC-Rangspread" : "Bitcoin · BTC/USD";
  const secondary = equity
    ? "Indexfutures über 40W-Mittel"
    : "CME · Asset Manager netto";
  const value = !fact
    ? "—"
    : equity
      ? rankLabel("value", fact.value) + " Rangpkt."
      : fmt(fact.value, "USD");
  const text = !fact
    ? "Kein aktueller, vollständiger Datenstand für diese Einordnung."
    : equity
      ? explainSpread(fact)
      : explainBitcoin(fact, extra);
  return `<article class="panel brief" data-asset="${title}">
    <div class="brief-head"><h2>${title}</h2><button data-tab="${equity ? "Internals" : "Crypto"}">${equity ? "Positionierung" : "Bitcoin"} →</button></div>
    <div class="tag">FAKTEN · ${equity ? "CFTC" : "Coin Metrics Community / CFTC"}</div>
    <button class="brief-main" ${equity ? 'data-tab="Internals"' : 'data-id="btc"'}>
      <span>${label}</span>
      <strong class="value">${value}</strong>
      <small>${fact ? fact.date + " · " + comparison(id, fact) : "Kein aktueller Wert"}</small>
      ${fact ? plot(segment(series[id], equity ? "1Y" : "3M"), false, id) : ""}
    </button>
    <button class="brief-extra" data-id="${extraId}"><span>${secondary} →</span><strong>${extra ? fmt(extra.value, "%") : "—"}</strong>
      <small>${extra ? extra.date + " · " + comparison(extraId, extra) : "Kein aktueller Wert"}</small></button>
    <div class="tag">EINORDNUNG</div><p>${text}</p>
  </article>`;
}

let contextFocus = "us10";
const contextIds = ["us10", "real", "curve", "funding"];
function decisionView() {
  const real = weeklyFact("real");
  const direction = real?.delta == null ? null : Number(real.delta.toFixed(2));
  const macro =
    direction === null
      ? "Kein aktueller Wochenvergleich für den Realzins."
      : direction === 0
        ? "Der zehnjährige Realzins blieb gerundet stabil."
        : `Der zehnjährige Realzins ${direction > 0 ? "stieg" : "sank"}. Damit ${direction > 0 ? "erhöhte" : "verringerte"} sich die inflationsbereinigte Vergleichsrendite für riskante Anlagen.`;
  const context = contextIds
    .map((id) => {
      const fact = weeklyFact(id);
      return `<button class="panel context-item" data-id="${id}">
      <span>${find(id)[1]} →</span>
      <strong>${fact ? fmt(fact.value, find(id)[3]) : "—"}</strong>
      <small>${fact ? comparison(id, fact) + "<br>" + fact.date : "Kein aktueller Wert"}</small>
    </button>`;
    })
    .join("");
  return `<div class="briefs">${assetBrief(true)}${assetBrief(false)}</div>
    ${calendarView(true)}
    <div class="brief-head"><h2>Global Macro · gemeinsamer Kontext</h2><button data-tab="Macro">Vertiefen →</button></div>
    <div class="context-grid">${context}</div>
    <p class="context-note"><span class="tag">EINORDNUNG</span> ${macro}</p>
    <p class="muted">Die Beobachtungen liefern keine validierte Prognose. Berichtsstände können voneinander abweichen.</p>
    <details class="context-history"><summary>Makrochart · zuletzt gewählte Kontextreihe</summary>${chart(find(contextFocus))}</details>`;
}

const fileLink =
  '<details class="panel"><summary>Eigene Marktdaten auswerten</summary><p>Für eigene lizenzierte Reihen steht die <a href="local.html" target="_blank" rel="noopener">lokale CSV-Auswertung</a> bereit. Die Daten bleiben im separaten Tab.</p></details>';
const gaps = `<details class="panel"><summary>Datenlücken und Abgrenzung</summary>
<p>Für SentimenTrader Confidence, AAII Bull/Bear, CNN Fear &amp; Greed, Forward-EPS und Forward-KGV ist keine zur Weitergabe freigegebene Historie hinterlegt. Die <a href="https://sentimentrader.com/dumb-money">Confidence-Methodik</a>, die <a href="https://www.aaii.com/sentiment-survey">AAII-Umfrage</a> und der <a href="https://www.cnn.com/markets/fear-and-greed">CNN-Index</a> bleiben beim Anbieter. Die CFTC misst Positionierung. Alternative.me misst die Stimmung am Kryptomarkt.</p>
<p>NAAIM erhebt Aktienquoten. Die Positionsquoten der CFTC haben eine andere Bezugsgröße. Die ETF-Vergleiche unter Rotation zeigen Kursentwicklungen. Equal Weight vs. S&amp;P 500 ist ein Hinweis auf Marktbreite, kein Anteil der Aktien über dem 200-Tage-Mittel.</p></details>`;
function render() {
  document.querySelector(".tv-expanded .tv-bar button")?.click();
  const nav = document.querySelector("#nav"),
    c = document.querySelector("#content");
  const activeSection = sectionOf(tab);
  nav.innerHTML = Object.entries(sections)
    .map(
      ([name, views]) =>
        `<button data-section="${name}" ${views.length ? `data-tab="${views[0]}"` : 'disabled title="Für eine spätere Version vorgesehen"'} class="${activeSection === name ? "active" : ""}" aria-pressed="${activeSection === name}">${name}</button>`,
    )
    .join("");
  const views = sections[activeSection];
  document.querySelector("#subnav").innerHTML =
    views.length < 2
      ? ""
      : views
          .map(
            (view) =>
              `<button data-tab="${view}" class="${tab === view ? "active" : ""}" aria-pressed="${tab === view}">${viewNames[view] || view}</button>`,
          )
          .join("");

  const group = spec.filter(
    ([k, , area]) =>
      area === tab &&
      !["fear", "creditStress", "fdStress"].includes(k) &&
      !disabled(k),
  );
  updateStrip();
  switch (tab) {
    case "Overview":
      c.innerHTML = decisionView();
      break;
    case "Internals":
      c.innerHTML = `<div id="cot-proxy"></div><section class="panel" id="positioning"></section>
        <section id="fear" class="panel independent"></section>
        <h2>Positionsbreite · vier Indexfutures</h2>
        <p class="muted">Anteile der Asset Manager im S&amp;P 500, Nasdaq 100, DJIA und S&amp;P 400. Kein Maß für die Kursentwicklung der Indexmitglieder.</p>
        ${grid(positionBasket.map(find))}
        <h2>Aktienbreite &amp; Optionen</h2>${providerPanel(tab)}${grid([find("vixFunds")])}`;
      break;
    case "Indices":
      c.innerHTML =
        "<h2>Aktienindizes</h2>" + providerPanel(tab) + widgetShell("indices");
      break;
    case "Volatility":
      c.innerHTML =
        "<h2>VIX · Laufzeitstruktur</h2>" +
        providerPanel(tab) +
        widgetShell("risk");
      break;
    case "Data Quality":
      c.innerHTML = qualityView();
      bindQuality();
      break;
    case "Fundamentals":
      c.innerHTML = earningsView();
      break;
    case "Rotation":
      c.innerHTML =
        "<h2>Sektor- und Faktorrotation</h2>" + rotationShell() + sectorGrid();
      break;
    case "Calendar":
      c.innerHTML = calendarView();
      break;
    case "Theses":
      mountTheses(c);
      break;
    case "Strategy":
      c.innerHTML = strategyView();
      break;
    case "Research":
      c.innerHTML = `<h2>Market Regime Score</h2>${regimeView(true)}
 <details class="panel"><summary>Forecast Tracker · Historische Arbeitshypothesen · empirisch nicht validiert</summary>
 <p>Übernommen aus dem Research Lab der V0.8. Als Erstellungsdatum ist dort der 12.12.2026 angegeben. Beide Hypothesen sind statisch, ohne automatische Aktualisierung und ohne Einfluss auf Marktindikatoren.</p>
 <div class="row"><span>S&amp;P 500 Ende 2027</span><strong>7.700</strong></div><div class="row"><span>Bitcoin Ende 2027</span><strong>65.000 USD</strong></div></details>${gaps}`;
      break;
    case "Markets":
      c.innerHTML =
        "<h2>Rohstoffe &amp; Devisen</h2>" +
        providerPanel(tab) +
        grid(group) +
        widgetShell("markets");
      break;
    case "Macro":
      c.innerHTML =
        labourView() +
        surveyView() +
        "<h2>Makroökonomie</h2>" +
        grid(
          group.filter(
            ([id]) => !labourIds.includes(id) && !surveyIds.includes(id),
          ),
        );
      break;
    case "Liquidity":
      c.innerHTML = liquidityView(group);
      break;
    case "Credit":
      c.innerHTML =
        creditView(group) +
        "<p class='muted'>Die Zinsvolatilität beruht auf Treasury-Renditen. Commercial-Paper-Spreads und OAS sind deaktiviert.</p><h2>MOVE · implizite Zinsvolatilität</h2>" +
        providerPanel(tab) +
        `<section class="panel"><div class="tag">HYG / LQD · KREDITMARKT</div><div id="rotation-chart"></div><small>Prozentuale ETF-Kursentwicklung in USD ohne Ausschüttungen.</small></section>`;
      break;
    case "Crypto":
      c.innerHTML = `<h2>Bitcoin &amp; On-Chain</h2>${grid(group)}<p class="muted">∗ Eigene Näherungen mit Coin Metrics Community. Der CFTC-Anteil zeigt Futures-Positionen. Für Spot-ETF-Flüsse fehlt eine zur Weitergabe freigegebene Historie.</p>${fngShell()}${widgetShell("crypto")}`;
      break;
    default:
      c.innerHTML = `<h2>${tab}</h2>${grid(group)}`;
  }
  if (["Research", "Credit", "Internals", "Crypto", "Rotation"].includes(tab))
    c.insertAdjacentHTML("beforeend", fileLink);
  mountWidgets();
  mountPanel();
  mountIndependent();
  mountComposite();
  mountProxy();
  mountRotation();
  mountFng();
}
const dialog = document.querySelector("#detail");
function detail(id) {
  selected = id;
  if (
    ["Quartal", "Monat"].includes(frequency(id)) &&
    ["1M", "3M"].includes(range)
  )
    range = "5Y";
  document.querySelector("#detailContent").innerHTML = chart(find(id), true);
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
}
dialog.addEventListener("close", () => {
  const focus = document.querySelector("#content .focus");
  if (focus && contextIds.includes(selected)) {
    contextFocus = selected;
    focus.outerHTML = chart(find(contextFocus));
  }
});
document.addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.horizon) {
    strategyHorizon = b.dataset.horizon;
    document.querySelector("#strategy").outerHTML = strategyView();
    document.querySelector("#strategy .active").focus({ preventScroll: true });
    return;
  }
  if (b.dataset.tab) {
    tab = b.dataset.tab;
    render();
    document
      .querySelector("nav .active")
      .scrollIntoView({ block: "nearest", inline: "nearest" });
    window.scrollTo(0, 0);
  }
  if (b.dataset.id) detail(b.dataset.id);
  if (b.dataset.range) {
    range = b.dataset.range;
    if (dialog.open) detail(selected);
    else {
      const focus = b.closest(".focus");
      focus.outerHTML = chart(find(focus.dataset.series));
    }
  }
  if (b.dataset.provider) {
    panelIndex[tab] = Number(b.dataset.provider);
    b.closest(".embed").outerHTML = providerPanel(tab);
    mountPanel();
  }
});
async function load() {
  const status = document.querySelector("#status"),
    refresh = document.querySelector("#refresh");
  refresh.disabled = true;
  status.textContent = "Daten werden geladen …";
  try {
    const res = await fetch("./direct-v1.json", {
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(20000),
    });
    if (!res.ok) throw Error("HTTP " + res.status);
    const data = await res.json();
    if (!verifiedSnapshot(data)) throw Error("Herkunft nicht bestätigt");
    const clean = normalize(data);
    const errors = Array.isArray(data.errors) ? data.errors : [];
    const stamp = new Date(data.updated);
    const ts = Number.isFinite(+stamp)
      ? stamp.toISOString().slice(0, 16).replace("T", " ") + " UTC"
      : "unbekannt";
    if (data.version !== "0.8.8" || !data.ids || !data.sources)
      throw Error("Falscher Snapshot");
    const accepted = Object.fromEntries(
      Object.entries(clean).filter(
        ([id]) => data.ids[id]?.length && !disabled(id, data),
      ),
    );
    if (
      !Object.keys(accepted).length ||
      !Number.isFinite(+stamp) ||
      +stamp > Date.now() + 60000
    )
      throw Error("Ungültiger Stand");
    if (snapshot.updated !== data.updated) workflowInfo = "";
    snapshot = data;
    series = accepted;
    checkWorkflow();
    const old = Object.keys(series).filter((id) =>
      stale(id, series[id].at(-1)),
    ).length;
    const n = Object.keys(series).length;
    if (!values(find(selected)).length) selected = Object.keys(series)[0];
    status.textContent = `${n} Reihen · Snapshot ${ts} · Zeitverzögert${old ? " · " + old + " veraltet" : ""}${errors.length ? " · Abruffehler: " + errors.join(", ") : ""}`;
    status.className =
      old ||
      errors.length ||
      n < Object.keys(snapshot.ids).filter((k) => !disabled(k)).length
        ? "warn"
        : "";
  } catch {
    status.textContent = Object.keys(series).length
      ? "Aktualisierung fehlgeschlagen · zuvor geladene Daten bleiben sichtbar."
      : "Daten konnten nicht geladen werden. Keine Demo-Daten.";
    status.className = "warn";
  } finally {
    refresh.disabled = false;
  }
  render();
}
if (document.querySelector("#refresh")) {
  document.querySelector("#refresh").onclick = () => {
    fngError = false;

    load();
  };
  render();
  load();
}

function labourView() {
  const trend = (id, label) => {
    const rows = series[id] || [],
      last = rows.at(-1),
      base = rows.find(
        (r) => Date.parse(r.date) === Date.parse(last.date) - 28 * DAY,
      );
    if (
      stale(id, last) ||
      !base ||
      last.date !== series[derived[id][0]]?.at(-1)?.date
    )
      return label + " · Kein aktueller Vierwochenvergleich.";
    const delta = last.value - base.value;
    return (
      label +
      (delta === 0
        ? " bleiben unverändert."
        : ` ${delta > 0 ? "steigen" : "sinken"} im Vierwochenschnitt um ${fmt(Math.abs(delta), "Anträge")} gegenüber vier Wochen zuvor.`)
    );
  };
  return `<section id="labour"><h2>Labour Market Monitor</h2>
 <div class="panel"><div class="tag">US Department of Labor · national · saisonbereinigt</div>
 <p>${trend("claims4", "Erstanträge")} ${trend("continued4", "Fortlaufende Anträge")}</p>
 ${series.claims?.length === 3 ? '<p class="warn">Nur drei Wochen aus der <a href="https://www.dol.gov/ui/data.pdf">DOL-Wochenmeldung</a>. Die XML-Historie fehlt.</p>' : ""}
 <small>Woche bis Samstag · Fortlaufende Anträge erscheinen eine Woche später. Vorläufige Angaben können sich ändern. Die Zahlen erfassen nur die Arbeitslosenversicherung.</small></div>
 ${grid(labourIds.filter((id) => !disabled(id)).map(find))}
 </section>`;
}
function incompleteMacro(id, row) {
  if (!(monthlyMacro.includes(id) || fundingIds.includes(id)) || !derived[id])
    return false;
  return derived[id].some((k) => row?.date !== series[k]?.at(-1)?.date);
}
function currentReading(id) {
  const row = series[id]?.at(-1);
  return row && !stale(id, row) && !incompleteMacro(id, row) ? row : null;
}
function tiles(ids) {
  return grid(ids.filter((id) => !disabled(id)).map(find));
}
function surveyView() {
  const pay = currentReading("payGain"),
    momentum = currentReading("payMomentum");
  const gap = currentReading("u3gap");
  const delta = currentReading("u3change3");
  return `<section id="surveys"><h2>Beschäftigung und Löhne</h2>
  <div class="panel"><div class="tag">BLS · CEA / GPO · saisonbereinigt</div>
  <p>${pay ? `Payrolls ${pay.date.slice(0, 7)} · ${deltaText(pay.value, "Tsd.")} zum Vormonat.` : "Keine aktuelle Monatsänderung der Payrolls."}
  ${momentum && momentum.value !== 0 && pay && momentum.date === pay.date ? `Der monatliche Zuwachs liegt im Dreimonatsmittel ${fmt(Math.abs(momentum.value), "Tsd.")} ${momentum.value < 0 ? "unter" : "über"} dem vorherigen Dreimonatsmittel.` : ""}
  ${delta ? `U3 ${delta.date.slice(0, 7)} · ${deltaText(delta.value, "PP")} in drei Monaten.` : ""}</p>
  <small>* Stundenlohn für Produktion und Beschäftigte ohne Aufsicht in der Privatwirtschaft. ${gap ? `Sahm-Näherung · ${fmt(gap.value, "PP")}.` : "Sahm-Näherung offen · 15 lückenlose aktuelle U3-Monate erforderlich."} Revidierbar, kein Echtzeitindikator. U6 und U6 − U3 bleiben offen.</small></div>
  ${tiles(surveyIds.slice(0, 4))}
  <details class="panel"><summary>Quoten, Arbeitszeit und Veränderungsraten</summary>
  <p>Haushaltsbefragung und Stellenstatistik haben verschiedene Grundgesamtheiten. Lohn und Arbeitszeit beziehen sich nur auf Produktion bzw. Personal ohne Aufsicht in der Privatwirtschaft.</p>
  ${tiles(surveyIds.slice(4))}</details></section>`;
}
function liquidityView(group) {
  const acc = currentReading("m2Accel");
  return `<section id="liquidity"><section id="money"><h2>Monetary Liquidity · M2</h2>
  <div class="panel"><div class="tag">Board of Governors via CEA / GPO · BEA</div>
  <p>${acc ? `${acc.date.slice(0, 7)} · Die nominale Vorjahresrate ${acc.value === 0 ? "ist gegenüber drei Monaten zuvor unverändert" : (acc.value > 0 ? "stieg" : "sank") + " in drei Monaten um " + fmt(Math.abs(acc.value), "PP")}.` : "Keine aktuelle Aussage zur Beschleunigung."}</p>
  <small>Reale M2 in Kaufkraft des PCE-Basisjahrs (BEA). Revidierbare Monatsdurchschnitte. Seit Mai 2020 gehören Spareinlagen zu M1 und bleiben Teil von M2.</small></div>
  ${tiles(moneyIds.slice(0, 4))}
  <details class="panel"><summary>Annualisierte Raten und Dynamik</summary>${tiles(moneyIds.slice(4))}</details></section>
  <h2>Zentralbankliquidität · Einzelkomponenten</h2>
  <p class="muted">TGA am Geschäftsschluss und ON RRP am Operationstag. Ohne die Fed-Bilanz desselben Mittwochs entfällt Net Liquidity. M2 misst die breite Geldmenge.</p>
  ${grid(group.filter(([id]) => !moneyIds.includes(id)))}</section>`;
}
function fundingView() {
  const point = currentReading("funding");
  const position = point && percentile(series.funding);
  const text = point
    ? point.value === 0
      ? "Besichertes und unbesichertes Tagesgeld kosten gleich viel."
      : `Der besicherte Satz liegt ${fmt(Math.abs(point.value), "BP")} ${point.value > 0 ? "über" : "unter"} dem effektiven Fed-Funds-Satz.`
    : "Kein aktueller gemeinsamer Handelstag.";
  return `<section id="funding"><h2>Kurzfristige Refinanzierung</h2>
  <div class="panel"><div class="tag">New York Fed · Overnight · eigene Auswertung</div>
  <p>${point ? point.date + " · " : ""}${text} ${position ? `Der Abstand liegt bei P${Math.round(position.p)} der letzten fünf Jahre.` : ""}</p>
  <small>Quartalsenden, Sicherheitenangebot und geldpolitische Regimewechsel können die Differenz verschieben. Kein Maß für Hochzinsanleihen.</small></div>
  ${tiles(["funding", "sofr", "fed", "dispersion"])}
  <details class="panel"><summary>Repo-Volumen und tägliche Verteilung</summary>${tiles(fundingIds.slice(3))}</details>
  <small>${esc(snapshot.sources?.ny?.credit || "")}</small></section>`;
}
function creditView(group) {
  return `${fundingView()}<h2>Unternehmensanleihen und Marktstress</h2>
 <p class="muted">Unternehmensanleihe-Spreads, OFR-Index und Beiträge deaktiviert. Die Weiterveröffentlichung ist ungeklärt.</p>
 <section class="panel independent" id="fdStress"></section>
 <details class="panel"><summary>Kreditqualität · FDIC</summary><p>Quartalsbeginn als Periodenschlüssel. Die jeweils meldenden Institute können sich durch Fusionen, Neuzugänge und Schließungen ändern. Problemquote, Wachstum und Ausfälle dienen der Einordnung und fließen nicht zusätzlich in den Score ein.</p>
 ${grid(group.filter(([id]) => id.startsWith("fd")))}</details>
 <details class="panel" id="creditStress"><summary>Standards und Zahlungsverzug · quartalsweise · deaktiviert</summary>Keine geprüften Erstveröffentlichungen der bisherigen Reihen.</details>
 <h2>Interest Rate Volatility</h2>${grid(group.filter(([id]) => !id.startsWith("fd") && !fundingIds.includes(id)))}`;
}
