# Priorisierte Aufgaben

## Nach V0.8.7 · Entscheidungsablauf

| Rang | Nächster Schritt | Mehrwert | Aufwand | Voraussetzung |
| --- | --- | --- | --- | --- |
| 1 | V0.8.8 · Analyst Thesis Tracker | Hoch | Mittel | Herkunft, Prüfdatum, Gegenbelege und geklärte private Speicherung |
| 2 | V0.9 · Weekly Investment Review | Hoch | Mittel | Vergleichbare Datenstände und belegte Änderungen je Anlageklasse |
| 3 | Evidenz je Zielmarkt verbessern, bevor Signale oder Gewichte geändert werden | Hoch | Groß | Zulässige Renditehistorien und nachvollziehbare Erststände |

Theses bleibt bis V0.8.8 deaktiviert. Neue Datenwege werden erst bei belegtem Nutzen für die Entscheidungen geprüft.

## Kalender · offene Abdeckung am 13.12.2026

- [Fed Board und BLS](https://github.com/gitterhub0954/market-terminal/actions/runs/49133162095) blockierten die direkte Prüfung mit HTTP 403. Keine FOMC-Termine ableiten. Ausgewählte US-Veröffentlichungen kommen aus dem eigenen Kalender der New York Fed.
- [Kalenderabruf](https://github.com/gitterhub0954/market-terminal/actions/runs/49134091459) mit noch fehlendem NY-Fed-Folgemonat. Eurostat liefert ganztägige Einträge. Bis zur Bestätigung der Uhrzeiten nur zukünftige volle Kalendertage anzeigen.
- Für Unternehmensberichte fehlt ein verifizierter, frei weiterverwendbarer Vorabkalender. SEC-Meldungen belegen keine künftigen Berichtstermine. Keine Schätzung aus Vorjahren.

## V0.8.4 · Validierung

[Explorative Ergebnisse](research/v084/README.md) für CFTC, Realzins und FDIC liegen vor. Offen bleiben echte Point-in-Time-Tests und freigegebene Zielhistorien für US-Aktien und Anleihe-Gesamtrenditen. Die BTC-Ergebnisse lassen sich darauf nicht übertragen. Den Einmonatsbefund zum Realzinsniveau und BTC-Drawdown erst an einem neuen, vorab festgelegten Zeitraum prüfen.

| Rang | Aufgabe und Ergebnis | Mehrwert | Aufwand | Machbarkeit |
| --- | --- | --- | --- | --- |
| 1 | Pro Reihe Beobachtung, erste belegte Verfügbarkeit, Revisionen, Lücken und zulässige Nutzung erfassen. Für Backtests geeignete und rein beschreibende Reihen trennen. | Hoch | Mittel | Hoch mit dem Datenverzeichnis |
| 2 | Hypothese, Zielgröße, Horizont, Referenz und getrennte Zeiträume vorab festlegen. Fehlt eine zulässige Zielhistorie, die betroffene Prognosefrage zurückstellen. | Hoch | Klein | Hoch für das Prüfdesign |
| 3 | Historische Berechnungen schrittweise nur mit damals bekannten Werten wiederholen. Prüfen, ob spätere Daten frühere Ränge, Beiträge oder Abdeckung verändern. | Hoch | Mittel | Abhängig von Rang 1 |
| 4 | Realzins-Teilscore, CFTC-Positionierung und FDIC-Kreditstress getrennt gegen die Referenz prüfen. Überschneidungen, Regimewechsel und Stichprobengröße ausweisen. | Hoch | Groß | Nur bei ausreichender Zeit- und Zielhistorie |

## Zurückgestellte Datenlücken

| Rang | Lücke | Mehrwert | Aufwand | Voraussetzung |
| --- | --- | --- | --- | --- |
| 1 | Fehlende Erststände und Veröffentlichungstermine der wichtigsten getesteten Reihen | Hoch | Mittel | Belegbare Originalausgaben und erlaubte Speicherung |
| 2 | Fed-Gesamtaktiva und Net Liquidity | Hoch | Mittel | Zulässige H.4.1-Mittwochstände, gemeinsame TGA- und ON-RRP-Tage, Vergleich mit alter Definition |
| 3 | U6 und U6 minus U3 | Mittel | Klein | Freigegebene saisonbereinigte Monatsreihe mit passender Grundgesamtheit |
| 4 | Aktienbreite, Gewinnrevisionen und Anleihe-Kreditrisiko | Hoch | Groß | Historische Mitglieder, datierte Konsensstände bzw. lizenzierte Spread-Historien |

**Zurückgestellt bis neue Nachweise vorliegen**

- Direkte BLS- und Board-Abrufe einschließlich Commercial Paper und IORB. Für genehmigte CEA-Tabellen gilt der [eigene Nutzungsumfang](docs/v083/README.md). Die U3-Erhebungslücke vom Oktober 2025 bleibt offen. Die Sahm-Näherung braucht wieder 15 lückenlose Monate.
- OFR, OAS und CCC-minus-B, proprietäre Sentimentreihen, VIX-Terminkurve, MOVE, Branchenportfolios, Index- und Sektorbewertungen sowie Bitcoin-ETF-Flüsse. Hürden sind je nach Reihe Rechte, historische Abdeckung oder ein unvollständiges Universum. Details im [Quellenentscheid](docs/compliance-v081.md) und im [Datenverzeichnis](quality.js).

FRED und ALFRED bleiben gesperrt. Wiederaufnahme anderer Kandidaten nur bei geändertem Befund zu Rechten, Zugang oder Methodik.
