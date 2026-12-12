# Market Intelligence · V0.8

Persönliches, nicht kommerzielles Research-Dashboard für GitHub Pages. Keine Orderfunktionen, keine persönlichen Finanzdaten. Alle bereitgestellten Kurse und Beobachtungen sind zeitverzögert.

**Neu in V0.8** · Unter **Fundamentals** stehen vier interaktive Monitore und eine sortierbare Heatmap. S&P-500-Historie, NYU-Gesamtmarkt und volkswirtschaftliche SPF-Prognosen werden getrennt ausgewiesen. [Quellen, Nutzungsrechte, Berechnungen, Backtest-Grenzen und offene Daten](docs/fundamentals-v08.md)

**V0.7.2** · Oben in „Internals“ zeigt der experimentelle **Positioning Composite** die gemeinsame Positionierung in E-mini S&P 500 und VIX-Futures. Die Anzeige im Halbkreis bleibt auf dem aktuellen Stand. Cursor und Schieberegler wählen die Berichtswoche für die Beiträge und die regelbasierte Interpretation. [Berechnung und Grenzen](docs/indicators-v07.md#positioning-composite)

**V0.7.1** · Unter dem Composite steht der **Smart/Dumb Money Proxy – CFTC**. Der Chart zeigt zunächst ein Jahr. Die Schalter 1J, 3J und 5J ändern den Ausschnitt beider Charts. Antippen, Maus oder Schieberegler wählen eine gemeinsame Berichtswoche. Leveraged Funds sind optional. Der Build verwendet ausschließlich die automatischen CFTC-Berichte. Ohne gültige Rangpaare erscheint ein Hinweis. Der Proxy ist kein SentimenTrader-Originalindex. Seine Prognosekraft ist noch nicht validiert.

**Neu in V0.7** · 16 CFTC-Auswertungen, drei zusätzliche Fed-Reihen, zwei Kredit- und Zinsproxies, erweiterte Anbietercharts und eine getrennte lokale CSV-Auswertung. [Methoden, Datenrechte, Grenzen und Dateiformat](docs/indicators-v07.md)

## Entwicklung und Veröffentlichung

Im Repository-Stamm mit Python 3.12 ausführen. Für den Build muss `FRED_API_KEY` sicher als Umgebungsvariable gesetzt sein. Das GitHub-Secret ist in lokalen Shells nicht automatisch verfügbar.

```sh
python3 -m pip install -r requirements-fundamentals.txt
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Der Build erzeugt die statischen Assets und `_site/data.json`. Nur dieses Verzeichnis wird ausgeliefert. „Aktualisieren“ liest den letzten veröffentlichten Stand erneut und lädt die aktiven Browserquellen. Es löst keinen Build aus.

GitHub Actions testet Pull Requests ohne Secrets. Der manuelle Lauf auf einem Entwicklungsbranch testet zusätzlich die echten Quelldaten mit dem Repository-Secret und überspringt das Deployment. Nur auf `main` folgen auf erfolgreiche Tests, Datenabruf, Plausibilitätsprüfung und Browsertest des fertigen Builds Upload und Deployment. Der Zeitplan ist 06:30 und 22:30 UTC. Bei einem fehlgeschlagenen Pflichtcheck bleibt die vorige Version online.

## Tests

```sh
python3 -m pip install -r requirements-fundamentals.txt
python3 -m unittest discover -s tests -v
python3 -m pip install playwright==1.56.0
python3 -m playwright install --with-deps chromium webkit
BROWSERS=chromium,webkit python3 tests/browser.py
BROWSERS=chromium,webkit python3 tests/browser.py --built
```

Der erste Browserlauf simuliert alle Datenquellen. Der zweite liest den vollständigen Build und ruft das Shiller-Paket im Browser ab. In beiden Läufen werden externe Widget-Aufrufe abgefangen. Bei manuellem Start protokolliert der Workflow die offiziellen FRED-Titel, Einheiten, Frequenzen und Saisonbereinigungen für die 24 Kernreihen, CPATAX und fünf Referenzen. Er prüft das CFTC-Schema und die Ränge anhand der Originalantwort. Chromium prüft zusätzlich die CFTC-Rangpaare im fertigen Build, die Antwort von Alternative.me und die Einbettung von TradingView. Fehler dieser externen Zusatzdienste werden separat gemeldet. Eine geladene Einbettung belegt keinen bestimmten lizenzpflichtigen Kurs. Die Bildschirmgrößen sind CSS-Viewports, keine physischen Geräte.

## Quellen und Grenzen

| Quelle | Verwendung |
| --- | --- |
| [FRED](https://fred.stlouisfed.org/) | 24 Reihen mit IDs und Umrechnungen in `build.py`. Der [Brent-Spotpreis der EIA](https://fred.stlouisfed.org/series/DCOILBRENTEU) wird in USD je Barrel angezeigt. Für [Core PCE](https://fred.stlouisfed.org/series/PCEPILFE) und [CP](https://fred.stlouisfed.org/series/CP) liefert FRED mit `pc1` die prozentuale Veränderung zum Vorjahresmonat bzw. Vorjahresquartal. Bei Monats- und Quartalsreihen bezeichnet das Datum den Beobachtungszeitraum. |
| [Coin Metrics Community](https://github.com/coinmetrics/data) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) | BTC-Tagesdaten aus dem CSV-Archiv, ergänzt über die [Community-API](https://docs.coinmetrics.io/). Gefiltert und um eigene Kennzahlen ergänzt. Bei einem API-Ausfall bleibt die datierte Archivhistorie erhalten. |
| [CFTC TFF Futures Only](https://publicreportinghub.cftc.gov/d/gpe5-46if) | Wöchentliche Netto-Positionen relativ zum Open Interest, darunter 13874A für den E-mini S&P 500. Rang je Gruppe anhand von mindestens 250 früheren Werten innerhalb von fünf Jahren. Keine SentimenTrader-Confidence. |
| [Alternative.me](https://alternative.me/crypto/fear-and-greed-index/) | Crypto Fear & Greed mit Attribution. Keine CNN-Aktienmarktstimmung. |
| [TradingView](https://www.tradingview.com/widget/) | Interaktive Anbietercharts und ETF-Vergleiche. Keine Extraktion oder lokale Weitergabe der Kursdaten. Lizenz, Region, Werbeblocker und Symbolunterstützung können die Anzeige begrenzen. |

**Unternehmensgewinne.** CP misst die US-Unternehmensgewinne nach Steuern ohne Anpassungen für Vorratsbewertung (IVA) und Kapitalverzehr (CCAdj). Die Kennzahl beschreibt vergangene Gewinne und fließt nicht als Gewinnrevision in das Regime-Modell ein.

Die BEA meldet CP in Milliarden US-Dollar als saisonbereinigte Jahresrate. Das Dashboard zeigt die Vorjahresänderung in Prozent. Eine Änderung dieser Wachstumsrate wird in Prozentpunkten (PP) angegeben.

### FRED-Einheiten und Zeitbezug

| FRED-ID | Ausgangsreihe | Anzeige und Umrechnung |
| --- | --- | --- |
| CP | Nachsteuergewinne ohne IVA und CCAdj, quartalsweise | Vorjahresänderung in % über `pc1` |
| PCEPILFE | Saisonbereinigter PCE-Preisindex ohne Lebensmittel und Energie, monatlich, 2017 = 100 | Vorjahresänderung in % über `pc1` |
| DEXUSEU | Kassakurs, täglich | USD je EUR |
| DFF | Effektiver US-Tagesgeldsatz (Federal Funds Rate), täglich einschließlich Wochenenden | % |
| DGS2, DGS5, DGS10, DGS30 | Nominale Treasury-Renditen für konstante Laufzeiten von 2, 10 und 30 Jahren, täglich | % |
| RIFSPPNA2P2D30NB, DCPN30 | 30-Tage-Commercial-Paper von Nichtfinanzunternehmen, A2/P2 und AA, täglich | % |
| DFII10 | Rendite inflationsindexierter Treasuries mit zehn Jahren konstanter Laufzeit, täglich | % |
| T10Y2Y | Renditedifferenz 10 Jahre minus 2 Jahre, täglich | FRED gibt den Spread in Prozent an. Der Zahlenwert entspricht PP. |
| T5YIE, T10YIE | Breakeven-Inflation für 5 und 10 Jahre, täglich | % |
| ICSA | Saisonbereinigte Erstanträge auf US-Arbeitslosenhilfe, Woche bis Samstag | Anzahl der Anträge |
| UNRATE, SAHMREALTIME | Saisonbereinigte Arbeitslosenquote und Sahm-Indikator, monatlich | Quote in %, Sahm-Indikator in PP |
| NFCI, NFCICREDIT | Chicago Fed National Financial Conditions Index und Kredit-Teilindex, Woche bis Freitag | Indexwerte |
| DTWEXBGS | Nominaler breiter US-Dollar-Index, täglich | Januar 2006 = 100 |
| WALCL | Konsolidierte Fed-Bilanzsumme am Mittwoch | Mio. USD ÷ 1.000.000 = Bio. USD |
| WTREGEN | Treasury General Account, Wochendurchschnitt bis Mittwoch | Mio. USD ÷ 1.000 = Mrd. USD |
| RRPONTSYD | Übernacht-Reverse-Repos der Fed mit Treasuries, täglich | Mrd. USD |
| DCOILBRENTEU | Brent-Spotpreis Europa, täglich | USD je Barrel |

Die weiteren FRED-Referenzen liefern keine lokal gespeicherten Beobachtungen. VIXCLS bezeichnet den VIX in Indexpunkten. BAMLH0A0HYM2, BAMLC0A0CM, BAMLH0A3HYC und BAMLH0A2HYB bezeichnen die täglichen ICE-BofA-Spreads für US High Yield, US Corporate (Investment Grade), CCC und niedriger sowie Single-B. Ein Prozentpunkt Spread entspricht 100 Basispunkten.

### Abgeleitete Kennzahlen und Modell

Der Liquiditätsproxy kombiniert den Mittwochswert der Fed-Bilanz mit dem TGA-Wochendurchschnitt und dem jüngsten ON-RRP-Wert. In Anzeigeeinheiten gilt `Bio. USD = Fed-Bilanz − (TGA + ON RRP) / 1.000`. Beide Abzüge dürfen höchstens sechs Tage vor dem Stichtag liegen. Die realisierte Zinsvolatilität ist die Stichproben-Standardabweichung von 20 täglichen Renditedifferenzen in Basispunkten mal √252. Sie misst andere Risiken als MOVE.

BTC-Drawdown bezieht sich auf das laufende Hoch der Tagesschlusswerte. Die 200-Wochen-Linie erfordert 200 aufeinanderfolgende Sonntage. Realized Price ≈ PriceUSD / CapMVRVCur. MVRV Z ≈ (CapMrktCurUSD − CapMrktCurUSD / CapMVRVCur) / laufende Populations-Standardabweichung der Marktkapitalisierung ab Beginn der Kurshistorie. Keine nachträgliche Normierung mit künftigen Werten.

**Regime.** Kredit 25 %, Liquidität 20 %, Gewinne 20 %, Geldpolitik 15 %, Marktbreite 10 %, Sentiment 10 %. Höchstens 60 % sind derzeit durch NFCI Credit, 91-Tage-Liquiditätsänderung und Realzins abgedeckt. Keine Doppelzählung der Gesamt-NFCI-Reihe, keine Ersetzung von Gewinnrevisionen durch rückblickende Gewinne und keine Ergänzung fehlender Dimensionen. Die Modellränge verwenden mindestens 30 frühere Werte aus höchstens fünf Jahren, Gleichstände zählen halb. Für die rein deskriptive Quartalsreihe genügen 16. Kein historisch validiertes Modell. Beobachtungsdaten sind keine Veröffentlichungszeitpunkte, Datenrevisionen schließen einen unverzerrten Backtest mit diesen Snapshots aus.

**Offen.** Für Smart/Dumb Money Confidence, AAII, CNN, S&P-500-Forward-EPS und -KGV und Bitcoin-ETF-Nettoflüsse fehlt eine bestätigte, zur öffentlichen Weitergabe geeignete Anbindung. ICE-Spreads, MOVE, VIX und Aktienindizes werden nicht aus den Widgets ausgelesen. CCC minus B lässt sich lokal mit eigenen Daten berechnen. Die Rotation von RSP gegenüber SPY zeigt keine Anzahl von Indexmitgliedern über ihrer 200-Tage-Linie.

## Visuelle Prüfung

Aktuelle Screenshots liegen in den GitHub-Actions-Artefakten. Die folgenden Aufnahmen dokumentieren V0.6.

Simulation mit Testwerten · [iPhone](docs/simulation-390.png) · [iPad hoch](docs/simulation-820.png) · [iPad quer](docs/simulation-1180.png)

Coin Metrics Community, CC BY-NC 4.0, eigene Berechnungen, lokales Archiv bis 23.05.2026 · [Bitcoin](docs/bitcoin-390.png) · [5-Jahres-Chart](docs/bitcoin-detail-390.png)
