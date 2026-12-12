# Quellenprüfung · 12. Dezember 2026

## Geltungsbereich

Die [maschinenlesbare Registrierung](../sources.py) enthält je Anbieter und Rechtegruppe Originalinhaber, URLs, Bedingungen, Stand, Kosten, Abrufgrenzen, Quellenangabe und getrennte Freigaben für Abruf, Speicherung, Verarbeitung, Ableitungen, Veröffentlichung, Direktanzeige und Einbettung. Die Zuordnung zu den einzelnen Serien steht in `DEFINITIONS`, `JOBS`, `DERIVED`, `SOURCES` und im [Indikatorenverzeichnis](../quality.js). Ein fehlender Lizenzlink bei gesperrten Kandidaten bedeutet, dass keine einschlägige Freigabe ermittelt wurde. Das Prüfdatum bezeichnet auch erfolglose Klärungsversuche. Die Freigabe bezieht sich ausschließlich auf das hier beschriebene nichtkommerzielle Projekt. Sie ist keine juristische Garantie.

- **Approved** umfasst die benannten amtlichen Treasury-, BEA- und CFTC-Aggregate und deren Auswertung.
- **Restricted** erfordert die registrierte Nutzungsform. Die Rechte der Plattform ersetzen keine Erlaubnis für Drittinhalte.
- **Unclear** umfasst unsichere Ursprungslizenzen und nicht verifizierbare Bedingungen.
- **Prohibited** umfasst untersagte Veröffentlichungen ohne erforderliche schriftliche Zustimmung.

## Korrektur des Abrufwegs

Am 12. Dezember 2026 wurde die vollständige [Legal-Seite](https://fred.stlouisfed.org/legal/) abgerufen und mit Blick auf die konkrete Verarbeitung geprüft ([Prüflauf](https://github.com/gitterhub0954/market-terminal/actions/runs/49011361752)). Der Geltungsbereich der FRED Services umfasst ALFRED. Neben den allgemeinen Nutzungs- und Drittanbieterregeln gelten eigene API-Vorgaben. **Additional Terms of Use for the FRED API, Prohibitions (l)** untersagen die Nutzung der API im Zusammenhang mit Speicherung, Caching oder Archivierung, die Bereitstellung so aufbewahrter Teile an Dritte und die Aufnahme in Datenbanken, Sammlungen oder andere Medien. Auch Beschränkungen etwa zu KI und Massendownloads sind separat zu beachten. Gemeinfreiheit, persönliche Nutzung und Quellenangabe heben diese Beschränkungen des Abrufwegs nicht auf. Es liegt keine individuelle Freigabe vor.

Die Registrierung sperrt beide Dienste für alle Operationen. Die öffentliche Anwendung enthält nur den Rechtshinweis als externes Prüfziel. Keine Metadatenabfrage, alternativen Endpunkte, FRED-Symbole, CSV-Übernahme aus FRED, Bildinterpretation oder Browserabrufe. Die lokale Dateiansicht akzeptiert nur das eigene Spaltenschema mit DATE und ist vollständig vom Snapshot getrennt. Der Nutzer muss für eigene Daten selbst die Rechte besitzen. Die Herkunft einer umbenannten Fremddatei lässt sich technisch nicht feststellen.

Der Builder erhält keinen Schlüssel, folgt keinen Weiterleitungen und prüft vor jeder Netzoperation die freigegebenen Wege. Ein technischer Wiederholungsversuch, bei 429 Host-Sperre im Lauf. Direkte Abrufe werden im Speicher verarbeitet. Es gibt keinen Restore alter Dateien, keinen Actions-Cache und keinen separaten Upload von Beobachtungen. Die aktuellen Treasury- und BEA-Dateien werden je Build neu gelesen. Diese Mehrarbeit vermeidet eine Übernahme von Altbeständen. Erzeuger und Browser prüfen Schema, zuständigen Auftrag und freigegebene Abhängigkeiten. Der Builder berechnet abgeleitete Reihen vor der Ausgabe erneut. Ein Herkunftsvermerk dokumentiert den Codepfad und ist keine kryptografische Bestätigung des Anbieters.

## Freigaben und Sperren

| Datenweg | Entscheidung und Beleg |
| --- | --- |
| FRED / ALFRED | Prohibited für dieses Projekt, auch bei staatlichen Ursprungsreihen. Siehe Vertragsprüfung oben. |
| US Treasury | Approved ausschließlich für eigene amtliche Zahlen der täglichen [nominalen](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=2026) und [realen](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_real_yield_curve&field_tdr_date_value=2026) Treasury-Kurven. Offizieller maschinenlesbarer Jahresdownload ohne Anmeldung. [17 USC §105](https://www.law.cornell.edu/uscode/text/17/105), eigene Bundesstatistik. Keine Übertragung von Bedingungen anderer Portale wie FiscalData. Keine Drittanbieterpreise oder Grafiken. |
| BEA | Approved ausschließlich für die originalen NIPA-Aggregate nach §105 aus dem [Open-Data-Angebot](https://www.bea.gov/open-data), [Monatsdatei](https://apps.bea.gov/national/Release/TXT/NipaDataM.txt) und [Quartalsdatei](https://apps.bea.gov/national/Release/TXT/NipaDataQ.txt). [Zitation und fehlende Billigung](https://www.bea.gov/help/guidelines-for-citing-bea), [Veröffentlichungsregeln](https://www.bea.gov/about/policies-and-information/data-dissemination). Kein registrierungspflichtiger API-Weg. |
| Federal Reserve Board | [Nutzungshinweise](https://www.federalreserve.gov/disclaimer.htm). Offizielle H.4.1-/H.10-Downloads und H.15-Zugang lieferten 403. Keine Umgehung. Kein freigegebener Ersatz für wöchentliche Bilanz, Treasury-Konto, Wechselkurse, Commercial Paper oder historische Erststände für SLOOS und Zahlungsverzug. Keine Ableitung aus einer aktuell revidierten Quartalsreihe. |
| BLS | Die Bundesreihe LNS14000000 ist technisch erreichbar. Die [API-Bedingungen](https://www.bls.gov/developers/termsOfService.htm) waren nicht verifizierbar (403). Allgemeine DOL-Hinweise allein genügen nicht. Arbeitslosenquote deaktiviert. |
| Department of Labor | [Hinweise zu amtlichen Bundeswerken und Fremdinhalten](https://www.dol.gov/general/aboutdol/copyright). [ETA-Downloads](https://oui.doleta.gov/unemploy/DataDownloads.asp) enthalten State-Daten. Für die landesweite saisonbereinigte Reihe ist kein belastbarer automatischer Direktweg bestätigt. Keine Summierung als Ersatz, keine Übernahme aus Reports. |
| New York Fed | [Permissible Use und Conditions](https://www.newyorkfed.org/privacy/termsofuse) erlauben automatisierte Abfragen, Aufbewahrung, Verarbeitung und Verteilung unter Auflagen. Originaltitel, Copyright, unveränderte Bedingungen, eigene Änderungen beschriftet. Direkte [Markets API](https://markets.newyorkfed.org/static/docs/markets-api.html). |
| CFTC | [TFF-API](https://publicreporting.cftc.gov/d/gpe5-46if), amtliche Aggregate nach §105, [Socrata-Limits](https://dev.socrata.com/docs/app-tokens.html). Es werden keine Indexkurse der Futures-Anbieter bezogen. |
| Coin Metrics | [Archiv](https://github.com/coinmetrics/data#license) und [Community API](https://docs.coinmetrics.io/packages/coin-metrics-community-data) separat auf [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) geprüft. Namensnennung und Kennzeichnung eigener Änderungen. Nur öffentliche Community-Daten. |
| Alternative.me | [API Rules](https://alternative.me/crypto/fear-and-greed-index/#api) für den vom Anbieter berechneten Crypto-Index. Nur Anzeige im Browser mit benachbarter Attribution. Kein dauerhaftes Archiv, eigener Teilscore oder Download der Bestandteile. Der alte Zusatzrang und die eigenen Deltas entfallen. |
| TradingView | [Widget-Angebot](https://www.tradingview.com/widget/) und [Policies §§3–4](https://www.tradingview.com/policies/). Nur Originaleinbettung mit Attribution unter Kontrolle des Anbieters, einschließlich der Freigabe durch den jeweiligen Börsen- oder Indexpartner. Kein Auslesen, Nachzeichnen, Speichern, Modellinput oder Bildschirmdatenimport. Die Einzelinstrumente haben keine eigene Datenfreigabe. |
| GitHub | Ausschließlich eigene öffentliche Laufmetadaten und bestehende Infrastruktur. Keine fremden Marktdaten über Actions. Bei fehlender Bestätigung bleibt die Uhrzeit unbekannt. Die Browser senden bei externen Anzeigen technische Verbindungsdaten. |
| Chicago Fed NFCI einschließlich Risk, Credit und Leverage | [Legal Notices](https://www.chicagofed.org/utilities/legal-notices) verlangen für die Weiterverteilung eine gesonderte Erlaubnis. Die Erlaubnis zur Reproduktion eigener schriftlicher Materialien reicht dafür nicht. |
| Sahm und Brent | Eigenständige Fremdrechte am Echtzeitindikator und [Drittinhalte bei EIA](https://www.eia.gov/about/copyrights_reuse.php) nicht ausreichend geklärt. Beide FRED-Datenwege gesperrt. |
| Shiller / DataHub | [PDDL der Zusammenstellung](https://github.com/datasets/s-and-p-500#license) klärt die Ursprungslizenz nicht. Auch der direkte Browserabruf entfällt. |
| Damodaran / NYU | [Usage Rules](https://pages.stern.nyu.edu/adamodar/New_Home_Page/datahistory.html#rules) für Finanzanalysen klären automatisierten öffentlichen Weitervertrieb von Aggregaten kommerzieller Datenlieferanten nicht. ERP, Bewertungs- und Sektorpfad gesperrt. |
| SPF | [Appropriate Use](https://www.philadelphiafed.org/about-us/privacy-notice) sichert das öffentliche Archiv und die Bearbeitung des Teilnehmerpanels nicht hinreichend ab. Keine Prognosen daraus. |
| Weitere Quellen | CRSP-basiertes [French-Angebot](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) mit Copyright und ohne ermittelte Weiterverteilungsfreigabe. EBP mit Unternehmensanleihen aus Drittquellen und ungesicherten Veröffentlichungsvintages. Fed Financial Accounts liefern keine täglichen Aktienportfolios. SEC-Entwicklerseiten und einzelne Lizenzseiten u. a. ICE und iShares waren nicht zugänglich. Keine alternativen Zugriffswege auf gesperrte Daten. |

Prüfprotokolle zu [Erreichbarkeit](https://github.com/gitterhub0954/market-terminal/actions/runs/49011461451), [Dateiformaten](https://github.com/gitterhub0954/market-terminal/actions/runs/49011567690), [BEA-Identitäten](https://github.com/gitterhub0954/market-terminal/actions/runs/49012127183) und [NY-Fed-Bedingungen](https://github.com/gitterhub0954/market-terminal/actions/runs/48995906001). Für die öffentlichen Direktdateien wurde kein garantiertes Kontingent oder SLA ermittelt. Es gibt keine kostenpflichtige Ausweichroute.

## Entscheidungsverzeichnis

A bezeichnet integrierte Originalbeobachtungen, B eine eigene Antwort auf die genannte wirtschaftliche Frage, C ausschließlich die externe Anzeige und D eine offene Lücke. C bestätigt keine Kurse. Die Einordnung gilt für die konkrete Kennzahl.

| Kennzahl | Weg | Ergebnis |
| --- | --- | --- |
| EFFR, Overnight Reverse Repo, Treasury-Kurven, NIPA | A | Originalquellen, Stand revidierbar |
| VIX und VIX-Indexlaufzeiten 9T, 30T, 3M, 6M | C | Cboe über TradingView. Futures-Kurve bleibt D |
| MOVE | C | Externe Anzeige. Eigene realisierte Zinsvolatilität unter B misst eine andere Größe |
| High Yield OAS / Investment Grade OAS | D | Frühere FRED-Widgets entfernt. Eigene Weitergabe gesperrt |
| CCC minus B | D | Beide früheren Einzelkurven entfernt |
| Put/Call | C | Externes Symbol, keine Auswertung |
| AAII Bull/Bear, NAAIM Exposure, CNN | D | Keine gesicherte Weitergabe. Die CFTC befragt keine Haushalte oder Anlageberater |
| Smart/Dumb Money | B | Institutionelle und nicht meldepflichtige Positionen. Original-Confidence bleibt D |
| Risk Appetite – Futures Positioning | B | Zwei CFTC-Komponenten mit Überschneidung zum Positioning Composite |
| Struktureller Kreditstress, quartalsweise | D | Kein gesicherter Zeitpunkt der Erstveröffentlichungen, Modell deaktiviert |
| Aktien über MA50 und MA200 | C | Externe Symbole, keine eigene Mitgliederhistorie |
| Kursbreite, A/D, Hochs/Tiefs, Branchenrenditen, Leadership | D | Kein freies vollständiges Tagesuniversum. Die vier CFTC-Kontrakte messen nur Positionsbreite |
| Small/Large, Equal Weight, defensiv/zyklisch, HYG/LQD | C | ETF-Kursvergleiche, kein selbst berechneter Total Return |
| S&P 500 und Nasdaq 100 Forward-KGV, Trailing-KGV, Forward EPS | D | Anbieterrechte, Divisoren und zeitlich konsistente Konsenshistorien ungeklärt |
| Analystenrevisionen, Überraschungen, Sektorbewertungen | D | Kein zugelassenes Panel. FactSet, S&P Global, Yardeni, State Street und Invesco liefern keine belegte freie gemeinsame Lösung |
| Bitcoin-ETF-Flüsse und kumulierte Flüsse | D | Kein durchgängig zulässiger historischer Bestand mit Anteilsmengen, Splitfaktoren, NAV, Währung und Fondslebenszyklen. SEC-Filings sind nicht durchgehend amtliche Werke. Änderungen des Fondsvermögens enthalten Kursbewegungen |
| Gewinnentwicklung der US-Gesamtwirtschaft | B | BEA-Istwerte mit und ohne Anpassungen, keine Index- oder Prognosekomponente |

## Bestehende Veröffentlichungen

**Die produktive V0.8 kann bis zur Bereinigung weiterhin betroffen sein.** [Inventar und konkrete Maßnahmen](cleanup-v081.md). Weder Live-Version noch Historie wurden mit diesem PR bereinigt.
