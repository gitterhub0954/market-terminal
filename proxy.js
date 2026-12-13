// The snapshot contains paired ranks and their difference. Zooming only clips time.
let proxyYears = 1;
let showFunds = false;
let proxyObserver;
const proxyGroups = [
  ["managers", "Asset Manager"],
  ["small", "Nicht meldepflichtig"],
  ["funds", "Leveraged Funds"],
  ["value", "Differenz"],
];
const isRank = (n) => Number.isFinite(n) && n >= 0 && n <= 100;
function rankLabel(key, number) {
  if (!Number.isFinite(number) || (key !== "value" && !isRank(number)))
    return "—";
  const n = Math.round(number * 10) / 10;
  return (
    (key === "value" ? (n > 0 ? "+" : "") : "P") +
    n.toLocaleString("de-AT", {
      minimumFractionDigits: 1,
      maximumFractionDigits: 1,
    })
  );
}

function validPair(r) {
  return (
    Number.isFinite(r?.value) &&
    isRank(r.managers) &&
    isRank(r.small) &&
    Math.abs(r.value - (r.managers - r.small)) < 1e-8
  );
}
function latestPair(row) {
  return (
    validPair(row) &&
    !stale("cotGap", row) &&
    ["cotGap", "cotManagers", "cotSmall"].every(
      (id) => series[id]?.at(-1)?.date === row.date,
    )
  );
}
function spreadChange(rows) {
  return latestPair(rows.at(-1)) && validPair(rows.at(-2))
    ? changeAt(rows, "cotGap", 0)
    : null;
}

function mountProxy() {
  proxyObserver?.disconnect();
  const root = document.querySelector("#cot-proxy");
  if (!root) return;
  const rows = (series.cotGap || []).filter(validPair);
  const delta = spreadChange(rows);
  const last = rows.at(-1);
  root.className = "panel";
  root.innerHTML = `
    <div class="tag">E-mini S&amp;P 500 · 5J-Perzentile · Woche</div>
    <div class="proxy-head">
      <h2>Smart/Dumb Money Proxy – CFTC</h2>
      <div class="ranges" role="group" aria-label="Chartzeitraum">
        ${[1, 3, 5].map((y) => `<button data-cot-years="${y}" aria-pressed="${y === proxyYears}" class="${y === proxyYears ? "active" : ""}">${y}J</button>`).join("")}
      </div>
    </div>
    <p class="muted">Kein Originalindex von SentimenTrader. Die Prognosekraft ist noch nicht validiert.</p>
    <div class="proxy-body"></div>
    <details>
      <summary>Methodik und Netto-Positionen</summary>
      <p>Jede Linie zeigt den Rang der Netto-Position (Long minus Short in Prozent des Open Interest) innerhalb der eigenen vorangegangenen fünf Jahre. Mindestens 250 gemeinsame frühere Beobachtungen, Gleichstände zählen halb. Die Zeitraumwahl verändert nur den Ausschnitt.</p>
      <p>Vom Rang der Asset Manager wird der Rang der nicht meldepflichtigen Positionen abgezogen. Erst danach wird gerundet. Positive Werte bedeuten einen höheren historischen Rang der Asset Manager. Die Extremzonen zeigen nur die historische Einordnung und sind keine Handelssignale. Leveraged Funds beeinflussen die Differenz nicht.</p>
      <p>Die Daten zeigen den Positionsstichtag und werden zeitversetzt veröffentlicht. Fehlende Berichtswochen bleiben offen. Der Proxy fließt nicht in den Regime-Score ein.</p>
      <a href="https://publicreporting.cftc.gov/d/gpe5-46if" target="_blank" rel="noopener">CFTC · TFF Futures Only · 13874A</a>
      <div class="ranges">${["cotManagers", "cotSmall"]
        .filter((id) => series[id]?.length)
        .map(
          (id) => `<button data-id="${id}">${find(id)[1]} · Netto %</button>`,
        )
        .join("")}</div>
    </details>`;
  const body = root.querySelector(".proxy-body");
  if (!last) {
    root
      .querySelectorAll("[data-cot-years]")
      .forEach((b) => (b.disabled = true));
    body.innerHTML =
      '<p class="warn">Keine vollständigen CFTC-Rangpaare verfügbar.</p><button>Erneut laden</button>';
    body.querySelector("button").onclick = () =>
      document.querySelector("#refresh").click();
    return;
  }
  let cursor = rows.length - 1;

  function paint() {
    const cutoff = new Date(last.date);
    cutoff.setUTCFullYear(cutoff.getUTCFullYear() - proxyYears);
    const startIndex = rows.findIndex((r) => Date.parse(r.date) >= +cutoff);
    const data = rows.slice(startIndex);
    cursor = Math.max(cursor, startIndex);
    const hasFunds = data.some((r) => isRank(r.funds));
    const groups = proxyGroups.filter(
      ([key]) => key !== "funds" || (hasFunds && showFunds),
    );
    const width = body.clientWidth;
    const narrow = width < 540;
    const left = 34,
      right = width - 9;
    const from = +cutoff,
      to = Date.parse(last.date);
    const x = (r) =>
      left + ((Date.parse(r.date) - from) / (to - from)) * (right - left);
    const coordinates = data.map(x);
    const scales = {};
    function graph(diff) {
      const compact = innerHeight <= 850;
      const height = diff ? (compact ? 100 : 132) : compact ? 164 : 228;
      const top = 10,
        bottom = height - 10;
      const y = (v) => top + ((100 - v) / (diff ? 200 : 100)) * (bottom - top);
      scales[diff ? "difference" : "ranks"] = y;
      const keys = groups.filter(([key]) => (key === "value") === diff);
      const zones = diff
        ? ""
        : [
            [100, 80, "high"],
            [20, 0, "low"],
          ]
            .map(
              ([a, b, label]) =>
                `<rect class="zone-${label}" x="${left}" y="${y(a)}" width="${right - left}" height="${y(b) - y(a)}"/>`,
            )
            .join("");
      const ticks = diff ? [-100, -50, 0, 50, 100] : [0, 20, 40, 60, 80, 100];
      const grid = ticks
        .map(
          (
            v,
          ) => `<line x1="${left}" x2="${right}" y1="${y(v)}" y2="${y(v)}" stroke="${diff && v === 0 ? "var(--muted)" : "var(--line)"}"/>
          <text x="${left - 7}" y="${y(v) + 4}" text-anchor="end">${diff && v > 0 ? "+" : ""}${v}</text>`,
        )
        .join("");
      const lines = keys
        .map(([key]) => {
          let previous;
          const path = data
            .map((r, i) => {
              const v = r[key];
              if (diff ? !Number.isFinite(v) : !isRank(v)) {
                previous = null;
                return "";
              }
              const command =
                previous &&
                Date.parse(r.date) - Date.parse(previous) <= 10 * DAY
                  ? "L"
                  : "M";
              previous = r.date;
              return (
                command + coordinates[i].toFixed(2) + " " + y(v).toFixed(2)
              );
            })
            .join("");
          return `<path class="proxy-${key}" data-trace="${key}" d="${path}" stroke="currentColor"/>`;
        })
        .join("");
      const dots = keys
        .map(
          ([key]) =>
            `<circle class="proxy-${key}" data-dot="${key}" r="4" fill="currentColor" stroke="var(--panel)"/>`,
        )
        .join("");
      return `<svg data-plot="${diff ? "difference" : "ranks"}" viewBox="0 0 ${width} ${height}" role="img"
        aria-label="${diff ? "Differenz der Perzentile in Rangpunkten" : "Rollierende Fünfjahresperzentile von 0 bis 100"}">
        ${zones}${grid}${lines}
        <line class="proxy-cursor" y1="${top}" y2="${bottom}" stroke="var(--muted)" stroke-dasharray="3 3"/>
        ${dots}
      </svg>`;
    }
    const dates = Array.from({ length: narrow ? 3 : 5 }, (_, i) =>
      new Date(from + ((to - from) * i) / (narrow ? 2 : 4)).toLocaleDateString(
        "de-DE",
        { month: "short", year: "2-digit", timeZone: "UTC" },
      ),
    );
    body.innerHTML = `
      <div class="proxy-controls">
        <small>${latestPair(last) ? "Stand" : "Historisch"} ${last.date}${freshness("cotGap", last)}</small>
        <label><input type="checkbox" id="cot-funds" ${showFunds && hasFunds ? "checked" : ""} ${hasFunds ? "" : "disabled"}> Leveraged Funds${hasFunds ? "" : " · keine Daten"}</label>
      </div>
      <div class="proxy-legend ${groups.length === 4 ? "with-funds" : ""}">
        ${groups
          .map(
            ([key, name]) => `<div class="proxy-${key}"><small>${name}</small>
          <strong>${rankLabel(key, last[key])}</strong>${key === "value" ? "<small> Rangpkt.</small>" : ""}</div>`,
          )
          .join("")}
      </div>
      ${graph(false)}
      <div class="proxy-zones"><span>0–20 · historisch niedrig</span><span>80–100 · historisch hoch</span></div>
      <div class="proxy-diff-title">Spread <small>in Rangpunkten</small>
        <span class="week-change">Δ Vorwoche ${delta === null ? "—" : rankLabel("value", delta)}</span>
      </div>
      ${graph(true)}
      <div class="proxy-dates">${dates.map((d) => `<span>${d}</span>`).join("")}</div>
      <input type="range" min="0" max="${data.length - 1}" value="${cursor - startIndex}" aria-label="CFTC-Berichtswoche auswählen">
      <output></output>`;
    const slider = body.querySelector("input[type=range]");
    function move(index) {
      cursor = index + startIndex;
      slider.value = index;
      const row = data[index];
      const xx = coordinates[index];
      for (const svg of body.querySelectorAll("svg")) {
        const line = svg.querySelector(".proxy-cursor");
        line.setAttribute("x1", xx);
        line.setAttribute("x2", xx);
        const scale = scales[svg.dataset.plot];
        for (const dot of svg.querySelectorAll("circle")) {
          const key = dot.dataset.dot,
            v = row[key];
          const valid = key === "value" || isRank(v);
          dot.setAttribute("visibility", valid ? "visible" : "hidden");
          if (valid) {
            dot.setAttribute("cx", xx);
            dot.setAttribute("cy", scale(v));
          }
        }
      }
      const labels = groups.map(
        ([key, name]) => name + " " + rankLabel(key, row[key]),
      );
      slider.setAttribute(
        "aria-valuetext",
        row.date + " · " + labels.join(", "),
      );
      body.querySelector("output").innerHTML =
        `<time>${row.date}</time>` +
        groups
          .map(
            ([key], i) =>
              `<span class="proxy-${key}" aria-label="${labels[i]}">${key === "value" ? "Δ " : ""}${rankLabel(key, row[key])}</span>`,
          )
          .join("");
    }
    function inspect(e) {
      const rect = e.currentTarget.getBoundingClientRect();
      const xx = ((e.clientX - rect.left) * width) / rect.width;
      move(
        coordinates.reduce(
          (best, p, i) =>
            Math.abs(xx - p) < Math.abs(xx - coordinates[best]) ? i : best,
          0,
        ),
      );
    }
    for (const svg of body.querySelectorAll("svg")) {
      svg.onpointerdown = svg.onpointermove = inspect;
    }
    slider.oninput = () => move(+slider.value);
    body.querySelector("#cot-funds").onchange = (e) => {
      showFunds = e.target.checked;
      paint();
      body.querySelector("#cot-funds").focus({ preventScroll: true });
    };
    move(cursor - startIndex);
  }
  root.querySelectorAll("[data-cot-years]").forEach(
    (b) =>
      (b.onclick = () => {
        proxyYears = +b.dataset.cotYears;
        root.querySelectorAll("[data-cot-years]").forEach((btn) => {
          btn.classList.toggle("active", btn === b);
          btn.setAttribute("aria-pressed", btn === b);
        });
        cursor = rows.length - 1;
        paint();
      }),
  );
  proxyObserver = observeChartWidth(body, paint);
  paint();
}

// A redraw can change the panel's height. Wait for the next frame so WebKit
// can finish delivering resize notifications before we write layout changes.
function observeChartWidth(element, draw) {
  let width = element.clientWidth;
  const observer = new ResizeObserver(() => {
    if (width === element.clientWidth || !element.clientWidth) return;
    width = element.clientWidth;
    requestAnimationFrame(() => {
      if (element.isConnected && element.clientWidth) draw();
    });
  });
  observer.observe(element);
  return observer;
}
