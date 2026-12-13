# Berechnung und Datenwörterbuch · V0.8.1

## Zeit und Abdeckung

Der Rang P(x) beträgt 100 × (Anzahl früherer Werte kleiner als x + 0,5 × Anzahl gleicher Werte) / Anzahl gültiger früherer Werte. Die Transformation ist robust gegen die Größe extremer Werte. Der aktuelle Wert ist ausgeschlossen. Es wird weder interpoliert noch auf einen Tageskalender hochgerechnet. Delta bezeichnet die Differenz zur vorigen Periode. Änderungen von Prozentwerten stehen in Prozentpunkten. Für die Gauge und Beiträge wird auf eine Nachkommastelle gerundet. Ein Rundungsrest geht an den Beitrag mit dem größten passenden Rest. Die Scores verwenden ungerundete Eingaben.

Beide neuen Modelle verlangen zwei gültige Komponenten. Die Zonen beginnen bei 0, 20, 40, 60 und 80 und schließen 100 ein. Der zusätzliche historische Rang des Scores vergleicht maximal fünf Jahre mit mindestens 200 früheren Wochen oder 16 früheren Quartalen. Modellrichtungen, Gleichgewichtung, Zonen und Mindesthistorien sind vorläufige Annahmen ohne Optimierung oder Prognosevalidierung. Extreme sind Zustandsbeschreibungen. Ob auf Extreme Fortsetzung oder Gegenbewegung folgt, bleibt offen.

### Risk Appetite – Futures Positioning

Beide Komponenten werden auch im Positioning Composite verwendet. Die Kennzahl beschreibt ausschließlich die relative Futures-Positionierung. Sie liefert keine unabhängige Bestätigung und kein umfassendes Stimmungsbild. Die interne Kennung `fear` bleibt zum Vergleich der Teststände erhalten.

- Je CFTC-Berichtstag ist die Nettoquote N = 100 × (Long − Short) / gesamtes Open Interest desselben Kontrakts. TFF Futures Only, wöchentlich. A bezeichnet N der Asset Manager in 13874A und V die Quote der Leveraged Funds in 1170E1.
- **F = 0,5 × P(A) + 0,5 × (100 − P(V))**. Die beiden Summanden sind die angezeigten Beiträge zwischen 0 und 50. Nur gemeinsame Berichtstage und mindestens 250 gemeinsame frühere Beobachtungen in fünf Kalenderjahren. Kein aktuelles Ergebnis bei auseinanderfallenden letzten Stichtagen oder nach 14 Tagen.
- Hohe Aktienpositionierung und relativ geringe VIX-Netto-Long-Positionierung erhöhen die geschätzte Risikobereitschaft. Beide können aus Hedging oder Arbitrage stammen. Nicht meldepflichtige Teilnehmer sind eine residuale Gruppe desselben Markts und bleiben im separaten Positionsvergleich. Der bestehende Positioning Composite geht nicht in F ein.
- Das Modell ist auf zwei Futures-Märkte begrenzt. Es erfasst weder Optionspreise noch Aktienrenditen oder Umfragen. Aktienmomentum, realisierte Aktienvolatilität, Small/Large-Renditen, Sektoren und Kreditrisikoprämien fehlen als frei verwendbare synchronisierte Historie. Positionierungsdaten werden erst nach dem Stichtag veröffentlicht und können korrigiert werden. Historische Veröffentlichungstage sind nicht rekonstruiert. Für Renditebacktests derzeit ungeeignet.

### Credit Stress Composite · deaktiviertes Quartalsmodell

Struktureller Kreditstress im Bankensystem, keine kurzfristige Messung von Marktstress oder High-Yield-Spreads. Der Entwurf verwendet den Nettoprozentsatz der Banken mit strengeren Standards für mittlere und große Firmen S und die Verzugsquote für Geschäftskredite D. C = 0,5 × P(S) + 0,5 × P(D). Höhere Werte bedeuten mehr Stress. Referenz wären mindestens 32 gemeinsame frühere Quartale in zehn Jahren, jeweils nur mit belegten Erstveröffentlichungen, die bereits bekannt waren.

Der bisherige Weg über ALFRED ist gesperrt. Es gibt keine zugelassenen historischen Erststände für beide Komponenten. Deshalb bleiben Berechnung, Historie und aktueller Score im produktiven Build aus. Nur isolierte Rechentests mit synthetischen Eingängen bleiben erhalten. Eine neue SLOOS-Welle allein schließt kein Quartal ab.

### Earnings Momentum und Core PCE

Die NIPA-Textdateien des BEA enthalten revidierbare Periodenwerte. A055RC bezeichnet US-Nachsteuergewinne ohne Vorratsbewertungs- und Kapitalverzehranpassungen. A551RC enthält beide Anpassungen. Die Bilanzidentitäten wurden für 2025 Q1 direkt geprüft. Mit Steuern A054RC ergeben sich A053RC beziehungsweise A051RC (Rundung auf Mio. USD). Die saisonbereinigten Jahresraten werden von Millionen in Milliarden USD umgerechnet (× 0,001). Quartalswachstum gegenüber Vorjahr = 100 × (Niveau / Niveau im selben Vorjahresquartal − 1). Änderung der Wachstumsrate gegenüber Vorquartal in Prozentpunkten. Keine Index-EPS, Prognoserevisionen oder Mittelung beider Varianten.

Core PCE nutzt den monatlichen Preisindex ohne Nahrungsmittel und Energie DPCCRG. Gleiche Formel mit exaktem Vorjahresmonat. Nur bei positiver Vergleichsbasis, ohne Auffüllung fehlender Perioden. Der Build liest ab dem zwölften Kalenderjahr vor dem laufenden Jahr. Monats- und Quartalsbeginn sind Periodenmarken, keine Veröffentlichungstermine.

### Weitere Formeln und Regime-Modell

- Tageswerte aus den Treasury-XML-Feeds für die letzten sechs abgeschlossenen Kalenderjahre und das laufende Jahr. Steigung = BC_10YEAR − BC_2YEAR in PP. Breakeven 5 und 10 Jahre = nominale BC- minus reale TC-Par-Rendite desselben Tages und derselben Laufzeit. Als implizite Jahresrate in Prozent dargestellt, einschließlich Risiko- und Liquiditätsprämien. Zinsvolatilität = Stichprobenstandardabweichung der letzten 20 täglichen Renditeänderungen in Basispunkten × √252. Für den Korb arithmetisches Mittel der vier Einzelvolatilitäten für 2, 5, 10 und 30 Jahre auf gemeinsamen Tagen. Bei über fünf Kalendertagen Abstand beginnt das Fenster neu. Keine implizite Optionsvolatilität.
- EFFR = `percentRate` der offiziellen Tagesbeobachtungen ohne Wochenendauffüllung. ON RRP = akzeptierte US-Dollar der festen Overnight-Reverse-Repo-Operation / 10⁹. Tage mit mehreren passenden Operationen entfallen. Kein Liquiditätsproxy allein aus ON RRP.
- Gewichte unverändert in Prozent für Kredit 25, Liquidität 20, Gewinne 20, Geldpolitik 15, Marktbreite 10, Sentiment 10. Derzeit ist nur 100 − P(TC_10YEAR) als Geldpolitik-Teilscore zugelassen. Mindestens 30 frühere Werte in fünf Jahren und Beobachtung höchstens sieben Tage alt. **15 % Abdeckung**, sonst 0 % und kein Wert. Kein Gesamtscore. Weder die beiden Modelle noch Arbeitshypothesen fließen ein.
- Gegenüber dem ersten PR-Entwurf entfallen EUR/USD, breiter USD-Index, Fed-Bilanz, Treasury-Konto, 30-Tage-Commercial-Paper AA und A2/P2, Erstanträge, Arbeitslosenquote, Kreditstandards und Zahlungsverzug. Aus diesen zehn Eingängen folgen drei weitere Ausfälle bei Liquiditätsproxy, Commercial-Paper-Spread und Credit Stress Composite.
- [Positioning, CFTC-Proxy und Sektorveränderungen](indicators-v07.md) bleiben separat. Für Bitcoin zählen abgeschlossene UTC-Tage. Drawdown = 100 × (Kurs / bisheriges Hoch − 1), 200-Wochen-Linie = Mittel von 200 durchgängigen Sonntagen. Realized Price ≈ Kurs / MVRV. MVRV-Z ≈ (Marktkapitalisierung − Marktkapitalisierung / MVRV) / expandierende Populationsstreuung der Marktkapitalisierung ab 365 Werten. Änderungen der Community-Definitionen sind möglich.
- Als isolierte, nur im Test aufgerufene Hilfsfunktion existiert die Einzelfondsformel (Anteile heute − Anteile vorher × Splitfaktor) × heutiger NAV je Anteil bei gemeinsamem Fonds, Währung, gültigem Vortag und Stichtag. Kein produktiver ETF-Flow. Erstauflegung, Schließung, fehlende oder asynchrone Eingänge verhindern die Berechnung.

## Datenwörterbuch und V0.9

| Feld im Snapshot oder Prüfbericht | Inhalt |
| --- | --- |
| `updated`, `release` | Build-Zeit UTC, Workflow-ID und Versuch. Keine Gleichsetzung mit Deployment oder Veröffentlichung einer Statistik |
| `sources`, `ids`, `definitions` | Rechte, Quellengruppen je ID, Produzentencode aktiver Reihen bzw. Referenzkennung gesperrter Reihen, Originaleinheit, Frequenz und Faktor |
| `series[id][]` | Beobachtungsdatum `date`, Zahlenwert `value`. Monats- und Quartalsdatum bezeichnen Periodenanfänge |
| `schema`, `origins` | `direct-v1` und Quelle des Abrufs je Reihe, `derived` bei im zweiten Schritt berechneten Reihen. Abhängigkeiten siehe `sources.DERIVED` |
| `parts`, `ranks`, `readings`, `available` | Beiträge, gerichtete Ränge, Ursprungswerte. `available` bleibt bei unbekannter Veröffentlichung leer |
| `attempts`, `errors` | Auftrag mit IDs, tatsächlichem Versuch, Erfolg und Fehlerklasse. Ohne bekannte Historie kein erfundener letzter Erfolg |
| `version`, `models` | Berechnungsstand, Universum, Gewichte, Fenster und Horizont. Keine aktiven Prognosen |

Die Statusprüfung verwendet 7/14/75/190 Tage für Tages-, Wochen-, Monats- und Quartalsdaten ab Beobachtung. Ein veralteter Wert bleibt als datierter historischer Wert sichtbar. Unbekannte Veröffentlichungstage, Feiertagskalender und unbekannte Fehlstellen stehen als Strich. Es werden nur Lücken innerhalb der belegten Zeitspanne gezählt. Wochenlücken sind aus dem Abstand der Randdaten geschätzt. Abgeleitete Werte übernehmen die Abrufinformationen der Inputs. Reine Darstellungen erhöhen nicht die Zahl der erfolgreichen Anbindungen.

Keine Übernahme früherer Caches, separaten Archivartefakte oder Vintages. Kein rückwirkender Point-in-Time-Bestand. Ein künftig zulässiges Archiv benötigt eine getrennte Freigabe und Quellenkennzeichnung.

**Grenzen.** Look-ahead entsteht durch revidierte Daten, unbekannte Freigabezeiten oder Nutzung des Quartalsbeginns als Handelsdatum. Survivorship und Selection Bias entstehen durch heutige Indexmitglieder, verfügbare Kontrakte und lizenzbedingte Auswahl. Historische Änderungen der Indexzusammensetzung sind hier nicht rekonstruiert. Die Modelle teilen teils Eingänge mit anderen Darstellungen. Die Korrelation und Stabilität der Komponenten bleiben zu prüfen. Keine Optimierung gegen historische Renditen, kein Data Snooping über gewichtete Varianten. Vor V0.9 sind echte Verfügbarkeitszeitpunkte, historische Universen, robuste Vergleichsperioden und getrennte Validierungsdaten erforderlich.

## Stichprobe des Echtdatenlaufs

[Direktabruf am 12. Dezember 2026](https://github.com/gitterhub0954/market-terminal/actions/runs/49012975506). Anzahl und Randdaten der 42 Reihen. Zeitverzögerungen und Lücken können auftreten.

| Reihe | n | Von | Bis |
| --- | ---: | --- | --- |
| adjusted | 51 | 2014-01-01 | 2026-07-01 |
| adjustedGrowth | 47 | 2015-01-01 | 2026-07-01 |
| be10 | 1737 | 2020-01-02 | 2026-12-11 |
| be5 | 1737 | 2020-01-02 | 2026-12-11 |
| btc | 5991 | 2010-07-18 | 2026-12-11 |
| btcManagers | 453 | 2018-04-10 | 2026-12-08 |
| cotGap | 350 | 2020-03-31 | 2026-12-08 |
| cotManagers | 600 | 2015-06-16 | 2026-12-08 |
| cotSmall | 600 | 2015-06-16 | 2026-12-08 |
| curve | 1737 | 2020-01-02 | 2026-12-11 |
| drawdown | 5991 | 2010-07-18 | 2026-12-11 |
| energy | 396 | 2018-02-27 | 2026-12-08 |
| fear | 350 | 2020-03-31 | 2026-12-08 |
| fed | 1503 | 2020-12-14 | 2026-12-10 |
| financials | 399 | 2017-08-08 | 2026-12-08 |
| health | 144 | 2017-07-25 | 2026-12-08 |
| industry | 102 | 2019-03-12 | 2026-12-08 |
| ma200 | 657 | 2014-05-11 | 2026-12-06 |
| mvrv | 5627 | 2011-07-17 | 2026-12-11 |
| pce | 142 | 2015-01-01 | 2026-10-01 |
| posAbove10 | 591 | 2015-08-18 | 2026-12-08 |
| posAbove40 | 561 | 2016-03-15 | 2026-12-08 |
| posExtremes | 548 | 2016-06-14 | 2026-12-08 |
| posNet | 596 | 2015-07-14 | 2026-12-08 |
| positioning | 350 | 2020-03-31 | 2026-12-08 |
| profits | 47 | 2015-01-01 | 2026-07-01 |
| rateBasket | 1717 | 2020-01-31 | 2026-12-11 |
| ratevol | 1717 | 2020-01-31 | 2026-12-11 |
| ratio | 5991 | 2010-07-18 | 2026-12-11 |
| real | 1737 | 2020-01-02 | 2026-12-11 |
| real5 | 1737 | 2020-01-02 | 2026-12-11 |
| realized | 5991 | 2010-07-18 | 2026-12-11 |
| rrp | 1487 | 2020-12-14 | 2026-12-11 |
| spFunds | 600 | 2015-06-16 | 2026-12-08 |
| staples | 212 | 2017-12-12 | 2026-12-08 |
| tech | 132 | 2018-03-20 | 2026-12-08 |
| us10 | 1737 | 2020-01-02 | 2026-12-11 |
| us2 | 1737 | 2020-01-02 | 2026-12-11 |
| us30 | 1737 | 2020-01-02 | 2026-12-11 |
| us5 | 1737 | 2020-01-02 | 2026-12-11 |
| utilities | 375 | 2017-08-29 | 2026-12-08 |
| vixFunds | 600 | 2015-06-16 | 2026-12-08 |
