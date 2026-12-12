# V0.8.1 · Prüfung der Nachbesserung am 12. Dezember 2026

[GitHub Actions mit direkten Originaldaten](https://github.com/gitterhub0954/market-terminal/actions/runs/49012975506) · [PR-Test](https://github.com/gitterhub0954/market-terminal/actions/runs/49012980739) · [Übernahme ausgewählter Aufnahmen](https://github.com/gitterhub0954/market-terminal/actions/runs/49013279364)

49 automatisierte Unit-Tests einschließlich Sperren, Redirects, Cache- und Historienimport, abgeleiteter Kennzahlen, Ausfallverhalten, statischer Dateien, Treasury-XML und NIPA-Perioden. Die früheren Formatprüfungen laufen mit isolierten Testobjekten ohne Netzwerk. Der frühere Metadatenabruf ist durch einen Sperrtest ersetzt.

Chromium und WebKit liefen jeweils mit simulierten Antworten sowie separat mit dem gebauten Snapshot in 390 × 844, 820 × 1180, 1180 × 820 und 1440 × 900 CSS-Pixeln. Darunter sind Touch, Rotation, historische Cursor, Karten, Lizenzanzeige, Filter, Sortierung, fehlgeschlagene Abrufe und die lokale CSV-Isolation. Die alte Bewertungs-Heatmap bleibt ein isolierter Regressionstest. Das sind emulierte Viewports, keine physischen Geräte.

## Kontrollbilder des direkten Builds

| CSS-Viewport | Data Quality | Risk Appetite – Futures Positioning | Credit mit Sperrhinweis | Earnings Momentum |
| --- | --- | --- | --- | --- |
| 390 × 844 | [Übersicht](direct/390-quality.png) | [Positionierung](direct/390-fear.png) | [Kredit](direct/390-credit.png) | [Gewinne](direct/390-momentum.png) |
| 820 × 1180 | [Übersicht](direct/820-quality.png) | [Positionierung](direct/820-fear.png) | [Kredit](direct/820-credit.png) | [Gewinne](direct/820-momentum.png) |
| 1180 × 820 | [Übersicht](direct/1180-quality.png) | [Positionierung](direct/1180-fear.png) | [Kredit](direct/1180-credit.png) | [Gewinne](direct/1180-momentum.png) |

Alle zwölf Chromium-Bilder visuell geprüft. Titel und Kredit-Sperrhinweis sind lesbar, keine sichtbaren Überlagerungen der Beitragszeilen. Die Qualitätsübersicht zeigt 232 registrierte Einträge über alle Kategorien, 42 aktuelle Snapshot-Reihen und 15 % Modellabdeckung. Die Tabelle scrollt separat. Die Panelaufnahmen können länger als ein Bildschirm sein. Die Bilder wurden aus dem verifizierten Artefakt über einen einmaligen, auf den Entwicklungsbranch begrenzten Dokumentationsschritt übernommen. Der endgültige Workflow besitzt keine Schreibrechte für Repository-Inhalte.

Im isolierten Browserlauf waren externe Anbieter blockiert. Das erklärt den einzelnen Abruffehler für Alternative.me und die leere TradingView-Fläche. Im separaten Online-Test lieferte Alternative.me 3.233 Beobachtungen. Vier TradingView-Anzeigen wurden eingebettet, ohne Kursprüfung oder Extraktion. In beiden Durchläufen blieben FRED und ALFRED als Datenquellen gesperrt.

Der Durchlauf dauerte 2 min 15 s, davon 42,9 s für den Datenbuild. Site 2.965.475 Byte, JSON 2.806.679 Byte. 42 Reihen inklusive Berechnungen ohne Fehler der Snapshot-Abrufe. Neun mehrdeutige ON-RRP-Tage entfielen. Das Deployment wurde übersprungen.

Die Bilder zeigen eigene Auswertungen von [CFTC TFF Futures Only](https://publicreporting.cftc.gov/d/gpe5-46if), [US Treasury](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve) und [BEA NIPA](https://www.bea.gov/open-data). Keine Billigung durch die Behörden. Zum Umgang mit früheren Bildständen siehe [Bereinigungsplan](../cleanup-v081.md).
