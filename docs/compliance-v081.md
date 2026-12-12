# Quellenprüfung · 12. Dezember 2026

## Geltungsbereich

Die [maschinenlesbare Registrierung](../sources.py) enthält je Anbieter und Rechtegruppe Originalinhaber, URLs, Bedingungen, Stand, Kosten, Abrufgrenzen, Quellenangabe und getrennte Freigaben für Abruf, Speicherung, Verarbeitung, Ableitungen, Veröffentlichung, Direktanzeige und Einbettung. Die Zuordnung zu den einzelnen Serien steht in `FED`, `SOURCES` und im [Indikatorenverzeichnis](../quality.js). Ein fehlender Lizenzlink bei gesperrten Kandidaten bedeutet, dass keine einschlägige Freigabe ermittelt wurde. Das Prüfdatum bezeichnet auch erfolglose Klärungsversuche. Die Freigabe bezieht sich ausschließlich auf das hier beschriebene nichtkommerzielle Projekt. Sie ist keine juristische Garantie.

- **Approved** umfasst die benannten amtlichen CFTC-Aggregate und deren Auswertung.
- **Restricted** erfordert die registrierte Nutzungsform. Die Rechte der Plattform ersetzen keine Erlaubnis für Drittinhalte.
- **Unclear** umfasst unsichere Ursprungslizenzen und nicht verifizierbare Bedingungen.
- **Prohibited** umfasst untersagte Veröffentlichungen ohne erforderliche schriftliche Zustimmung.

Der Build verweigert ungeprüfte Hosts, fremde FRED-IDs, Weiterleitungen und Ausgaben außerhalb des Schemas. Die FRED-API prüft zuerst ID, Originaleinheit, Frequenz und Copyright-Vermerke. Das Archiv für Monat und Quartal gilt maximal 20 h, für wöchentliche Abrufe 10 h. Der Actions-Cache auf main ist nach Code- und Richtlinienstand getrennt. Es gibt höchstens einen technischen Wiederholungsversuch je Anfrage. HTTP 429 sperrt weitere Anfragen an den Host im Lauf. Bei fehlenden Daten werden keine früheren Marktwerte als neue Werte übernommen. Zugangsdaten stehen weder in Browseranfragen noch in Fehlermeldungen.

## Freigaben und Sperren

| Datenweg | Entscheidung und Beleg |
| --- | --- |
| FRED / ALFRED | [API Terms](https://fred.stlouisfed.org/docs/api/terms_of_use.html) und [Legal](https://fred.stlouisfed.org/legal/). Nur ausdrücklich registrierte Bundesstatistik. Persönliche Nutzung, Link, Hinweis auf fehlende Billigung und Quellenbezug. Keine Drittanbieterarchive, Grafiken, KI-Nutzung oder Ersetzung des Dienstes. |
| US Treasury, Federal Reserve Board, BEA, BLS und DOL | Amtliche eigene Statistik nach [17 USC $105](https://www.law.cornell.edu/uscode/text/17/105), [Board](https://www.federalreserve.gov/disclaimer.htm) und [DOL](https://www.dol.gov/general/aboutdol/copyright). H.15, H.10, H.4.1, CP-Aggregate, SLOOS, Kreditverzug, Arbeitsmarkt und NIPA. Kein Zugriff auf geschützte Einzeltransaktionen oder Fremdgrafiken. |
| New York Fed | [Permissible Use und Conditions](https://www.newyorkfed.org/privacy/termsofuse) erlauben automatisierte Abfragen, Aufbewahrung, Verarbeitung und Verteilung unter Auflagen. Originaltitel, Copyright, unveränderte Bedingungen, eigene Änderungen beschriftet. Direkte [Markets API](https://markets.newyorkfed.org/static/docs/markets-api.html). |
| CFTC | [TFF-API](https://publicreporting.cftc.gov/d/gpe5-46if), amtliche Aggregate nach $105, [Socrata-Limits](https://dev.socrata.com/docs/app-tokens.html). Es werden keine Indexkurse der Futures-Anbieter bezogen. |
| Coin Metrics | [Archiv](https://github.com/coinmetrics/data#license) und [Community API](https://docs.coinmetrics.io/packages/coin-metrics-community-data) separat auf [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) geprüft. Namensnennung und Kennzeichnung eigener Änderungen. Nur öffentliche Community-Daten. |
| Alternative.me | [API Rules](https://alternative.me/crypto/fear-and-greed-index/#api) für den vom Anbieter berechneten Crypto-Index. Nur Anzeige im Browser mit benachbarter Attribution. Kein dauerhaftes Archiv, eigener Teilscore oder Download der Bestandteile. Der alte Zusatzrang und die eigenen Deltas entfallen. |
| TradingView | [Widget-Angebot](https://www.tradingview.com/widget/) und [Policies $$3–4](https://www.tradingview.com/policies/). Nur Originaleinbettung mit Attribution unter Kontrolle des Anbieters, einschließlich der Freigabe durch den jeweiligen Börsen- oder Indexpartner. Kein Auslesen, Nachzeichnen, Speichern, Modellinput oder Bildschirmdatenimport. Die Einzelinstrumente haben keine eigene Datenfreigabe. |
| GitHub | Ausschließlich eigene öffentliche Laufmetadaten und bestehende Infrastruktur. Keine fremden Marktdaten über Actions. Bei fehlender Bestätigung bleibt die Uhrzeit unbekannt. Die Browser senden bei externen Anzeigen technische Verbindungsdaten. |
| Chicago Fed NFCI einschließlich Risk, Credit und Leverage | [Legal Notices](https://www.chicagofed.org/utilities/legal-notices) verlangen für die Weiterverteilung eine gesonderte Erlaubnis. Die Erlaubnis zur Reproduktion eigener schriftlicher Materialien reicht dafür nicht. |
| Sahm und Brent | Eigenständige Fremdrechte am Echtzeitindikator und [Drittinhalte bei EIA](https://www.eia.gov/about/copyrights_reuse.php) nicht ausreichend geklärt. Beide FRED-Datenwege gesperrt. |
| Shiller / DataHub | [PDDL der Zusammenstellung](https://github.com/datasets/s-and-p-500#license) klärt die Ursprungslizenz nicht. Auch der direkte Browserabruf entfällt. |
| Damodaran / NYU | [Usage Rules](https://pages.stern.nyu.edu/adamodar/New_Home_Page/datahistory.html#rules) für Finanzanalysen klären automatisierten öffentlichen Weitervertrieb von Aggregaten kommerzieller Datenlieferanten nicht. ERP, Bewertungs- und Sektorpfad gesperrt. |
| SPF | [Appropriate Use](https://www.philadelphiafed.org/about-us/privacy-notice) sichert das öffentliche Archiv und die Bearbeitung des Teilnehmerpanels nicht hinreichend ab. Keine Prognosen daraus. |
| Weitere Quellen | CRSP-basiertes [French-Angebot](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) mit Copyright und ohne ermittelte Weiterverteilungsfreigabe. EBP mit Unternehmensanleihen aus Drittquellen und ungesicherten Veröffentlichungsvintages. Fed Financial Accounts liefern keine täglichen Aktienportfolios. SEC-Entwicklerseiten und einzelne Lizenzseiten u. a. ICE und iShares waren nicht zugänglich. Keine alternativen Zugriffswege auf gesperrte Daten. |

Die Lizenzprüfung umfasste auch die [API- und Rechtsquellen](https://github.com/gitterhub0954/market-terminal/actions/runs/48995597714), [ergänzende Bedingungen](https://github.com/gitterhub0954/market-terminal/actions/runs/48995666678), [FRED-Definitionen](https://github.com/gitterhub0954/market-terminal/actions/runs/48995740902), [NY-Fed-Bedingungen](https://github.com/gitterhub0954/market-terminal/actions/runs/48995906001) und [Community-Lizenz](https://github.com/gitterhub0954/market-terminal/actions/runs/48996707876). Beim letzten genannten Prüflauf scheiterte die getrennte ON-RRP-Validierung an mehrfachen Terminen. Die [erneute Prüfung](https://github.com/gitterhub0954/market-terminal/actions/runs/48996904132) schließt diese Tage aus.

## Entscheidungsverzeichnis

A bezeichnet integrierte Originalbeobachtungen, B eine eigene Antwort auf die genannte wirtschaftliche Frage, C ausschließlich die externe Anzeige und D eine offene Lücke. C bestätigt keine Kurse. Die Einordnung gilt für die konkrete Kennzahl.

| Kennzahl | Weg | Ergebnis |
| --- | --- | --- |
| EFFR, Overnight Reverse Repo, fünfjähriger Realzins, SLOOS, Verzugsquote, CPATAX | A | Amtliche Serien und archivierte Stände |
| VIX und VIX-Indexlaufzeiten 9T, 30T, 3M, 6M | C | Cboe über TradingView. Futures-Kurve bleibt D |
| MOVE | C | Externe Anzeige. Eigene realisierte Zinsvolatilität unter B misst eine andere Größe |
| High Yield OAS / Investment Grade OAS | C | Nur Originaleinbettung, zugrunde liegende ICE-Serien gesperrt |
| CCC minus B | D | Zwei externe Kurven ergeben keine eigene Differenz |
| Put/Call | C | Externes Symbol, keine Auswertung |
| AAII Bull/Bear, NAAIM Exposure, CNN | D | Keine gesicherte Weitergabe. Die CFTC befragt keine Haushalte oder Anlageberater |
| Smart/Dumb Money | B | Institutionelle und nicht meldepflichtige Positionen. Original-Confidence bleibt D |
| Risikobereitschaft / Kreditstress | B | Zwei getrennte Modelle ohne geschützte Indexdaten |
| Aktien über MA50 und MA200 | C | Externe Symbole, keine eigene Mitgliederhistorie |
| Kursbreite, A/D, Hochs/Tiefs, Branchenrenditen, Leadership | D | Kein freies vollständiges Tagesuniversum. Die vier CFTC-Kontrakte messen nur Positionsbreite |
| Small/Large, Equal Weight, defensiv/zyklisch, HYG/LQD | C | ETF-Kursvergleiche, kein selbst berechneter Total Return |
| S&P 500 und Nasdaq 100 Forward-KGV, Trailing-KGV, Forward EPS | D | Anbieterrechte, Divisoren und zeitlich konsistente Konsenshistorien ungeklärt |
| Analystenrevisionen, Überraschungen, Sektorbewertungen | D | Kein zugelassenes Panel. FactSet, S&P Global, Yardeni, State Street und Invesco liefern keine belegte freie gemeinsame Lösung |
| Bitcoin-ETF-Flüsse und kumulierte Flüsse | D | Kein durchgängig zulässiger historischer Bestand mit Anteilsmengen, Splitfaktoren, NAV, Währung und Fondslebenszyklen. SEC-Filings sind nicht durchgehend amtliche Werke. Änderungen des Fondsvermögens enthalten Kursbewegungen |
| Gewinnentwicklung der US-Gesamtwirtschaft | B | BEA-Istwerte mit und ohne Anpassungen, keine Index- oder Prognosekomponente |

## Bestehende Veröffentlichungen

Geprüft wurden der aktuelle Git-Bestand und historische Dateinamen, frühere HTML-Stände, Veröffentlichungsworkflow, Pages-Metadaten und Artefaktverzeichnis. In der Git-Historie fanden sich keine versionierten Markt-CSV- oder Snapshot-JSON-Dateien. Die älteren Bitcoin-Abbildungen stammen aus dem lizenzierten Archiv, die übrigen früheren Testabbildungen sind als Simulation dokumentiert. Die alte Shiller-Datei wurde im Browser verarbeitet. Frühere Pages-Builds konnten dagegen NFCI, NYU- und SPF-Auswertungen, Brent und Sahm in `data.json` und Screenshots sowie Auszüge in Diagnoseprotokollen enthalten.

Beim ersten Inventar waren 19 Pages-Artefakte, 17 Snapshot-Bildpakete und 36 Simulationspakete in den letzten 100 Einträgen sichtbar. Die Prüfung umfasst Metadaten und erzeugenden Code. Der direkte Blob-Download war gesperrt. Es liegt keine vollständige inhaltliche Prüfung jedes früheren ZIP oder jeder externen Kopie vor.

**Offene Bereinigung.** Der produktive Stand bleibt bis zu einer autorisierten Veröffentlichung unverändert. V0.8 kann bis dahin weiterhin die inzwischen gesperrten Quellen laden. Nach Freigabe die neue Positivliste veröffentlichen, alte Pages-Caches kontrollieren, ältere Artefakte und öffentliche Protokolle mit Fremdinhalten auslaufen lassen oder gezielt nach Freigabe entfernen. Vor einer erneuten Ausführung historischer Workflows deren Datenzugriffe prüfen. Keine alte Veröffentlichung, kein Protokoll und keine Git-Historie wurde gelöscht oder umgeschrieben.
