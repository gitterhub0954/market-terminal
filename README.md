# Market Intelligence · V0.6

Persönliches, nicht kommerzielles Research-Dashboard für GitHub Pages. Keine Orderfunktionen, keine persönlichen Finanzdaten. Alle bereitgestellten Kurse und Beobachtungen sind zeitverzögert.

## Entwicklung und Veröffentlichung

Im Repository-Stamm mit Python 3.12 ausführen. Für den Build muss `FRED_API_KEY` sicher als Umgebungsvariable gesetzt sein. Das GitHub-Secret ist in lokalen Shells nicht automatisch verfügbar.

```sh
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Der Build erzeugt die statischen Assets und `_site/data.json`. Nur dieses Verzeichnis wird ausgeliefert. „Aktualisieren“ liest den letzten veröffentlichten Stand erneut und lädt die aktiven Browserquellen. Es löst keinen Build aus.

GitHub Actions testet Pull Requests ohne Secrets. Der manuelle Lauf auf einem Entwicklungsbranch testet zusätzlich die echten Quelldaten mit dem Repository-Secret und überspringt das Deployment. Nur auf `main` folgen auf erfolgreiche Tests, Datenabruf, Plausibilitätsprüfung und Browsertest des fertigen Builds Upload und Deployment. Der Zeitplan ist 06:30 und 22:30 UTC. Bei einem fehlgeschlagenen Pflichtcheck bleibt die vorige Version online.

## Tests

```sh
python3 -m unittest discover -s tests -v
python3 -m pip install playwright==1.56.0
python3 -m playwright install --with-deps chromium webkit
BROWSERS=chromium,webkit python3 tests/browser.py
python3 tests/browser.py --built
```

Der erste Browserlauf simuliert alle Datenquellen. Der zweite setzt einen vollständigen Build voraus und liest dessen Daten. In beiden Läufen werden externe Widget-Aufrufe abgefangen. Ein manueller Workflow prüft zusätzlich in Chromium, ob CFTC und Alternative.me parsebare Daten liefern und ob TradingView einen Frame einbettet. Fehler dieser externen Zusatzdienste werden separat gemeldet. Eine geladene Einbettung belegt keinen bestimmten lizenzpflichtigen Kurs. Die Bildschirmgrößen sind CSS-Viewports, keine physischen Geräte.

## Quellen und Grenzen

| Quelle | Verwendung |
| --- | --- |
| [FRED](https://fred.stlouisfed.org/) | 21 Reihen mit IDs und Umrechnungen in `build.py`. Der [Brent-Spotpreis der EIA](https://fred.stlouisfed.org/series/DCOILBRENTEU) wird in USD je Barrel angezeigt. Für [Core PCE](https://fred.stlouisfed.org/series/PCEPILFE) und [CP](https://fred.stlouisfed.org/series/CP) liefert FRED mit `pc1` die prozentuale Veränderung zum Vorjahresmonat bzw. Vorjahresquartal. Bei Monats- und Quartalsreihen bezeichnet das Datum den Beobachtungszeitraum. |
| [Coin Metrics Community](https://github.com/coinmetrics/data) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) | BTC-Tagesdaten aus dem CSV-Archiv, ergänzt über die [Community-API](https://docs.coinmetrics.io/). Gefiltert und um eigene Kennzahlen ergänzt. Bei einem API-Ausfall bleibt die datierte Archivhistorie erhalten. |
| [CFTC TFF Futures Only](https://publicreportinghub.cftc.gov/d/gpe5-46if) | Wöchentliche Netto-Positionen für 13874A relativ zum Open Interest. Rang je Gruppe anhand von mindestens 250 früheren Werten innerhalb von fünf Jahren. Keine SentimenTrader-Confidence. |
| [Alternative.me](https://alternative.me/crypto/fear-and-greed-index/) | Crypto Fear & Greed mit Attribution. Keine CNN-Aktienmarktstimmung. |
| [TradingView](https://www.tradingview.com/widget/) | Interaktive Anbietercharts und ETF-Vergleiche. Keine Extraktion oder lokale Weitergabe der Kursdaten. Lizenz, Region, Werbeblocker und Symbolunterstützung können die Anzeige begrenzen. |

**Unternehmensgewinne.** CP misst die US-Unternehmensgewinne nach Steuern ohne Anpassungen für Vorratsbewertung (IVA) und Kapitalverzehr (CCAdj). Die Kennzahl beschreibt vergangene Gewinne und fließt nicht als Gewinnrevision in das Regime-Modell ein.

**Berechnungen.** WALCL in Mio. USD wird in Bio. USD umgerechnet. WTREGEN in Mio. und RRPONTSYD in Mrd. USD werden zuerst in Mrd. vereinheitlicht und dann in Bio. abgezogen. Nur Eingaben vom Stichtag oder maximal sechs Tage davor zählen. Die realisierte Zinsvolatilität ist die Stichproben-Standardabweichung von 20 täglichen Renditedifferenzen in Basispunkten mal √252. Sie misst andere Risiken als MOVE.

BTC-Drawdown bezieht sich auf das laufende Hoch der Tagesschlusswerte. Die 200-Wochen-Linie erfordert 200 aufeinanderfolgende Sonntage. Realized Price ≈ PriceUSD / CapMVRVCur. MVRV Z ≈ (CapMrktCurUSD − CapMrktCurUSD / CapMVRVCur) / laufende Populations-Standardabweichung der Marktkapitalisierung ab Beginn der Kurshistorie. Keine nachträgliche Normierung mit künftigen Werten.

**Regime.** Kredit 25 %, Liquidität 20 %, Gewinne 20 %, Geldpolitik 15 %, Marktbreite 10 %, Sentiment 10 %. Höchstens 60 % sind derzeit durch NFCI Credit, 91-Tage-Liquiditätsänderung und Realzins abgedeckt. Keine Doppelzählung der Gesamt-NFCI-Reihe, keine Ersetzung von Gewinnrevisionen durch rückblickende Gewinne und keine Ergänzung fehlender Dimensionen. Die Modellränge verwenden mindestens 30 frühere Werte aus höchstens fünf Jahren, Gleichstände zählen halb. Für die rein deskriptive Quartalsreihe genügen 16. Kein historisch validiertes Modell. Beobachtungsdaten sind keine Veröffentlichungszeitpunkte, Datenrevisionen schließen einen unverzerrten Backtest mit diesen Snapshots aus.

**Offen.** Für Smart/Dumb Money Confidence, AAII, CNN, Forward EPS/KGV und Bitcoin-ETF-Nettoflüsse fehlt eine bestätigte, zur öffentlichen Weitergabe geeignete Anbindung. ICE-Spreads, MOVE, VIX und Aktienindizes werden nicht aus den Widgets ausgelesen. CCC minus B wird daher nicht ausgerechnet. Die Ratio von RSP zu SPY ist keine gemessene Zahl von Indexmitgliedern über ihrer 200-Tage-Linie.

## Visuelle Prüfung

Simulation mit Testwerten · [iPhone](docs/simulation-390.png) · [iPad hoch](docs/simulation-820.png) · [iPad quer](docs/simulation-1180.png)

Coin Metrics Community, CC BY-NC 4.0, eigene Berechnungen, lokales Archiv bis 23.05.2026 · [Bitcoin](docs/bitcoin-390.png) · [5-Jahres-Chart](docs/bitcoin-detail-390.png)
