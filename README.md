# Market Intelligence · V0.8.8

Persönliches, nichtkommerzielles Decision Dashboard für Tagesanalysen und wöchentliche Strategieentscheidungen. Zeitverzögerte Daten, keine persönlichen Finanzdaten, Orders oder Handelssignale.

**Overview** trennt Aktien und Krypto. **Global Macro** liefert den gemeinsamen Kontext. Unter **Equities** beginnt die Analyse mit dem CFTC-Rangspread, unter **Crypto** mit Bitcoin und den On-Chain-Daten. **Research** enthält den Market Regime Score und Data Quality. **Strategy** vergleicht Aktien und Bitcoin für eine Woche sowie einen, sechs und zwölf Monate. Der Schwerpunkt liegt auf sechs Monaten. Fakten lassen sich im Chart nachprüfen. Die Szenarien bleiben unvalidierte Hypothesen. [Methodik](DECISIONS.md) · [Roadmap](ROADMAP.md)

**Theses** erfasst eigene Notizen zu Analystenaussagen. „Fenofolio“ füllt nur den Namen aus. Gib Quelle, Datum, These, Prognose, Anlageklasse und Horizont an. „Neu beurteilen“ ergänzt eine begründete Version. Frühere Einschätzungen bleiben aufklappbar. Nur das aktuelle Urteil erhält die heutigen Strategy-Vergleiche. Keine Videoanalyse.

Die Einträge liegen unverschlüsselt in IndexedDB im jeweiligen Browserprofil. Keine Synchronisation oder Sicherung im Repository. Andere Nutzer desselben Profils und Skripte derselben Webherkunft können darauf zugreifen. Beim Löschen der Websitedaten gehen die Einträge verloren.

**TradingView** lässt sich im selben Fenster vergrößern. „Schließen“ bringt den Chart in seine vorherige Größe zurück. Das Terminal liest keine Widget-Werte aus.

**Calendar** zeigt die nächsten 30 Tage in Wiener Zeit. Overview priorisiert Zinsentscheidung, US-Inflation und Arbeitsmarktbericht vor BIP und der Inflationsschnellschätzung. Bei Gleichstand zählt der frühere Termin. [Vier freigegebene Kalender](sources.py) liefern nur Termindaten. Die Zuordnung zu Märkten und die Erklärungen stammen vom Terminal. Ein Build erfasst 33 Tage als Puffer. Nach 48 Stunden blendet die Seite den Kalender bis zur Aktualisierung aus. [Abdeckung](BACKLOG.md)

Der Build versieht JavaScript und CSS in beiden HTML-Seiten mit inhaltsabhängigen URLs und SHA-256-Integritätsprüfungen.

**Vor dem Merge beachten** · Die produktive V0.8 kann bis zur Bereinigung weiterhin betroffen sein. Die Entwicklungsversion sperrt alle FRED- und ALFRED-Datenwege. [Bereinigungsplan, betroffene Dateien und Lauf-IDs](docs/cleanup-v081.md).

## V0.8.4 · Empirische Validierung

[Ergebnisse und Offline-Reproduktion](research/v084/README.md) · [Prüfplan](research/v084/PLAN.md) · [99 Modellvergleiche](research/v084/results.csv). Die Studie ist vom Dashboard V0.8.3 getrennt.

## V0.8.3 · Data Recovery & Macro Expansion

[Ergebnisse, Methoden, Quellennachweise, Datenstände und Screenshots](docs/v083/README.md) · [Positivliste](sources.py)

- **Macro** ergänzt die Wochenmeldungen um sieben monatliche Reihen der US-Arbeitsmarktstatistik aus den amtlichen Economic Indicators. U6 bleibt offen. Eine Lücke im Oktober 2025 unterbricht die Sahm-Näherung.
- **Liquidity** trennt die nominale US-Geldmenge M2, ihre Kaufkraft auf Basis des PCE-Gesamtpreisindex und die Wachstumsraten von den Zentralbankkomponenten. Ohne die Fed-Bilanz bleibt Net Liquidity aus.
- **Credit** vergleicht besicherte und unbesicherte Tagesgeldsätze sowie die Streuung der Repo-Konditionen. Kein neuer Composite. Die Modellabdeckung steht an erster Stelle und beträgt höchstens 15 %.
- **Data Quality** weist den Ausgabemonat der CEA-Tabellen, Abhängigkeiten und lückenhafte Berechnungen aus. Der Direktzugang zu BLS und Board bleibt getrennt gesperrt. Kein Import alter Datenstände.

Geprüft wird in einem isolierten Branch ohne Veröffentlichung. Die Produktionsautomatik bleibt deaktiviert. Die Löschung von Altartefakten belegt keine Stilllegung eines früheren Pages-Deployments.

## Rückblick auf V0.8.2 · Arbeitsmarkt, Liquidität und Kreditstress

[Änderungen, Datenstände, Formeln, Rechte, Tests und neun Kontrollbilder](docs/v082/README.md) · [Quellenregistrierung](sources.py)

- **Macro** zeigt nationale saisonbereinigte Erst- und Folgeanträge des U.S. Department of Labor, eigene Vierwochenschnitte und die Dynamik.
- **Liquidity** trennt den TGA-Tagesendbestand aus dem Daily Treasury Statement der US Treasury und die Overnight-Reverse-Repos der New York Fed. Keine Aggregation ohne verifizierte Fed-Bilanz.
- **Credit** trennt kurzfristigen Finanzmarktstress, strukturelle Kreditqualität und Zinsvolatilität. FDIC Quarterly Banking Profile und BankFind liefern Quartalswerte. Das neue experimentelle Strukturmodell bleibt außerhalb des Regime-Modells.
- **Data Quality** weist fehlende BLS-, OFR- und Board-Freigaben aus. Der vollständige Kontrolllauf enthält 58 Reihen einschließlich Ableitungen. Die Modellabdeckung bleibt auf höchstens 15 % begrenzt.

Der bisherige Produktionsworkflow ist auf GitHub manuell deaktiviert. Sein Zeitplan ist weiterhin konfiguriert. Bis zur Prüfung und Bereinigung der Altbestände keine früheren Veröffentlichungsjobs erneut starten.

## Historischer Vergleich von V0.8.1 mit V0.8

| Bereich | V0.8 | V0.8.1 |
| --- | --- | --- |
| Quellensteuerung | Einzelne Integrationen | Zentrale [Registrierung](sources.py), Rechteprüfung vor Abruf und Ausgabe, getrennte Regeln für Browserdienste |
| Data Quality | Globale Anzahl | Eigener Tab mit Kennzahlen, Suche, Filtern, Sortierung, Quellen und Datenständen |
| Internals | Positioning und CFTC-Proxy | Risk Appetite – Futures Positioning, wöchentlich aus zwei bereits im Positioning Composite enthaltenen CFTC-Komponenten |
| Credit | NFCI und Zinsproxies | Zinsrisiko direkt aus Treasury-Daten. NFCI, Commercial Paper, OAS und struktureller Credit Stress Composite gesperrt |
| Fundamentals | Shiller, NYU, SPF und ALFRED | Gesperrte Datenwege, Earnings Momentum mit getrennten BEA-Istwerten |
| Zeitreihen im Snapshot | 51 Kernreihen plus gesonderte Fundamentals | 42 Reihen einschließlich Berechnungen aus überprüften Direktwegen |
| Regime-Modell | Maximal 60 % | 0 oder 15 % über TC_10YEAR, unveränderte Sollgewichte |
| Research | Zwei feste Werte | Separat aufklappbare historische Hypothesen mit Herkunft und Stichtag |
| Historie | CPATAX-Datenstände | Revidierbare Direktstände. Kein Cache-Import, keine historischen Erststände und kein separates Marktarchiv |

- [Rechteprüfung, Anbieterauswahl, offene Indikatoren und Altbestände](docs/compliance-v081.md)
- [Formeln, Datenwörterbuch, historische Abdeckung und Backtesting](docs/methods-v081.md)
- [Testprotokoll und Verweis auf neue Bildartefakte](docs/v081/README.md)
- [CFTC-Formeln, Positionsbreite und lokale CSV-Auswertung](docs/indicators-v07.md)

## Nachbesserung von PR 6 am 12. Dezember 2026

Der frühere PR-Entwurf mit 55 Reihen und bis zu 35 % Modellabdeckung ist zurückgezogen. Sechs Treasury-Reihen und drei BEA-Eingänge kommen jetzt vom Produzenten. 13 Zeitreihen entfallen gegenüber diesem Entwurf. Die Kreditkennzahl ist ein deaktiviertes quartalsweises Strukturmodell. Die aktive CFTC-Kennzahl misst ausschließlich Futures-Positionierung. Beide bleiben außerhalb des Regime-Modells.

## Betrieb

Python 3.12, keine Zugangsdaten. Nur den neuen Ausgabeordner bereitstellen. Alte Ordner, einzelne Dateien aus früheren Deployments und das Repository selbst dürfen nicht als Veröffentlichung dienen. Die Positivliste `build.ASSETS` und `direct-v1.json` sind der gesamte öffentliche Build.

```sh
python3 -m pip install -r requirements-fundamentals.txt
python3 -m unittest discover -s tests -v
python3 -m pip install playwright==1.56.0
python3 -m playwright install --with-deps chromium webkit
BROWSERS=chromium,webkit python3 tests/browser.py
python3 build.py
BROWSERS=chromium,webkit python3 tests/browser.py --built
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site_direct
```

Bei aktiviertem regulärem Workflow durchlaufen Pull Requests die Offline-Tests ohne Secrets. Manuelle Branch-Läufe prüfen zusätzlich Originaldaten, Metadaten und optional die externen Anzeigen. Nur `main` kann nach bestandenem Test und Build deployen. Der Zeitplan bleibt bei 06:30 und 22:30 UTC. „Aktualisieren“ liest den veröffentlichten Snapshot. Die Seite kennzeichnet dessen Erstellungszeit. Nur ein erfolgreicher, passender Pages-Schritt bestätigt die Veröffentlichung. Neuere Workflows können scheitern, ohne die Seite zu verändern.

Das Projekt nutzt das bestehende öffentliche Repository mit Standard-Linux-Runnern und GitHub Pages. Keine zusätzlichen Abos, Dienste, Probezeiträume oder kostenpflichtigen Überläufe eingerichtet. [GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) und [Pages-Grenzen](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) bei Wechsel der Sichtbarkeit oder Infrastruktur neu prüfen.

## Quellenhinweise

US Department of the Treasury · tägliche nominale und reale Par-Renditen. U.S. Bureau of Economic Analysis · NIPA. Eigene Berechnungen. Keine Billigung durch die Behörden. Die [Nutzungsbedingungen von FRED](https://fred.stlouisfed.org/legal/) sind Grundlage der Sperre.

© 2026 Federal Reserve Bank of New York. Content from the New York Fed subject to the [Terms of Use at newyorkfed.org](https://www.newyorkfed.org/privacy/termsofuse). [Effective Federal Funds Rate und Reverse Repo Operations](https://markets.newyorkfed.org/static/docs/markets-api.html). Umrechnungen und Filter stammen aus diesem Projekt.

The Effective Federal Funds Rate and Secured Overnight Financing Rate data are subject to the Terms of Use posted at newyorkfed.org. The New York Fed is not responsible for publication of the EFFR and SOFR data by Market Intelligence Terminal, does not sanction or endorse any particular republication, and has no liability for your use. Market Intelligence Terminal is not affiliated with the New York Fed. The New York Fed does not sanction, endorse, or recommend any products or services offered by Market Intelligence Terminal.

[CFTC TFF Futures Only](https://publicreporting.cftc.gov/d/gpe5-46if) · eigene Berechnungen. [Coin Metrics Community](https://github.com/coinmetrics/data) unter [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), gefiltert und um eigene Kennzahlen ergänzt. Das gilt auch für die früheren [Bitcoin-](docs/bitcoin-390.png) und [Detailaufnahmen](docs/bitcoin-detail-390.png). Ältere Dateien mit `simulation` im Namen zeigen ausschließlich Testdaten.
