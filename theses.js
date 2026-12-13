// Only manually entered revisions belong in this store. Never persist feed data.
const thesisAssets = { equities: "Aktien", bitcoin: "Bitcoin" };
const thesisDirections = {
  open: "Keine eindeutige Richtung",
  up: "Steigend",
  down: "Fallend",
};
const thesisStates = [
  "Offen",
  "In Prüfung",
  "Gestützt",
  "Widersprochen",
  "Zurückgezogen",
];
const thesisFields = [
  "analyst",
  "source",
  "date",
  "asset",
  "thesis",
  "forecast",
  "direction",
  "horizon",
  "period",
  "status",
  "note",
];

function thesisStore(entry, remove = false) {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open("market-terminal-theses", 1);
    req.onupgradeneeded = () =>
      req.result.createObjectStore("entries", {
        keyPath: "id",
        autoIncrement: true,
      });
    req.onerror = req.onblocked = () =>
      reject(new Error("Lokaler Speicher nicht verfügbar."));
    req.onsuccess = () => {
      const db = req.result;
      const tx = db.transaction("entries", entry ? "readwrite" : "readonly");
      db.close();
      const store = tx.objectStore("entries");
      let result;
      tx.oncomplete = () => resolve(result);
      tx.onabort = () =>
        reject(
          new Error(
            "Speichern fehlgeschlagen. Prüfe den lokalen Speicher oder Änderungen in einem anderen Tab.",
          ),
        );
      if (!entry) {
        const all = store.getAll();
        all.onsuccess = () => {
          result = all.result;
        };
      } else if (!entry.id) {
        store.add({ versions: [entry.revision] });
      } else {
        const read = store.get(entry.id);
        read.onsuccess = () => {
          // Do not lose a more recent assessment from another tab.
          if (read.result?.versions.length !== entry.count) return tx.abort();
          if (remove) store.delete(entry.id);
          else {
            read.result.versions.push(entry.revision);
            store.put(read.result);
          }
        };
      }
    };
  });
}

// Interpret the same comparisons as Strategy, conditional on manual direction.
function thesisEvidence({ asset, direction, horizon }) {
  if (
    !Object.hasOwn(thesisAssets, asset) ||
    !Object.hasOwn(strategyHorizons, horizon)
  )
    return "<p>Für diesen Zeitraum ist kein passender Strategy-Vergleich definiert.</p>";
  const facts = strategyCases[asset][horizon].ids.map((id) =>
    strategyFactor(id, horizon),
  );
  const missing = facts.filter((f) => f.side === "missing");
  const block = (
    side,
    title,
    rows,
  ) => `<div class="strategy-block" data-side="${side}"><div class="tag">${title}</div>
    ${rows.map(strategyLine).join("") || "<small>Kein belegter Faktor.</small>"}</div>`;
  const rows = (side) => facts.filter((f) => f.side === side);
  const directional = direction === "up" || direction === "down";
  const up = direction === "up";
  return `<p class="muted">Aktuelle Vergleiche aus Strategy · ${esc(strategyHorizons[horizon])}. ${directional ? "Die Zuordnung bezieht sich nur auf die gewählte Kursrichtung. Sie prüft weder Kursziel noch Eintritt." : "Ohne Kursrichtung bleiben die Beobachtungen unbewertet."}</p>
  ${
    directional
      ? `<div class="thesis-pair">${block("support", "Unterstützend", rows(up ? "support" : "counter"))}${block("counter", "Widersprechend", rows(up ? "counter" : "support"))}</div>
  ${rows("flat").length ? block("flat", "Unverändert", rows("flat")) : ""}`
      : block(
          "context",
          "Kontext",
          facts.filter((f) => f.side !== "missing"),
        )
  }
  ${missing.length ? `<p class="warn">Fehlend oder veraltet · ${missing.map((f) => esc(f.label)).join(" · ")}</p>` : ""}`;
}

function thesisVersion(v) {
  const source = /^https?:\/\/\S+$/i.test(v.source)
    ? `<a href="${esc(v.source)}" rel="noopener noreferrer" target="_blank">${esc(v.source)} ↗</a>`
    : esc(v.source);
  return `<div class="thesis-version">
  <small>${esc(v.analyst)} · ${esc(v.date)} · ${source}</small>
  <p>${esc(v.thesis)}</p>
  <div class="tag">Prognose · ${esc(thesisAssets[v.asset])} · ${esc(strategyHorizons[v.horizon] || v.period)} · ${esc(thesisDirections[v.direction])}</div>
  <p>${esc(v.forecast)}</p>
  <strong>Eigene Beurteilung · ${esc(v.status)}</strong>
  ${v.note ? `<p>${esc(v.note)}</p>` : ""}
  <small>Erfasst am ${esc(new Date(v.saved).toLocaleString("de-AT", { timeZone: "Europe/Vienna" }))} · Wien</small></div>`;
}

function thesisCard({ id, versions }, open) {
  const last = versions.at(-1),
    past = versions.slice(0, -1).reverse();
  return `<details class="panel thesis-card" data-entry="${esc(id)}" ${open ? "open" : ""}>
    <summary>${esc(last.analyst)} · ${esc(thesisAssets[last.asset])} · ${esc(last.status)}<span>${esc(last.thesis)}</span></summary>
    ${thesisVersion(last)}
    ${thesisEvidence(last)}
    <div class="thesis-actions"><button data-revise>Neu beurteilen</button><button data-remove>Löschen</button></div>
    ${past.length ? `<details class="thesis-history"><summary>Frühere Einschätzungen (${past.length})</summary>${past.map(thesisVersion).join("")}</details>` : ""}
  </details>`;
}

function thesisForm(previous) {
  const options = (map) =>
    Object.entries(map)
      .map(([v, label]) => `<option value="${v}">${label}</option>`)
      .join("");
  return `<form class="panel" id="thesis-form" autocomplete="off">
    <div class="brief-head"><h2>${previous ? "Neue Beurteilung" : "These erfassen"}</h2><button type="button" data-cancel>Abbrechen</button></div>
    <div class="thesis-pair">
    <div><label for="thesis-analyst">Analyst</label><div class="thesis-author"><input id="thesis-analyst" name="analyst" required maxlength="100"><button type="button" data-fenofolio>Fenofolio</button></div></div>
    <label>Datum der Aussage<input type="date" name="date" max="${viennaDay.format(Date.now())}" required></label>
    </div>
    <label>Quelle<input name="source" placeholder="Link oder Titel mit Zeitmarke" required maxlength="1024"></label>
    <div class="thesis-pair">
    <label>These<textarea name="thesis" rows="3" maxlength="2000" required></textarea></label>
    <label>Prognose<textarea name="forecast" rows="3" maxlength="1500" required></textarea></label>
    <label>Anlageklasse<select name="asset" required><option value="">Auswählen</option>${options(thesisAssets)}</select></label>
    <label>Kursrichtung<select name="direction">${options(thesisDirections)}</select></label>
    <label>Zeithorizont<select name="horizon" required><option value="">Auswählen</option>${options(strategyHorizons)}<option value="other">Anderer Zeitraum</option></select></label>
    <label>Eigene Beurteilung<select name="status">${thesisStates.map((s) => `<option>${s}</option>`).join("")}</select></label>
    </div>
    <label hidden>Zeitraum oder Zieltermin<input name="period" maxlength="100"></label>
    <label>${previous ? "Was hat sich geändert?" : "Eigene Notiz (optional)"}<textarea name="note" rows="2" maxlength="1500" ${previous ? "required" : ""}></textarea></label>
    <p role="alert" class="warn"></p>
    <button class="active" type="submit">${previous ? "Neue Version speichern" : "These speichern"}</button>
  </form>`;
}

async function mountTheses(content) {
  if (content.querySelector("#thesis-form")) return;
  content.innerHTML = `<section id="theses">
    <div class="brief-head"><h2>Analyst Thesis Tracker</h2><button data-create disabled>+ Neue These</button></div>
    <p class="muted">Manuelle Erfassung ohne Videoanalyse. Einträge bleiben unverschlüsselt in diesem Browserprofil. Beim Löschen der Websitedaten gehen sie verloren.</p>
    <div id="thesis-list" aria-live="polite">Lokale Einträge werden geladen …</div>
  </section>`;
  const root = content.querySelector("#theses"),
    list = root.querySelector("#thesis-list"),
    create = root.querySelector("[data-create]");
  let entries = [];
  function renderEntries() {
    create.disabled = false;
    list.innerHTML =
      entries.map((e, i) => thesisCard(e, i === 0)).join("") ||
      `<div class="panel"><strong>Noch keine Thesen</strong><p>Erfasse eine Aussage mit Quelle und Prognose. Unter „Neu beurteilen“ kannst du später Änderungen mit Begründung festhalten.</p></div>`;
  }
  async function loadEntries() {
    try {
      entries = await thesisStore();
      entries.sort((a, b) => b.versions.at(-1).saved - a.versions.at(-1).saved);
      renderEntries();
    } catch {
      create.disabled = true;
      list.textContent =
        "Lokale Einträge können nicht gelesen werden. Bitte den Browserspeicher prüfen.";
    }
  }
  function edit(entry) {
    create.disabled = true;
    const previous = entry?.versions.at(-1);
    list.innerHTML = thesisForm(previous);
    const form = list.querySelector("form"),
      fields = form.elements;
    if (previous)
      for (const k of thesisFields)
        if (k !== "note") fields[k].value = previous[k];
    function period() {
      const custom = fields.horizon.value === "other";
      fields.period.parentElement.hidden = !custom;
      fields.period.required = custom;
      if (!custom) fields.period.value = "";
    }
    period();
    fields.horizon.onchange = period;
    form.querySelector("[data-fenofolio]").onclick = () => {
      fields.analyst.value = "Fenofolio";
    };
    form.querySelector("[data-cancel]").onclick = loadEntries;
    form.onsubmit = async (e) => {
      e.preventDefault();
      const revision = { saved: Date.now() };
      for (const k of thesisFields) {
        revision[k] = fields[k].value.trim();
        if (fields[k].required && !revision[k]) {
          fields[k].focus();
          form.querySelector("[role=alert]").textContent =
            "Bitte alle Pflichtfelder ausfüllen.";
          return;
        }
      }
      if (previous && revision.date < previous.date) {
        form.querySelector("[role=alert]").textContent =
          "Das Quelldatum liegt vor der letzten Aussage.";
        return;
      }
      const submit = form.querySelector("[type=submit]");
      submit.disabled = true;
      try {
        await thesisStore({
          id: entry?.id,
          count: entry?.versions.length,
          revision,
        });
        await loadEntries();
        root.scrollIntoView({ block: "start" });
      } catch {
        submit.disabled = false;
        form.querySelector("[role=alert]").textContent =
          "Nicht gespeichert. Prüfe den Browserspeicher und mögliche Änderungen in anderen Tabs.";
      }
    };
    form.scrollIntoView({ block: "start" });
  }
  create.onclick = () => edit();
  list.onclick = async (e) => {
    const card = e.target.closest("[data-entry]");
    if (!card) return;
    const entry = entries.find((x) => x.id === Number(card.dataset.entry));
    if (e.target.closest("[data-revise]")) edit(entry);
    if (
      e.target.closest("[data-remove]") &&
      confirm(
        "Diese These einschließlich aller Versionen aus diesem Browser löschen?",
      )
    ) {
      try {
        await thesisStore({ id: entry.id, count: entry.versions.length }, true);
        await loadEntries();
      } catch {
        list.textContent =
          "Löschen fehlgeschlagen. Bitte die Einträge neu laden.";
      }
    }
  };
  await loadEntries();
}
