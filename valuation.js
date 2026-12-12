// The PDDL package is read by the visitor. The site does not mirror Shiller's workbook.
const shillerPackage =
  "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv";
const finite = Number.isFinite;
function multiple(price, earnings) {
  return finite(price) && price > 0 && finite(earnings) && earnings > 0
    ? price / earnings
    : null;
}
function earningsYield(pe) {
  return finite(pe) && pe > 0 ? 100 / pe : null;
}
function growth(now, prior) {
  return finite(now) && finite(prior) && prior > 0
    ? 100 * (now / prior - 1)
    : null;
}
function spread(a, b) {
  return finite(a) && finite(b) ? a - b : null;
}
function shiftMonth(date, n) {
  const d = new Date(date.slice(0, 7) + "-01");
  d.setUTCMonth(d.getUTCMonth() + n);
  return d.toISOString().slice(0, 10);
}
function valuationStats(value, history, minimum = 120) {
  if (!finite(value) || history.length < minimum) return {};
  const past = history.slice().sort((a, b) => a - b);
  function quantile(p) {
    const index = (past.length - 1) * p;
    const lo = Math.floor(index),
      hi = Math.ceil(index);
    return past[lo] + (index - lo) * (past[hi] - past[lo]);
  }
  const median = quantile(0.5);
  return {
    median,
    low: quantile(0.2),
    high: quantile(0.8),
    deviation: growth(value, median),
    percentile:
      (100 *
        past.reduce((n, x) => n + (x < value ? 1 : x === value ? 0.5 : 0), 0)) /
      past.length,
  };
}
function shillerHistory(text, today) {
  const [header, ...lines] = text
    .trim()
    .replace(/^\uFEFF/, "")
    .split(/\r?\n/);
  const fields = header.split(",");
  const indexes = [
    "Date",
    "SP500",
    "Earnings",
    "Consumer Price Index",
    "Long Interest Rate",
    "PE10",
  ].map((k) => fields.indexOf(k));
  if (indexes.includes(-1)) throw Error("Shiller schema");
  const byMonth = new Map();
  for (const line of lines) {
    const cols = line.split(",");
    const [date, ...cells] = indexes.map((i) => cols[i]?.trim());
    if (
      !/^\d{4}-(0[1-9]|1[0-2])-01$/.test(date) ||
      cols.length !== fields.length ||
      byMonth.has(date)
    )
      throw Error("Shiller date");
    // Omit incomplete months and the pre-index reconstruction.
    if (date < "1957-04-01" || date >= today.slice(0, 7) + "-01") continue;
    const [price, eps, cpi, rate, cape] = cells.map((s) =>
      s && finite(Number(s)) ? Number(s) : null,
    );
    byMonth.set(date, {
      date,
      price,
      eps,
      cpi,
      rate,
      cape: cape > 0 ? cape : null,
    });
  }
  const rows = [];
  for (const date of [...byMonth.keys()].sort()) {
    const { price, eps, cpi, rate, cape } = byMonth.get(date);
    const base = byMonth.get(shiftMonth(date, -120))?.cpi;
    const inflation =
      base > 0 && cpi > 0 ? 100 * ((cpi / base) ** 0.1 - 1) : null;
    const realRate = spread(rate, inflation);
    const pe = multiple(price, eps),
      yieldTTM = earningsYield(pe);
    const epsGrowth = growth(eps, byMonth.get(shiftMonth(date, -12))?.eps);
    const row = {
      date,
      eps,
      epsGrowth,
      pe,
      cape,
      rate,
      yieldTTM,
      realRate,
      yieldRatio: multiple(yieldTTM, rate),
      ttmSpread: spread(yieldTTM, rate),
      ecy: spread(earningsYield(cape), realRate),
    };
    const start = shiftMonth(date, -240);
    const past = rows.slice(-240).filter((r) => r.date >= start);
    for (const key of ["pe", "cape", "ttmSpread", "ecy"]) {
      const stats = valuationStats(
        row[key],
        past.map((r) => r[key]).filter(finite),
      );
      for (const [suffix, x] of Object.entries(stats))
        row[key + "_" + suffix] = x;
    }
    rows.push(row);
  }
  if (!rows.some((r) => r.pe && r.cape)) throw Error("Shiller input");
  return rows;
}

// Annual US means are a separate universe. Match them to the last completed GS10 month.
function marketHistory(rows, monthly) {
  const rates = new Map(monthly.map((r) => [r.date, r.rate]));
  return rows.map((r, i) => {
    const prior = rows
      .slice(0, i)
      .map((p) => p.trailing)
      .filter(finite);
    const rate = rates.get(shiftMonth(r.date, -1));
    const forwardYield = earningsYield(r.forward);
    const annual = {
      ...r,
      rate,
      forwardYield,
      forwardSpread: spread(forwardYield, rate),
    };
    if (prior.length >= 5) {
      const stats = valuationStats(r.trailing, prior, 5);
      Object.assign(annual, {
        median: stats.median,
        low: stats.low,
        high: stats.high,
      });
    }
    return annual;
  });
}
function sameTarget(rows, year) {
  return rows
    .filter((r) => r.target === year || r.target === year - 1)
    .map((r) => ({
      date: r.date,
      forecast: r.target === year ? r.current : r.following,
    }));
}
function asOf(editions, day) {
  return editions.filter(
    (r) => r.date <= day && r.validFrom <= day && day <= r.validTo,
  );
}

// Both the vintage and the forecast must be known on the same survey release day.
function profitPath(editions, release) {
  if (!release) return [];
  const [year, q] = release.survey.split(" Q").map(Number);
  const base = year + "-" + String(3 * q - 2).padStart(2, "0") + "-01";
  const values = new Map(
    asOf(editions, release.date).map((r) => [r.date, r.value]),
  );
  return Array.from({ length: 18 }, (_, i) => {
    const date = shiftMonth(base, (i - 13) * 3);
    const actual = values.get(date);
    return {
      date,
      actual,
      expected: !finite(actual) && i >= 12 ? release.quarters[i - 12] : null,
    };
  });
}
