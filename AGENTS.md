# Arbeitsregeln für das Market Intelligence Terminal

## Vor dem ersten Eingriff

- Arbeite auf einem eigenen Branch vom aktuellen `main`. Prüfe den Arbeitsbaum und erhalte fremde Änderungen.
- Lies nur die für den Auftrag relevanten Stellen. [Roadmap](ROADMAP.md) beschreibt Ziele, [Backlog](BACKLOG.md) die nächsten Aufgaben, [Entscheidungen](DECISIONS.md) die Gründe für bestehende Grenzen.
- Prüfe zuerst den analytischen Nutzen und die Machbarkeit. Entscheide technische Details selbst. Frage nur nach, wenn eine notwendige Berechtigung oder fachliche Entscheidung fehlt.

## Kosten, Rechte und Daten

- **0 € Zusatzkosten**, einmalig und laufend. Keine kostenpflichtigen Dienste, Testabos oder automatischen Mehrkosten.
- Prüfe vor jedem neuen Datenweg die Rechte des Urhebers und des Anbieters für Abruf, Speicherung, Verarbeitung, Ableitungen und öffentliche Anzeige. Beachte Quellenpflichten und Limits. Die [Positivliste](sources.py) ist verbindlich. Alle Sperren einschließlich FRED und ALFRED bleiben bestehen.
- Stoppe bei ungeklärten Rechten oder gesperrtem Zugang frühzeitig. Keine Umgehung, keine wiederholten Versuche ohne neue Evidenz. Halte den Hinderungsgrund im [Backlog](BACKLOG.md) fest und arbeite an der nächsten machbaren Aufgabe weiter.
- Prüfe bei zulässigem Zugang mit einer kleinen Stichprobe Format, Einheit, Historie, Aktualität und Veröffentlichungslage vor dem Ausbau. Keine Dummy-Werte, Fortschreibung oder neutralen Ersatzwerte. Testdaten bleiben isoliert.

## Mobile First

- Entwickle Oberflächen zuerst für das iPhone im Hochformat. Nutze im Querformat die verfügbare Breite und passe das Layout anschließend für iPad und Desktop an.
- Prüfe bei relevanten Oberflächenänderungen die betroffenen Ansichten bei 390 × 844 und 844 × 390 CSS-Pixeln. Achte auf Touch-Bedienung, lesbare Beschriftungen, erreichbare Bedienelemente und den Erhalt der Auswahl beim Drehen. Vermeide horizontales Scrollen der gesamten Seite.

## Umsetzung und Abschluss

- Begrenze Änderungen auf den Auftrag. Nutze vorhandene Komponenten. Vermeide Nebenrefactorings und verlinke bestehende Nachweise.
- Prüfe bei reiner Dokumentation Diff, Links und Konsistenz. Bei Codeänderungen teste gezielt die betroffenen Pfade und Fehlerfälle. Wiederhole bestandene Prüfungen nur bei relevanten Änderungen. Screenshots nur bei sichtbaren Änderungen, die eine Bildprüfung rechtfertigen.
- Vor produktiven Releases vollständige [Regression](README.md#betrieb) mit Unit-Tests, getrennter Simulation und freigegebenem Echtdatenbuild sowie Chromium und WebKit in allen vier Größen.
- Erstelle einen separaten PR. Berichte knapp über Ergebnis, Prüfungen, offene Punkte und PR-Link. Kein eigenständiger Merge oder Deployment.
