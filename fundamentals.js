let fundamentalSnapshot = {},
  shillerRows = [],
  shillerRetrieved,
  shillerError = false,
  shillerRequest;
const fundCharts = new Map();
const fundObservers = [];
function resetValuation() {
  shillerRequest?.abort();
  shillerRequest = null;
  shillerError = false;
  shillerRetrieved = null;
  shillerRows = [];
}
async function loadValuation() {
  const controller = new AbortController();
  shillerRequest = controller;
  const timer = setTimeout(() => controller.abort(), 16000);
  try {
    const response = await fetch(shillerPackage, {
      signal: controller.signal,
      cache: "no-cache",
      referrerPolicy: "no-referrer",
    });
    if (!response.ok) throw Error("Shiller response");
    const text = await response.text();
    if (controller !== shillerRequest) return;
    const now = new Date().toISOString();
    shillerRows = shillerHistory(text, now);
    shillerRetrieved = now;
    // Keep source metadata only. Never save the upstream price or earnings file.
    try {
      localStorage.setItem(
        "fundamentals.shiller.metadata",
        JSON.stringify({
          retrieved: now,
          source: shillerPackage,
          frequency: "monthly",
          published: null,
          pointInTime: false,
          observations: shillerRows.map((r) => r.date),
          units: {
            eps: "USD TTM",
            pe: "x",
            cape: "x",
            yieldTTM: "%",
            rate: "%",
            ttmSpread: "pp",
            ecy: "pp",
          },
        }),
      );
    } catch {
      /* Storage may be disabled in private browsing. */
    }
  } catch {
    if (controller === shillerRequest) shillerError = true;
  } finally {
    clearTimeout(timer);
    if (controller === shillerRequest) {
      shillerRequest = null;
      mountFundamentals();
    }
  }
}
function fundNumber(value, unit = "", digits = 2) {
  if (!finite(value)) return "—";
  return (
    value.toLocaleString("de-DE", {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
    }) + unit
  );
}
const fundDate = (row) => row?.date?.slice(0, 7) || "—";
const lastValid = (rows, key) => rows.findLast((r) => finite(r[key]));
const fundAge = (row, days) =>
  !row ||
  !validDate(row.date) ||
  Math.floor(Date.now() / DAY) - Date.parse(row.date) / DAY > days;
function fundTile(label, value, unit, note, dated, days = 150) {
  return `<div class="panel fund-tile"><small>${label}</small><strong>${fundNumber(value, unit)}</strong><small>${note}</small>
  ${dated ? `<small class="${fundAge(dated, days) ? "warn" : ""}">${fundDate(dated)}${fundAge(dated, days) ? " · veraltet" : ""}</small>` : ""}</div>`;
}
const fundColors = ["#60d9b7", "#90bfff", "#efbc7c", "#ec9798"];
function fundPanel(id, title, charts) {
  fundCharts.set(id, charts);
  return `<section class="panel fund-monitor" id="${id}"><div class="proxy-head"><h3>${title}</h3>
    ${charts.length > 1 ? `<select aria-label="${title} · Datenreihe">${charts.map((c, i) => `<option value="${i}">${c.name}</option>`).join("")}</select>` : ""}
    </div><div class="fund-body"></div></section>`;
}
function showMonitor(panel, config) {
  const host = panel.querySelector(".fund-body");
  const { lines, note, band, interval = 45 } = config;
  const last = config.rows.findLastIndex((r) =>
    lines.some(([key]) => finite(r[key])),
  );
  const rows = config.rows.slice(0, last + 1);
  if (
    !rows.length ||
    !rows.some((r) => lines.some(([key]) => finite(r[key])))
  ) {
    host.innerHTML = `<p class="warn">Keine verwertbaren Beobachtungen verfügbar.</p><small>${note}</small>`;
    return;
  }
  let years = config.years ?? 5;
  let index = rows.length - 1;
  function paint() {
    if (!host.isConnected || !host.clientWidth) return;
    const end = Date.parse(rows.at(-1).date);
    const start = years
      ? Date.parse(shiftMonth(rows.at(-1).date, -12 * years))
      : Date.parse(rows[0].date);
    const first = rows.findIndex((r) => Date.parse(r.date) >= start);
    const data = rows.slice(first);
    const width = host.clientWidth,
      height = width < 500 ? 175 : 220,
      l = width < 500 ? 48 : 57,
      right = width - 9;
    const keys = lines.map(([k]) => k).concat(band || []);
    const vals = data.flatMap((r) => keys.map((k) => r[k])).filter(finite);
    const lo = vals.length ? Math.min(...vals) : 0,
      hi = vals.length ? Math.max(...vals) : 1;
    const pad = (hi - lo) * 0.09 || 1;
    const y = (v) =>
      height - 10 - ((v - lo + pad) / (hi - lo + 2 * pad)) * (height - 20);
    const x = (r) =>
      l +
      ((Date.parse(r.date) - Date.parse(data[0].date)) /
        Math.max(1, end - Date.parse(data[0].date))) *
        (right - l);
    const xs = data.map(x);
    function segments(required) {
      const parts = [];
      let chain;
      data.forEach((r, i) => {
        if (!required.every((k) => finite(r[k]))) {
          chain = null;
          return;
        }
        if (
          !chain ||
          Date.parse(r.date) - Date.parse(data[i - 1].date) > interval * DAY
        ) {
          chain = [];
          parts.push(chain);
        }
        chain.push(i);
      });
      return parts;
    }
    const coords = (indices, k) =>
      indices
        .map((i) => xs[i].toFixed(2) + "," + y(data[i][k]).toFixed(2))
        .join(" ");
    const zones = band
      ? segments(band)
          .map(
            (s) =>
              `<polygon points="${coords(s, band[0])} ${coords(s.slice().reverse(), band[1])}" fill="var(--blue)" opacity=".12"/>`,
          )
          .join("")
      : "";
    const grid = Array.from({ length: 5 }, (_, i) => {
      const v = lo - pad + (i * (hi - lo + 2 * pad)) / 4;
      return `<line x1="${l}" x2="${right}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${l - 7}" y="${y(v) + 4}" text-anchor="end">${fundNumber(v, "", Math.abs(v) > 99 ? 0 : 1)}</text>`;
    }).join("");
    const traces = lines
      .map(([key, , , dash], n) => {
        const parts = segments([key]);
        return parts
          .map(
            (s) =>
              `<polyline points="${coords(s, key)}" fill="none" stroke="${fundColors[n]}" stroke-linejoin="round" stroke-width="1.8" ${dash ? 'stroke-dasharray="5 4"' : ""}/>` +
              (s.length === 1 || data.length < 25
                ? s
                    .map(
                      (i) =>
                        `<circle cx="${xs[i]}" cy="${y(data[i][key])}" fill="${fundColors[n]}" r="2.6"/>`,
                    )
                    .join("")
                : ""),
          )
          .join("");
      })
      .join("");
    const range = config.fixed
      ? ""
      : `<div class="ranges">${[3, 5, 10, 0].map((n) => `<button data-period="${n}" class="${n === years ? "active" : ""}" aria-pressed="${n === years}">${n ? n + "J" : "Max"}</button>`).join("")}</div>`;
    host.innerHTML = `<div class="proxy-head"><strong class="fund-stamp"></strong>${range}</div>
    <output></output><svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${config.name}">
    ${zones}${grid}${lo <= 0 && hi >= 0 ? `<line x1="${l}" x2="${right}" y1="${y(0)}" y2="${y(0)}" stroke="var(--muted)"/>` : ""}
    ${traces}<line class="cross" y1="10" y2="${height - 10}" stroke="var(--muted)" stroke-dasharray="3 3"/>
    ${lines.map((_, n) => `<circle class="marker" r="4" fill="${fundColors[n]}" stroke="var(--panel)"/>`).join("")}</svg>
    <div class="proxy-dates"><span>${fundDate(data[0])}</span><span>${fundDate(data.at(-1))}</span></div>
    <input type="range" min="0" max="${data.length - 1}" aria-label="${config.name} · Zeitpunkt">
    <small>${note}</small>`;
    const svg = host.querySelector("svg"),
      slider = host.querySelector("input");
    function inspect(i) {
      index = i + first;
      const r = data[i];
      slider.value = i;
      host.querySelector(".fund-stamp").textContent = r.date;
      for (const attr of ["x1", "x2"])
        svg.querySelector(".cross").setAttribute(attr, xs[i]);
      const dots = svg.querySelectorAll(".marker");
      host.querySelector("output").innerHTML = lines
        .map(([key, name, unit], n) => {
          dots[n].setAttribute("cx", xs[i]);
          dots[n].setAttribute(
            "visibility",
            finite(r[key]) ? "visible" : "hidden",
          );
          if (finite(r[key])) dots[n].setAttribute("cy", y(r[key]));
          return `<span style="color:${fundColors[n]}">${name} <b>${fundNumber(r[key], unit, unit === " Pers." ? 0 : 2)}</b></span>`;
        })
        .join("");
      slider.setAttribute(
        "aria-valuetext",
        r.date + " · " + host.querySelector("output").innerText,
      );
    }
    svg.onpointermove = svg.onpointerdown = (e) => {
      const at = e.clientX - svg.getBoundingClientRect().left;
      inspect(
        xs.reduce(
          (best, n, i) =>
            Math.abs(n - at) < Math.abs(xs[best] - at) ? i : best,
          0,
        ),
      );
    };
    slider.oninput = () => inspect(+slider.value);
    host.querySelectorAll("[data-period]").forEach(
      (b) =>
        (b.onclick = () => {
          years = +b.dataset.period;
          index = rows.length - 1;
          paint();
        }),
    );
    inspect(Math.max(0, index - first));
  }
  paint();
  return observeChartWidth(host, paint);
}

const sectorColumns = [
  ["name", "Sektor", ""],
  ["percentile", "TTM-Rang", ""],
  ["forward", "KGV NTM", "×"],
  ["trailing", "KGV TTM", "×"],
  ["growth", "EPS · 5J p. a.", " %"],
  ["margin", "Nettomarge", " %"],
  ["peg", "PEG", "×"],
];
const sectorNames = [
  "Technologie",
  "Kommunikation",
  "Zyklischer Konsum",
  "Basiskonsum",
  "Energie",
  "Finanzen",
  "Gesundheit",
  "Industrie",
  "Grundstoffe",
  "Immobilien",
  "Versorger",
];
function sectorTable(root, rows) {
  let key = "percentile",
    ascending = false;
  const sectors = sectorNames.map(
    (name) => rows.find((s) => s.name === name) || { name },
  );
  function paintTable() {
    const table = root.querySelector("table");
    sectors.sort((a, b) => {
      if (key !== "name") {
        if (!finite(a[key])) return finite(b[key]) ? 1 : 0;
        if (!finite(b[key])) return -1;
      }
      const result =
        key === "name" ? a.name.localeCompare(b.name, "de") : a[key] - b[key];
      return ascending ? result : -result;
    });
    table.innerHTML = `<thead><tr>${sectorColumns.map(([id, label]) => `<th scope="col" aria-sort="${id !== key ? "none" : ascending ? "ascending" : "descending"}"><button data-sort="${id}">${label} ${id === key ? (ascending ? "↑" : "↓") : "↕"}</button></th>`).join("")}</tr></thead>
    <tbody>${sectors
      .map(
        (row) =>
          `<tr><th scope="row">${esc(row.name)}</th>${sectorColumns
            .slice(1)
            .map(([id, , unit]) => {
              const v = row[id];
              if (!finite(v)) return '<td aria-label="Nicht verfügbar">—</td>';
              if (id === "percentile")
                return `<td style="background:rgba(125,179,255,${0.04 + v * 0.0036})">P${Math.round(v)}</td>`;
              return `<td>${fundNumber(v, unit, unit === " %" ? 1 : 2)}</td>`;
            })
            .join("")}</tr>`,
      )
      .join("")}</tbody>`;
    table.querySelectorAll("button").forEach(
      (b) =>
        (b.onclick = () => {
          ascending =
            b.dataset.sort === key ? !ascending : b.dataset.sort === "name";
          key = b.dataset.sort;
          paintTable();
          table
            .querySelector(`[data-sort="${key}"]`)
            .focus({ preventScroll: true });
        }),
    );
  }
  paintTable();
}
function fundSummary(pe, eps, survey, relative, cape) {
  const rank = pe?.pe_percentile;
  const value =
    finite(rank) && !fundAge(pe, 150)
      ? `${rank >= 80 ? "Historisch teuer" : rank <= 20 ? "Historisch günstig" : rank > 50 ? "Über dem Median" : rank < 50 ? "Unter dem Median" : "Am Median"} · P${Math.round(rank)}`
      : "Keine aktuelle Einordnung";
  const delta = survey?.change3;
  const expectation =
    !fundAge(survey, 150) && finite(delta)
      ? `Die US-Gewinnprognose (SPF) für ${survey.target} ${delta > 0 ? "stieg" : delta < 0 ? "sank" : "blieb stabil"}${delta ? " um " + fundNumber(Math.abs(delta), " %") : ""} seit der Vorumfrage.`
      : "Keine aktuelle SPF-Revision.";
  const yieldText =
    !fundAge(relative, 150) && finite(relative?.ttmSpread)
      ? `${fundNumber(Math.abs(relative.ttmSpread), " PP")} ${relative.ttmSpread < 0 ? "unter" : relative.ttmSpread > 0 ? "über" : "Differenz zu"} US-10Y`
      : "Kein aktueller Vergleich";
  return `<div class="fund-summary">${[
    [
      "Bewertung · S&P 500",
      value,
      finite(rank)
        ? `TTM-KGV · ${fundDate(pe)}${finite(cape?.cape_percentile) && !fundAge(cape, 90) ? " · CAPE P" + Math.round(cape.cape_percentile) + " (" + fundDate(cape) + ")" : ""}`
        : "KGV-Historie fehlt.",
    ],
    [
      "Gewinne · S&P 500 und USA",
      !fundAge(eps, 150) && finite(eps?.epsGrowth)
        ? `S&P-EPS ${eps.epsGrowth > 0 ? "+" : ""}${fundNumber(eps.epsGrowth, " %")} zum Vorjahr`
        : "Keine aktuelle EPS-Änderung",
      expectation,
    ],
    [
      "Aktien gegenüber Anleihen",
      yieldText,
      `S&P-500-Gewinnrendite · ${fundDate(relative)}. ${finite(relative?.ttmSpread_percentile) ? "Historischer Rang P" + Math.round(relative.ttmSpread_percentile) + "." : "Kein belastbarer Rang."}`,
    ],
  ]
    .map(
      ([tag, title, text]) =>
        `<section class="panel"><div class="tag">${tag}</div><strong>${title}</strong><small>${text}</small></section>`,
    )
    .join("")}</div>`;
}
function fundamentalContent(data, monthly) {
  const market = marketHistory(data.market || [], monthly);
  const survey = data.survey || [],
    s = survey.at(-1),
    p = data.profit,
    annual = market.at(-1);
  const pe = lastValid(monthly, "pe"),
    cape = lastValid(monthly, "cape"),
    eps = lastValid(monthly, "eps");
  const relative = lastValid(monthly, "ttmSpread"),
    ecy = lastValid(monthly, "ecy"),
    erp = data.erp || [];
  const combined = new Map(monthly.map((r) => [r.date, { ...r }]));
  for (const r of erp) combined.set(r.date, { ...combined.get(r.date), ...r });
  const premium = [...combined.values()].sort((a, b) =>
    a.date.localeCompare(b.date),
  );
  const stats = (key, label) => ({
    name: label,
    rows: monthly,
    lines: [
      [key, label, "×"],
      [key + "_median", "Median", "×", true],
    ],
    band: [key + "_low", key + "_high"],
    years: 10,
    note: "Schattierung P20 bis P80 · rollierend 20 Jahre, mindestens 120 frühere Monate. Shiller / DataHub, abgeschlossene Monate. Keine Timing-Aussage.",
  });
  const valTile = (label, row, key) =>
    fundTile(
      label,
      row?.[key],
      "×",
      finite(row?.[key + "_percentile"])
        ? `P${Math.round(row[key + "_percentile"])} · ${row[key + "_deviation"] > 0 ? "+" : ""}${fundNumber(row[key + "_deviation"], " %", 1)} zum Median`
        : "Rang nicht verfügbar",
      row,
      key === "cape" ? 90 : 150,
    );
  const meta = s
    ? `SPF · ${s.survey} · veröffentlicht ${s.date}`
    : "SPF · keine aktuelle Umfrage";
  const sources = `<details class="panel fund-sources"><summary>Quellen, Definitionen und Datenstände</summary>
    <p><a href="https://github.com/datasets/s-and-p-500">Robert Shiller / DataHub</a> · Monatsmittel, nominale Vierquartals-EPS zwischen Quartalen interpoliert. Die Historie kann revidiert werden und später bekannt gewordene Gewinne enthalten. Abruf im Browser ${esc(shillerRetrieved || "—")}.</p>
    <p><a href="https://pages.stern.nyu.edu/adamodar/New_Home_Page/datacurrent.html">Aswath Damodaran, NYU Stern</a> · Jahresstichproben des US-Gesamtmarkts und monatliche implizite Risikoprämie. Datenstand und Veröffentlichung können abweichen.</p>
    <p><a href="https://www.philadelphiafed.org/surveys-and-data/cprof">Philadelphia Fed · SPF</a> · eigene Mediane aus Umfrageteilnehmern, Prognosen für US-Unternehmensgewinne nach Steuern mit IVA und CCAdj ab 2006. <a href="https://fred.stlouisfed.org/series/CPATAX">BEA / ALFRED · CPATAX</a> liefert passende Datenstände. Die bisherige CP-Reihe ohne diese Anpassungen bleibt separat.</p>
    <p>PEG und Wachstum beziehen sich auf einen Fünfjahreshorizont. Keine sektorspezifischen EPS-Beträge. NYU aktualisiert die Branchenwerte jährlich und die Risikoprämie monatlich.</p>
    <p>Build-Abruf ${esc(data.retrieved || "—")}. Nur für die ALFRED-Daten liegen historische Gültigkeitsintervalle vor. Die übrigen Historien sind keine gesicherten Point-in-Time-Reihen. Kein Fundamental-Score. Für die Gewinndimension im Regime-Modell fehlen zeitgerecht dokumentierte Indexrevisionen.</p></details>`;
  const valMon = fundPanel("valuation-monitor", "Valuation Monitor", [
    stats("pe", "S&P 500 · KGV TTM"),
    stats("cape", "Shiller CAPE"),
    {
      name: "USA · Forward & Trailing",
      rows: market,
      interval: 400,
      years: 0,
      fixed: true,
      lines: [
        ["forward", "NTM", "×", true],
        ["trailing", "TTM", "×"],
        ["median", "TTM-Median", "×", true],
      ],
      band: ["low", "high"],
      note: "NYU · US-Gesamtmarkt, Mittel der Firmen-KGVs zum jährlichen Stichtag, nur positive Gewinne. P20–P80 und Median ab fünf früheren Jahresständen. Ausreißer können den Mittelwert verzerren.",
    },
  ]);
  const earningsMon = fundPanel("earnings-monitor", "Earnings Monitor", [
    {
      name: "S&P 500 · EPS TTM",
      rows: monthly,
      lines: [["eps", "EPS TTM", " USD"]],
      years: 10,
      note: "Shiller · nominale Gewinne je Indexeinheit, monatlich interpoliert. Keine freigegebene NTM-EPS-Reihe.",
    },
    {
      name: "S&P 500 · EPS-Wachstum",
      rows: monthly,
      lines: [["epsGrowth", "Zum Vorjahr", " %"]],
      years: 10,
      note: "Vergleich mit demselben Monat des Vorjahres. Bei nicht positiver Basis entfällt die Wachstumsrate.",
    },
    {
      name: "USA · Ist & Prognose",
      rows: profitPath(data.editions || [], s),
      interval: 110,
      years: 0,
      fixed: true,
      lines: [
        ["actual", "BEA · Ist", ""],
        ["expected", "SPF · Schätzung", "", true],
      ],
      note:
        meta +
        ". Mrd. USD, saisonbereinigte Jahresrate. Durchgezogen sind verfügbare BEA-Stände am Umfragetag. Gestrichelt folgen SPF-Schätzungen inklusive noch offener Quartale.",
    },
  ]);
  const revisionMon = fundPanel(
    "revision-monitor",
    "Earnings Revision Monitor",
    [
      {
        name: "Prognoseänderung",
        rows: survey,
        interval: 125,
        lines: [
          ["change3", "3M", " %"],
          ["change12", "12M", " %"],
        ],
        note: "Änderung des SPF-Medians für dasselbe Kalenderjahr gegenüber der Vorumfrage bzw. dem Vorjahr. Ein Quartal entspricht ungefähr drei Monaten. Keine Monatsinterpolation.",
      },
      {
        name: "Anhebungen & Senkungen",
        rows: survey,
        interval: 125,
        lines: [
          ["up", "Höher", " Pers."],
          ["down", "Tiefer", " Pers."],
        ],
        note: "Nur identische Teilnehmer und gleiches Zieljahr. Unveränderte Prognosen zählen zur Vergleichsgruppe.",
      },
      {
        name: "Revisionsbreite",
        rows: survey,
        interval: 125,
        lines: [["breadth", "SPF-Breite", " %"]],
        note: "100 × (Anhebungen − Senkungen) / Zahl der gemeinsam beobachteten Personen. Mindestens fünf Antworten.",
      },
      ...[...new Set(survey.map((r) => r.target))].reverse().map((year) => ({
        name: "Gewinnschätzung " + year,
        rows: sameTarget(survey, year),
        interval: 125,
        fixed: true,
        years: 0,
        lines: [["forecast", "SPF " + year, " Mrd. USD", true]],
        note: "Fester Prognosehorizont. Die Linie zeigt die Schätzungen für ein einziges Zieljahr.",
      })),
    ],
  );
  const premiumMon = fundPanel(
    "premium-monitor",
    "Equity Risk Premium Monitor",
    [
      {
        name: "Prämie & Abstände",
        rows: premium,
        lines: [
          ["erp", "Implizite ERP", " %"],
          ["ttmSpread", "TTM − 10Y", " PP"],
          ["ecy", "Excess CAPE Yield", " PP"],
        ],
        note: "NYU · implizite ERP (T12m) zum Monatsanfang aus einem Cashflow-Modell. Shiller-Abstände für den jeweiligen Beobachtungsmonat. Unterschiedliche Konzepte und Zeitpunkte.",
      },
      {
        name: "S&P 500 · Renditen",
        rows: monthly,
        lines: [
          ["yieldTTM", "Gewinnrendite", " %"],
          ["rate", "US-10Y", " %"],
        ],
        note: "100 / TTM-KGV gegenüber dem nominalen zehnjährigen US-Zins desselben Monats.",
      },
      {
        name: "USA · Forward-Abstand",
        rows: market,
        interval: 400,
        fixed: true,
        years: 0,
        lines: [["forwardSpread", "NTM − 10Y", " PP"]],
        note: "Näherung für den NYU-Gesamtmarkt. 100 / durchschnittliches Forward-KGV abzüglich GS10 des letzten abgeschlossenen Monats. Keine modellbasierte Risikoprämie.",
      },
    ],
  );
  const grid = (items) => '<div class="fund-grid">' + items.join("") + "</div>";
  return `<div class="proxy-head"><h2>Fundamentals</h2><small>USA · Bewertung und Gewinne</small></div>
  ${shillerError ? '<p class="warn">Shiller-Daten nicht abrufbar. <button id="fund-retry">Erneut laden</button></p>' : shillerRequest ? '<p class="muted">Monatsdaten werden geladen …</p>' : ""}
  ${data.errors?.length ? `<p class="warn">Datenlücken · ${data.errors.map(esc).join(", ")}</p>` : ""}
  ${fundSummary(pe, eps, s, relative, cape)}
  <h2>Market Valuation</h2>
  ${grid([valTile("S&P 500 · KGV TTM", pe, "pe"), valTile("Shiller CAPE", cape, "cape"), fundTile("Gewinnrendite TTM", pe?.yieldTTM, " %", "S&P 500 · 100 / KGV", pe), fundTile("Gewinnrendite / US-10Y", relative?.yieldRatio, "×", "Nur bei positivem Zins", relative)])}
  ${valMon}
  <p class="muted">S&P 500 NTM und Nasdaq 100 NTM/TTM · keine freigegebene Indexhistorie. Der Vergleich von Forward und Trailing im Auswahlmenü nutzt den breiten US-Markt von NYU.</p>
  <h2>Earnings &amp; Profitability</h2>
  ${grid([
    fundTile("S&P 500 · EPS TTM", eps?.eps, " USD", "Nominal · Shiller", eps),
    fundTile(
      "EPS-Wachstum",
      eps?.epsGrowth,
      " %",
      "S&P 500 · zum Vorjahr",
      eps,
    ),
    fundTile(
      "Nettogewinnmarge",
      p?.margin,
      " %",
      "US-Gesamtmarkt · NYU",
      p,
      400,
    ),
    fundTile("Umsatzwachstum", p?.revenue, " %", "US-Markt · 5J CAGR", p, 400),
    fundTile("Gewinnwachstum", p?.earnings, " %", "US-Markt · 5J CAGR", p, 400),
    fundTile(
      "Gewinn minus Umsatz",
      p?.difference,
      " PP",
      "Differenz der Wachstumsraten",
      p,
      400,
    ),
    fundTile(
      "Erwartetes EPS-Wachstum",
      p?.epsGrowth,
      " %",
      "US-Markt · 5J p. a.",
      p,
      400,
    ),
    fundTile("Positive Überraschungen", null, "", "Keine belegte Konsensbasis"),
  ])}
  ${earningsMon}
  <h2>Earnings Expectations</h2>
  <p class="muted">${meta} · Gesamtwirtschaftliche US-Nachsteuergewinne. S&P-500-Forward-EPS, Monatsrevisionen und Analystenbreite sind nicht verfügbar.</p>
  ${grid([fundTile("SPF · " + (s?.target || "laufendes Jahr"), s?.current, "", "Mrd. USD · Median", s), fundTile("SPF · " + (s ? s.target + 1 : "Folgejahr"), s?.following, "", "Mrd. USD · Median", s), fundTile("Zuwachs zum Folgejahr", s?.growth, " %", "Verhältnis der Mediane", s), fundTile("Revisionsbreite", s?.breadth, " %", s?.count ? `${s.up} höher · ${s.down} tiefer · ${s.count} gesamt` : "Keine Vergleichsgruppe", s)])}
  ${revisionMon}
  <h2>Relative Valuation</h2>
  ${grid([fundTile("Implizite US-ERP", erp.at(-1)?.erp, " %", "Damodaran · ERP (T12m)", erp.at(-1), 75), fundTile("TTM-Rendite − US-10Y", relative?.ttmSpread, " PP", "S&P 500 · nominal", relative), fundTile("Excess CAPE Yield", ecy?.ecy, " PP", "S&P 500 · realer Vergleich", ecy, 90), fundTile("NTM-Rendite − US-10Y", annual?.forwardSpread, " PP", "US-Markt · Näherung", annual, 400)])}
  ${premiumMon}
  <p class="muted">Excess CAPE Yield = 100 / CAPE minus Realzins. Der Realzins wird als US-10Y abzüglich der annualisierten US-Inflation der vorangegangenen zehn Jahre angenähert. Ein Renditeabstand ist keine modellbasierte ERP.</p>
  <h2>Sector Valuation</h2><section class="panel sector-map">
   <div class="tag">USA · Branchengruppen als Proxy · ${fundDate(annual)}${fundAge(annual, 400) ? " · veraltet" : ""}</div>
   <p>Die Blautöne zeigen ausschließlich den TTM-Rang innerhalb der eigenen Historie. Dunkel steht für niedrig, hell für hoch. Fehlende Werte sind mit — markiert.</p>
   <small class="heat-hint">Weitere Spalten durch seitliches Wischen</small><div class="heat-scroll" tabindex="0" role="region" aria-label="Sortierbare Sektorbewertung"><table aria-label="US-Branchengruppen"></table></div>
   <details><summary>Branchen, Berechnung und Grenzen</summary><p>Je Gruppe der Median ausgewählter NYU-Branchen. Keine offiziellen Indexsektoren. Rang ab sechs früheren Jahreswerten. PEG = TTM-KGV / erwartetes jährliches EPS-Wachstum in Prozent für fünf Jahre. Nur für positives KGV und Wachstum von 1 bis 100 % p. a. Für Immobilien sind KGV und PEG nur eingeschränkt aussagekräftig.</p>
   ${(data.sectors || []).map((r) => `<p>${esc(r.name)} · ${r.industries.map(esc).join(", ")} · ${r.sample} Vergleichsjahre</p>`).join("")}</details>
  </section>${sources}`;
}
function mountFundamentals() {
  fundObservers.splice(0).forEach((o) => o?.disconnect());
  fundCharts.clear();
  const root = document.querySelector("#fundamentals");
  if (!root) return;
  if (!shillerRequest && !shillerRetrieved && !shillerError) loadValuation();
  root.innerHTML = fundamentalContent(fundamentalSnapshot, shillerRows);
  const retry = root.querySelector("#fund-retry");
  if (retry)
    retry.onclick = () => {
      resetValuation();
      mountFundamentals();
    };
  for (const [id, charts] of fundCharts) {
    const panel = root.querySelector("#" + id),
      selector = panel.querySelector("select");
    const i = fundObservers.length;
    const update = () => {
      fundObservers[i]?.disconnect();
      fundObservers[i] = showMonitor(
        panel,
        charts[Number(selector?.value || 0)],
      );
    };
    if (selector) selector.onchange = update;
    update();
  }
  sectorTable(root, fundamentalSnapshot.sectors || []);
}
