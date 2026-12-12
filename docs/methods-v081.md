# Berechnung und Datenwörterbuch · V0.8.1

## Zeit und Abdeckung

Der Rang P(x) beträgt 100 × (Anzahl früherer Werte kleiner als x + 0,5 × Anzahl gleicher Werte) / Anzahl gültiger früherer Werte. Die Transformation ist robust gegen die Größe extremer Werte. Der aktuelle Wert ist ausgeschlossen. Es wird weder interpoliert noch auf einen Tageskalender hochgerechnet. Delta bezeichnet die Differenz zur vorigen Periode. Änderungen von Prozentwerten stehen in Prozentpunkten. Für die Gauge und Beiträge wird auf eine Nachkommastelle gerundet. Ein Rundungsrest geht an den Beitrag mit dem größten passenden Rest. Die Scores verwenden ungerundete Eingaben.

Beide neuen Modelle verlangen zwei gültige Komponenten. Die Zonen beginnen bei 0, 20, 40, 60 und 80 und schließen 100 ein. Der zusätzliche historische Rang des Scores vergleicht maximal fünf Jahre mit mindestens 200 früheren Wochen oder 16 früheren Quartalen. Modellrichtungen, Gleichgewichtung, Zonen und Mindesthistorien sind vorläufige Annahmen ohne Optimierung oder Prognosevalidierung. Extreme sind Zustandsbeschreibungen. Ob auf Extreme Fortsetzung oder Gegenbewegung folgt, bleibt offen.

### Market Fear & Greed

- Je CFTC-Berichtstag ist die Nettoquote N = 100 × (Long − Short) / gesamtes Open Interest desselben Kontrakts. TFF Futures Only, wöchentlich. A bezeichnet N der Asset Manager in 13874A und V die Quote der Leveraged Funds in 1170E1.
- **F = 0,5 × P(A) + 0,5 × (100 − P(V))**. Die beiden Summanden sind die angezeigten Beiträge zwischen 0 und 50. Nur gemeinsame Berichtstage und mindestens 250 gemeinsame frühere Beobachtungen in fünf Kalenderjahren. Kein aktuelles Ergebnis bei auseinanderfallenden letzten Stichtagen oder nach 14 Tagen.
- Hohe Aktienpositionierung und relativ geringe VIX-Netto-Long-Positionierung erhöhen die geschätzte Risikobereitschaft. Beide können aus Hedging oder Arbitrage stammen. Nicht meldepflichtige Teilnehmer sind eine residuale Gruppe desselben Markts und bleiben im separaten Positionsvergleich. Der bestehende Positioning Composite geht nicht in F ein.
- Das Modell ist auf zwei Futures-Märkte begrenzt. Es erfasst weder Optionspreise noch Aktienrenditen oder Umfragen. Aktienmomentum, realisierte Aktienvolatilität, Small/Large-Renditen, Sektoren und Kreditrisikoprämien fehlen als frei verwendbare synchronisierte Historie. Positionierungsdaten werden erst nach dem Stichtag veröffentlicht und können korrigiert werden. Historische Veröffentlichungstage sind nicht rekonstruiert. Für Renditebacktests derzeit ungeeignet.

### Credit Stress Composite

- S ist der Nettoprozentsatz der inländischen Banken mit strengeren Standards für Kredite an große und mittlere Unternehmen (DRTSCILM, SLOOS). D ist die Verzugsquote für Geschäftskredite aller US-Geschäftsbanken (DRBLACBS). Beide Fed-Reihen sind quartalsweise. Verwendet wird der jeweils erste in ALFRED verfügbare Stand mit höchstens 185 Tagen Abstand zum Quartalsbeginn. Der linke Abfragerand 01.01.2006 zählt nicht als Erstveröffentlichung.
- **C = 0,5 × P(S) + 0,5 × P(D)**. Höhere Werte bedeuten mehr Stress. Referenz sind mindestens 32 gemeinsame Vorquartale innerhalb von zehn Jahren. Beide historischen Eingänge müssen vor dem späteren der beiden aktuellen Gültigkeitstage verfügbar gewesen sein. Spätere Änderungen fließen nicht rückwirkend in die Erststände ein. Die Einzelkarten zeigen die jeweils jüngste Fassung und können abweichen.
- Die X-Achse bezeichnet das Beobachtungsquartal. Für eine spätere Ereignisstudie ist ausschließlich der spätere Gültigkeitstag als frühestmöglicher Informationsstand zu verwenden, für Handelssimulationen zusätzlich ein sicherer Veröffentlichungspuffer. Das ist keine intraday Point-in-Time-Garantie. Eine bereits veröffentlichte neue SLOOS-Welle allein bildet kein neues vollständiges Quartal. Nach 190 Tagen, fehlendem Partner zur jüngsten Verzugsquote oder zu alten Eingängen entfällt der aktuelle Score.
- Kreditangebot und bereits beobachteter Verzug bilden zwei Kanäle. Ausfallraten überlappen mit D. Allgemeines Kreditwachstum hängt von Nachfrage und Angebot ab. Insolvenzen besitzen andere Meldezyklen. EBP und NFCI sind gesperrt. Der kurzfristige A2/P2-Abstand wird wegen anderer Laufzeit und Frequenz separat gezeigt. Liquidität, Zinsen und der Stress-Score werden nicht gemischt. Keine Schätzung eines ICE- oder High-Yield-Spreads.

### Earnings Momentum

CP bezeichnet US-Nachsteuergewinne ohne Anpassungen für Vorratsbewertung und Kapitalverzehr. CPATAX enthält beide Anpassungen. Niveaus sind Mrd. USD als saisonbereinigte Jahresrate. Das Wachstum ist 100 × (Wert / Wert im Vorjahresquartal − 1). Für CP wird die amtliche FRED-Transformation `pc1` genutzt, für CPATAX eine eigene Berechnung mit exaktem Vorjahresquartal und positiver Basis. Die Veränderung der Wachstumsrate wird bei ausreichendem Periodenanschluss zum Vorquartal in PP ausgewiesen. Beide Reihen sind revidierbar und wirtschaftlich eng verwandt. Keine Mittelung, keine Index-EPS, keine Erwartungsrevisionen, kein Gewinn-Composite.

### Weitere Formeln und Regime-Modell

- H.15 am selben Tag. Steigung = DGS10 − DGS2 in PP. Breakeven 5 und 10 Jahre = DGS5 − DFII5 bzw. DGS10 − DFII10 in Prozent. Ein Renditeabstand enthält Risiko- und Liquiditätsprämien. CP-Risiko in BP = 100 × (RIFSPPNA2P2D30NB − DCPN30). Zinsvolatilität = Stichprobenstandardabweichung über 20 Tagesänderungen in BP × √252, nach einer Lücke von mehr als fünf Tagen neu beginnen. Korb = Mittel der vier auf gemeinsame Tage ausgerichteten Laufzeiten 2, 5, 10 und 30 Jahre.
- EFFR = `percentRate` der offiziellen Tagesbeobachtungen ohne Wochenendauffüllung. ON RRP = akzeptierte US-Dollar der festen Overnight-Reverse-Repo-Operation / 10⁹. Tage mit mehreren passenden Operationen entfallen. Liquidität in Bio. USD = WALCL / 10⁶ − (WTREGEN / 10³ + ON RRP in Mrd.) / 10³. Schnittmenge der Stichtage. WALCL ist der Mittwochstand, WTREGEN ein Wochendurchschnitt. Das Ergebnis ist deskriptiv, ohne historische Veröffentlichungssynchronisierung.
- Gewichte bleiben Kredit 25, Liquidität 20, Gewinne 20, Geldpolitik 15, Marktbreite 10, Sentiment 10. Berücksichtigt werden P der absoluten 91-Tage-Änderung der Liquidität (vorheriger Stichtag höchstens zehn Tage vor Ziel) und 100 − P(DFII10), je mindestens 30 frühere Werte in fünf Jahren. Maximal **35 %**. Teilscore = Summe abgedeckter Werte × jeweiliges Gewicht, geteilt durch abgedecktes Gesamtgewicht. Bei null Abdeckung leer. Neue Modelle und Arbeitshypothesen erhalten kein Gewicht.
- [Positioning, CFTC-Proxy und Sektorveränderungen](indicators-v07.md) bleiben separat. Für Bitcoin zählen abgeschlossene UTC-Tage. Drawdown = 100 × (Kurs / bisheriges Hoch − 1), 200-Wochen-Linie = Mittel von 200 durchgängigen Sonntagen. Realized Price ≈ Kurs / MVRV. MVRV-Z ≈ (Marktkapitalisierung − Marktkapitalisierung / MVRV) / expandierende Populationsstreuung der Marktkapitalisierung ab 365 Werten. Änderungen der Community-Definitionen sind möglich.
- Als isolierte, nur im Test aufgerufene Hilfsfunktion existiert die Einzelfondsformel (Anteile heute − Anteile vorher × Splitfaktor) × heutiger NAV je Anteil bei gemeinsamem Fonds, Währung, gültigem Vortag und Stichtag. Kein produktiver ETF-Flow. Erstauflegung, Schließung, fehlende oder asynchrone Eingänge verhindern die Berechnung.

## Datenwörterbuch und V0.9

| Feld im Snapshot oder Prüfbericht | Inhalt |
| --- | --- |
| `updated`, `release` | Build-Zeit UTC, Workflow-ID und Versuch. Keine Gleichsetzung mit Deployment oder Veröffentlichung einer Statistik |
| `sources`, `ids`, `definitions` | Rechte, Quellengruppen je ID, FRED-ID, Originaleinheit, Frequenz und Faktor |
| `series[id][]` | Beobachtungsdatum `date`, Zahlenwert `value`. Monats- und Quartalsdatum bezeichnen Periodenanfänge |
| `editions[id][]` | ALFRED-Daten mit `validFrom` und `validTo`. Abfrageende begrenzt das sichtbare Gültigkeitsintervall |
| `parts`, `ranks`, `readings`, `available` | Beiträge, gerichtete Ränge, Ursprungswerte und ggf. ALFRED-Gültigkeitstage für beide neuen Scores |
| `attempts`, `errors` | Auftrag mit IDs, tatsächlichem Versuch, Erfolg, Cache-Kennzeichen und Fehlerklasse. Ohne bekannte Historie kein erfundener letzter Erfolg |
| `version`, `models` | Berechnungsstand, Universum, Gewichte, Fenster und Horizont. Keine aktiven Prognosen |
| `audit.json` | Auf main zusätzlich zur Datendatei als Laufartefakt. Einheit, Takt, Status, Anzahl, Lücken, Backtesting-Einstufung und Modellabdeckung. Rein lokale Browserdienste sind ausgeschlossen |

Die Statusprüfung verwendet 7/14/75/190 Tage für Tages-, Wochen-, Monats- und Quartalsdaten ab Beobachtung. H.10 erscheint gebündelt und kann deshalb vorsorglich veraltet wirken. Ein veralteter Wert bleibt als datierter historischer Wert sichtbar. Unbekannte Veröffentlichungstage, Feiertagskalender und unbekannte Fehlstellen stehen als Strich. Es werden nur Lücken innerhalb der belegten Zeitspanne gezählt. Wochenlücken sind aus dem Abstand der Randdaten geschätzt. Abgeleitete Werte übernehmen die Abrufinformationen der Inputs. Reine Darstellungen erhöhen nicht die Zahl der erfolgreichen Anbindungen.

Jeder main-Build erzeugt ein eigenes unveränderliches Artefakt für 30 Tage. Der Abrufcache ist kein Archiv. Die neuen Stände ergeben eine begrenzte Vorwärtshistorie, keine dauerhafte Datenbank. Bei Revisionen bleiben frühere Laufartefakte bis zum Ablauf getrennt. Für längere Backtests muss eine zulässige Aufbewahrung vor Ablauf gesondert sichergestellt werden.

**Grenzen.** Look-ahead entsteht durch revidierte Daten, unbekannte Freigabezeiten oder Nutzung des Quartalsbeginns als Handelsdatum. Survivorship und Selection Bias entstehen durch heutige Indexmitglieder, verfügbare Kontrakte und lizenzbedingte Auswahl. Historische Änderungen der Indexzusammensetzung sind hier nicht rekonstruiert. Die Modelle teilen teils Eingänge mit anderen Darstellungen. Die lineare Korrelation der gerichteten Rangpaare wird zur Diagnose im Build protokolliert. Das ersetzt keine Stabilitätsprüfung. Keine Optimierung gegen historische Renditen, kein Data Snooping über gewichtete Varianten. Vor V0.9 sind echte Verfügbarkeitszeitpunkte, historische Universen, robuste Vergleichsperioden und getrennte Validierungsdaten erforderlich.

## Stichprobe des Echtdatenlaufs

[GitHub Actions · 12. Dezember 2026](https://github.com/gitterhub0954/market-terminal/actions/runs/49007643416). Stichtage der Beobachtungen. Die Verfügbarkeit kann später liegen. Es gibt keine Garantie für Vollständigkeit zwischen den Randdaten.

| ID | Werte | Beginn | Letzter Stichtag |
| --- | ---: | --- | --- |
| adjusted | 83 | 2006-01-01 | 2026-07-01 |
| adjustedGrowth | 79 | 2007-01-01 | 2026-07-01 |
| be10 | 1505 | 2020-12-03 | 2026-12-10 |
| be5 | 1505 | 2020-12-03 | 2026-12-10 |
| btc | 5991 | 2010-07-18 | 2026-12-11 |
| btcManagers | 453 | 2018-04-10 | 2026-12-08 |
| claims | 314 | 2020-12-05 | 2026-12-05 |
| cotGap | 350 | 2020-03-31 | 2026-12-08 |
| cotManagers | 600 | 2015-06-16 | 2026-12-08 |
| cotSmall | 600 | 2015-06-16 | 2026-12-08 |
| cpRisk | 1214 | 2020-12-03 | 2026-12-08 |
| cpa2 | 1498 | 2020-12-03 | 2026-12-10 |
| cpaa | 1216 | 2020-12-03 | 2026-12-08 |
| creditStress | 31 | 2019-01-01 | 2026-07-01 |
| curve | 1505 | 2020-12-03 | 2026-12-10 |
| drawdown | 5991 | 2010-07-18 | 2026-12-11 |
| energy | 396 | 2018-02-27 | 2026-12-08 |
| eurusd | 1500 | 2020-12-03 | 2026-12-04 |
| fear | 350 | 2020-03-31 | 2026-12-08 |
| fed | 1503 | 2020-12-14 | 2026-12-10 |
| fedassets | 314 | 2020-12-09 | 2026-12-09 |
| financials | 399 | 2017-08-08 | 2026-12-08 |
| health | 144 | 2017-07-25 | 2026-12-08 |
| industry | 102 | 2019-03-12 | 2026-12-08 |
| late | 83 | 2006-01-01 | 2026-07-01 |
| liq | 304 | 2020-12-16 | 2026-12-09 |
| ma200 | 657 | 2014-05-11 | 2026-12-06 |
| mvrv | 5627 | 2011-07-17 | 2026-12-11 |
| pce | 71 | 2020-12-01 | 2026-10-01 |
| posAbove10 | 591 | 2015-08-18 | 2026-12-08 |
| posAbove40 | 561 | 2016-03-15 | 2026-12-08 |
| posExtremes | 548 | 2016-06-14 | 2026-12-08 |
| posNet | 596 | 2015-07-14 | 2026-12-08 |
| positioning | 350 | 2020-03-31 | 2026-12-08 |
| profits | 40 | 2016-10-01 | 2026-07-01 |
| rateBasket | 1485 | 2021-01-04 | 2026-12-10 |
| ratevol | 1485 | 2021-01-04 | 2026-12-10 |
| ratio | 5991 | 2010-07-18 | 2026-12-11 |
| real | 1505 | 2020-12-03 | 2026-12-10 |
| real5 | 1505 | 2020-12-03 | 2026-12-10 |
| realized | 5991 | 2010-07-18 | 2026-12-11 |
| rrp | 1487 | 2020-12-14 | 2026-12-11 |
| spFunds | 600 | 2015-06-16 | 2026-12-08 |
| staples | 212 | 2017-12-12 | 2026-12-08 |
| tech | 132 | 2018-03-20 | 2026-12-08 |
| tga | 314 | 2020-12-09 | 2026-12-09 |
| tight | 84 | 2006-01-01 | 2026-10-01 |
| unemp | 71 | 2020-12-01 | 2026-11-01 |
| us10 | 1505 | 2020-12-03 | 2026-12-10 |
| us2 | 1505 | 2020-12-03 | 2026-12-10 |
| us30 | 1505 | 2020-12-03 | 2026-12-10 |
| us5 | 1505 | 2020-12-03 | 2026-12-10 |
| usd | 1500 | 2020-12-03 | 2026-12-04 |
| utilities | 375 | 2017-08-29 | 2026-12-08 |
| vixFunds | 600 | 2015-06-16 | 2026-12-08 |
