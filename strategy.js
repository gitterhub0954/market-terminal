// Horizons are review questions, not forecast models. The first observation
// anchors the question. No vote or combined signal is calculated.
let strategyHorizon = "6m";
const strategyHorizons = {
  "1w": "1 Woche",
  "1m": "1 Monat",
  "6m": "6 Monate",
  "12m": "12 Monate",
};

const strategyCases = {
  equities: {
    "1w": {
      ids: ["cotGap", "real"],
      option:
        "Den nächsten CFTC-Bericht auf eine Bestätigung des Rangspreads prüfen.",
      review:
        "Die Wochenänderung des Spreads wechselt das Vorzeichen oder der Realzins dreht.",
      bull: "Der Rang der Asset Manager steigt relativ zur Vergleichsgruppe und der Realzins fällt.",
      base: "Der Spread bleibt nahezu unverändert oder der Realzins wirkt der Positionierung entgegen.",
      bear: "Der Rang der Asset Manager fällt relativ zur Vergleichsgruppe und der Realzins steigt.",
    },
    "1m": {
      ids: ["posAbove10", "real"],
      option:
        "Prüfen, ob mehrere Indexfutures die Veränderung der Positionierung tragen.",
      review:
        "Der Anteil über dem Zehnwochenmittel dreht im Vierwochenvergleich oder der Zinstrend kippt.",
      bull: "Mehr Indexfutures liegen über ihrem Positionsmittel und der Realzins sinkt.",
      base: "Die Positionsbreite stagniert oder die Zinsen entwickeln sich gegenläufig zur These.",
      bear: "Die Positionsbreite nimmt ab und höhere Realzinsen belasten die Bewertung.",
    },
    "6m": {
      ids: ["posAbove40", "profits", "real"],
      option:
        "Die strategische Aktienquote anhand von Positionsbreite, Gewinnlage und Zinsrisiko überprüfen.",
      review:
        "Die Positionsbreite dreht, die Gewinne wechseln zwischen Wachstum und Rückgang oder der Realzinstrend kehrt sich um.",
      bull: "Breitere Positionierung und wachsende Gewinne treffen auf niedrigere Realzinsen.",
      base: "Gewinne und Positionierung entwickeln sich uneinheitlich oder höhere Zinsen begrenzen den Spielraum.",
      bear: "Engere Positionierung, rückläufige Gewinne und steigende Realzinsen belasten die Aktienthese.",
    },
    "12m": {
      ids: ["profits", "real"],
      option:
        "Die langfristige Gewinnannahme auch bei höheren Diskontsätzen auf Tragfähigkeit prüfen.",
      review:
        "Die nächste BEA-Ausgabe ändert die Wachstumsrichtung oder der Realzins überschreitet bzw. unterschreitet den Vorjahreswert.",
      bull: "Steigende Unternehmensgewinne und niedrigere Realzinsen stützen die Bewertung.",
      base: "Gewinn- und Zinseffekt gleichen sich teilweise aus.",
      bear: "Sinkende Gewinne und höhere Realzinsen erzeugen doppelten Bewertungsdruck.",
    },
  },
  bitcoin: {
    "1w": {
      ids: ["btc", "btcManagers"],
      option:
        "Die Kursbewegung mit dem nächsten CFTC-Bericht zu CME-Futures abgleichen.",
      review:
        "Die Siebentagesrendite dreht oder der Nettoanteil der Asset Manager ändert seine Richtung.",
      bull: "BTC legt zu und die Asset Manager erhöhen ihren Nettoanteil an CME-Futures.",
      base: "Kurs und Futures-Positionierung bestätigen einander nicht oder bewegen sich kaum.",
      bear: "BTC gibt nach und der Nettoanteil der Asset Manager fällt.",
    },
    "1m": {
      ids: ["btc", "real"],
      option:
        "Die Monatsbewegung auf ihre Empfindlichkeit gegenüber dem Zinsumfeld prüfen.",
      review:
        "Die Monatsrendite von BTC wechselt das Vorzeichen oder der Realzinstrend kehrt sich um.",
      bull: "Der Kurs steigt bei sinkenden realen Vergleichsrenditen.",
      base: "Der Kurs stagniert oder die Zinsbewegung wirkt dem Kurstrend entgegen.",
      bear: "Der Kurs fällt und die reale Vergleichsrendite steigt.",
    },
    "6m": {
      ids: ["btc", "realized", "real"],
      option:
        "Prüfen, wie viel Rückgang die Bitcoin-Strategie bei steigenden Realzinsen verkraften könnte.",
      review:
        "Die Halbjahresrendite dreht, Kurs und Realized Price wechseln zwischen Gleichlauf und Divergenz oder die Realzinsen drehen.",
      bull: "Kurs und geschätzte Kostenbasis steigen bei nachlassendem Zinsdruck.",
      base: "Kurs und Kostenbasis entwickeln sich unterschiedlich oder das Zinsumfeld wirkt entgegen.",
      bear: "Kurs und geschätzte Kostenbasis fallen, während der Realzins steigt.",
    },
    "12m": {
      ids: ["btc", "real"],
      option:
        "Das langfristige Verlustrisiko auch für einen anhaltenden Abwärtstrend prüfen.",
      review:
        "Der Kurs kreuzt das Vorjahresniveau oder die Richtung der jährlichen Realzinsänderung wechselt.",
      bull: "Der Kurs liegt über dem Vorjahresniveau und die reale Vergleichsrendite fällt.",
      base: "Der Jahrestrend bleibt flach oder Kurs und Realzins bewegen sich in dieselbe Richtung.",
      bear: "BTC unterschreitet den Vorjahreskurs und höhere Realzinsen belasten die Risikobereitschaft.",
    },
  },
};

const strategyLabels = {
  cotGap: "CFTC-Rangspread · 1W",
  posAbove10: "Positionen über 10W-Mittel · Δ 4W",
  posAbove40: "Positionen über 40W-Mittel · Δ 26W",
  profits: "US-Nachsteuergewinne · YoY",
  real: "US-Realzins 10J",
  btc: "BTC/USD",
  btcManagers: "CME · Nettoanteil der Asset Manager · 1W",
  realized: "Realized Price ∗",
};

// Clamp the comparison day at the end of the target calendar month.
function strategyDate(date, horizon) {
  const d = new Date(date);
  if (horizon === "1w") return +d - 7 * DAY;
  const day = d.getUTCDate();
  d.setUTCMonth(d.getUTCMonth() - parseInt(horizon, 10) + 1, 0);
  d.setUTCDate(Math.min(day, d.getUTCDate()));
  return +d;
}

function strategyFactor(id, horizon) {
  const last = currentReading(id);
  const label =
    strategyLabels[id] +
    (["real", "btc", "realized"].includes(id)
      ? " · " + strategyHorizons[horizon]
      : "");
  const missing = { id, label, side: "missing" };
  if (!last || !receipt(id, snapshot)) return missing;
  const rows = series[id];
  let base, delta, unit;
  if (id === "profits") {
    // Already a YoY rate. Quarter start is a period key, not the publication date.
    delta = last.value;
    unit = "%";
  } else if (cotCodes[id]) {
    const weeks = { posAbove10: 4, posAbove40: 26 }[id] || 1;
    const target = Date.parse(last.date) - 7 * weeks * DAY;
    base =
      weeks === 1
        ? rows.at(-2)
        : rows.find((r) => Math.abs(Date.parse(r.date) - target) <= 3 * DAY);
    if (!base || Math.abs(Date.parse(base.date) - target) > 3 * DAY)
      return missing;
    if (id === "cotGap") {
      delta = spreadChange(rows);
      unit = "Rangpkt.";
    } else {
      delta = last.value - base.value;
      unit = "PP";
    }
  } else {
    const target = strategyDate(last.date, horizon);
    base = priorAt(rows, target);
    if (!base || target - Date.parse(base.date) > (id === "real" ? 3 : 0) * DAY)
      return missing;
    if (id === "real") {
      delta = last.value - base.value;
      unit = "PP";
    } else {
      if (base.value <= 0 || last.value <= 0) return missing;
      if (
        id === "realized" &&
        (["btc", "ratio"].some(
          (key) =>
            !receipt(key, snapshot) || series[key]?.at(-1)?.date !== last.date,
        ) ||
          [base, last].some(
            (r) =>
              !series.btc?.some((p) => p.date === r.date && p.value > 0) ||
              !series.ratio?.some((p) => p.date === r.date && p.value > 0),
          ))
      )
        return missing;
      delta = 100 * (last.value / base.value - 1);
      unit = "%";
    }
  }
  if (!Number.isFinite(delta)) return missing;
  const rounded = Number(delta.toFixed(unit === "Rangpkt." ? 1 : 2));
  const value = Object.is(rounded, -0) ? 0 : rounded;
  const supportive = id === "real" ? value < 0 : value > 0;
  return {
    id,
    label,
    value,
    unit,
    date: last.date,
    from: base?.date,
    side: value === 0 ? "flat" : supportive ? "support" : "counter",
  };
}

function strategyLine(factor) {
  const { id, label, date, from, value, unit } = factor;
  const period =
    id === "profits"
      ? `Q${Math.ceil(Number(date.slice(5, 7)) / 3)} ${date.slice(0, 4)} · zum Vorjahr`
      : `${from} → ${date}`;
  return `<button class="strategy-line" data-id="${id}">
    <span>${label} →<small>${period}</small></span>
    <strong>${value > 0 ? "+" : ""}${fmt(value, unit)}</strong>
  </button>`;
}

function strategyCard(asset, horizon) {
  const plan = strategyCases[asset][horizon];
  const facts = plan.ids.map((id) => strategyFactor(id, horizon));
  const group = (side) => facts.filter((f) => f.side === side);
  const missing = group("missing"),
    flat = group("flat");
  const unavailable = facts[0].side === "missing";
  const mixed = group("support").length > 0 && group("counter").length > 0;
  const evidence = unavailable
    ? "Unzureichend"
    : missing.length
      ? "Lückenhaft"
      : "Gering";
  const assessment = unavailable
    ? "Die zentrale Vergleichsreihe fehlt oder ist nicht aktuell."
    : mixed
      ? "Die Beobachtungen widersprechen sich."
      : missing.length
        ? "Die Einordnung bleibt unvollständig."
        : flat.length === facts.length
          ? "Keine messbare Veränderung."
          : "Die Prognosekraft für diesen Horizont ist ungeklärt.";
  const title = asset === "equities" ? "Aktien" : "Bitcoin";
  const action = unavailable
    ? `Abwarten, bis der Vergleich für ${facts[0].label} vorliegt.`
    : missing.length
      ? `Den fehlenden Vergleich für ${missing[0].label} abwarten. ${plan.option}`
      : mixed
        ? `Widerspruch klären. ${plan.option}`
        : plan.option;
  function block(side, heading) {
    const rows = group(side);
    return `<div class="strategy-block" data-side="${side}"><div class="tag">${heading}</div>
      ${rows.length ? rows.map(strategyLine).join("") : "<small>Kein belegter Faktor.</small>"}</div>`;
  }
  return `<article class="panel" data-strategy="${asset}">
    <div class="brief-head"><h2>${title} · ${strategyHorizons[horizon]}</h2><small>Evidenz · ${evidence}</small></div>
    <div class="tag">Handlungsoption</div>
    <p>${action}</p>
    <p class="strategy-evidence">${assessment} <strong>Keine belastbare Empfehlung.</strong></p>
    ${block("support", "Unterstützend")}
    ${block("counter", "Widersprechend")}
    ${flat.length ? block("flat", "Gerundet unverändert") : ""}
    ${missing.length ? `<p class="warn">Ohne aktuellen Vergleich · ${missing.map((f) => f.label).join(" · ")}</p>` : ""}
    <div class="strategy-block"><div class="tag">Bedingungen für eine Neubewertung</div>
      <p>${missing.length ? "Bei Eingang fehlender Daten erneut prüfen. " : ""}${plan.review}</p>
    </div>
    <details class="scenarios" open><summary>Szenarien · unvalidierte Hypothesen</summary>
      ${["bull", "base", "bear"].map((key) => `<p><b>${key[0].toUpperCase() + key.slice(1)}</b><span>${plan[key]}</span></p>`).join("")}
    </details>
  </article>`;
}

function strategyView() {
  return `<section id="strategy">
    <div class="brief-head"><h2>Investment Strategy</h2><small>Strategischer Schwerpunkt · 6 Monate</small></div>
    <div class="ranges" role="group" aria-label="Anlagehorizont">
      ${Object.entries(strategyHorizons)
        .map(
          ([id, label]) =>
            `<button data-horizon="${id}" class="${id === strategyHorizon ? "active" : ""}" aria-pressed="${id === strategyHorizon}">${label}</button>`,
        )
        .join("")}
    </div>
    <p class="muted">Die Faktoren beziehen sich auf die These steigender Kurse. Die Vergleiche blicken zurück. Für die Szenarien liegen keine belastbaren Wahrscheinlichkeiten vor.</p>
    <div class="briefs">${strategyCard("equities", strategyHorizon)}${strategyCard("bitcoin", strategyHorizon)}</div>
    <details class="panel"><summary>Methodik, Datenstände und Grenzen</summary>
      <p>Die Auswahl bezeichnet den Planungshorizont. Die Zeilen zeigen beobachtete Veränderungen und öffnen den jeweiligen Chart mit Quelle. Die Zuordnung zu den beiden Seiten ist eine unvalidierte Annahme. Auch bei vollständigen Daten bleibt die Evidenz gering. Fehlende Kernwerte führen zum Abwarten. Es gibt keine Gewichtung und kein Handelssignal.</p>
      <p>Steigende Kurse und breitere Positionierung können auf stärkere Nachfrage hindeuten. CFTC-Positionen umfassen auch Absicherungen und werden verzögert veröffentlicht. Die Positionsbreite ist der Anteil von vier Indexfutures, bei denen die Nettoposition der Asset Manager über ihrem eigenen gleitenden Mittel liegt. Der Spread vergleicht die Ränge von Asset Managern und nicht meldepflichtigen Teilnehmern.</p>
      <p>Höhere Gewinne können Bewertungen stützen. Die BEA-Gewinne betreffen die US-Gesamtwirtschaft und sind revidierbar. Indexgewinne lassen sich daraus nicht ableiten. Sinkende reale US-Zinsen reduzieren die reale Vergleichsrendite, können aber auch eine schwächere Konjunktur widerspiegeln.</p>
      <p>∗ Realized Price schätzt die Kostenbasis über BTC-Kurs und MVRV. Ein Anstieg kann auf höhere Bewertungen bei Transfers hindeuten. Der Realized Price hängt mit dem Kurs zusammen und liefert keine unabhängige Bestätigung. Tagesvergleiche nutzen Kalendertage, bei Treasury höchstens drei Tage früher. CFTC-Wochen erlauben drei Tage Abweichung. PP bedeutet Prozentpunkte.</p>
      <button data-tab="Data Quality">Data Quality →</button>
    </details>
  </section>`;
}
