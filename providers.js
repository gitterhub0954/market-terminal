const watchlists = {
  indices: [
    ["FOREXCOM:SPXUSD", "S&P 500 CFD"],
    ["FOREXCOM:NSXUSD", "Nasdaq 100 CFD"],
    ["NASDAQ:SOX", "Halbleiterindex"],
    ["INDEX:DEU40", "DAX"],
  ],
  markets: [
    ["TVC:GOLD", "Gold"],
    ["TVC:UKOIL", "Brent"],
    ["FX:EURUSD", "EUR/USD"],
    ["TVC:DXY", "DXY"],
  ],
  risk: [
    ["CBOE:VIX9D", "9 Tage"],
    ["CBOE:VIX", "30 Tage"],
    ["CBOE:VIX3M", "3 Monate"],
    ["CBOE:VIX6M", "6 Monate"],
  ],
  crypto: [["BITSTAMP:BTCUSD", "Bitcoin"]],
};
function widgetShell(k) {
  return `<div class="tvwrap"><div data-widget="${k}"></div><details><summary>Einzelne Symbole</summary><div class="tvlinks">${watchlists[k].map(([symbol, label]) => `<a href="https://www.tradingview.com/symbols/${symbol.replace(":", "-")}/" target="_blank" rel="noopener">${label} ↗</a>`).join("")}</div></details><div class="tvnote">Marktdaten via TradingView; ggf. verzögert. ${k === "risk" ? "Implizite S&P-500-Volatilität für vier Horizonte. Kurze Laufzeiten über langen deuten auf kurzfristigen Absicherungsdruck hin. Keine VIX-Futures-Kurve." : k === "indices" ? "S&P 500 und Nasdaq 100 sind CFD-Kursindikationen." : ""} Verfügbarkeit je nach Region und Lizenz.</div></div>`;
}
function mountWidgets() {
  if (!browserAllowed("tv")) return;
  document.querySelectorAll("[data-widget]").forEach((el) => {
    let k = el.dataset.widget,
      items = watchlists[k];
    el.className = "tradingview-widget-container";
    const holder = document.createElement("div");
    holder.className = "tradingview-widget-container__widget";
    el.append(holder);
    const credit = document.createElement("div");
    credit.className = "tradingview-widget-copyright";
    credit.innerHTML =
      '<a href="https://www.tradingview.com/markets/" rel="noopener nofollow" target="_blank"><span class="blue-text">World markets</span></a><span class="trademark"> by TradingView</span>';
    el.append(credit);
    const js = document.createElement("script");
    js.type = "text/javascript";
    js.src =
      "https://s3.tradingview.com/external-embedding/embed-widget-market-overview.js";
    js.async = true;
    js.textContent = JSON.stringify({
      colorTheme: "dark",
      dateRange: "3M",
      locale: "de",
      isTransparent: false,
      showFloatingTooltip: true,
      showSymbolLogo: true,
      showChart: true,
      width: "100%",
      height: "100%",
      tabs: [
        {
          title:
            k === "risk" ? "Volatility" : k === "crypto" ? "Crypto" : "Markets",
          symbols: items.map(([s, d]) => ({ s, d })),
        },
      ],
    });
    watchEmbed(
      js,
      el,
      {
        indices: "Indizes",
        risk: "Volatilität",
        crypto: "Bitcoin",
        markets: "Märkte",
      }[k],
    );
    el.append(js);
  });
}
let fngAttempt = 0,
  fngRows = null,
  fngError = false,
  fngPromise = null,
  fngDays = 365,
  fngFetched = 0;
function parseFng(raw) {
  if (!Array.isArray(raw?.data)) throw Error("Missing data");
  const map = new Map();
  for (const row of raw.data) {
    if (
      !row ||
      !["string", "number"].includes(typeof row.value) ||
      !["string", "number"].includes(typeof row.timestamp)
    )
      continue;
    const v = Number(row.value),
      t = Number(row.timestamp) * 1000;
    if (
      row.value == null ||
      String(row.value).trim() === "" ||
      !Number.isFinite(v) ||
      v < 0 ||
      v > 100 ||
      !Number.isFinite(t) ||
      t <= 0 ||
      t > Date.now()
    )
      continue;
    const date = new Date(t).toISOString().slice(0, 10);
    if (map.has(date)) throw Error("Doppelter Stichtag");
    map.set(date, { date, value: v });
  }
  return [...map.values()].sort((a, b) => a.date.localeCompare(b.date));
}
function fngLabel(v) {
  return v <= 24
    ? "Extreme Angst"
    : v <= 44
      ? "Angst"
      : v <= 55
        ? "Neutral"
        : v <= 74
          ? "Gier"
          : "Extreme Gier";
}
function fngShell() {
  return `<div class="panel" style="margin-bottom:14px"><div class="tag">CRYPTO SENTIMENT · TÄGLICH</div><h2 style="margin:8px 0">Crypto Fear &amp; Greed</h2><div class="ranges">${[
    [30, "1M"],
    [90, "3M"],
    [365, "1J"],
    [1826, "5J"],
  ]
    .map(
      ([n, l]) =>
        `<button data-fng-days="${n}" class="${fngDays === n ? "active" : ""}">${l}</button>`,
    )
    .join(
      "",
    )}</div><div id="fng-chart" aria-live="polite">Daten werden geladen …</div><small>Quelle: <a href="https://alternative.me/crypto/fear-and-greed-index/" target="_blank" rel="noopener">Alternative.me – Crypto Fear &amp; Greed Index</a>. Bitcoin-orientiertes Sentiment, nicht CNNs Aktienmarktindex. Kein Bestandteil des Regime Score.</small></div>`;
}
function drawFng() {
  const el = document.querySelector("#fng-chart");
  if (!el) return;
  if (!fngRows) {
    el.innerHTML = fngError
      ? '<p class="muted">Datenabruf fehlgeschlagen. <button data-fng-retry="1">Erneut versuchen</button></p>'
      : "Daten werden geladen …";
    return;
  }
  const last = fngRows.at(-1),
    end = Date.parse(last.date),
    a = fngRows.filter((r) => Date.parse(r.date) >= end - fngDays * 86400000),
    p = 33,
    w = 550,
    h = 185,
    t0 = Date.parse(a[0].date),
    span = end - t0 || 1;
  const X = (r) => p + ((Date.parse(r.date) - t0) / span) * (w - p - 10),
    Y = (v) => 10 + ((100 - v) / 100) * (h - 35);
  const points = a
    .map((r) => `${X(r).toFixed(2)},${Y(r.value).toFixed(2)}`)
    .join(" ");
  const col =
    last.value <= 44 ? "#e58d87" : last.value <= 55 ? "#9ba9bd" : "#73bba4";

  el.innerHTML = `<div class="regime-top"><div><div class="regime-score" style="color:${col}">${last.value} / 100</div><strong>Alternative.me</strong></div></div><div class="bar" style="margin-top:12px"><i style="width:${last.value}%;background:${col}"></i></div><svg viewBox="0 0 ${w} ${h}" style="display:block;width:100%;margin-top:12px" role="img" aria-label="Historischer Crypto Fear and Greed Index, Skala 0 bis 100"><rect x="${p}" y="${Y(100)}" width="${w - p - 10}" height="${Y(75) - Y(100)}" fill="#73bba4" opacity=".1"/><rect x="${p}" y="${Y(25)}" width="${w - p - 10}" height="${Y(0) - Y(25)}" fill="#e58d87" opacity=".1"/><g font-size="11" fill="#9ba9bd">${[0, 25, 50, 75, 100].map((v) => `<line x1="${p}" x2="${w - 10}" y1="${Y(v)}" y2="${Y(v)}" stroke="#344051"/><text x="${p - 4}" y="${Y(v) + 4}" text-anchor="end">${v}</text>`).join("")}<text x="${p}" y="${h - 5}">${a[0].date}</text><text x="${w - 10}" y="${h - 5}" text-anchor="end">${last.date}</text></g><polyline points="${points}" fill="none" stroke="#8eb3e6" stroke-width="2"/><circle cx="${X(last)}" cy="${Y(last.value)}" r="3" fill="${col}"/></svg><p class="muted" style="font-size:12px;margin:6px 0 12px">Datenstand ${last.date} ${freshness("fng", last)} · ${a.length} Tageswerte${fngError ? " · Neuer Abruf fehlgeschlagen, vorherige Daten bleiben sichtbar." : ""}</p>`;
  historyReadout(el, a, X, (r) => r.value + " / 100");
}
function mountFng(force = false) {
  if (!browserAllowed("alt")) return;
  if (!document.querySelector("#fng-chart")) return;
  drawFng();
  if (
    fngPromise ||
    (!force && ((fngRows && Date.now() - fngFetched < 300000) || fngError))
  )
    return;
  fngAttempt = Date.now();
  fngError = false;
  drawFng();
  fngPromise = (async () => {
    const ctrl = new AbortController(),
      timer = setTimeout(() => ctrl.abort(), 15000);
    try {
      const r = await fetch(snapshot.sources.alt.url, {
        cache: "no-store",
        redirect: "error",
        signal: ctrl.signal,
      });
      if (!r.ok) throw Error("HTTP " + r.status);
      const rows = parseFng(await r.json());
      if (rows.length < 2) throw Error("Missing data");
      fngRows = rows;
      fngFetched = Date.now();
    } catch (e) {
      fngError = true;
    } finally {
      clearTimeout(timer);
      fngPromise = null;
      drawFng();
      updateStrip();
      if (tab === "Data Quality") refreshDirectory();
    }
  })();
}
document.addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.fngDays) {
    fngDays = Number(b.dataset.fngDays);
    document
      .querySelectorAll("[data-fng-days]")
      .forEach((x) =>
        x.classList.toggle("active", Number(x.dataset.fngDays) === fngDays),
      );
    drawFng();
  }
  if (b.dataset.fngRetry) mountFng(true);
});

const rotationPairs = [
  [
    "Equal Weight vs. S&P 500",
    "AMEX:RSP",
    "AMEX:SPY",
    "Breitere Marktführerschaft: RSP stärker als SPY kann auf eine Rotation weg von Mega-Caps hindeuten. Kein direkter Anteil steigender Aktien.",
  ],
  [
    "Value vs. Growth",
    "AMEX:VTV",
    "AMEX:VUG",
    "Relative Stärke von Value gegenüber Growth. Beide ETFs bilden US-Large-Caps ab.",
  ],
  [
    "Halbleiter vs. Nasdaq 100",
    "NASDAQ:SOXX",
    "NASDAQ:QQQ",
    "Zeigt, ob Halbleiter den technologielastigen Vergleichsmarkt über- oder untertreffen.",
  ],
  [
    "Small Caps vs. S&P 500",
    "AMEX:IWM",
    "AMEX:SPY",
    "Relative Stärke kleiner US-Unternehmen als ergänzender Hinweis auf die Breite der Marktbewegung.",
  ],
  [
    "Zyklischer vs. defensiver Konsum",
    "AMEX:XLY",
    "AMEX:XLP",
    "Relative Stärke zyklischer gegenüber defensiven Konsumaktien; auch von Indexzusammensetzung beeinflusst.",
  ],
  [
    "Developed ex USA vs. S&P 500",
    "AMEX:VEA",
    "AMEX:SPY",
    "Geografische Rotation zwischen entwickelten Märkten außerhalb der USA und US-Large-Caps, jeweils in USD.",
  ],
  [
    "High Yield vs. Investment Grade",
    "AMEX:HYG",
    "AMEX:LQD",
    "Ergänzender Kreditmarktvergleich. Unterschiedliche Duration und Ausschüttungen beeinflussen die Kurse; kein Ersatz für Credit Spreads.",
  ],
];
for (const [ticker, label] of Object.entries({
  XLK: "Technologie",
  XLF: "Finanzen",
  XLV: "Gesundheit",
  XLY: "Zyklischer Konsum",
  XLP: "Basiskonsum",
  XLE: "Energie",
  XLI: "Industrie",
  XLB: "Materialien",
  XLU: "Versorger",
  XLRE: "Immobilien",
  XLC: "Kommunikation",
})) {
  rotationPairs.push([
    label + " vs. S&P 500",
    "AMEX:" + ticker,
    "AMEX:SPY",
    "US-Sektor-ETF relativ zum breiten US-Markt. Liegt die Hauptlinie höher, hat der Sektor im gewählten Zeitraum stärker abgeschnitten.",
  ]);
}
const creditPair = rotationPairs.findIndex(
  ([, symbol]) => symbol === "AMEX:HYG",
);
let rotationIndex = 0;
function rotationShell() {
  return `<div class="panel"><div class="tag">INTERMARKET · ETF-KURSVERGLEICH</div><div class="ranges">${rotationPairs.map((p, i) => (i === creditPair ? "" : `<button data-rotation="${i}" class="${i === rotationIndex ? "active" : ""}">${esc(p[0])}</button>`)).join("")}</div><div id="rotation-chart"></div><p class="muted" style="font-size:12px">Prozentuale Kursentwicklung ab Beginn des gewählten Zeitraums in USD. Kein Total Return, keine berechnete Ratio. Externe TradingView-Daten können verzögert oder nicht verfügbar sein; kein Einfluss auf den Regime Score.</p></div>`;
}
function mountRotation() {
  if (!browserAllowed("tv")) return;
  const root = document.querySelector("#rotation-chart");
  if (!root) return;
  const [label, a, b, desc] =
    rotationPairs[tab === "Credit" ? creditPair : rotationIndex];
  const ticker = (x) => x.split(":")[1];
  const url = (x) =>
    "https://www.tradingview.com/symbols/" + x.replace(":", "-") + "/";
  root.innerHTML = `<h2>${esc(label)}</h2><p class="muted">${esc(desc)}</p><div class="row" style="justify-content:flex-start;gap:12px"><span >${ticker(a)} · Hauptlinie</span><span >${ticker(b)} · Vergleich</span></div><div class="tradingview-widget-container"><div class="tradingview-widget-container__widget"></div><div class="tradingview-widget-copyright"><a href="${url(a)}" target="_blank" rel="noopener nofollow">${ticker(a)} Chart</a> by TradingView</div></div><div class="tvlinks"><a href="${url(a)}" target="_blank" rel="noopener">${ticker(a)} ↗</a><a href="${url(b)}" target="_blank" rel="noopener">${ticker(b)} ↗</a></div>`;
  const host = root.querySelector(".tradingview-widget-container");
  const script = document.createElement("script");
  script.type = "text/javascript";
  script.src =
    "https://s3.tradingview.com/external-embedding/embed-widget-symbol-overview.js";
  script.async = true;
  script.textContent = JSON.stringify({
    symbols: [[ticker(a), a + "|1D"]],
    chartOnly: true,
    width: "100%",
    height: "100%",
    locale: "en",
    colorTheme: "dark",
    autosize: true,
    showVolume: false,
    showMA: false,
    hideDateRanges: false,
    hideMarketStatus: true,
    hideSymbolLogo: true,
    scalePosition: "right",
    scaleMode: "Percentage",
    fontSize: "12",
    noTimeScale: false,
    valuesTracking: "1",
    changeMode: "price-only",
    chartType: "line",
    lineWidth: 2,
    lineType: 0,
    lineColor: "#73bba4",
    compareSymbol: { symbol: b, lineColor: "#e5ae79", lineWidth: 2 },
    dateRanges: ["1w|15", "1m|60", "3m|60", "12m|1D"],
    bottomColor: "rgba(0,0,0,0)",
  });
  watchEmbed(script, host, ticker(a) + " · " + ticker(b));
  host.append(script);
}
document.addEventListener("click", (e) => {
  const b = e.target.closest("button[data-rotation]");
  if (!b) return;
  rotationIndex = Number(b.dataset.rotation);
  document
    .querySelectorAll("[data-rotation]")
    .forEach((x) =>
      x.classList.toggle(
        "active",
        Number(x.dataset.rotation) === rotationIndex,
      ),
    );
  mountRotation();
});

// Display licensed series at the provider. Never read or cache iframe quotes.
const panels = {
  Indices: [
    ["S&P 500", "SP:SPX"],
    ["Nasdaq 100", "NASDAQ:NDX"],
    ["Halbleiter", "NASDAQ:SOX"],
  ],
  Markets: [
    ["Gold", "TVC:GOLD"],
    ["Brent", "TVC:UKOIL"],
  ],
  Volatility: [
    ["VIX", "CBOE:VIX"],
    ["VIX 9T", "CBOE:VIX9D"],
    ["VIX 3M", "CBOE:VIX3M"],
    ["VIX 6M", "CBOE:VIX6M"],
  ],
  Credit: [["MOVE", "TVC:MOVE"]],
  Internals: [
    ["S&P 500 über 50-Tage-Linie", "INDEX:S5FI"],
    ["S&P 500 über 200-Tage-Linie", "INDEX:S5TH"],
    ["Put/Call gesamt", "USI:PCC"],
  ],
};
const panelIndex = {};
function providerPanel(name) {
  const i = panelIndex[name] || 0;
  return `<section class="panel embed"><div class="tag">TradingView · Anbieterchart</div>
 <div class="ranges">${panels[name].map(([label], j) => `<button data-provider="${j}" class="${i === j ? "active" : ""}">${label}</button>`).join("")}</div>
 <div id="provider"></div>
 <small>Anzeige durch TradingView, ggf. verzögert. Symbol, Region und Datenlizenz bestimmen die Verfügbarkeit. Keine Übernahme ins Modell.
 ${name === "Internals" ? "S5FI und S5TH zeigen die Anteile über dem 50- bzw. 200-Tage-Mittel. Ein hohes Put/Call-Verhältnis deutet auf mehr Absicherung hin." : ""}</small></section>`;
}
// Enlarge in place so the vendor iframe keeps its symbol, zoom and interval.
function chartFrame(host, title) {
  const frame = document.createElement("div");
  frame.className = "tv-frame";
  const bar = document.createElement("div");
  bar.className = "tv-bar";
  const label = document.createElement("strong");
  label.textContent = title;
  const toggle = document.createElement("button");
  toggle.textContent = "Vergrößern";
  toggle.setAttribute("aria-expanded", "false");
  bar.append(label, toggle);
  host.before(frame);
  frame.append(bar, host);

  const background = [];
  function expand(open) {
    if (open) {
      for (
        let node = frame;
        node !== document.body;
        node = node.parentElement
      ) {
        for (const other of node.parentElement.children) {
          if (other !== node && !other.inert) {
            other.inert = true;
            background.push(other);
          }
        }
      }
      frame.setAttribute("role", "dialog");
      frame.setAttribute("aria-modal", "true");
      frame.setAttribute("aria-label", title);
    } else {
      for (const el of background.splice(0)) el.inert = false;
      frame.removeAttribute("role");
      frame.removeAttribute("aria-modal");
      frame.removeAttribute("aria-label");
    }
    frame.classList.toggle("tv-expanded", open);
    toggle.textContent = open ? "Schließen" : "Vergrößern";
    toggle.setAttribute("aria-expanded", String(open));
    toggle.focus({ preventScroll: true });
  }
  toggle.onclick = () => expand(!frame.classList.contains("tv-expanded"));
  frame.onkeydown = (e) => {
    if (e.key === "Escape" && frame.classList.contains("tv-expanded"))
      expand(false);
  };
}

function watchEmbed(script, host, title) {
  chartFrame(host, title);
  script.onerror = () => {
    host.classList.add("tv-failed");
    host.querySelector(".tradingview-widget-container__widget").innerHTML =
      '<p class="warn">TradingView konnte nicht geladen werden.</p>';
  };
}
function mountPanel() {
  if (!browserAllowed("tv")) return;
  const root = document.querySelector("#provider");
  if (!root) return;
  const [name, symbol] = panels[tab][panelIndex[tab] || 0];
  const url =
    "https://www.tradingview.com/symbols/" + symbol.replace(":", "-") + "/";
  root.innerHTML = `<div class="tradingview-widget-container"><div class="tradingview-widget-container__widget"></div><div class="tradingview-widget-copyright"><a href="${url}" rel="noopener nofollow" target="_blank">${name} · ${symbol}</a> by TradingView</div></div>`;
  const script = document.createElement("script");
  script.src =
    "https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js";
  script.async = true;
  script.textContent = JSON.stringify({
    autosize: true,
    symbol,
    interval: "D",
    theme: "dark",
    locale: "de",
    allow_symbol_change: false,
    range: "12M",
    withdateranges: true,
    hide_side_toolbar: true,
    style: "3",
  });
  const host = root.firstElementChild;
  watchEmbed(script, host, name);
  host.append(script);
}

function historyReadout(root, rows, X, label) {
  const svg = root.querySelector("svg");
  const cursor = document.createElementNS("http://www.w3.org/2000/svg", "line");
  cursor.setAttribute("y1", "10");
  cursor.setAttribute("y2", "160");
  cursor.setAttribute("stroke", "currentColor");
  cursor.setAttribute("stroke-dasharray", "3 4");
  svg.append(cursor);
  const output = document.createElement("output");
  const slider = document.createElement("input");
  slider.type = "range";
  slider.min = 0;
  slider.max = rows.length - 1;
  slider.value = slider.max;
  slider.setAttribute("aria-label", "Historischen Wert anzeigen");
  const update = () => {
    const r = rows[slider.value];
    output.textContent = r.date + " · " + label(r);
    for (const attr of ["x1", "x2"]) cursor.setAttribute(attr, X(r));
  };
  slider.oninput = update;
  svg.after(slider, output);
  svg.onpointerdown = svg.onpointermove = (e) => {
    const rect = svg.getBoundingClientRect();
    const x = ((e.clientX - rect.left) * 550) / rect.width;
    slider.value = rows.reduce(
      (i, r, j) => (Math.abs(X(r) - x) < Math.abs(X(rows[i]) - x) ? j : i),
      0,
    );
    update();
  };
  update();
}
