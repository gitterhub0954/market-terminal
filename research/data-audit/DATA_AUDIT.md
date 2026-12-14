# Datenprüfung · V0.8.8 · 14. Dezember 2026

**Ergebnis für das Investmentmodell** · Zwei der drei priorisierten Märkte besitzen verwendbare, aber vertragsspezifische Derivathistorien. Für keinen der drei Märkte ist eine Originalindexreihe als Referenz freigegeben. Keine Renditeverkettung, Signale, Kalibrierung, Prognose oder Integration in die Anwendung.

[Register](SOURCE_REGISTRY.csv) · [Rechteprüfung](LICENSE_AUDIT.md) · [Abdeckung](DATA_COVERAGE.csv) · [Qualitätsbefunde](QUALITY_REPORT.csv) · [Ausschlüsse](BLOCKED_SOURCES.md)

## Umfang und Status

79 Quellenprofile inklusive bestehender Sperren und Anzeigewege. Profile zählen getrennte Rechte- und Bezugswege, nicht juristische Personen. 22 davon lieferten technische Prüfergebnisse. 786 Einträge insgesamt. Davon sind 735 Zeitreihen- oder Feldkandidaten, 12 Kalenderarten, 31 Widget-Symbole, zwei Anzeige- bzw. Betriebswege und sechs offene Beschaffungslücken. Ein Feld je Produkt und Bezugsweg zählt einmal. TFX-Kursfelder wie OHLC zählen als Merkmale desselben Kontrakts. Zinsoptionen werden als Panel je Produktgruppe ausgewiesen. Archiv, API, Berechnungen und Aggregationen sind unterschiedliche Prüfobjekte. Die Anzahl ist keine Zahl unabhängiger ökonomischer Signale.

| Status | Reihen und Felder | Alle Einträge | Entscheidung |
|---|---:|---:|---|
| APPROVED | 214 | 214 | Bezugsweg und technische Prüfung für den genannten Umfang bestätigt |
| RESTRICTED | 320 | 328 | Unter Quellen-, Lizenz-, Historien- oder Qualitätsauflagen nutzbar |
| TECHNICALLY_BLOCKED | 0 | 3 | Unvollständiger NY-Kalenderabruf ohne bestätigten Termin der jeweiligen Kategorie |
| LEGALLY_UNCLEAR | 166 | 166 | Konkreter Nutzungsnachweis fehlt, kein Datenversuch |
| UNAVAILABLE | 35 | 42 | Keine geeignete Route, ausdrückliche Sperre oder leeres Ergebnis im Prüffenster |
| NOT_TESTED | 0 | 33 | Anzeige-/Betriebswege einschließlich 31 Widget-Symbolen, kein historischer Datenversuch |

**573 technische Ergebnisse** aus 561 Reihen- und 12 Terminprüfungen. 534 Reihen und acht Terminarten enthalten Beobachtungen. Davon sind zwei Terminarten nur teilweise geprüft. 28 Prüfobjekte blieben leer und drei wegen Teilabruf offen. Die drei Kategorien betreffen denselben Abruffehler. Die 90 vorhandenen Zeitreihen einschließlich bestehender Berechnungen lieferten Beobachtungen. Keine Aussage über die heutige Marktlage oder Renditequalität.


## Priorisierte Aktienmärkte

| Markt | Original und Alternativen | Ergebnis der realen Abfrage |
|---|---|---|
| S&P 500 | S&P DJI, CME, TAIFEX einschließlich Katalog 11319 ungeklärt. TFX-Formular ohne entsprechenden Kontrakt. | Kein geeigneter Kurs. CFTC-Positionierung ist kein Kursersatz. |
| Nasdaq 100 | Nasdaq und TAIFEX ungeklärt. TFX Click Kabu 365 Q22 bis Q27. | Q22 ab 28.02.2022, 211 Abrechnungen. Q27 bis 11.12.2026. Keine bestätigte frühere Erweiterung. |
| Nikkei 225 | Nikkei und JPX ungeklärt. TFX NKY, N21 bis N27, Micro separat. | NKY vom 22.11.2010 bis 12.03.2021 mit 2.681 Abrechnungen. N21 beginnt bereits am 26.10.2020. N27 bis 11.12.2026. |

**Fonds nur als Rückfalloption** · C Fund ist ein USD-Anteilspreis mit wiederangelegten Erträgen und Kosten. Abweichungen durch Indexnachbildung, Cash, Gebühren und Bewertungsschluss sind möglich. Kein Price Return und keine exakte Total-Return-Reihe. TSP, SPY, QQQ und Nikkei-ETF bleiben wegen offener Rechte ungetestet. Ohne Ausschüttungs- und Splitdaten, Stichtag und Anteilsklasse wäre ein Vergleich auch methodisch unvollständig.

**Kontraktlogik** · Die [TFX-Handelsregeln](https://www.clickkabu365.jp/en/start/start02.html) verwenden japanische Handelstage einschließlich Nachtabschnitten und Sommerzeitregeln. Keine Umdeutung als Schlusskurs in New York oder Tokio. Die US-Indexreferenz lautet auf USD, die TFX-Abrechnung erfolgt in JPY nach Vertrag, die Indexnotiz in Punkten. Für Nikkei ist die Referenz japanisch. JPY-Gewinn und -Verlust hängt vom Multiplikator des jeweiligen Kontrakts ab. Micro getrennt halten. Ein Kursunterschied kann aus Basis, abweichender Uhrzeit oder Restlaufzeit entstehen.

Die täglichen Futures haben eigene Settlement-, Zins- und Dividendenfelder. Ein Preisverlauf ignoriert diese Zahlungsströme. Ein Kontorenditevergleich müsste Richtung, Multiplikator, Zins- und Dividendenäquivalente, Spread, Gebühren, Währung und Rollkosten berücksichtigen. Keine leeren Carry-Felder als Null angenommen. Die [TFX-Beschreibung](https://www.clickkabu365.jp/en/tr.html) ist keine zeitlich vollständige Spezifikationshistorie. Die folgenden Grenzen sind beobachtete Abrechnungen. Ein letzter Messwert belegt weder Reset- noch letzten handelbaren Tag. Der laufende Kontrakt kann über das Prüfdatum hinausreichen. Kein Rolltermin wurde erfunden.


| TFX-Code | Erste Abrechnung | Letzte im Test | Abrechnungen | Vollständige OHLC | Zinsfelder | Dividendenfelder |
|---|---|---|---:|---:|---:|---:|
| NKY | 2010-11-22 | 2021-03-12 | 2681 | 2667 | 1280 | 109 |
| N21 | 2020-10-26 | 2021-12-10 | 294 | 293 | 0 | 8 |
| N22 | 2021-09-13 | 2022-12-09 | 325 | 324 | 0 | 11 |
| N23 | 2022-09-12 | 2023-12-08 | 324 | 323 | 0 | 12 |
| N24 | 2023-09-11 | 2024-12-13 | 329 | 328 | 182 | 12 |
| N25 | 2024-09-16 | 2025-12-12 | 324 | 323 | 303 | 12 |
| N26 | 2025-09-15 | 2026-12-11 | 324 | 323 | 301 | 12 |
| N27 | 2026-09-14 | 2026-12-11 | 65 | 65 | 59 | 2 |
| Q22 | 2022-02-28 | 2022-12-19 | 211 | 208 | 192 | 93 |
| Q23 | 2022-09-12 | 2023-12-18 | 330 | 327 | 309 | 148 |
| Q24 | 2023-09-11 | 2024-12-23 | 335 | 331 | 312 | 165 |
| Q25 | 2024-09-16 | 2025-12-22 | 330 | 326 | 306 | 169 |
| Q26 | 2025-09-15 | 2026-12-11 | 324 | 323 | 301 | 169 |
| Q27 | 2026-09-14 | 2026-12-11 | 65 | 65 | 59 | 35 |

## Weitere empirische Befunde

| Bereich | Tatsächlicher Befund | Nutzungsgrenze |
|---|---|---|
| Liquidität | EZB M1/M2/M3 monatlich 01/1980–10/2026, je 562 Beobachtungen. Konsolidierte Bilanz 1.458 Wochen. BIS CBTA monatlich für JP, CN, GB und Euroraum. GLI für Kredit in USD, EUR und JPY an Nichtbanken. | Umrechnung, Splicing und Bruchbereinigung getrennt. Eurogebiet mit wechselnder Zusammensetzung. GLI bezeichnet Finanzierung, keine globale Geldmenge. |
| USA | Treasury-Kurven 2020–2026, TGA ab Oktober 2005, ON RRP ab Dezember 2020. GPO M2 ab November 2019. | H.6-Umgruppierung 2020. Zwei BIS-CBTA-Reihen durch Herkunftsprüfung verworfen. Keine belegte wöchentliche Fed-Gesamtbilanz, keine Net Liquidity. |
| Kredit | BIS DSR u. a. US-Privatsektor 1999 Q1–2026 Q2 mit 110 Quartalen. Kreditbestände, BIP-Quoten und Wachstum. FDIC-Quoten ab 2000 Q1. | Bevölkerung und Bankfusionen prüfen. Keine unterstellte Äquivalenz zu IG/HY-OAS. |
| Konjunktur | Eurostat EU27 Industrie, Bau, reale Umsätze, Wohnpreise, BIP und Erwerbslosigkeit. Kommissionssalden für Verbraucher, Industrie, Auftragslage, Beschäftigung und Preise. | Umfrage statt Ist-Umsatz bei Erwartungen. Keine nationalen US-Auftragseingänge oder OECD-CLI. |
| Arbeit, Inflation | US U3 ab 12/2019 mit einer Monatslücke, Payrolls 84 Monate. PCE und Kern-PCE als BEA-Preisindizes ab 1959. EU-HVPI in zwei Basen. Treasury-Breakevens. | Keine Verknüpfung der HVPI-Klassifikationen. Breakevens enthalten Liquiditäts- und Risikoprämien. Kein US-U6, kein CPI. |
| Gewinne | BEA NIPA mit nominalem und realem BIP, Unternehmensgewinnen und Steuern. A055RC ohne IVA und CCAdj, A551RC mit beiden Anpassungen. | Aggregierte US-Gewinne, keine EPS, Überraschungen, Forward-KGV oder Revisionen je Aktie. |
| Positionierung | CFTC TFF Futures Only, 13 Märkte × 11 Felder, darunter Dealer, Asset Manager, Leveraged Funds, sonstige Meldepflichtige, nicht Meldepflichtige und Open Interest. Vier Indexmärkte ab 13.06.2006 mit je 1.070 Wochen. BTC ab 10.04.2018. | Technologie hat nur 132 verwertbare Vierwochenänderungen. Keine Fortschreibung bei Meldelücken. Berichtstag vor Veröffentlichung. Keine echte Sektorrotation oder Aktienbreite. |
| BTC | Community-Archiv BTC-Preis 18.07.2010–23.05.2026 und API-Ergänzung um 204 Tage bis 13.12.2026. MVRV, Marktkapitalisierung, Ausgabe, Gebühren in BTC, Hashrate, Transaktionen, Adressen und zwei aggregierte Börsenflussfelder. | Zusatzfelder im Archiv teils deutlich veraltet. Der API-Nachlauf ergänzt nur drei Felder. Realized Price aus Preis/MVRV ist berechnet. Keine originäre Realized-Cap-Reihe im Test. Nur nichtkommerziell. |
| Rohstoffe und Devisen | TFX-ETF-Derivate auf Gold, Silber, Platin und Öl in JPY. 36 FX-Produktcodes inklusive Large und ausgelaufener Paare. USD/JPY ab Juli 2005. EZB USD und JPY je EUR ab 1999. BIS breite nominale und reale Wechselkursindizes. | ETF-Kosten, Währung und ggf. Rollverluste. Kein Kupfer und keine Spotpreisgleichheit. Der effektive Dollarindex der BIS ist kein ICE DXY. |
| Zinsderivate | TFX Euroyen und TONA inklusive Blöcken und Optionsfeldern. Stichproben 2022 Q1, 2023 Q2 und 2026 bis zum Prüftag. | Wechsel des Referenzzinses. Keine Verbindung über Regime hinweg. In den Optionsstichproben kein Handelsvolumen trotz Settlement. |
| Erststände und Prognosen | Mehrere GPO-Ausgaben mit abweichenden Beobachtungen, darunter sieben Änderungen bei M2 und sieben bei Payrolls. Ankündigungstermine separat. | Kein vollständiges Archiv erster Meldungen. Keine historisch belastbare externe Prognosedatenbank. |

**Eigene Berechnungen** · USD/JPY als JPY je EUR geteilt durch USD je EUR am gleichen Referenztag. 7.156 gemeinsame Beobachtungen. Kreditwachstum als 100 × (Bestand / Bestand im gleichen Vorjahresquartal − 1) nur bei positivem Nenner. CFTC und Bestandsberechnungen unverändert nach [Methoden](../../docs/methods-v081.md) und [V0.8.3](../../docs/v083/README.md). Keine Glättung von Datenlücken.


## Wie die Dateien zu lesen sind

`id` verbindet alle drei Tabellen. `rights` ist die Rechtsgrundlage unabhängig vom Befund `technical`. `source` enthält die Profil-IDs aller benötigten Eingänge. Keine Lese- oder Verarbeitungsberechtigung aus einem technischen Erfolg ableiten. Ausgefallene oder leere Felder können derselben erfolgreichen HTTP-Antwort entstammen. Bei `APPROVED` bleiben Quellenpflichten und fachliche Grenzen bestehen. Das Label ist keine Zusicherung lückenloser Kursgeschichte. `RESTRICTED` erfasst auch bedingt aussagekräftige Felder wie kurze Archive, mehrfach belegte Operationstage und zusätzliche BEA-Codes mit noch zu bestätigender Interpretation.

**Abdeckung** · Erste und letzte gültige Beobachtung im tatsächlichen Download bzw. im geprüften Ausschnitt der bestehenden Pipeline. Kein Nachweis der frühestmöglichen Veröffentlichung. D = Kalendertage, B = Geschäftstagsraster, W/M/Q = Woche/Monat/Quartal, E = Ankündigung. Periodenanfänge dienen als Schlüssel. `age_days` misst den Abstand zum 14.12.2026 in UTC, keine Freigabeverzögerung. US-Statistiken verwenden den veröffentlichten Berichtszeitraum, Treasury/NY den US-Geschäftstag, Krypto abgeschlossene UTC-Tage, Europa den amtlichen Referenztag und TFX den JST-Handelstag. Das Kalenderfenster ist zukunftsgerichtet und kein Backtest. Keine Synchronität allein aufgrund gleicher Datumszeichenketten unterstellen. Leeres Veröffentlichungsdatum bedeutet unbekannt. Kein Feld erhält einen fingierten Erststand.

**Qualität** · `http_or_error` zählt logische Abrufe nach eventuellem zulässigem Retry. Bei Bestandsadaptern steht 200 für erfolgreich gelesene reguläre Antworten. Abgefangene Weiterleitungen ohne bekannten HTTP-Code werden als Fehlerklasse geführt. Übertragungsgrößen und Laufzeit je Gruppe nur einmal je Lauf und Gruppe zählen. Beim DOL kam eine ergänzende PDF-Prüfung mit 540.169 Bytes hinzu. US-Basis und Zusatzfelder teilen dieselben Abrufe. `null` zählt fehlende numerische Felder im eingelesenen Raster, `invalid` ungültige Zahlen oder Datumsangaben, `dup` doppelte Termine pro Schlüssel, `bad` Verletzungen gesetzter Bereichsgrenzen. Diese Prüfungen beziehen sich bei Bestand auf die bereits validierte Serie. Rohzeilen können früher durch den Bestandsparser ausscheiden. `gaps` zählt unbelegte Rasterpunkte zwischen den gültigen Rändern einschließlich möglicher Feiertage, `maxgap` den größten Abstand in Tagen. Keine Fehlerbehauptung aus Feiertagen. `marked` zählt Providerkennzeichnungen, `break_info` vorhandene Bruchhinweise. Die GPO-Spalte `revisions` zählt abweichende Wiederbelegungen einschließlich Änderungen der Verfügbarkeit, keine vollständigen Vintage-Deltas.

**Statistik** · `flags` markiert bei mindestens zehn Punkten Differenzen mit Abstand vom Median über 8 × 1,4826 × MAD der Differenzen. Bei MAD null oder zu kurzer Reihe entfällt der Test. Keine Bereinigung oder Prognose. Leere Messfelder sind nicht anwendbar bzw. unbestimmt. CFTC-Positionen wurden auch gegen das gesamte Open Interest geprüft. Keine Überschreitung festgestellt. Die zusätzlichen ON-RRP-Felder enthalten neun wiederholte Tageszuordnungen. Die Prüfstatistik zählt den ersten Treffer pro Tag und markiert Konflikte. Der Bestandsadapter schließt mehrdeutige Tage aus.

**TFX** · `windows` enthält die Startdaten der Abruffenster. CFD 2010–2026 kalenderjährlich mit benachbarten Reset-Jahrgängen, FX 2005–2026, Zinsen höchstens drei Monate je Abruf. Abrechnung als Hauptfeld, bei Blockgeschäften Volumen. `field_counts` zählt numerisch belegte Zellen jeder Spalte. Nicht genannte Spalten im jeweiligen [Schema](exchange.py) haben keine numerische Belegung. `settlement_price` ist der Vortagesstand, `day_settlement_price` die aktuelle Abrechnung. `equivalent_rate`, `divident_equivalent` und `swap_point` sind die Feldkennungen der Börse. Menge und offene Positionen in Kontrakten, Optionen einschließlich Strike und Ausübungsfeldern, ohne Rückschluss auf Ausführbarkeit. Je Laufzeit, Optionsart, Strike und Stichprobenjahr getrennte Prüfung. Keine Aggregation der Preise über Laufzeiten. 161.173 vollständige OHLC-Balken. Genau ein USD/JPY-Balken verletzt Low ≤ min(Open, Close) ≤ max(Open, Close) ≤ High. Vor einer Verwendung isolieren. Nach Korrektur der FTSE-Familienkennung bleiben keine doppelten TFX-Schlüssel. 1.307 China-Beobachtungen werden separat gezählt.

## Testnachweise und Reproduktion

- [Indexrechte und Dokumentation](https://github.com/gitterhub0954/market-terminal/actions/runs/49260212929), [TFX-Datenbank und Tagesberichte](https://github.com/gitterhub0954/market-terminal/actions/runs/49261332726), [Formulargrenzen](https://github.com/gitterhub0954/market-terminal/actions/runs/49261786442), [CSV-Schema](https://github.com/gitterhub0954/market-terminal/actions/runs/49262405720).
- [Internationale Nutzungsregeln](https://github.com/gitterhub0954/market-terminal/actions/runs/49261695503), [ECB und Produktschlüssel](https://github.com/gitterhub0954/market-terminal/actions/runs/49262538535), [BIS-Nutzungsregeln](https://github.com/gitterhub0954/market-terminal/actions/runs/49263725560), [BIS-API](https://github.com/gitterhub0954/market-terminal/actions/runs/49263856093), [BIS-Felder](https://github.com/gitterhub0954/market-terminal/actions/runs/49264150726).
- Vorprüfungen mit [gekürzten Annotationszeilen](https://github.com/gitterhub0954/market-terminal/actions/runs/49261386169), [TFX-Zählerfehler](https://github.com/gitterhub0954/market-terminal/actions/runs/49262740825) und [vier ungeeigneten Eurostat-Filtern](https://github.com/gitterhub0954/market-terminal/actions/runs/49262912426) sind keine Erfolgsnachweise für diese Felder. [Dimensionsabgleich](https://github.com/gitterhub0954/market-terminal/actions/runs/49263248675) und [Nachtest](https://github.com/gitterhub0954/market-terminal/actions/runs/49263391978) lösten die EU-Abfragen.
- Maßgeblich sind der [Vierer-Lauf](https://github.com/gitterhub0954/market-terminal/actions/runs/49264772114) mit 326 Bestands- und US-Prüfungen, 25 europäischen und 108 BIS-Prüfungen sowie der [korrigierte TFX-Lauf](https://github.com/gitterhub0954/market-terminal/actions/runs/49265384281) mit 114 Prüfungen. Die frühere TFX-Messung wurde ersetzt. Zusammen 156 logische Aufrufe, rund 170 MB eingelesene Antworten, 133/60/30/112 Sekunden Messzeit für Bestand, Europa, BIS und TFX. Diese Summe enthält keine Rechercheläufe.
- [Wiederholung mit den finalen Prüfskripten](https://github.com/gitterhub0954/market-terminal/actions/runs/49266220396) für alle vier Bereiche. Die in den CSV-Dateien festgehaltenen Messungen bleiben separat nachvollziehbar.
- Bei zwei frühen Dokumentationsläufen gelangten durch einen Webseiten-Auszug einzelne TFX-Kurse in die Prüfprotokolle. Beide Läufe wurden entfernt und mit HTTP 404 nachgeprüft. Ein vorheriger Zugriff ist nicht auszuschließen. Die verbleibende Messpipeline gibt nur verdichtete Qualitätsmetadaten aus. Keine Kurswerte in den Ergebnisdateien.

Der [isolierte Workflow](../../.github/workflows/data-audit.yml) läuft nur bei Änderungen an den Prüfskripten auf dem Forschungsbranch im öffentlichen Originalrepository. Standard-Ubuntu, zehn Minuten je Job, nur Leserechte, keine gespeicherten Git-Zugangsdaten, keine Artefakte, keine Bereitstellung. 0 € Zusatzkosten. Die produktive Anwendung einschließlich Positivliste bleibt unangetastet.

Im Repository-Stamm liest `python3 -B research/data-audit/read_run.py 49264772114` mit der GitHub CLI die komprimierten JSON-Metadaten der Checks. Für TFX stattdessen die ID 49265384281 verwenden. Das setzt die Verfügbarkeit der GitHub-Annotationen voraus. Keine Rohdaten werden daraus rekonstruiert. Für eine neue zulässige Messung nach Rechteabgleich `python3 -B research/data-audit/audit.py` mit jeweils einem Argument `domestic`, `europe`, `bis` oder `exchange` und den vorhandenen Abhängigkeiten aus `requirements-fundamentals.txt` starten. Die TFX-Auswahl ist auf den Prüfstichtag fixiert. Andere Reihen können bei Wiederholung revidiert sein. Keine belastbare Aussage über ungeprüfte frühere Kontraktbedingungen, alle Länder, alle Anbieterfelder oder historische Veröffentlichungszeiten außerhalb dieser Stichproben.


## Praktische Einschränkungen der Messung

- Der aktuelle U3-Messpunkt liegt im November 2026. Die revidierbare Sahm-Näherung `u3gap` endet wegen des lückenhaften Vergleichsfensters bereits im September 2025. Nicht als aktuell behandeln. Ein ähnliches Problem besteht bei BTC-Archivfeldern wie `coin_FlowInExUSD` und `coin_FlowOutExUSD` mit letztem Datum 23.05.2026.
- Die BIS-IDs folgen dem Series-Schlüssel des jeweiligen Downloads. `WS_DSR` bezeichnet den Schuldendienst relativ zum Einkommen, `WS_GLI` die externe bzw. Fremdwährungsfinanzierung, `WS_TC` Kredite an Haushalte (H), nichtfinanzielle Unternehmen (N) und den privaten nichtfinanziellen Sektor (P). `3P` schließt die jeweiligen Inländer aus, `4T` benennt das ausgewählte Schwellenländeraggregat im GLI. `WS_CBTA` ist die von der BIS verkettete Zentralbankbilanz, `B` am Ende die bruchbereinigte und `N` die untransformierte Variante. `WS_CBPOL` ist der geldpolitische Referenzzins, `WS_EER` der breite effektive Wechselkurs und `WS_SPP` die Veränderung der Wohnimmobilienpreise. Fünf ausgewählte Wirtschaftsräume, je nach Reihe und tatsächlicher Verfügbarkeit US, JP, CN, GB und XM. Kein globaler Vollzensus.
- Weder eine Meldung mit Nullvolumen noch ein offizieller Abrechnungspreis garantiert Ausführbarkeit. FX weist Swap-Punkte separat aus. Vor einem Renditetest fehlen insbesondere zeitabhängige Multiplikatoren, vollständige Handelskalender, genaue historische Reset-Regeln, Margin-Annahmen und unabhängige Originalindizes für einen Basisvergleich. Keine empirische Proxygüte ausgewiesen.
- Einige Vorprüfungen beschränken sich auf den dokumentierten Nutzungsumfang und Hinweise auf Drittmaterial. Wo keine eindeutige Erlaubnis vorlag, endete die Prüfung vor dem Datenabruf. Insbesondere externe Börsen, Prognosearchive und Fondsveröffentlichungen sind damit nicht abschließend über sämtliche möglichen Anbieter bewertet.

Mit `python3 -B research/data-audit/verify.py` lassen sich Vollständigkeit des Bestands, Schlüssel, Status, lokale Links und die Trennung gesperrter Wege prüfen. `--github` vergleicht zusätzlich Zeitgrenzen, Stichprobengrößen, Frequenzen, Einheiten und Qualitätsmerkmale mit den verlinkten GitHub-Checks. Es werden dabei keine Marktquellen kontaktiert.

## Wiederholbarkeit

Die [erste Wiederholung](https://github.com/gitterhub0954/market-terminal/actions/runs/49266220396/attempts/1) erfasste drei Bereiche erfolgreich. Bei der BIS trat beim EER-Download nach rund 32 Sekunden ein Timeout auf. Der [gezielt wiederholte BIS-Job](https://github.com/gitterhub0954/market-terminal/actions/runs/49266220396/attempts/2) lieferte alle 108 Befunde. Die Spalten `recheck` und `recheck_note` des Qualitätsberichts beziehen sich auf diese Wiederholung. Bei 569 von 573 Objekten stimmten die Reihenmetadaten überein. Das ist kein Vergleich einzelner Kurse oder Datenrevisionen.

**Ausnahme DOL** · Der ETA-Abruf lieferte in der Basismessung 517.726 Bytes, in der Wiederholung trotz HTTP 200 nur 127 Bytes und keine verwendbare Historie. Die zugelassene PDF-Quelle lieferte unverändert 540.169 Bytes. Erst- und Folgeanträge fielen von 1.406 bzw. 1.405 auf jeweils drei Beobachtungen ab 21. bzw. 14.11.2026. Die Vierwochenmittel fielen von 1.403 bzw. 1.402 auf null. Die Basismessung bleibt in der Abdeckung erhalten. Der Status aller vier Reihen ist aufgrund der unzuverlässigen historischen Verfügbarkeit RESTRICTED. Keine Fortschreibung und keine Rekonstruktion aus älteren Veröffentlichungen. Auch bei grünen Jobstatus bleiben Einzelbefunde maßgebend.
