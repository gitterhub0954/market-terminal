# V0.8.2 · Monetary Liquidity, Labour Market & Credit Stress

**Entwicklungsstand vom 12. Dezember 2026 UTC.** [PR #6](https://github.com/gitterhub0954/market-terminal/pull/6) war noch offen. [PR #7](https://github.com/gitterhub0954/market-terminal/pull/7) setzt als Entwurf auf dessen geprüftem Stand `1e99df9` auf. Erst nach Integration von #6 die Basis von #7 auf `main` prüfen und gegebenenfalls umstellen. Kein produktives Deployment. Der manuell deaktivierte Aktualisierungsworkflow blieb ausgeschaltet.

## Vergleich und Ergebnis

| Bereich | V0.8.1 | V0.8.2 |
|---|---|---|
| Snapshot | 42 Reihen | 58 Reihen einschließlich Ableitungen, 0 fehlgeschlagene Jobs im Kontrolllauf |
| Macro | Nationale Erstanträge gesperrt | Zwei saisonbereinigte US-Wochenreihen aus ETA-539 und DOL-Wochenmeldung mit gleitenden Durchschnitten und Vierwochenvergleich |
| Liquidity | ON RRP | Zusätzlich TGA-Schlussbestand und exakte Vierwochendifferenz. H.4.1 und M2 offen |
| Credit | Zinsvolatilität, gesperrtes Strukturmodell | Drei getrennte Ebenen. OFR gesperrt, FDIC-Quartalsmonitor mit eigenem Modell, Zinsvolatilität wie bisher |
| Data Quality | Prüfungen je Reihe und Quelle | Zusätzliche Anbieter, Abrufbelege, Datenstände, Lizenzsperren, Historien und Ausgabe der aktuellen DOL-Meldung |
| Regime | Höchstens 15 % | 15 % im Echtdatenlauf, weiterhin höchstens 15 % |
| Zusätzliche Kosten | 0 € | **0 € einmalig und laufend** |

Die 16 zusätzlichen Reihen umfassen zehn direkt übernommene Datenreihen, eine Ereigniszählung und fünf weitere Berechnungen. Dieselben Daten in Chart, Kachel und Detailansicht zählen einmal.

## Messwerte aus dem Echtdatenbuild

| Reihe | Letzter Zeitraum | Wert | Historie ab | Werte |
|---|---|---:|---|---:|
| Erstanträge SA | 05.12.2026 | 193.000 | 01.01.2000 | 1.406 |
| Erstanträge Ø 4 Wochen | 05.12.2026 | 191.750 | 22.01.2000 | 1.403 |
| Fortlaufende Anträge SA | 28.11.2026 | 1.661.000 | 01.01.2000 | 1.405 |
| Fortlaufende Anträge Ø 4 Wochen | 28.11.2026 | 1.712.750 | 22.01.2000 | 1.402 |
| TGA-Schlussbestand | 10.12.2026 | 805,541 Mrd. USD | 03.10.2005 | 5.322 |
| TGA-Veränderung 4 Wochen | 10.12.2026 | −127,586 Mrd. USD | 31.10.2005 | 5.115 |
| ON RRP, Bestand der bisherigen Integration | 11.12.2026 | 0,376 Mrd. USD | 14.12.2020 | 1.487 |
| Noncurrent Loan Rate | Q3 2026 | 0,934 % | Q1 2000 | 107 |
| Annualisierte Nettoabschreibungsquote | Q3 2026 | 0,549 % | Q1 2000 | 107 |
| Deckungsquote | Q3 2026 | 169,26 % | Q1 2000 | 107 |
| 30–89 Tage überfällig | Q3 2026 | 0,522 % | Q1 2000 | 107 |
| Problemkredite bei nicht landwirtschaftlich genutzten Nichtwohnimmobilien | Q3 2026 | 1,153 % | Q1 2000 | 107 |
| Kredite und Leasingforderungen | Q3 2026 | 14.195,757 Mrd. USD | Q1 2000 | 107 |
| Meldende Institute | Q3 2026 | 4.205 | Q1 2000 | 107 |
| Ausfälle laut BankFind | Q3 2026 | 4 | Q1 2000 | 107 |
| Kreditwachstum zum Vorjahr | Q3 2026 | +7,46 % | Q1 2001 | 103 |
| Structural Credit Stress | Q3 2026 | 65 von 100 | Q1 2010 | 67 |

Die gleitenden Durchschnitte der Erst- und Folgeanträge änderten sich gegenüber vier Wochen zuvor um −4.000 und +6.000. Die Berichtswoche unterscheidet sich um sieben Tage. Der FDIC-Score sank zum Vorquartal um rund 1,3 Punkte. Das Niveau liegt etwa am 73. Perzentil der vorausgehenden fünf Jahre. Diese Angaben beschreiben den Datenstand und erlauben kein vollständiges Markturteil.

## Freigaben und Methodik

Die [Positivliste](../../sources.py) enthält Anbieter, Quellen, Rechtsgrundlage, erlaubte Handlungen, Nutzungsgrenzen, Quellenvermerke und Prüfdatum. [Import](../../feeds.py), [Berechnung](../../economy.py), [Buildprüfung](../../build.py) und [Clientprüfung](../../quality.js) trennen Originale und Ableitungen. Direkte Abrufe nur an die geprüften Adressen. Keine Weiterleitung zu anderen Quellen, kein Import alter Snapshots oder Ersatzwerte. Begrenzte Wiederholung bei temporären Fehlern und Abbruch weiterer Anfragen an den Host nach HTTP 429.

### U.S. Department of Labor · ETA

[Öffentlicher XML-Bericht](https://oui.doleta.gov/unemploy/claims.asp), [Wochenmeldung](https://www.dol.gov/ui/data.pdf), [DOL Copyright](https://www.dol.gov/general/aboutdol/copyright). Freigabe ausschließlich für die amtlichen nationalen Statistikwerte der Behörde. Keine Übernahme von Layout, Logos oder Drittmaterial. Eigene Verarbeitung ohne Billigung durch DOL.

Der XML-Export liefert `InitialClaims/SA` und `ContinuedClaims/SA` bis zum jeweiligen Samstag. Leere saisonale Vorauszeilen zählen nicht. Im Kontrolllauf endeten die befüllten XML-Werte am 14.11.2026. Die Pressemitteilung vom 10.12.2026 enthält jüngere Wochen und Revisionen. Je Reihe werden drei eindeutig datierte SA-Werte aus der nationalen Tabelle nach Ablauf der Sperrfrist um 08:30 Uhr New Yorker Zeit übernommen. Die erste Meldewoche wird mit dem Veröffentlichungsdatum versehen. Fehler beim PDF führen zu einer Warnung und zum ausgewiesenen XML-Stand. Bei fehlendem XML entfällt der Job. Einträge sind vorläufig und saisonal revidierbar.

Ø 4 Wochen ist das arithmetische Mittel von vier aufeinanderfolgenden Samstagen einschließlich der Berichtswoche. Veränderung ist der Abstand zum Mittel exakt 28 Tage zuvor. Keine Interpolation. Altersgrenzen ab Beobachtungsdatum 14 Tage für Erst- und 21 Tage für Folgeanträge wegen der zusätzlichen Berichtswoche.

### U.S. Treasury · FiscalData

[Operating Cash Balance](https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/operating-cash-balance/) und [License and Authorization](https://fiscaldata.treasury.gov/api-documentation/). Kopieren, Anpassen und Weitergeben der API-Daten ausdrücklich erlaubt. DTS Tabelle I, in der Regel am folgenden Geschäftstag verfügbar, Korrekturen möglich.

| Zeitraum | Exaktes Konto | Feld |
|---|---|---|
| 03.10.2005 bis 30.09.2021 | Federal Reserve Account | `close_today_bal` |
| 01.10.2021 bis 15.04.2022 | Treasury General Account (TGA) | `close_today_bal` |
| Ab 18.04.2022 | Treasury General Account (TGA) Closing Balance | `open_today_bal` |

Im jüngsten Format trägt die **Zeile** die Bezeichnung Closing Balance. Der Betrag steht dort in der ersten Betragsspalte. Eröffnungszeilen, übrige Staatskonten und Summen bleiben ausgeschlossen. Millionen USD geteilt durch 1.000 ergeben Milliarden USD. Differenz zum exakten Kalendertag vor 28 Tagen, bei fehlendem Vergleichstag kein Wert. Das Terminal zeigt ON RRP und TGA jeweils mit eigenem Datum. Mehrdeutige ON-RRP-Operationstage bleiben wie bisher ausgeschlossen.

### FDIC · strukturelle Kreditqualität

[Quarterly Banking Profile](https://www.fdic.gov/quarterly-banking-profile), [Website Policies](https://www.fdic.gov/about/website-policies), [17 USC $ 105](https://www.law.cornell.edu/uscode/text/17/105), [BankFind](https://api.fdic.gov/banks/docs/), [FDIC-Datenkatalog](https://www.fdic.gov/data.json). Für QBP nur von der FDIC erstellte amtliche Branchenaggregate der Time Series Spreadsheets. Für BankFind ist die Distribution der Bank Failures and Assistance Data im Katalog als Public Domain ausgewiesen. Diese Entscheidung gilt nicht pauschal für alle Inhalte der Websites.

Der Import folgt der neuesten Quartalsveröffentlichung zur zugehörigen XLSX-Datei. Geprüft werden Tabellen, Spaltenperioden, Zeilenbezeichnungen, Einheiten und Gruppe. Nur All Insured Institutions im jeweiligen Quartal. Im aktuellen Quartal werden Institutszahl, Problemquote und Deckung gegen das Bilanzblatt gegengeprüft. Ein Schemawechsel ohne passende Zuordnung sperrt den Import.

- Problemquote = 100 × (≥ 90 Tage überfällig und noch verzinst + Nonaccrual) / Kredite und Leasingforderungen. Deckung = 100 × Verlustreserven / diese Problemforderungen.
- Nettoabschreibungen als annualisierte Quartalsquote am durchschnittlichen Kredit- und Leasingbestand. Frühverzug und Noncurrent werden getrennt geführt. Die CRE-Teilgruppe kommt als Bruchteil und wird mit 100 multipliziert. Sie erfasst nur einen Ausschnitt der Gewerbeimmobilien.
- Kreditwachstum = 100 × (Bestand / Bestand im Vorjahresquartal − 1). Millionen USD im Bilanzblatt werden für die Niveauanzeige durch 1.000 geteilt.
- BankFind zählt eindeutige `FAILURE`-Fälle nach Ausfalldatum ohne `ASSISTANCE`. Abgleich der Trefferzahl mit den Metadaten. Nur Quartale, die zum Stand des Quellenindex abgeschlossen sind. Eine Null setzt eine vollständige Abfrage ohne passenden Fall voraus. Keine Hochrechnung des laufenden Quartals.

**Experimenteller Score** = 0,5 × P(Nettoabschreibungsquote) + 0,5 × (100 − P(Deckungsquote)). P = 100 × (Anzahl niedrigerer Werte + 0,5 × Anzahl gleicher Werte) / 40. Exakt 40 gemeinsame vorherige Quartale sind erforderlich. Keine Neubewertung älterer Punkte anhand späterer Vergleichswerte. Höhere Werte zeigen höhere realisierte Verluste oder geringere Deckung an. Gleichgewichtung und fünf Zonen zu je 20 Punkten sind unvalidierte Annahmen.

Im Überschneidungscheck der rollierenden Ränge Q3 2010 bis Q3 2026 betrug die Korrelation zwischen Abschreibungs- und Deckungsrang rund −0,45, nach Inversion +0,45. Der Zusammenhang bleibt relevant. Problemquote und Deckung korrelierten mit rund −0,96, Abschreibungen und früher Verzug mit +0,74. Diese zusätzlichen Größen werden nicht gewichtet. Kreditwachstum kann sowohl Kreditangebot als auch Nachfrage abbilden. Die Kennzahlen dienen der Einordnung, ohne Optimierung anhand künftiger Renditen.

Quartalsbeginn ist nur ein Periodenschlüssel. Die Werte werden erst Wochen nach Quartalsende publiziert. Fusionen, Neuzugänge, Schließungen, Bilanzierungsänderungen und Revisionen beeinflussen die Zeitreihe. Historische Aggregate vermeiden eine rückwirkende Auswahl heute überlebender Banken, garantieren jedoch kein konstantes Universum. Der aktuelle Auszug ist keine historische Point-in-Time-Datenbank. Keine tägliche Fortschreibung.


## Gesperrte Daten und Methoden ohne Produktivwerte

| Quelle | Ergebnis der Prüfung |
|---|---|
| [BLS Public Data API](https://www.bls.gov/developers/termsOfService.htm) | Der direkte Abruf der Bedingungen im GitHub-Runner ergab HTTP 403. Auch der unabhängige Cloud-Zugang lieferte keinen lesbaren Stand. Ein 403 ist kein Nutzungsverbot. Anforderungen zu Weiterveröffentlichung, Abrufdatum, Quellenangabe und Haftung bleiben unverifiziert. Die allgemeinen DOL-Regeln ersetzen diese Prüfung nicht. LNS14000000, LNS13000000, CES0000000001, LNS11300000 und LNS13327709 bleiben gesperrt. |
| [Federal Reserve H.6](https://www.federalreserve.gov/releases/h6/current/) und [H.4.1](https://www.federalreserve.gov/releases/h41/) | Veröffentlichungsseiten, geprüfte Downloadwege für CSV, SDMX/XML, ZIP und H.4.1-PDF sowie [Nutzungshinweise](https://www.federalreserve.gov/disclaimer.htm) waren nicht verifizierbar. Fehlende Zugänglichkeit belegt weder ein gültiges Schema noch eine Nutzungsfreigabe. Kein Zugriff über FRED oder ALFRED. |
| [OFR FSI](https://www.financialresearch.gov/financial-stress-index/) | OFR bietet Download und Zitiervorgaben. Die [Copyright-Regel](https://www.financialresearch.gov/legal-notices/) unterscheidet eigene Bundeswerke und geschütztes Material. Eine spezifische Bestätigung für die automatisierte Speicherung und Weiterveröffentlichung der Aggregate aus teils kommerziellen Eingängen einschließlich aller Beiträge fehlt. Kein Abruf der CSV und keine Anzeige. |

OFR meldet mit zwei Geschäftstagen Verzögerung. Positive Werte stehen für überdurchschnittlichen Stress. Credit, Funding, Equity Valuation, Safe Assets und Volatility wären additive Beiträge zum Gesamtwert auf Originalskala. Die drei Regionen sind eine alternative Zerlegung und dürfen nicht zusätzlich zu den Kategorien summiert werden. Der isolierte Rechentest der Addition ist keine Integration.

- Der Monatscode prüft U3-Differenzen in Prozentpunkten über 3, 6 und 12 Monate. Eigene Sahm-Näherung = gleitender Dreimonatsdurchschnitt minus Minimum der zwölf **vorherigen** gleitenden Dreimonatsdurchschnitte. Ohne lückenlose Historie kein Abstand. Revidierbare Näherung, kein offizieller Echtzeitindikator. Es gibt keine BLS-Monatswerte, keine U6−U3-Anzeige und keine Payroll-Auswertung im Dashboard.
- Nominales Wachstum über n Monate annualisiert = 100 × ((Niveau heute / Niveau vor n Monaten)^(12/n) − 1). Für reale M2 wäre ein breiter saisonbereinigter PCE-Gesamtpreisindex mit Basis 100 fachlich passend, da die Kaufkraft des gesamten privaten Konsums einschließlich Energie und Lebensmitteln zählt. Der vorhandene Kern-PCE-Zuwachs ist als Deflator ungeeignet. Reales Niveau = 100 × M2 / Preisindex im selben Monat. Reales Jahreswachstum = 100 × ((M2 / M2 vor 12 Monaten) / (Preisindex / Preisindex vor 12 Monaten) − 1). Die Umgruppierung von Spareinlagen ab Mai 2020 verändert M1 und die Zusammensetzung von M2. Ein Bruch im M2-Gesamtvolumen lässt sich daraus allein nicht ableiten. Kein produktiver M2-Monitor.
- Getestete Net-Liquidity-Rechnung in Mrd. USD = Fed-Gesamtaktiva − TGA − ON RRP am selben Mittwoch. Vergleich nach genau 4, 13 und 52 Wochen. Beiträge sind ΔAktiva, −ΔTGA und −ΔON RRP. Kein Wochenmittel, keine Fortschreibung, keine Ersatzreihe. Die reine Datumszuordnung stellt keinen historischen Wissensstand her. Vor Aktivierung wären Verfügbarkeit aller Komponenten und Umrechnung der Fed-Aktiva in Milliarden zu prüfen.
- Der Regime-Teilscore verwendet nur den direkten zehnjährigen Treasury-Realzins. Ohne aktuellen geeigneten Realzins fällt die Abdeckung auf 0 %. Zielgewichte bleiben Kredit 25 %, Liquidität 20 %, Gewinne 20 %, Geldpolitik 15 %, Breite 10 %, Sentiment 10 %. Die neuen Reihen und das Quartalsmodell bleiben außerhalb.

## Altbestände und Betrieb

Vor Beginn um 19:14 UTC waren sämtliche 79 im [Bereinigungsplan](../cleanup-v081.md) erfassten Artefakte noch in der GitHub-Inventur enthalten. Einschließlich weiterer Tests 86 Artefakte, davon 19 Pages, 22 Snapshot- und 45 Simulationspakete. Null Actions-Caches. Auch die Nachkontrolle um 23:38 UTC fand alle 86 IDs. Die zusätzlichen zwei Pakete stammten aus der neuen Prüfung. Bestehende Artefakte, Logs, lokale Altdateien, Git-Historie und Pages wurden nicht bereinigt. **Die produktive V0.8 aus main `4b99c5f` kann bis zur Bereinigung weiterhin betroffen sein.** Der gesperrte Aktualisierungsworkflow wurde nicht aktiviert.

Geprüft mit Standard-Linux-Runnern im öffentlichen Repository ohne Secrets für Datenanbieter. Der temporäre Prüfworkflow für diesen Branch enthielt kein Deployment und wurde aus dem abschließenden Diff entfernt. Der Bildtransfer lief getrennt vom Build und übernahm ausschließlich die neun freigegebenen Dokumentationsbilder. Der ursprüngliche Zeitplan bleibt im bisherigen Workflow konfiguriert. Während seiner manuellen Deaktivierung erfolgen keine automatischen Datenupdates. Keine Abos, kostenpflichtigen Dienste, Testtarife oder neue Infrastruktur.

## Prüfprotokoll und Screenshots

[Quellenprüfung](https://github.com/gitterhub0954/market-terminal/actions/runs/49014897044) · [Formate und Rechte](https://github.com/gitterhub0954/market-terminal/actions/runs/49015040997) · [Konten und Wochenberichte](https://github.com/gitterhub0954/market-terminal/actions/runs/49015170872) · [FDIC-Tabellen](https://github.com/gitterhub0954/market-terminal/actions/runs/49015454733) · [Korrelationen](https://github.com/gitterhub0954/market-terminal/actions/runs/49015567169) · [Wochenmeldung und Katalog](https://github.com/gitterhub0954/market-terminal/actions/runs/49015664838)

**[Abschließende GitHub-Actions-Prüfung](https://github.com/gitterhub0954/market-terminal/actions/runs/49041602045)** auf `1961794` bestand in 2 Minuten 27 Sekunden. [64 Unit-Tests und simulierte Browserprüfungen](https://github.com/gitterhub0954/market-terminal/actions/runs/49041602045/job/150849076727) sowie der [unabhängige Echtdatenbuild](https://github.com/gitterhub0954/market-terminal/actions/runs/49041602045/job/150849076890) waren erfolgreich. Für den Build wurden 54,1 Sekunden, 3.686.702 Bytes insgesamt und 3.518.405 Bytes für den Snapshot gemessen. 58 Reihen, keine Abruffehler, 15 % Modellabdeckung. Neun mehrdeutige ON-RRP-Tage wurden protokolliert und ausgeschlossen. Anschließend wurden nur der Bericht ergänzt und der temporäre Prüfworkflow entfernt.

Chromium und WebKit liefen für Simulation und Echtdaten separat in 390 × 844, 820 × 1180, 1180 × 820 und 1440 × 900 CSS-Pixeln. Darunter sind Touch, Bildschirmrotation, Bereichswechsel, Cursor, synchronisierte Beiträge, Detailcharts, Quellen, Tabellenfilter, Datenlücken und die Trennung der lokalen CSV-Auswertung. Die Unit-Tests decken Zeitabgleich, Einheiten, Wachstumsraten, Sahm-Näherung, OFR-Addition, Datenrevisionen, Sperrfristen, Lizenzregeln, FDIC-Nenner und vollständige historische Rangfenster ab.

Der [vollständige Echtdatenlauf mit Bildern](https://github.com/gitterhub0954/market-terminal/actions/runs/49040862483) benötigte 63,8 Sekunden für den Build. Der Ausgabeordner umfasste 3.685.402 Bytes, davon 3.518.333 Bytes für den Snapshot. Die Tests trennten simulierte Antworten und echte Serverdaten. Im Echtdaten-Browsertest waren externe Netzaufrufe der Seite blockiert. TradingView, Alternative.me und der öffentliche Deployment-Status wurden dabei nicht live bestätigt.

| CSS-Viewport | Labour Market | Liquidität | Structural Credit Stress |
|---|---|---|---|
| 390 × 844 | [Anträge](390-labour.png) | [TGA und ON RRP](390-liquidity.png) | [Score](390-fdStress.png) |
| 820 × 1180 | [Anträge](820-labour.png) | [TGA und ON RRP](820-liquidity.png) | [Score](820-fdStress.png) |
| 1180 × 820 | [Anträge](1180-labour.png) | [TGA und ON RRP](1180-liquidity.png) | [Score](1180-fdStress.png) |

Bei einem [Zwischenlauf](https://github.com/gitterhub0954/market-terminal/actions/runs/49041193700) schlug die ETA-Validierung fehl. Alle vier abhängigen Reihen entfielen. Der Test erwartete dennoch eine Diagrammsteuerung und schlug fehl. Die zugrunde liegende Antwort wurde nicht gespeichert. Der Fehler war im [erneuten vollständigen Lauf](https://github.com/gitterhub0954/market-terminal/actions/runs/49041380297) mit 58 Reihen und 15 % Abdeckung nicht reproduzierbar. Eine separate Simulation prüft jetzt die vier Fehlerzustände und das Ausbleiben von Charts und aktuellen Aussagen. Der Test mit realen Daten kontrolliert den tatsächlichen Quellenstatus.

Neun visuell geprüfte Chromium-Ausschnitte. Die Viewports emulieren die Bildschirmgrößen. Es wurden keine physischen Geräte verwendet.

© 2026 Federal Reserve Bank of New York. Content from the New York Fed subject to the [Terms of Use at newyorkfed.org](https://www.newyorkfed.org/privacy/termsofuse). [Reverse Repo Operations](https://markets.newyorkfed.org/static/docs/markets-api.html). Eigene Verarbeitung ohne Billigung durch die New York Fed.
