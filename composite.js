// The current reading stays fixed while the chart and its drivers move together.
const positioningZones = [
  ["Ausgeprägte Vorsicht", "#ff8685"],
  ["Erhöhte Vorsicht", "#f0b37d"],
  ["Neutral", "#a9bbd4"],
  ["Konstruktiv", "#78c5b7"],
  ["Stark konstruktiv", "#45d9a6"],
];
function positioningZone(value) {
  // Ignore binary representation noise at exact model thresholds.
  const n = Math.round(value * 1e10) / 1e10;
  return positioningZones[
    n < -60 ? 0 : n < -20 ? 1 : n <= 20 ? 2 : n <= 60 ? 3 : 4
  ];
}
const scoreFormat = new Intl.NumberFormat("de-DE", {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
  signDisplay: "exceptZero",
});
const toTenths = (v) => Math.sign(v) * Math.round(Math.abs(v) * 10);
const points = (v) => scoreFormat.format(toTenths(v) / 10);
const driverNames = [
  "Asset Manager",
  "Nicht meldepflichtige Teilnehmer",
  "VIX-Futures Leveraged Funds",
];

function validComposite(r) {
  if (
    ![r.managers, r.small, r.vix].every(isRank) ||
    !Array.isArray(r.parts) ||
    r.parts.length !== 3 ||
    !Number.isFinite(r.value) ||
    Math.abs(r.value) > 100
  )
    return false;
  const expected = [
    0.8 * (r.managers - 50),
    0.8 * (50 - r.small),
    0.2 * (100 - 2 * r.vix),
  ];
  return (
    r.parts.every(
      (x, i) => Number.isFinite(x) && Math.abs(x - expected[i]) < 1e-9,
    ) && Math.abs(r.parts.reduce((sum, x) => sum + x, 0) - r.value) < 1e-9
  );
}

function currentPositioning(last, data) {
  if (!last || stale("positioning", last)) return false;
  // Do not fall back to last week's complete triple after a partial report.
  return (
    ["cotManagers", "cotSmall", "vixFunds"].every(
      (id) => data[id]?.at(-1)?.date === last.date,
    ) &&
    Object.keys(cotCodes).every(
      (id) => !data[id]?.length || data[id].at(-1).date <= last.date,
    )
  );
}

function roundedParts(row) {
  // Distribute the rounding residual to the most under/over-rounded contribution.
  const raw = row.parts.map((x) => x * 10);
  const tenths = row.parts.map(toTenths);
  const diff = toTenths(row.value) - tenths.reduce((a, b) => a + b, 0);
  if (diff) {
    const errors = raw.map((v, i) => (v - tenths[i]) * diff);
    tenths[errors.indexOf(Math.max(...errors))] += diff;
  }
  return tenths.map((n) => n / 10);
}

function explainPositioning(row) {
  const subjects = [
    "Die Nettoquote der Asset Manager",
    "Die Nettoquote der nicht meldepflichtigen Teilnehmer",
    "Die VIX-Nettoquote der Leveraged Funds",
  ];
  const ranks = [row.managers, row.small, row.vix];
  const active = roundedParts(row)
    .map((v, i) => ({ v, i }))
    .filter(({ v }) => v !== 0)
    .sort((a, b) => Math.abs(b.v) - Math.abs(a.v));
  if (!active.length)
    return "Alle drei Gruppen liegen am historischen Median. Ihre Beiträge sind null.";

  // Lead with the largest driver. If signals diverge, name the strongest offset.
  const lead = active[0];
  const opposite = active.find(({ v }) => v * lead.v < 0);
  const direction = lead.v > 0 ? "erhöht" : "senkt";
  const relative = ranks[lead.i] > 50 ? "über" : "unter";
  const magnitude = (v) => points(Math.abs(v)).replace(/^\+/, "");
  const first = `${subjects[lead.i]} liegt ${relative} ihrem Fünfjahresmedian. Das ${direction} den Score um ${magnitude(lead.v)} Punkte.`;
  if (opposite) {
    const verb = opposite.v > 0 ? "erhöht" : "senkt";
    return (
      first +
      ` ${subjects[opposite.i]} ${verb} ihn dagegen um ${magnitude(opposite.v)} Punkte.`
    );
  }
  if (active.length > 1)
    return (
      first +
      " " +
      (active.length === 3
        ? "Beide anderen Beiträge wirken"
        : "Der zweite Beitrag wirkt") +
      " in dieselbe Richtung."
    );
  return first;
}

function drivers(row) {
  const ranks = [row.managers, row.small, row.vix];
  const bars = roundedParts(row)
    .map((part, i) => {
      const start = 50 + Math.min(0, part) * 1.25;
      const color =
        part < 0 ? "var(--red)" : part > 0 ? "var(--green)" : "var(--muted)";
      return `<div class="driver" style="--part:${color}">
      <span>${driverNames[i]}</span><small>${rankLabel("rank", ranks[i])}</small>
      <div class="driver-track"><i style="left:${start}%;width:${Math.abs(part) * 1.25}%"></i></div>
      <strong>${points(part)}</strong></div>`;
    })
    .join("");
  return `<div class="driver-table">${bars}</div>
    <div class="spread-note">CFTC-Rangdifferenz <b>${points(row.managers - row.small)} Rangpunkte</b> · bereits enthalten</div>
    <p class="reading">${explainPositioning(row)}</p>`;
}

function positioningGauge(value) {
  const polar = (score) => {
    const t = ((score + 100) * Math.PI) / 200;
    return [115 - 92 * Math.cos(t), 109 - 92 * Math.sin(t)];
  };
  return `<svg class="score-arc" viewBox="0 0 230 136" role="img" aria-label="Skala von minus 100 bis plus 100, Score ${points(value)}">
    ${positioningZones.map(([, color], i) => `<path d="M${polar(i * 40 - 99)} A92 92 0 0 1 ${polar(i * 40 - 61)}" stroke="${color}" stroke-width="12" fill="none"/>`).join("")}
    <circle cx="${polar(value)[0]}" cy="${polar(value)[1]}" r="7" stroke="var(--panel)" stroke-width="3" fill="white"/>
    <g fill="var(--muted)" text-anchor="middle" font-size="13"><text x="23" y="130">−100</text><text x="115" y="45">0</text><text x="207" y="130">+100</text></g>
    <text class="current-score" x="115" y="100" font-size="36" font-weight="650" fill="var(--ink)" text-anchor="middle">${points(value)}</text>
  </svg>`;
}

let compositeYears = 1,
  compositeObserver;
function mountComposite() {
  compositeObserver?.disconnect();
  const root = document.querySelector("#positioning");
  if (!root) return;
  const rows = (series.positioning || []).filter(validComposite);
  const last = rows.at(-1);
  const current = currentPositioning(last, series);
  const delta = current ? changeAt(rows, "positioning", 0) : null;
  const header = `<div class="proxy-head">
      <div><div class="tag">CFTC · Experimentell</div><h2>Positioning Composite</h2></div>
      <small>${last ? (current ? "Stand " : "Letzter vollständiger Stand ") + last.date : "Keine vollständigen Daten"}</small>
    </div>`;
  if (!last) {
    root.innerHTML =
      header +
      '<p class="warn">Für den Score fehlen gemeinsame CFTC-Daten oder mindestens 250 frühere Vergleichswerte.</p>';
    return;
  }
  const [label, color] = positioningZone(last.value);
  const summary = current
    ? `${positioningGauge(last.value)}
    <div><strong style="color:${color}">${label}</strong>
    <small>Zur Vorwoche <b>${delta === null ? "—" : points(delta)}</b></small></div>`
    : `<p class="warn">Kein aktueller Score. Die CFTC-Daten sind ${stale("positioning", last) ? "veraltet" : "unvollständig"}. Der Verlauf zeigt frühere Berichte.</p>`;
  root.innerHTML =
    header +
    `<div class="score-top"><div class="score-now">${summary}</div>
    <div class="score-history">
      <div class="score-toolbar"><output></output>
        <div class="ranges" role="group" aria-label="Zeitraum des Composite">
        ${[1, 3, 5].map((y) => `<button data-years="${y}">${y}J</button>`).join("")}</div></div>
      <div class="score-plot"></div>
      <input type="range" min="0" aria-label="Berichtswoche des Composite">
    </div></div>
    <h3>Was treibt den Score?</h3>
    <div class="score-drivers"></div>
    <p class="model-warning">Gewichtungen, Signalrichtungen und Schwellenwerte sind unvalidierte Modellannahmen. Absicherung und Arbitrage können VIX-Futures-Positionen prägen. Kein Handelssignal.</p>
    <details><summary>Berechnung, Bewertungszonen und Quelle</summary>
      <p>Wir vergleichen die Nettoanteile am offenen Kontraktvolumen mit mindestens 250 gemeinsamen früheren Berichtstagen der letzten fünf Jahre. Gleichstände zählen halb. A und B stehen für die Ränge von Asset Managern und nicht meldepflichtigen Teilnehmern im E-mini S&amp;P 500. V ist der Rang der Leveraged Funds in VIX-Futures.</p>
      <p>Score = 0,8 × (A − B) + 0,2 × (100 − 2 × V). Die Balken zeigen 0,8 × (A − 50), 0,8 × (50 − B) und den VIX-Beitrag auf derselben Skala von −40 bis +40 Punkten. Rundungsreste werden bei der Anzeige ausgeglichen.</p>
      <p>Unter −60 gilt ausgeprägte Vorsicht, ab −60 bis unter −20 erhöhte Vorsicht. −20 bis +20 ist neutral. Über +20 bis +60 gilt konstruktiv, darüber stark konstruktiv.</p>
      <p>Die Positionen werden zeitversetzt veröffentlicht. Nach 14 Tagen oder bei unterschiedlichen Datenständen entfällt der aktuelle Score. Der Composite bleibt außerhalb des Market Regime Score.</p>
      <a href="https://publicreporting.cftc.gov/d/gpe5-46if" target="_blank" rel="noopener">CFTC · TFF Futures Only · 13874A und 1170E1</a>
    </details>`;
  const plot = root.querySelector(".score-plot");
  const slider = root.querySelector("input");
  let selected = last;
  function draw() {
    const width = plot.clientWidth;
    if (!width) return;
    const narrow = width < 500;
    const height = narrow ? 152 : 192;
    const start = new Date(last.date);
    start.setUTCFullYear(start.getUTCFullYear() - compositeYears);
    const rowsInRange = rows.filter((r) => Date.parse(r.date) >= +start);
    const left = 35,
      right = width - 9;
    const x = (t) =>
      left + ((t - start) / (Date.parse(last.date) - start)) * (right - left);
    const y = (v) => 10 + ((100 - v) * (height - 20)) / 200;
    const xs = rowsInRange.map((r) => x(Date.parse(r.date)));
    const path = rowsInRange
      .map((r, i) => {
        const gap =
          !i ||
          Date.parse(r.date) - Date.parse(rowsInRange[i - 1].date) > 10 * DAY;
        return (
          (gap ? "M" : "L") + xs[i].toFixed(2) + " " + y(r.value).toFixed(2)
        );
      })
      .join("");
    const ticks = [-100, -60, -20, 0, 20, 60, 100];
    const labels = Array.from({ length: narrow ? 3 : 5 }, (_, i) => i);
    const dates = labels.map((i) =>
      new Date(
        +start + ((Date.parse(last.date) - start) * i) / (labels.length - 1),
      ).toLocaleDateString("de-DE", {
        month: "short",
        year: "2-digit",
        timeZone: "UTC",
      }),
    );
    plot.innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Historischer Positioning Composite mit fünf Bewertungszonen">
      ${positioningZones.map(([, color], i) => `<rect x="${left}" y="${y(i * 40 - 60)}" width="${right - left}" height="${(height - 20) / 5}" fill="${color}" opacity="${i === 2 ? 0.045 : 0.11}"/>`).join("")}
      ${ticks
        .map(
          (
            v,
          ) => `<line x1="${left}" x2="${right}" y1="${y(v)}" y2="${y(v)}" stroke="${v === 0 ? "var(--muted)" : "var(--line)"}"/>
       <text text-anchor="end" x="${left - 6}" y="${y(v) + 4}">${v > 0 ? "+" : ""}${v}</text>`,
        )
        .join("")}
      <path d="${path}" fill="none" stroke="var(--blue)" stroke-width="2" stroke-linejoin="round"/>
      <line class="crosshair" stroke="var(--ink)" stroke-dasharray="3 3" y1="10" y2="${height - 10}"/>
      <circle r="4" fill="var(--blue)" stroke="var(--bg)"/>
    </svg><div class="proxy-dates">${dates.map((d) => `<span>${d}</span>`).join("")}</div>`;
    const svg = plot.querySelector("svg");
    const line = svg.querySelector(".crosshair"),
      dot = svg.querySelector("circle");
    slider.max = rowsInRange.length - 1;
    function move(i) {
      selected = rowsInRange[i];
      slider.value = i;
      const [zone, tint] = positioningZone(selected.value);
      slider.setAttribute(
        "aria-valuetext",
        selected.date + " · " + points(selected.value) + " · " + zone,
      );
      line.setAttribute("x1", xs[i]);
      line.setAttribute("x2", xs[i]);
      dot.setAttribute("cx", xs[i]);
      dot.setAttribute("cy", y(selected.value));
      root.querySelector("output").innerHTML =
        `<time>${selected.date}</time> <b>${points(selected.value)}</b><span style="color:${tint}">${zone}</span>`;
      root.querySelector(".score-drivers").innerHTML = drivers(selected);
    }
    svg.onpointerdown = svg.onpointermove = (e) => {
      const position = e.clientX - svg.getBoundingClientRect().left;
      move(
        xs.reduce(
          (best, n, i) =>
            Math.abs(n - position) < Math.abs(xs[best] - position) ? i : best,
          0,
        ),
      );
    };
    slider.oninput = () => move(+slider.value);
    move(Math.max(0, rowsInRange.indexOf(selected)));
  }
  const buttons = root.querySelectorAll("[data-years]");
  function setRange(n) {
    compositeYears = n;
    selected = last;
    for (const b of buttons) {
      const on = +b.dataset.years === n;
      b.classList.toggle("active", on);
      b.setAttribute("aria-pressed", on);
    }
    draw();
  }
  buttons.forEach((b) => (b.onclick = () => setRange(+b.dataset.years)));
  setRange(compositeYears);
  let width = plot.clientWidth;
  compositeObserver = new ResizeObserver(() => {
    if (width !== plot.clientWidth) {
      width = plot.clientWidth;
      draw();
    }
  });
  compositeObserver.observe(plot);
}
