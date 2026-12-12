# V0.8.1 · Prüfung am 12. Dezember 2026

Die zwölf Aufnahmen stammen aus dem [vollständigen Echtdatenlauf](https://github.com/gitterhub0954/market-terminal/actions/runs/48997338936) auf dem Entwicklungsbranch. Sichtkontrolle der Chromium-Aufnahmen für alle drei mobilen CSS-Größen. Erkennbare Datenstände, lesbare Beitragszeilen und keine Überlagerung der Charts. Die breite Tabelle scrollt im eigenen Bereich. Der finale Workflow besitzt keine Schreibberechtigung auf den Branch. Für die einmalige Übernahme der Bilder lief ein auf den Entwicklungsbranch begrenzter GitHub-Actions-Schritt.

| CSS-Viewport | Data Quality | Market Fear & Greed | Credit Stress | Earnings Momentum |
| --- | --- | --- | --- | --- |
| 390 × 844 | [iPhone](390-quality.png) | [Score](390-fear.png) | [Score](390-creditStress.png) | [Gewinne](390-momentum.png) |
| 820 × 1180 | [iPad hoch](820-quality.png) | [Score](820-fear.png) | [Score](820-creditStress.png) | [Gewinne](820-momentum.png) |
| 1180 × 820 | [iPad quer](1180-quality.png) | [Score](1180-fear.png) | [Score](1180-creditStress.png) | [Gewinne](1180-momentum.png) |

**Der eine Abruffehler im Bild** entsteht durch die absichtliche Netzsperre für Alternative.me im isolierten Browserlauf. Die 55 Snapshot-Reihen stammen aus Originalabrufen. Zwei H.10-Reihen waren am Stichtag nach der konservativen 7-Tage-Grenze veraltet. Der anschließende separate Chromium-Lauf erhielt 3.233 echte Alternative.me-Beobachtungen und bestätigte vier TradingView-Einbettungen. Die Kurse wurden weder geprüft noch extrahiert.

Der erste Lauf mit Bildern benötigte 2 min 56 s einschließlich Bildübernahme. Der Build-Job dauerte 165 s. Die Website belegte 3.317.948 Bytes einschließlich 3.164.303 Bytes für `data.json`. Das [Bildarchiv mit weiteren Ansichten](https://github.com/gitterhub0954/market-terminal/actions/runs/48997338936/artifacts/16626756249) umfasste 9.392.170 Bytes. GitHub entfernt Testbilder nach fünf Tagen. Die zwölf verlinkten Dateien im Repository bleiben erhalten.

Chromium und WebKit wurden außerdem bei 1440 × 900 getestet. Die Playwright-Tests umfassen Berührung, Wechsel von Breite und Höhe, Zeitfenster, Cursor, synchronisierte Beiträge, Filter, Sortierung, Detaildialoge, Überlauf und Fehlerfälle. Es handelt sich um emulierte Bildschirmgrößen. Alte Sektor-Heatmaps und gesperrte Datenpfade werden ausschließlich mit lokalen Fixtures getestet. Im Produkt gibt es keine freigeschaltete Kursbreiten- oder Sektorbewertungs-Heatmap.

Die Browserregression simuliert Datenantworten und behandelt externe Widgets als nicht verfügbar. Der Build-Test liest die echte statische Datendatei. Fehlerfälle werden anschließend gezielt ausgelöst. Die unabhängige lokale CSV-Funktion prüft ausschließlich künstliche Dateien im Testtab. Der Test für Veröffentlichungszeiten verwendet ein lokales Jobobjekt. Die Struktur des passenden realen Deploy-Jobs wurde anhand der GitHub-API auf main geprüft. Eine Veröffentlichung des Entwicklungsstands fand nicht statt.

Datenherkunft der Abbildungen und Berechnungen · CFTC TFF Futures Only, Federal Reserve Board und BEA via FRED und ALFRED, Federal Reserve Bank of St. Louis. This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis.


## Abschließende Prüfung

Der [erneute vollständige Lauf](https://github.com/gitterhub0954/market-terminal/actions/runs/49007643416) umfasst 40 bestandene Unit-Tests, beide Browser in vier Größen je Testmodus und 55 Snapshot-Reihen ohne fehlgeschlagenen Abruf. Ein vorheriger Lauf hatte eine leere Kurszeile am Ende des Bitcoin-Archivs als Dublette des gültigen API-Tages behandelt. Die korrigierte Verarbeitung prüft die Eindeutigkeit innerhalb jeder Quelle und verwendet nur abgeschlossene Tage mit positivem Kurs. Eine Regression simuliert genau diesen Grenzfall.

Laufdauer 158 Sekunden, davon 154 Sekunden Build-Job. Website 3.322.057 Bytes inklusive 3.165.841 Bytes für die Datendatei. [Abschließendes Screenshot-Archiv](https://github.com/gitterhub0954/market-terminal/actions/runs/49007643416/artifacts/16630788291) mit 9.420.391 Bytes bis 17.12.2026. Die Gesamtlaufzeit schließt die parallel laufenden Offline-Tests ein. Eine spätere main-Ausführung ergänzt Cache, 30-Tage-Archiv und Veröffentlichung. Diese Schritte sind auf dem Entwicklungsbranch gesperrt.

Die linearen Korrelationen der gerichteten Eingangsränge im Abschlusslauf betragen −0,248 beim Stimmungsmodell (350 Paare) und +0,002 beim Kreditmodell (31 Paare). Kein Beleg für Unabhängigkeit oder Prognosekraft. Die zwei H.10-Reihen enden am 04.12.2026, der letzte abgeschlossene Bitcoin-Tag ist der 11.12.2026.
