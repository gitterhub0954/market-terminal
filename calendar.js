// Release dates are isolated from market series and model inputs.
const calendarSources = {
  ecbDates: [
    "EZB",
    "https://www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html",
  ],
  beaDates: [
    "US BEA",
    "https://www.bea.gov/news/schedule/ics/online-calendar-subscription.ics",
  ],
  nyDates: [
    "New York Fed",
    "https://www.newyorkfed.org/research/calendars/nationalecon_cal",
  ],
  euDates: ["Eurostat", "https://ec.europa.eu/eurostat/news/release-calendar"],
};
const calendarAssets = ["Aktien", "Krypto", "Anleihen"];
const traditionalMarkets = ["Aktien", "Anleihen"];
// Editorial tiers, then chronological order within each tier.
const releases = {
  ecb: [
    "ecbDates",
    "Zinsen",
    1,
    "EZB-Zinsentscheid",
    "Die Leitzinsen beeinflussen Finanzierungskosten, Anleiherenditen und den Euro.",
    calendarAssets,
  ],
  cpi: [
    "nyDates",
    "Inflation",
    1,
    "Consumer Price Index",
    "US-Verbraucherpreise können die Erwartungen an den nächsten Zinsschritt der Fed verändern.",
    calendarAssets,
  ],
  jobs: [
    "nyDates",
    "Arbeitsmarkt",
    1,
    "Employment Situation",
    "Beschäftigung und Löhne zeigen, wie stark die US-Nachfrage und der Lohndruck sind.",
    calendarAssets,
  ],
  pce: [
    "beaDates",
    "Inflation",
    1,
    "US-Konsum und PCE-Preise",
    "Der PCE-Preisindex ist das Inflationsmaß für das Zwei-Prozent-Ziel der Fed.",
    calendarAssets,
  ],
  gdp: [
    "beaDates",
    "BIP",
    2,
    "US-Bruttoinlandsprodukt",
    "Das US-Wachstum prägt die Erwartungen an Unternehmensgewinne und Zinsen.",
    calendarAssets,
  ],
  flash: [
    "euDates",
    "Inflation",
    2,
    "Euroraum · HVPI-Schnellschätzung",
    "Die erste Inflationsschätzung kann die Zinserwartungen im Euroraum verschieben.",
    calendarAssets,
  ],
  hicp: [
    "euDates",
    "Inflation",
    3,
    "EU und Euroraum · HVPI",
    "Die Verbraucherpreise zeigen, wie breit der Preisdruck über Länder und Güter verteilt ist.",
    traditionalMarkets,
  ],
  euJobs: [
    "euDates",
    "Arbeitsmarkt",
    3,
    "EU und Euroraum · Arbeitslosigkeit",
    "Die Arbeitslosenquote gibt Hinweise auf Kaufkraft und Lohnspielräume.",
    traditionalMarkets,
  ],
  euGDP: [
    "euDates",
    "BIP",
    2,
    "EU und Euroraum · BIP",
    "Die Wirtschaftsleistung hilft, die Nachfrage und die Auslastung der Unternehmen einzuschätzen.",
    traditionalMarkets,
  ],
  ppi: [
    "nyDates",
    "Inflation",
    3,
    "Producer Price Index (PPI)",
    "US-Erzeugerpreise geben Hinweise auf Kostendruck und mögliche Margenänderungen.",
    traditionalMarkets,
  ],
  claims: [
    "nyDates",
    "Arbeitsmarkt",
    3,
    "Initial Claims",
    "Wöchentliche US-Erstanträge können früh auf zunehmende Entlassungen hinweisen.",
    traditionalMarkets,
  ],
  jolts: [
    "nyDates",
    "Arbeitsmarkt",
    3,
    "JOLTS",
    "Offene Stellen und Kündigungen zeigen, wie angespannt der US-Arbeitsmarkt ist.",
    traditionalMarkets,
  ],
};

const viennaDay = new Intl.DateTimeFormat("sv-SE", {
  timeZone: "Europe/Vienna",
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
});
const viennaTime = new Intl.DateTimeFormat("de-AT", {
  timeZone: "Europe/Vienna",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
});
const calendarDate = (day) => day.split("-").reverse().join(".");
function releaseUrl(source, url, date) {
  if (source === "beaDates") return "https://www.bea.gov/news/schedule";
  if (source !== "nyDates") return url;
  const month = "jan feb mar apr may jun jul aug sep oct nov dec".split(" ")[
    Number(date.slice(5, 7)) - 1
  ];
  return url.replace(
    "nationalecon_cal",
    "i-" + month + date.slice(2, 4) + ".html",
  );
}

function calendarData(data, now) {
  const events = [],
    problems = [];
  const age = now - Date.parse(data.updated);
  const day = 86400000,
    end = now + 30 * day;
  if (!Number.isFinite(age) || age < -60000 || age > 2 * day || !data.calendar)
    return { events, problems: ["Kein aktueller Kalenderstand verfügbar."] };
  for (const [source, [name, url]] of Object.entries(calendarSources)) {
    const feed = data.calendar[source];
    if (
      !licensed(
        source,
        ["fetch", "store", "process", "derive", "publish"],
        data,
      ) ||
      data.sources[source].url !== url ||
      !Array.isArray(feed?.events) ||
      !["ok", "partial"].includes(feed.state)
    ) {
      problems.push(name + " nicht verfügbar.");
      continue;
    }
    if (feed.state === "partial")
      problems.push(name + " nur teilweise verfügbar.");
    for (const row of feed.events) {
      if (!Array.isArray(row) || row.length !== 2) continue;
      const [code, stamp] = row;
      if (
        !Object.hasOwn(releases, code) ||
        releases[code][0] !== source ||
        typeof stamp !== "string"
      )
        continue;
      const dateOnly = source === "euDates";
      const t = Date.parse(stamp);
      if (!Number.isFinite(t)) continue;
      const iso = new Date(t).toISOString();
      if (stamp !== (dateOnly ? iso.slice(0, 10) : iso.slice(0, 16) + "Z"))
        continue;
      const date = dateOnly ? stamp : viennaDay.format(t);
      if (
        dateOnly
          ? date <= viennaDay.format(now) || date >= viennaDay.format(end)
          : t <= now || t >= end
      )
        continue;
      const [, category, priority, title, why, assets] = releases[code];
      events.push({
        code,
        stamp,
        date,
        time: dateOnly ? null : viennaTime.format(t),
        category,
        priority,
        title,
        why,
        assets,
        name,
        url: releaseUrl(source, url, date),
      });
    }
  }
  events.sort(
    (a, b) =>
      a.date.localeCompare(b.date) ||
      (a.time || "99").localeCompare(b.time || "99") ||
      a.priority - b.priority,
  );
  return { events, problems };
}

function releaseCard(event, compact) {
  const {
    code,
    stamp,
    date,
    time,
    category,
    priority,
    title,
    why,
    assets,
    name,
    url,
  } = event;
  const relevance = ["", "sehr hoch", "hoch", "mittel"][priority];
  return `<article data-release="${code}" class="release tier-${priority}">
    <time datetime="${stamp}">${calendarDate(date)} <strong>${time || "Uhrzeit offen"}</strong></time>
    <div><small>${category} · <span>Relevanz ${relevance}</span></small>
    <h3>${title}</h3>
    ${compact ? "" : `<p>${why}</p>`}
    <small>${assets.join(" · ")}</small></div>
    <a href="${url}" rel="noreferrer">${name}</a>
  </article>`;
}
function releaseList(compact, category = "", asset = "", now = Date.now()) {
  const { events, problems } = calendarData(snapshot, now);
  const items = compact
    ? events.sort((a, b) => a.priority - b.priority).slice(0, 3)
    : events.filter(
        (e) =>
          (!category || category === e.category) &&
          (!asset || e.assets.includes(asset)),
      );
  const empty = events.length
    ? "Keine Termine für diese Filter."
    : "Keine bestätigten Termine im Zeitraum.";
  return `${items.length ? `<div class="release-grid">${items.map((e) => releaseCard(e, compact)).join("")}</div>` : `<p class="muted">${empty}</p>`}
    ${problems.length ? `<small class="warn">${problems.join(" ")}</small>` : ""}`;
}

function calendarView(compact = false) {
  const options = (items) => items.map((x) => `<option>${x}</option>`).join("");
  const categories = new Set(Object.values(releases).map((r) => r[1]));
  return `<section class="economic-calendar ${compact ? "compact" : ""}">
    <div class="brief-head"><h2>${compact ? "Wichtige Termine" : "Economic Calendar"}</h2>
      ${compact ? '<button data-tab="Calendar">Calendar →</button>' : ""}</div>
    <div class="release-controls"><small>Nächste 30 Tage · Ortszeit Wien · ${compact ? "Nach Relevanz" : "Chronologisch"}</small>
      ${
        compact
          ? ""
          : `<div>
        <label>Kategorie<select id="release-category"><option value="">Alle</option>${options([...categories])}</select></label>
        <label>Anlageklasse<select id="release-asset"><option value="">Alle</option>${options(calendarAssets)}</select></label>
      </div>`
      }</div>
    <div id="releases" aria-live="polite">${releaseList(compact)}</div>
    ${
      compact
        ? ""
        : `<p class="muted">Auswahl ohne Fed-Zinsentscheid und Unternehmensberichte. Änderungen möglich. Termine ohne bestätigte Uhrzeit entfallen am Veröffentlichungstag.</p>
    <details class="panel"><summary>Quellen und Priorisierung</summary>
      <p>Höchste Priorität haben der EZB-Zinsentscheid, die US-Verbraucherpreise, der PCE-Bericht und der US-Arbeitsmarktbericht. Es folgen BIP und die Inflationsschnellschätzung des Euroraums. Bei gleicher Priorität zählt der frühere Termin. Die Zuordnung zu Märkten beschreibt mögliche Auswirkungen.</p>
      <p>Eigene Auswahl, Zeitumrechnung und Erläuterungen zu Terminen der EZB, des US Bureau of Economic Analysis, des <a href="${calendarSources.nyDates[1]}">Economic Indicators Calendar</a> der New York Fed und von Eurostat. Für die US-Titel der New York Fed gelten die <a href="https://www.newyorkfed.org/privacy/termsofuse">Terms of Use</a>. Eurostat übernimmt keine Verantwortung für diese Bearbeitung (<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</p>
      <button data-tab="Data Quality">Quellenstatus →</button></details>`
    }
  </section>`;
}
function refreshCalendar() {
  const target = document.querySelector("#releases");
  if (!target) return;
  const category = document.querySelector("#release-category");
  const html = releaseList(
    !category,
    category?.value,
    document.querySelector("#release-asset")?.value,
  );
  if (target.innerHTML !== html) target.innerHTML = html;
}
document.addEventListener("change", (e) => {
  if (e.target.closest(".release-controls")) refreshCalendar();
});
document.addEventListener("visibilitychange", () => {
  if (!document.hidden) refreshCalendar();
});
setInterval(refreshCalendar, 60000);
