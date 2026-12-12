# V0.7.2 · Quellen, Berechnung und Abdeckung

> Historischer Entwicklungsstand. Für V0.8.1 gelten die [aktuelle Quellenprüfung](compliance-v081.md) und die [aktuelle Methodik](methods-v081.md).

Die 22 seit V0.7 hinzugekommenen Reihen bestehen aus 17 Auswertungen der CFTC-Berichte, drei neuen Fed-Zinsreihen und zwei daraus abgeleiteten Kennzahlen. Sie ergänzen die 29 bisherigen Reihen. Ein Sektor mit älteren Daten behält seinen eigenen Stichtag. Ein eingebetteter Anbieterchart und eine lokale Dateiauswertung zählen nicht zu diesen 51 Reihen.

## Positionierung und Marktbreite

Grundlage sind die [CFTC-Felddefinitionen für TFF Futures Only](https://publicreporting.cftc.gov/api/views/gpe5-46if.json) und der [öffentliche Datensatz](https://publicreporting.cftc.gov/d/gpe5-46if). Verwendet werden die Long- und Short-Kontrakte der jeweiligen Gruppe sowie das gesamte Open Interest des jeweiligen Kontrakts. Die Differenz von Long und Short dividiert durch das Open Interest mal 100 ergibt einen **Nettoanteil in Prozent**. Spreading-Positionen werden nicht als Long oder Short zugeschlagen. Ein Berichtsdatum ist kein Veröffentlichungszeitpunkt. Die Daten sind erst nach Veröffentlichung nutzbar.

| Bereich | Kontrakte | Auswertung |
| --- | --- | --- |
| Internals | E-mini S&P 500, 13874A | Nettoanteile und Rangvergleich von Asset Managern und nicht meldepflichtigen Positionen, Rangdifferenz und optionaler Rang der Leveraged Funds |
| Internals | VIX-Futures, 1170E1 | Nettoanteil der Leveraged Funds über Laufzeiten hinweg. Positionierung zum Volatilitätsrisiko |
| Internals | 13874A, 209742, 124603, 33874A | Nettoanteile der Asset Manager in S&P 500, Nasdaq 100, DJIA und S&P MidCap 400. Alle vier Märkte müssen für jede Woche des jeweiligen Fensters vorliegen |
| Rotation | 13874I, 13874C, 13874F, 138749, 13874E, 138748, 13874J | Technologie, Finanzen, Industrie, Energie, Gesundheit, Basiskonsum, Versorger. Differenz der Nettoanteile der Asset Manager zur vierten Vorwoche in Prozentpunkten. Nur Fenster mit fünf aufeinanderfolgenden Berichten |
| Crypto | CME Bitcoin, 133741 | Nettoanteil der Asset Manager ohne Micro-Kontrakte. Futures können Basisgeschäfte und Absicherungen enthalten. Daraus lassen sich keine ETF-Zuflüsse bestimmen |

### Positioning Composite

Für jede Woche werden die drei Nettoanteile nur mit Werten der vorangegangenen fünf Jahre verglichen. Berücksichtigt werden mindestens 250 gemeinsame frühere Berichtstage für alle drei Gruppen. Der aktuelle Tag bleibt ausgeschlossen. Gleichstände zählen halb. Eine Lücke bei den VIX-Futures kann die gemeinsame Stichprobe verändern, sodass die S&P-Ränge hier vom eigenständigen Proxy abweichen können.

| Perzentil | Kontrakt und Gruppe | Beitrag in Punkten |
| --- | --- | --- |
| A | 13874A · Asset Manager | 0,8 × (A − 50) |
| B | 13874A · Nicht meldepflichtige Teilnehmer | 0,8 × (50 − B) |
| V | 1170E1 · Leveraged Funds in VIX-Futures | 0,2 × (100 − 2 × V) |

Der Score ist die Summe dieser Beiträge und damit **0,8 × (A − B) + 0,2 × (100 − 2 × V)**. Die Rangdifferenz A − B ist bereits enthalten. Berechnet wird vor dem Runden. Damit auch die drei angezeigten Beiträge zusammen den angezeigten Score ergeben, erhält der Beitrag mit der größten passenden Rundungsabweichung gegebenenfalls den Rest von 0,1 Punkten.

Unter −60 gilt ausgeprägte Vorsicht, von −60 bis unter −20 erhöhte Vorsicht. Der Bereich −20 bis +20 ist neutral. Über +20 bis einschließlich +60 gilt konstruktiv, darüber bis +100 stark konstruktiv. Diese Einordnung verwendet den ungerundeten Score. Die Interpretation benennt die größte Wirkung nach Betrag und gegebenenfalls den stärksten gegenläufigen Beitrag.

Bei fehlenden Eingängen, abweichenden Stichtagen oder einem Alter von mehr als 14 Tagen wird kein aktueller Score angezeigt. Die Historie bleibt verfügbar. Die Wochenänderung entfällt ohne direkte Vorwoche (sieben Tage mit drei Tagen Feiertagstoleranz). Die Ansicht 1J, 3J oder 5J ändert nur den dargestellten Zeitraum.

Der Composite ist experimentell. Gewichtungen, Signalrichtungen und Schwellenwerte sind unvalidierte Annahmen. Absicherung und Arbitrage können die VIX-Positionen prägen. Der Composite liefert keine Handelssignale und bleibt außerhalb des Market Regime Score.

### Weitere CFTC-Auswertungen

**Smart/Dumb Money Proxy – CFTC.** Für jeden Berichtstag werden die Nettoanteile von Asset Managern und nicht meldepflichtigen Positionen mit ihrer jeweiligen Historie verglichen. Berücksichtigt werden nur gemeinsame Stichtage aus den fünf vorhergehenden Kalenderjahren (rollierend ab dem gleichen Datum vor fünf Jahren bis ausschließlich zum Berichtstag). Mindestens 250 frühere Beobachtungen je Gruppe sind erforderlich. Rang = 100 × (Anzahl niedrigerer Werte + halbe Anzahl gleicher Werte) / Anzahl aller Vergleichswerte. Für Leveraged Funds sind mindestens 250 gültige frühere Werte aus denselben Berichtswochen erforderlich. Fehlende Werte dieser optionalen Linie verändern die beiden Hauptränge nicht.

**Rangdifferenz.** Rang der Asset Manager minus Rang der nicht meldepflichtigen Positionen ergibt −100 bis +100 Rangpunkte. Erst die Anzeige rundet auf eine Nachkommastelle. Ein positiver Wert bedeutet eine relativ höhere Positionierung der Asset Manager gegenüber der eigenen Historie. Die Zonen 0–20 und 80–100 markieren historisch niedrige und hohe Ränge. Daraus folgt keine Handelsempfehlung. Nicht meldepflichtige Positionen sind eine Restgröße. Sie identifizieren weder Privatanleger noch deren Erfolg. Die Prognosekraft des Proxys ist nicht validiert. Der SentimenTrader-Originalindex wird nicht nachgebildet.

**Positionsbreite.** Die 10- und 40-Wochen-Maße zählen den Anteil dieser vier Indexfutures über dem eigenen gleitenden Mittel einschließlich der aktuellen Berichtswoche. Weitere Kennzahlen zählen Zunahmen minus Abnahmen über vier Wochen und Überschreitungen des vorherigen 52-Wochen-Hochs minus Unterschreitungen des Tiefs. Gleichstände tragen null bei. Die Märkte überlappen sich. Diese Kennzahlen sind keine Messung der 500 Aktien und keine kursbasierte Advance/Decline-Linie.

**Modell.** Weder Absicherungsgeschäfte noch die Konzentration auf vier Futures erlauben eine eindeutige Interpretation als allgemeines Sentiment oder Aktienbreite. Die Reihen bleiben rein beschreibend. Regime-Gewichte und maximale Abdeckung von 60 % bleiben erhalten. Die Rangberechnung benutzt keine späteren Werte. Historische Veröffentlichungsstände und nachträgliche Revisionen sind nicht rekonstruiert.

## Kreditrisiko und Zinsen

- [Federal Reserve Commercial Paper](https://www.federalreserve.gov/releases/cp/) über [RIFSPPNA2P2D30NB](https://fred.stlouisfed.org/series/RIFSPPNA2P2D30NB) und [DCPN30](https://fred.stlouisfed.org/series/DCPN30). Gleicher Tag, Laufzeit 30 Tage, Nichtfinanzunternehmen. Zins der zweiten Bonitätsstufe A2/P2 minus AA in Prozentpunkten mal 100 ergibt Basispunkte. Eine Ausweitung spricht für höhere kurzfristige Risikoprämien. Das ist kein optionsbereinigter Spread lang laufender Unternehmensanleihen.
- [Treasury-Renditen](https://www.federalreserve.gov/releases/h15/) über DGS2, [DGS5](https://fred.stlouisfed.org/series/DGS5), DGS10 und DGS30. Pro Laufzeit wird die Stichprobenstreuung von 20 aufeinanderfolgenden Renditeänderungen in Basispunkten an gemeinsamen Beobachtungstagen mit √252 annualisiert. Die vier Werte gehen gleichgewichtet ein. Bei über fünf Kalendertagen Abstand beginnt ein neues Fenster. Der Proxy misst realisierte Zinsvolatilität. MOVE verwendet implizite Volatilitäten aus Optionen.

## Anbieter und fehlende Originalhistorien

| Gewünscht | Verfügbar und Grenze |
| --- | --- |
| Smart Money / Dumb Money Confidence | [SentimenTrader](https://sentimentrader.com/terms) schränkt Kopie, Weitergabe und abgeleitete Veröffentlichungen ein. Keine Originaldaten. Die unabhängige CFTC-Analyse verwendet ausschließlich Futures-Positionen. |
| VIX, Laufzeitstruktur und Put/Call | [Cboe](https://www.cboe.com/terms/) erlaubt keine allgemeine öffentliche Weiterverteilung. TradingView-Einbettungen für VIX9D, VIX, VIX3M, VIX6M und Put/Call. Die Volatilitätshorizonte sind keine VIX-Futures-Kurve. Region, Lizenz und Symbol können den Chart einschränken. |
| AAII, CNN, NAAIM | Für die [AAII-Umfrage](https://www.aaii.com/sentimentsurvey) und den [NAAIM Exposure Index](https://www.naaim.org/programs/naaim-exposure-index/) ist keine Freigabe zur öffentlichen automatisierten Weiterveröffentlichung bestätigt. [CNN](https://www.cnn.com/terms) schränkt Weiterverarbeitung und Veröffentlichung ein. Alternative.me bleibt ausschließlich Krypto-Stimmung. |
| HY, IG, CCC minus B, MOVE | [ICE-Hinweis bei FRED](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) verlangt vorherige Freigabe zur Reproduktion. Die Einzelreihen bleiben Anbietercharts. Keine öffentliche Kopie oder Extraktion. |
| HYG/LQD, RSP/SPY, Sektoren | In Rotation sind die prozentualen Kursverläufe der ETF-Paare und elf US-Sektor-ETFs gegen SPY eingebettet. Es handelt sich um Kursvergleiche ohne Ausschüttungen. Der CFTC-Sektorvergleich wird unabhängig davon berechnet. |
| Aktienbreite | S5FI und S5TH als Anbietercharts. Keine verifizierte frei weiterverwendbare Historie der Einzelkurse mit zeitpunktgerechter Indexzugehörigkeit, Advances/Declines und 52-Wochen-Extremen. |
| Spot-Bitcoin-ETF-Flüsse | Der geprüfte [Coin-Metrics-Community-Katalog](https://community-api.coinmetrics.io/v4/catalog-v2/asset-metrics?assets=btc) lieferte keine BTC-ETF-Flussreihe. SEC-Companyfacts war im Test mit HTTP 403 gesperrt. Quartalsmeldungen reichen für Tagesflüsse ohnehin nicht aus. Keine verifizierte freie tägliche Gesamtserie. |

## Eigene CSV-Dateien

Unter Research, Credit, Internals, Rotation und Crypto öffnet „Eigene Marktdaten auswerten“ die eigenständige Seite `local.html`. Sie enthält keine Widgets, lädt keine Kurse und blockiert externe Verbindungen. Nur Daten verwenden, deren lokale Verarbeitung erlaubt ist. Keine Datei gehört ins Repository. Der Dateidialog zeigt Spalten, Einheiten und Format. Keine automatische Speicherung oder Übernahme in den Regime-Score.

- Mehrere Dateien können gemeinsam gewählt werden. Jede Daten-Spalte und jedes Datum innerhalb einer Datei dürfen nur einmal vorkommen. Datum im ISO-Format, Dezimalpunkt, Komma als Trennzeichen. Nur numerische Werte. Keine zukünftigen Datumsangaben.
- Vergleiche verwenden nur gemeinsame Tage. Für VIX3M minus VIX werden Indexpunkte, für AAII Bull minus Bear Prozentpunkte und für CCC & Lower minus Single-B Basispunkte ausgegeben. OAS-Eingaben entsprechen der FRED-Prozentskala. Put/Call erfordert positive Call-Umsätze. HYG/LQD und RSP/SPY benötigen vergleichbare Kurse.
- ADV und DEC sind Anzahlen desselben Universums. Die A/D-Linie beginnt vor dem ersten Datenpunkt bei null. HIGHS minus LOWS verwendet Anzahlen neuer 52-Wochen-Hochs und -Tiefs. S5FI und S5TH sind bereits berechnete Prozentanteile.
- BTC_ETF_FLOW ist der tägliche Nettofluss eines konstanten Spot-ETF-Universums in Mio. USD. Kumuliert wird ab dem ersten gelieferten Datum. Bei expliziten Datenlücken wird keine kumulierte Kurve erzeugt. Ganz ausgelassene Handelstage sind ohne externen Kalender nicht zuverlässig erkennbar. Der Import verifiziert weder Anbieter noch Lizenz oder Vollständigkeit.
