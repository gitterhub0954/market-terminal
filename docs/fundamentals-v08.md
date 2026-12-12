# Fundamentals · V0.8

> Historischer Entwicklungsstand. Für V0.8.1 gelten die [aktuelle Quellenprüfung](compliance-v081.md) und die [aktuelle Methodik](methods-v081.md).

Die Übersichtszeile trennt historische Bewertung, Gewinnentwicklung und den Vergleich zu zehnjährigen US-Anleihen. Die Datenstände können voneinander abweichen. Die Auswahl im jeweiligen Monitor wechselt zwischen Index, breitem US-Aktienmarkt und Gesamtwirtschaft. Es gibt keinen Gesamtpunktwert und keine kurzfristigen Handelssignale.

## Quellen, Nutzungsrahmen und Übertragung

| Quelle | Frequenz und Verwendung | Rechte und Grenzen |
| --- | --- | --- |
| [Robert Shiller](https://www.econ.yale.edu/~shiller/data.htm) · [Datenpaket und Quellenbeschreibung](https://github.com/datasets/s-and-p-500#license) | Monatlich. Der Browser ruft beim Öffnen die CSV von datasets/DataHub ab und berechnet die Kennzahlen vor Ort. Verwendet werden abgeschlossene Monate ab April 1957. | Der Paketbetreuer erklärt ODC-PDDL 1.0 für die Zusammenstellung und weist auf die fehlende explizite Originallizenz hin. Das Repository und der veröffentlichte Build enthalten weder Tabelle noch Kopie des Indexverlaufs. Die Kennzahlen dienen der persönlichen Recherche. Bei Ausfall ist ein erneuter Abruf möglich. |
| [Aswath Damodaran, NYU Stern](https://pages.stern.nyu.edu/adamodar/New_Home_Page/datahistory.html#rules) · [aktuell](https://pages.stern.nyu.edu/adamodar/New_Home_Page/datacurrent.html) und [Archiv](https://pages.stern.nyu.edu/adamodar/New_Home_Page/dataarchived.html) | Monatliche [implizite Risikoprämie](https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPbymonth.xlsx), jährliche [KGVs](https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/pedata.html), [Margen](https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/margin.html) und [Wachstum](https://pages.stern.nyu.edu/adamodar/New_Home_Page/datafile/histgr.html). | Damodaran erlaubt in seinen Usage Rules die Nutzung für Analyse und Bewertung. Angezeigt werden ausgewählte aggregierte Kennzahlen und eigene Ableitungen mit Quellenangabe. Keine vollständigen Dateien, Einzelwerte aus kommerziellen Firmenfeeds oder pauschale Lizenz für deren Weitervertrieb. Methodische Änderungen historischer Dateien sind möglich. |
| [Philadelphia Fed · SPF](https://www.philadelphiafed.org/surveys-and-data/cprof) · [Dokumentation](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/survey-of-professional-forecasters) | Quartalsweise eigene Mediane und Änderungen aus Individual CPROF. Der offizielle Kalender liefert die tatsächlichen Veröffentlichungstage. | [Appropriate Use](https://www.philadelphiafed.org/about-us/privacy-notice) umfasst Information, Bildung und Forschung. Nur eigene Auswertungen, keine Einzelantworten, IDs, Dokumente, Logos oder kommerzielle Nutzung. |
| [BEA · CPATAX via FRED](https://fred.stlouisfed.org/series/CPATAX) · [ALFRED](https://alfred.stlouisfed.org/series?seid=CPATAX) | Quartalswerte, Mrd. USD als saisonbereinigte Jahresrate, ab 2006. Historische Gültigkeitsintervalle nach [FRED-API](https://fred.stlouisfed.org/docs/api/fred/series_observations.html). | Statistische Fakten der US-Bundesbehörde mit Quellenangabe. [FRED-Nutzungsbedingungen](https://fred.stlouisfed.org/legal/) und Rechte der jeweiligen Urheber gelten weiterhin. Das vorhandene Secret bleibt im Build. |

## Methodik

### Bewertung

- **TTM-KGV** ist das Monatsmittel des S&P 500 geteilt durch die nominalen Gewinne je Indexeinheit desselben Monats. Shillers Quartalssummen über vier Quartale werden zwischen den Quartalen linear interpoliert. Die letzten Monate können fehlen. Der Chart endet beim letzten berechenbaren Monat. Weder Gewinn noch Kurs werden fortgeschrieben. Ein Datum am Monatsersten kennzeichnet den Beobachtungsmonat.
- Nicht positive Gewinne liefern kein KGV und keine daraus abgeleitete Gewinnrendite. EPS-Wachstum vergleicht den gleichen Monat des Vorjahrs und erfordert eine positive Basis. **CAPE** ist die PE10-Spalte des Pakets mit realen, über zehn Jahre geglätteten Gewinnen.
- Rang = 100 × (Anzahl niedrigerer Werte + halbe Anzahl gleicher Werte) / Anzahl gültiger früherer Werte. Monatsreihen verwenden 20 Jahre mit mindestens 120 früheren Beobachtungen. Median, P20 und P80 sind linear interpolierte Quantile. Medianabweichung = 100 × (Wert / Median − 1). Die Zusammenfassung nennt ab P80 historisch teuer und bis P20 historisch günstig. Die Grenzen sind rein beschreibend.
- **Forward und Trailing gemeinsam** verwenden Damodarans US-Gesamtmarkt. Er mittelt Firmen-KGVs auf Grundlage der nächsten bzw. vorigen vier Quartale mit positiven Gewinnen. Verlustfirmen fallen heraus, Ausreißer haben großen Einfluss. Zehn Vorjahresdateien werden am tatsächlichen Tabellenstichtag geordnet. Das historische TTM-Band beginnt bei fünf früheren Jahreswerten. Diese Reihe hat weder die Zusammensetzung noch die Gewichtung von S&P 500 oder Nasdaq 100.

### Gewinne und Erwartungen

- Die Nettomarge ist aggregierter Nettogewinn geteilt durch Umsatz. Die Fünfjahresraten für Nettogewinn und Umsatz sind Durchschnitte jährlicher geometrischer Wachstumsraten der von NYU erfassten Unternehmen. Für Gewinne verlangt NYU positive Start- und Endwerte. Die Grundgesamtheiten können daher abweichen. Ihr Abstand wird in Prozentpunkten dargestellt. Das erwartete EPS-Wachstum ist eine durchschnittliche Analystenschätzung pro Jahr für fünf Jahre.
- Die **SPF** beschreibt US-Unternehmensgewinne nach Steuern einschließlich IVA und CCAdj seit 2006. Die bestehende CP-Reihe ohne diese Anpassungen bleibt davon getrennt. Das Jahresniveau entspricht dem Median positiver Schätzungen für das jeweilige Kalenderjahr. Wachstum zum Folgejahr = 100 × (Folgejahr / laufendes Jahr − 1). Das sind keine Unternehmensgeschäftsjahre oder Index-EPS.
- Der Earnings Monitor zeigt im US-Modus die am SPF-Veröffentlichungstag gültige BEA-Fassung und getrennt davon die geschätzten Quartale. Der Zeitstempel bezeichnet den Quartalsbeginn. CPROF1 bis CPROF6 reichen von Q−1 bis Q+4. Bei bereits vorliegendem Istwert wird keine Schätzung darübergelegt.
- Im Revision Monitor vergleichen 3M und 12M die Mediane einer bzw. vier Umfragen zuvor. Das Zieljahr bleibt fix. Im Januar wechselt die vorherige Vergleichsspalte von CPROFA auf CPROFB. Ein Sprung allein durch Weiterrollen wird damit ausgeschlossen. Eine veränderte Panelzusammensetzung kann den Median beeinflussen. Über das Auswahlmenü ist der Pfad für jedes einzelne Zieljahr abrufbar.
- Die Revisionsbreite vergleicht nur IDs mit positiven Antworten in beiden aufeinanderfolgenden Wellen für genau dasselbe Jahr. Breite = 100 × (Anhebungen − Senkungen) / Zahl der Paare einschließlich unveränderter Antworten. Unter fünf Antworten bzw. Paaren bleibt der jeweilige Wert leer. Diese Breite misst Umfrageteilnehmer und keine Zahl revidierter Aktien.

### Relative Bewertung

| Anzeige | Berechnung |
| --- | --- |
| Implied Equity Risk Premium | Implizite US-Prämie aus Damodarans Cashflow-Modell, Blatt Historical ERP, Spalte ERP (T12m). Excel-Bruchzahl × 100, zum Monatsanfang. |
| S&P 500 TTM minus 10Y | 100 / TTM-KGV minus nominaler GS10-Zins des gleichen Monats, in Prozentpunkten. Das Verhältnis teilt die Gewinnrendite durch den positiven GS10-Zins. |
| US-Forward-Abstand | 100 / NYU-Mittel der Forward-KGVs minus GS10 des letzten abgeschlossenen Monats vor dem Jahresstichtag. Näherung für den Gesamtmarkt. Der Kehrwert des Mittels ist keine aggregierte Indexgewinnrendite. |
| Excess CAPE Yield | 100 / CAPE minus angenäherter Realzins. Realzins = GS10 minus geometrisch annualisierte CPI-Inflation der letzten 120 Monate. Keine inflationsindexierte Anleiherendite. |

Nur die erste Zeile beruht auf einer modellbasierten Risikoprämie. Für die monatlichen Vergleiche wird die Zinsreihe im Shiller-Paket genutzt. Die übrigen Terminal-Ansichten verwenden weiterhin DGS10 auf Tagesbasis.

### Sektoren

Elf selbst definierte Branchengruppen werden als Proxy ausgewiesen. Die Zuordnung steht in `fundamentals.py` und unter der Tabelle. Für jede Spalte wird der ungewichtete Median der Branchen mit gültigen Daten berechnet, wenn mehr als die Hälfte vorliegt. Das Universum kann sich durch Datenlücken und Änderungen der Branchenklassifikation verändern. Der Rang bezieht sich nur auf das eigene TTM-KGV der Gruppe mit mindestens sechs früheren Jahreswerten. Die Farbsättigung steigt mit dem Rang. Alle übrigen Spalten bleiben farblich neutral.

PEG = TTM-KGV / erwartete jährliche EPS-Wachstumsrate in Prozent für fünf Jahre. Als transparente Plausibilitätsgrenze sind 1 bis 100 Prozent p. a. zugelassen. Bei fehlendem oder nicht positivem KGV sowie nicht belastbarem Wachstum bleibt die Zelle leer. Die Kennzahl ist bei Immobilien und stark zyklischen Branchen eingeschränkt interpretierbar.

## Verfügbarkeit und Backtesting

`data.json → fundamentals` enthält den Abrufzeitpunkt in UTC, Quellen, Frequenzen, Einheiten, Horizonte, Beobachtungen und Abruffehler. Die SPF-Veröffentlichungstage kommen aus dem Feld News Release Date. ALFRED speichert `validFrom` und `validTo` je CPATAX-Beobachtung. Dies sind Gültigkeitstage der Datenbank, keine präzisen Uhrzeiten einer Veröffentlichung. Unbekannte Veröffentlichungstage bleiben leer. Für Shiller werden bei verfügbarer lokaler Speicherung nur Metadaten des letzten Abrufs im Browser gespeichert.

Als veraltet markiert werden CAPE und ECY nach 90 Tagen, EPS-basierte Werte und SPF nach 150, ERP nach 75 und Jahresdaten nach 400 Tagen. Die Übersicht unterdrückt aktuelle Aussagen bei veralteter Basis. Fehlerhafte Quellen erhalten keine synthetischen Ersatzdaten. Monats- und Quartalswerte sind zeitverzögert. Die Rechenfenster schließen den aktuellen Wert aus, trotzdem können Interpolation und nachträglich revidierte Quelldaten spätere Informationen enthalten. Der Datenbestand ist insgesamt nicht Point-in-Time.

Für die Gewinnkomponente des Market Regime Score fehlen insbesondere zeitlich verlässliche Analystenrevisionen für ein konsistentes Aktienuniversum. Die 20 % bleiben offen. NFCI Credit, 91-Tage-Liquidität und Realzins decken weiterhin höchstens 60 % ab.

## Weiterhin offen

- [FactSet Earnings Insight](https://insight.factset.com/), [S&P Global](https://www.spglobal.com/spdji/en/indices/equity/sp-500/) und [Yardeni](https://yardeni.com/copyright) bieten keine hier bestätigte freie Weiterveröffentlichung konsistenter Analystenhistorien. Die öffentlich sichtbaren Berichte werden nicht extrahiert.
- [State Street SPY](https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-500-etf-trust-spy) und [Invesco QQQ](https://www.invesco.com/qqq-etf/en/home.html) veröffentlichen Fondsmerkmale. Weder eine freigegebene Zeitreihe beider Index-KGVs noch durchgängig identische Perioden und Aggregationen sind belegt.
- [SEC EDGAR](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) und [Financial Statement Data Sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets) enthalten Rechnungslegung einzelner Emittenten. Der geprüfte Zugriff war blockiert. Historische Indexmitglieder, Divisoren und zeitgestempelte Erwartungen vor Ergebnisveröffentlichung fehlen dort als vollständiges Paket.
- [Financial Accounts der Fed](https://www.federalreserve.gov/releases/z1/) und BEA erfassen volkswirtschaftliche Größen. Sie liefern keine Index-EPS oder Überraschungsquoten. Die [Nutzungsregeln der Fed](https://www.federalreserve.gov/disclaimer.htm) nehmen Inhalte Dritter aus.
- Offen bleiben S&P-500-NTM-KGV und Forward-EPS, Nasdaq-100-KGVs, der exakte Index-Forward-Spread, fixe EPS-Schätzungsänderungen über 1/3/12 Monate, Analystenbreite, positive Gewinnüberraschungen und offizielle Sektor-EPS bzw. GICS-Indexbewertungen.
