# V0.8.3 · Data Recovery & Macro Expansion

Prüfung am 13.12.2026 UTC auf Basis von main `0e6bc9c`. Der Kontrolllauf verwendet frisch geladene Originalveröffentlichungen. Keine früheren Snapshots, keine historischen Logwerte als Eingaben, keine FRED- oder ALFRED-Anfragen. Kein Merge oder Deployment. Einmalige und laufende Zusatzkosten **0 €** im öffentlichen Repository auf den vorhandenen Standard-Linux-Runnern. Keine neuen Abos, Schlüssel, Dienste oder kostenpflichtigen Nutzungslimits.

## Gegenüber V0.8.2

| Bereich | Bisher | V0.8.3 |
|---|---|---|
| Arbeitsmarkt | DOL-Erst- und Folgeanträge | Zusätzlich 7 BLS-Monatsreihen aus CEA-Tabellen, 11 Ableitungen mit exakter Monatszuordnung |
| Geldmenge | M2 offen | Nominales M2, BEA-Gesamtpreisindex, 6 Ableitungen einschließlich realer Kaufkraft |
| Kurzfristige Refinanzierung | Effektiver Fed-Funds-Satz | Zusätzlich 4 SOFR-Felder und 2 eigene Differenzen |
| Kredit | FDIC-Struktur und Zinsvolatilität | Separater Tagesgeldvergleich. Anleiherisiko bleibt offen |
| Regime | Realzins bis 15 % | Unverändert. Abdeckung steht vor dem Teilscore |
| Reihen bei vollständigem Abruf | 58 | 90 einschließlich 13 neuer Originalreihen und 19 eigener Berechnungen |
| Unit-Tests | 64 | 78 einschließlich angepasster Freigabeprüfungen |

**[Echtdaten und getrennte Simulation](https://github.com/gitterhub0954/market-terminal/actions/runs/49093631778)** · 90 Reihen im Snapshot. Alle Abrufjobs erfolgreich. Die DOL-Wochenreihen und Vierwochenmittel liegen vor. Build in rund 114 s, 4119704 Bytes insgesamt, davon 3938613 Bytes für direct-v1.json. Tatsächliche Modellabdeckung 15 %. 78 Unit-Tests, Chromium und WebKit mit je vier Viewports, getrennt für Simulation und Echtdaten. Prüfworkflow auf dem Branch ohne Deployment, anschließend aus dem aktuellen Dateistand entfernt.

Die ersten Echtdatenprüfungen lieferten unter anderem ein nicht lesbares ETA-XML-Dokument. Beide abhängigen Reihen und ihre Durchschnitte entfielen in diesen Läufen. Das zusätzliche Verfahren mit der eigenständigen Wochenmeldung prüft die Veröffentlichungssperre, drei Datumsangaben und die nationalen saisonbereinigten Werte in beiden Tabellen. Ein Unit-Test isoliert diesen Fall.

## Datenstände des Kontrolllaufs

Monatsdaten sind mit dem ersten Kalendertag der Periode beschriftet. Der Tag kennzeichnet weder Veröffentlichung noch damalige Verfügbarkeit. BP sind Basispunkte, PP Prozentpunkte. Anzeigen sind gerundet.

| Reihe | Erste Beobachtung | Letzte Beobachtung | Anzahl | Letzter Wert |
|---|---|---|---:|---:|
| PCE-Gesamtpreisindex | 2014-01-01 | 2026-10-01 | 154 | 132,703 |
| SOFR (%) | 2020-12-15 | 2026-12-10 | 1494 | 4,15 |
| SOFR P25 (%) | 2020-12-15 | 2026-12-10 | 1493 | 4,13 |
| SOFR P75 (%) | 2020-12-15 | 2026-12-10 | 1493 | 4,21 |
| SOFR-Volumen (Mrd. USD) | 2020-12-15 | 2026-12-10 | 1494 | 3.303 |
| U3 (%) | 2019-12-01 | 2026-11-01 | 83 | 4 |
| Arbeitslose (Tsd.) | 2019-12-01 | 2026-11-01 | 83 | 6.868 |
| Erwerbsquote (%) | 2019-12-01 | 2026-11-01 | 83 | 61,8 |
| Beschäftigungsquote (%) | 2019-12-01 | 2026-11-01 | 83 | 59,3 |
| Nonfarm Payrolls (Tsd.) | 2019-12-01 | 2026-11-01 | 84 | 159.209 |
| Wochenstunden¹ | 2019-11-01 | 2026-11-01 | 85 | 33,8 |
| Stundenlohn¹ (USD) | 2019-11-01 | 2026-11-01 | 85 | 32,86 |
| M2 (Mrd. USD) | 2019-11-01 | 2026-10-01 | 84 | 23.532,8 |
| U3 Ø 3 Monate (%) | 2020-02-01 | 2026-11-01 | 79 | 4,1 |
| Sahm-Näherung (PP) · historisch | 2021-02-01 | 2025-09-01 | 56 | 0,23 |
| U3 Δ 3M (PP) | 2020-03-01 | 2026-11-01 | 79 | -0,1 |
| U3 Δ 6M (PP) | 2020-06-01 | 2026-11-01 | 76 | -0,3 |
| U3 Δ 12M (PP) | 2020-12-01 | 2026-11-01 | 70 | -0,5 |
| Payrolls 1M (%) | 2020-01-01 | 2026-11-01 | 83 | -0,0038 |
| Payrolls 3M (%) | 2020-03-01 | 2026-11-01 | 81 | 0,09 |
| Payrolls 12M (%) | 2020-12-01 | 2026-11-01 | 72 | 0,48 |
| Neue Stellen (Tsd.) | 2020-01-01 | 2026-11-01 | 83 | -6 |
| Payroll-Dynamik (Tsd.) | 2020-06-01 | 2026-11-01 | 78 | -22 |
| Lohnwachstum¹ 12M (%) | 2020-11-01 | 2026-11-01 | 73 | 3,37 |
| SOFR − EFFR (BP) | 2020-12-15 | 2026-12-10 | 1494 | 1 |
| SOFR P75 − P25 (BP) | 2020-12-15 | 2026-12-10 | 1493 | 8 |
| Reale M2 (Mrd. USD des Basisjahres) | 2019-11-01 | 2026-10-01 | 84 | 17.733,43 |
| Reale M2 12M (%) | 2020-11-01 | 2026-10-01 | 72 | 1,97 |
| M2 12M (%) | 2020-11-01 | 2026-10-01 | 72 | 5,89 |
| M2 3M annualisiert (%) | 2020-02-01 | 2026-10-01 | 81 | 6,28 |
| M2 6M annualisiert (%) | 2020-05-01 | 2026-10-01 | 78 | 7,21 |
| M2-Dynamik (PP) | 2021-02-01 | 2026-10-01 | 69 | 0,68 |
| Erstanträge | 2000-01-01 | 2026-12-05 | 1406 | 193.000 |
| Folgeanträge | 2000-01-01 | 2026-11-28 | 1405 | 1.661.000 |
| Erstanträge Ø 4W | 2000-01-22 | 2026-12-05 | 1403 | 191.750 |
| Folgeanträge Ø 4W | 2000-01-22 | 2026-11-28 | 1402 | 1.712.750 |
| ON RRP (Mrd. USD) | 2020-12-15 | 2026-12-11 | 1486 | 0,376 |
| TGA (Mrd. USD) | 2005-10-03 | 2026-12-10 | 5322 | 805,541 |
| EFFR (%) | 2020-12-15 | 2026-12-10 | 1502 | 4,14 |

¹ Private Produktion und Beschäftigte ohne Aufsicht. DOL, TGA, ON RRP und EFFR dienen dem Vergleich mit dem Bestand.

**Keine aktuelle Sahm-Näherung.** Das CEA-Blatt 11 dokumentiert die Erhebungslücke im Oktober 2025 infolge der Haushaltsunterbrechung. Die letzte vollständige historische Näherung stammt vom September 2025. Im November 2026 liegen erst 13 aufeinanderfolgende Monatswerte vor. Die Serie kann bei durchgängig vorhandenen Folgemonaten frühestens für Januar 2027 wieder einen Wert liefern. Keinerlei Ersatzwert.

## Quellen, Nutzungsumfang und Grenzen

Die [Positivliste](../../sources.py) kontrolliert Abruf, Speicherung, Berechnung, Ableitung und öffentliche Anzeige einzeln. [Server](../../build.py) und [Client](../../quality.js) prüfen die abhängigen Quellen, den Job und den erfolgreichen Abruf. Bei HTTP 429 keine weitere Abfrage an diesen Host im Lauf. Keine Weiterleitungen und höchstens eine technische Wiederholung für vorübergehende Netzwerkprobleme. Die Detailansicht nennt Herkunft, Nutzungsbedingungen, Zeitstand und Revisionseignung.

### Council of Economic Advisers / Joint Economic Committee · U.S. Government Publishing Office

Die [Economic Indicators](https://www.govinfo.gov/help/econi) sind eine eigenständige monatliche Regierungsveröffentlichung. GPO dokumentiert einzelne XLS-Tabellen und deren URL-Schema. [Developer Hub](https://www.govinfo.gov/developers) und [Public Domain & Copyright Notice](https://www.govinfo.gov/about/policies) beschreiben den maschinellen Zugang und die freie Verwendung bundeseigener Werke einschließlich der ausdrücklichen Ausnahme für Fremdmaterial. Geprüft wurden Tabellenüberschriften, Einheiten, Saisonstatus und Quellenzeilen. Nur die folgenden amtlichen Zahlen sind zugelassen, keine Grafiken, privaten Vergleichsreihen, sonstigen Spalten oder Drittinhalte. Kein Abruf bei den gesperrten Direktdiensten. Abruf der vier Einzelblätter höchstens einmal je Ausgabe und Lauf, bis acht Ausgaben je Tabelle mit mindestens einer Sekunde Abstand. Keine garantierte Quote oder Laufzeit. Technische Details in [economic_tables.py](../../economic_tables.py).

| Kontrollausgabe November 2026 | Urheber und Umfang |
|---|---|
| [S. 11 · Status of the Labor Force](https://www.govinfo.gov/content/pkg/ECONI-2026-11/xls/ECONI-2026-11-Pg11.xls) | BLS, CPS. U3, Arbeitslose in Tausend, Erwerbs- und Beschäftigungsquote ab 16 Jahren. Bevölkerungsanpassungen im Januar können Niveauvergleiche stören |
| [S. 14 · Nonagricultural Employment](https://www.govinfo.gov/content/pkg/ECONI-2026-11/xls/ECONI-2026-11-Pg14.xls) | BLS, CES. Gesamtzahl der Stellen außerhalb der Landwirtschaft, einschließlich Staat, in Tausend. Mehrfachbeschäftigung und Benchmarkrevisionen möglich |
| [S. 15 · Hours and Earnings](https://www.govinfo.gov/content/pkg/ECONI-2026-11/xls/ECONI-2026-11-Pg15.xls) | BLS, CES. Durchschnittliche Wochenstunden und nominale Stundenlöhne nur für private Produktion bzw. Personal ohne Aufsicht. Keine Aussage über alle Beschäftigten |
| [S. 26 · Money Stock and Debt Measures](https://www.govinfo.gov/content/pkg/ECONI-2026-11/xls/ECONI-2026-11-Pg26.xls) | Board of Governors. M2-Niveau in Mrd. USD, saisonbereinigter Monatsdurchschnitt der Tageswerte. Die separat publizierte einfache Sechsmonatsrate wird nicht verwendet |

Saisonbereinigte Monatsblöcke aus sechs Dezemberheften und der jüngsten geprüften Ausgabe. Die Ausgaben werden frühestens im Folgemonat berücksichtigt. Bei noch fehlendem direkten XLS für das jüngste Heft kann die vorherige Ausgabe mit eigenem Datum herangezogen werden. Ältere Jahrgänge werden im selben Lauf neu bezogen. Es gilt pro Beobachtung die jüngste unter den ausgewählten Ausgaben. Fehlende Zellen einer jüngeren Ausgabe verdrängen frühere Einträge. Keine Jahreswerte, Fortschreibung oder Interpolation. Die konkrete Ausgabe wird als `issue` gespeichert. Sie ist kein belegtes Veröffentlichungsdatum. Saisonrevisionen und Unterschiede an den Übergängen der Ausgaben können Veränderungen beeinflussen. Die Stichprobe ist deskriptiv und keine konsistente Echtzeithistorie.

[Dezember 2025, Blatt 14](https://www.govinfo.gov/content/pkg/ECONI-2025-12/xls/ECONI-2025-12-Pg14.xls) schreibt den Monat zwischen Juni und August als „Juily.“. Der Parser akzeptiert diese Schreibweise nur für diese Ausgabe, diese Tabelle und diese Nachbarbeschriftungen. Er übernimmt die numerische Zelle unverändert. [Formatprüfung](https://github.com/gitterhub0954/market-terminal/actions/runs/49092879663).

### Bureau of Economic Analysis · NIPA

Der bestehende [BEA-Monatsdownload](https://apps.bea.gov/national/Release/TXT/NipaDataM.txt) liefert zusätzlich DPCERG als Gesamtpreisniveau einschließlich Nahrung und Energie. DPCCRG bleibt die Grundlage der Kernrate. [Open Data](https://www.bea.gov/open-data), [Quellenangabe](https://www.bea.gov/help/guidelines-for-citing-bea) und [Verbreitung](https://www.bea.gov/about/policies-and-information/data-dissemination) wie bei der bisherigen Freigabe. Eigene Verarbeitung ohne amtliche Billigung. Kein zusätzlicher Abruf. Der meist etwa einen Monat nachlaufende, revidierbare Gesamtindex misst die Kaufkraft gegenüber privaten Konsumausgaben. Das reale Niveau ist vom Indexbasisjahr abhängig. Der Vergleich gilt nur für gemeinsame Monate.

### Federal Reserve Bank of New York · Markets API

[Terms of Use](https://www.newyorkfed.org/privacy/termsofuse) unter „Permissible Use“, „Conditions“ und „Use Restrictions – Reference Rates“ erlauben automatischen störungsfreien Zugriff, Speicherung, Verarbeitung und Verbreitung mit Kennzeichnung eigener Änderungen und vorgeschriebenen Vermerken. [Markets API](https://markets.newyorkfed.org/static/docs/markets-api.html), [SOFR](https://www.newyorkfed.org/markets/reference-rates/sofr), [Methodik und Revisionen](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates). Freigabe beschränkt auf veröffentlichte Referenzdaten, einschließlich ihrer publizierten Quartile und Volumina. Keine Einzeldaten von Handelsplätzen oder Clearingstellen. Die Befugnis erfasst keinen OFR-Finanzstressindex. Sechs 365-Tage-Fenster je Reihe bzw. Feldgruppe, maximal eine Anfrage je Sekunde. Veröffentlichung am folgenden Geschäftstag, Revisionen am Veröffentlichungstag möglich. Ein historischer „NA“-Tag für Quartile bleibt eine Lücke, während Rate und Handelsvolumen erhalten sind.

© 2026 Federal Reserve Bank of New York. Content from the New York Fed subject to the Terms of Use at newyorkfed.org. The Effective Federal Funds Rate and Secured Overnight Financing Rate data are subject to the Terms of Use posted at newyorkfed.org. The New York Fed is not responsible for publication of the EFFR and SOFR data by Market Intelligence Terminal, does not sanction or endorse any particular republication, and has no liability for your use. Market Intelligence Terminal is not affiliated with the New York Fed. The New York Fed does not sanction, endorse, or recommend any products or services offered by Market Intelligence Terminal.

## Formeln und Interpretation

- **Monatsvergleich** · Für Niveau X gilt g(n) = 100 × (X(t) / X(t−n) − 1). Payrolls über 1, 3 und 12 Monate, Nominallohn über 12 Monate. Stellenänderung = X(t) − X(t−1). Dynamik in Tausend Stellen pro Monat = [(X(t) − X(t−3)) − (X(t−3) − X(t−6))] / 3 mit sieben lückenlosen Monaten.
- **U3** · U(t) − U(t−n) in PP für n aus 3, 6, 12. Mittelwert A(t) der jüngsten drei Monate. Sahm-Näherung = A(t) − min(A(t−1), …, A(t−12)) mit 15 vollständigen U3-Werten. Revidierbar, kein offizielles Echtzeitsignal.
- **M2** · Vorjahresrate g(12). Annualisierte Rate 100 × ((M(t) / M(t−n))^(12/n) − 1) für n = 3 und 6. Beschleunigung = aktuelle Vorjahresrate minus jene vor drei Monaten in PP. Realer Bestand R = 100 × M / PCE-Gesamtindex. Reale Vorjahresrate = 100 × ((M(t) / M(t−12)) / (P(t) / P(t−12)) − 1). Spareinlagen wurden ab Mai 2020 innerhalb von M2 dem Aggregat M1 zugeordnet. Vergleiche der Einzelkomponenten über den Wechsel erfordern besondere Vorsicht.
- **Refinanzierung** · 100 × (SOFR − EFFR) sowie 100 × (SOFR-P75 − SOFR-P25) in BP, immer am identischen effektiven Handelstag. SOFR ist der volumengewichtete Median besicherter Repo-Finanzierung gegen Treasuries, EFFR ein unbesicherter Tagesgeldsatz. Positive Differenzen bedeuten relativ höhere Kosten am besicherten Markt. Quartalsenden, Sicherheitenknappheit, Bilanzrestriktionen und Veränderungen des geldpolitischen Regimes können die Differenz verschieben. Der Quartilsabstand misst Streuung. Gemeinsame SOFR-Abhängigkeit, daher kein zusätzlicher Composite und keine Gleichsetzung mit High Yield OAS.
- **Historischer Rang** · 100 × (Anzahl niedrigerer Werte + 0,5 × Anzahl gleicher Werte) / Anzahl früherer Beobachtungen in den vorherigen fünf Jahren. Mindestens 30 Vergleichswerte für die neuen Reihen. Tagesquartile der Transaktionen und historische Zeitreihenränge sind getrennte Konzepte.
- **Datenqualität** · Verschiedene Stichtage verhindern die Ausweisung eines aktuellen gemeinsamen Ergebnisses. Historisch gültige Werte bleiben mit Datum sichtbar. Die DOL-Wochenmeldung darf nach der Sperrfrist unabhängig von einem fehlerhaften XML-Dokument drei explizit datierte Beobachtungen beisteuern. Ohne vier vollständige Wochen bleibt der Durchschnitt leer.

## Bewusst offen

- [BLS-API](https://www.bls.gov/developers/termsOfService.htm), [Linkhinweise](https://www.bls.gov/bls/linksite.htm) und [Dateiverzeichnis](https://download.bls.gov/pub/time.series/) ergaben HTTP 403. Die Prüfung von Secondary Use, Abrufdatum und Haftungsanforderungen für diesen Direktweg bleibt offen. Der Fehler ist kein generelles Nutzungsverbot. U6 und die Differenz U6 − U3 fehlen. Die Erwerbslosenquoten einzelner Gruppen auf S. 12 sind kein U6-Ersatz.
- [Board-Bedingungen](https://www.federalreserve.gov/disclaimer.htm), [H.6](https://www.federalreserve.gov/releases/h6/current/), [H.4.1](https://www.federalreserve.gov/releases/h41/), [Datenportal](https://www.federalreserve.gov/datadownload/) und geprüfte Downloadpakete bzw. PDF lieferten HTTP 403. Kein bestätigter aktueller Direktzugang für XML, SDMX oder CSV. [SOMA-Bestände](https://www.newyorkfed.org/markets/soma-holdings) erfassen Wertpapiere und decken die konsolidierte Fed-Bilanz nicht ab.
- Die geprüften [OECD-Bedingungen](https://www.oecd.org/en/about/terms-conditions.html) und [IMF-Datenbedingungen](https://data.imf.org/en/terms-of-use) waren ebenfalls nicht verifizierbar. Keine bestätigte freie US-Reihe mit identischer Definition und originärer Herkunft. Keine Verwendung allgemeiner Breitgeldreihen.
- **Net Liquidity** bleibt aus. Erforderlich sind Gesamtaktiva in Mio. USD / 1.000 minus TGA-Schlussbestand minus ON RRP, alle in Mrd. USD vom selben Mittwoch. Die bestehende Prüffunktion verlangt für die Veränderungen passende Mittwochstände exakt 4, 13 und 52 Wochen zuvor. Das ältere TGA-Wochenmittel ist methodisch verschieden. Keine Verkettung, Komponentenfortschreibung oder Freigabe für das Modell.
- [Commercial Paper](https://www.federalreserve.gov/releases/cp/) und IORB ohne bestätigten Board-Direktweg. [Standing Repo](https://www.newyorkfed.org/markets/desk-operations/repo) ist eine Backstop-Fazilität mit veränderten Konditionen, kein kontinuierlicher Marktpreis. Keine neue SRF-Historie. Bankkreditvolumen aus Economic Indicators S. 28 misst Bestände ohne Trennung von Kreditangebot und Nachfrage. FDIC-Strukturindikatoren bleiben quartalsweise getrennt, Treasury-Volatilität separat. OFR bleibt mangels eindeutiger Weiterverwendungsrechte gesperrt.
- **Regime** · Kredit 25 %, Liquidität 20 %, Gewinne 20 %, Geldpolitik 15 %, Breite 10 %, Sentiment 10 %. Nur der direkte Treasury-Realzins kann die Geldpolitik abdecken. Weder M2 noch Refinanzierung oder neue Arbeitsmarktreihen erhalten Gewicht. Keine umfassende Marktbeurteilung.

## Prüfpfad

[Erreichbarkeit](https://github.com/gitterhub0954/market-terminal/actions/runs/49092183820) · [GPO und NY Fed](https://github.com/gitterhub0954/market-terminal/actions/runs/49092271019) · [NIPA und Referenzdaten](https://github.com/gitterhub0954/market-terminal/actions/runs/49092334829) · [Spalten und Quellen](https://github.com/gitterhub0954/market-terminal/actions/runs/49092393044) · [Monatsblöcke](https://github.com/gitterhub0954/market-terminal/actions/runs/49092454969) · [Lücken und Ausgaben](https://github.com/gitterhub0954/market-terminal/actions/runs/49092513224) · [Erster Import](https://github.com/gitterhub0954/market-terminal/actions/runs/49092740111) · [Früher Build](https://github.com/gitterhub0954/market-terminal/actions/runs/49092942218) · [Browserprüfung](https://github.com/gitterhub0954/market-terminal/actions/runs/49093163744) · [ETA-Diagnose und Alternativen](https://github.com/gitterhub0954/market-terminal/actions/runs/49093506249)

## Echtdatenbilder

| Viewport | Beschäftigung | Geldmenge | Refinanzierung |
|---|---|---|---|
| 390 × 844 | [BLS](390-surveys.png) | [M2](390-money.png) | [Tagesgeld](390-funding.png) |
| 820 × 1180 | [BLS](820-surveys.png) | [M2](820-money.png) | [Tagesgeld](820-funding.png) |
| 1180 × 820 | [BLS](1180-surveys.png) | [M2](1180-money.png) | [Tagesgeld](1180-funding.png) |
| 1440 × 900 | [BLS](1440-surveys.png) | [M2](1440-money.png) | [Tagesgeld](1440-funding.png) |

Chromium, CSS-Viewports mit emulierter Touch-Bedienung auf den drei kleineren Geräten. Keine Prüfung auf physischer Hardware. Die Screenshots dokumentieren nur die drei neuen Bereiche. Auch WebKit wurde in allen vier Größen separat getestet. Die Echtdaten kamen aus dem serverseitigen Build. Externe Browseraufrufe einschließlich TradingView, Alternative.me und öffentlicher Deployment-Anzeige waren isoliert. Die Simulation verwendet unabhängig davon Testantworten. Keine alten Marktdaten im Build, kein Pages-Artefakt und keine Reaktivierung des Update-Workflows.
