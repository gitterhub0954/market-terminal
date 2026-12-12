# Market Intelligence · V0.8.1

Persönliches, nichtkommerzielles Research-Dashboard auf GitHub Pages. Zeitverzögerte Daten, keine persönlichen Finanzdaten, Orders oder Handelssignale.

## Änderungen gegenüber V0.8

| Bereich | V0.8 | V0.8.1 |
| --- | --- | --- |
| Quellensteuerung | Einzelne Integrationen | Zentrale [Registrierung](sources.py), Rechteprüfung vor Abruf und Ausgabe, getrennte Regeln für Browserdienste |
| Data Quality | Globale Anzahl | Eigener Tab mit Kennzahlen, Suche, Filtern, Sortierung, Quellen und Datenständen |
| Internals | Positioning und CFTC-Proxy | Zusätzlich Market Fear & Greed auf Wochenbasis |
| Credit | NFCI und Zinsproxies | NFCI gesperrt, neuer Quartalsmonitor für Kreditstandards und Zahlungsverzug |
| Fundamentals | Shiller, NYU, SPF und ALFRED | Gesperrte Datenwege, Earnings Momentum mit getrennten BEA-Istwerten |
| Zeitreihen im Snapshot | 51 Kernreihen plus gesonderte Fundamentals | 55 Reihen im geprüften Lauf, darunter neue und überführte Kennzahlen. Keine Gleichsetzung mit größerer Indexabdeckung |
| Regime-Modell | Maximal 60 % | Maximal 35 %, Gewichtung bleibt erhalten |
| Research | Zwei feste Werte | Separat aufklappbare historische Hypothesen mit Herkunft und Stichtag |
| Historie | CPATAX-Datenstände | Zusätzlich zwei ALFRED-Reihen und getrennte Laufartefakte für 30 Tage auf main |

- [Rechteprüfung, Anbieterauswahl, offene Indikatoren und Altbestände](docs/compliance-v081.md)
- [Formeln, Datenwörterbuch, historische Abdeckung und Backtesting](docs/methods-v081.md)
- [Echtdaten-Screenshots und Testprotokoll](docs/v081/README.md)
- [CFTC-Formeln, Positionsbreite und lokale CSV-Auswertung](docs/indicators-v07.md)

## Betrieb

Python 3.12 und das vorhandene Repository-Secret `FRED_API_KEY` genügen für den Datenabruf. Der Schlüssel gehört ausschließlich in die Build-Umgebung. Die Ausgabe ist auf die Dateien in `build.ASSETS` und `data.json` beschränkt. Ein frisches, leeres Zielverzeichnis verwenden. Unbekannte Dateien in `_site` blockieren den Build.

```sh
python3 -m pip install -r requirements-fundamentals.txt
python3 -m unittest discover -s tests -v
python3 -m pip install playwright==1.56.0
python3 -m playwright install --with-deps chromium webkit
BROWSERS=chromium,webkit python3 tests/browser.py
python3 build.py
BROWSERS=chromium,webkit python3 tests/browser.py --built
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Pull Requests durchlaufen die Offline-Tests ohne Secrets. Manuelle Branch-Läufe prüfen zusätzlich Originaldaten, Metadaten und optional die externen Anzeigen. Nur `main` kann nach bestandenem Test und Build deployen. Der Zeitplan bleibt bei 06:30 und 22:30 UTC. „Aktualisieren“ liest den veröffentlichten Snapshot. Die Seite kennzeichnet dessen Erstellungszeit. Nur ein erfolgreicher, passender Pages-Schritt bestätigt die Veröffentlichung. Neuere Workflows können scheitern, ohne die Seite zu verändern.

Das Projekt nutzt das bestehende öffentliche Repository mit Standard-Linux-Runnern und GitHub Pages. Keine zusätzlichen Abos, Dienste, Probezeiträume oder kostenpflichtigen Überläufe eingerichtet. [GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) und [Pages-Grenzen](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) bei Wechsel der Sichtbarkeit oder Infrastruktur neu prüfen.

## Quellenhinweise

This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis. Mit der Nutzung gelten die [FRED® API Terms of Use](https://fred.stlouisfed.org/docs/api/terms_of_use.html). US-Statistiken von Federal Reserve Board, US Treasury, BEA, Department of Labor und BLS über FRED und ALFRED, Federal Reserve Bank of St. Louis.

© 2026 Federal Reserve Bank of New York. Content from the New York Fed subject to the [Terms of Use at newyorkfed.org](https://www.newyorkfed.org/privacy/termsofuse). [Effective Federal Funds Rate und Reverse Repo Operations](https://markets.newyorkfed.org/static/docs/markets-api.html). Umrechnungen, Filter und Liquiditätsproxy stammen aus diesem Projekt.

[CFTC TFF Futures Only](https://publicreporting.cftc.gov/d/gpe5-46if) · eigene Berechnungen. [Coin Metrics Community](https://github.com/coinmetrics/data) unter [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), gefiltert und um eigene Kennzahlen ergänzt. Das gilt auch für die früheren [Bitcoin-](docs/bitcoin-390.png) und [Detailaufnahmen](docs/bitcoin-detail-390.png). Ältere Dateien mit `simulation` im Namen zeigen ausschließlich Testdaten.
