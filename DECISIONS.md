# Bestehende Entscheidungen

Stand der Anwendung V0.8.8. Historische Berichte erklären frühere Entscheidungen. Maßgeblich für den zulässigen Betrieb ist die aktuelle [Quellenregistrierung](sources.py).

## Decision Dashboard

- **Täglich und wöchentlich.** Overview stellt die jüngsten überprüften Werte und ihre Veränderung dar. Die vertiefte Wochenanalyse erfolgt je Anlageklasse. Strategy öffnet mit sechs Monaten als primärem Planungshorizont.
- **Getrennter Informationsfluss.** Global Macro liefert gemeinsame Zins-, Konjunktur-, Liquiditäts- und Kreditdaten. Equities nutzt Aktienindex- und Volatilitätsfutures. Crypto nutzt Bitcoin, CME-Bitcoin-Futures und die separate Krypto-Stimmungsanzeige. Ein neuer Bitcoin-Bericht bestimmt nicht die Aktualität eines Aktienmodells.
- **Vergleiche.** Tagesreihen werden mit dem exakten Kalendertag der Vorwoche verglichen. CFTC-Vergleiche nutzen die vorherige Berichtswoche mit der bestehenden Feiertagstoleranz. Kursänderungen sind relativ, Zinsänderungen in Prozentpunkten und Spreadänderungen in Rangpunkten. Bei Datenlücken entfällt der jeweilige Vergleich.
- **Evidenz.** Messwerte und regelbasierte Einordnungen sind getrennt. Das experimentelle Regime-Modell, statische Arbeitshypothesen und das Datenverzeichnis liegen unter Research. Fehlende Evidenz begründet keine Handlungsaufforderung.

## Analyst Thesis Tracker

- **Trennung.** Der [Tracker](theses.js) speichert nur manuelle Versionen mit Quelldatum, Erfassungszeit und eigener Beurteilung. Keine Marktwerte im lokalen Journal. Bei gleichzeitigen Änderungen desselben Eintrags wird ein veralteter Schreibversuch abgewiesen.
- **Heutige Evidenz.** Die vier Standardhorizonte verwenden dieselben Vergleiche wie Strategy. Bei fallender Kursrichtung tauschen unterstützende und widersprechende Faktoren die Seiten. Ohne Richtung bleibt der Vergleich beschreibend. Freie Zeiträume erhalten keine ersatzweise Zuordnung. Kein Rückschluss auf damalige Datenstände oder Zielerreichung.

## Investment Strategy

- **Zeithorizont und Beobachtungsfenster.** Die [Übersicht je Anlageklasse](strategy.js) stellt der These steigender Kurse die beobachteten Faktoren gegenüber. Für CFTC-Positionen dienen eine, vier oder 26 Wochen als Rückblick. Die BEA-Reihe zeigt das Wachstum zum Vorjahresquartal. Bitcoin und Realzins verwenden sieben Tage oder Kalendermonate mit Monatsendkorrektur. Für Treasury gilt bei fehlendem Vergleichstag der letzte Wert bis zu drei Tage davor. Start- und Enddaten bleiben sichtbar.
- **Grenzen.** Der Realzins ist gemeinsamer Kontext. BEA-Gewinne sind keine Indexgewinne. Der Realized Price hängt vom BTC-Kurs ab. Gleichgerichtete Faktoren erhöhen die Evidenz nicht. Ohne Validierung bleibt sie höchstens gering. Fehlende Ergänzungen werden als lückenhaft ausgewiesen, fehlende Kernwerte als unzureichend. Die Kernwerte sind CFTC-Spread, Positionsbreite bzw. BEA-Gewinnwachstum für Aktien und der Kursvergleich für Bitcoin.
- **Szenarien.** Bull, Base und Bear sind bedingte Annahmen ohne Eintrittswahrscheinlichkeit. Die Handlungsoptionen beschreiben Prüfschritte. Es gibt keine automatische Positionsänderung und keine Rückkopplung in das Regime-Modell.

## Architektur und Compliance

- **Statischer Betrieb.** Der [Python-Build](build.py) erzeugt in `_site_direct/` die freigegebenen Dateien einschließlich `direct-v1.json`. GitHub Actions und Pages genügen für den Betrieb. Ein erfolgreicher Abruf belegt noch keine [Veröffentlichung](README.md#betrieb).
- **Freigabe je Datenweg.** Urheberrechte und Vertragsbedingungen des Abrufwegs gelten gemeinsam. FRED und ALFRED sind einschließlich Speicherung und Weitergabe ausgeschlossen. Eine amtliche Tabelle bei GPO hat einen eigenen, eng begrenzten Freigabeumfang. [Rechteprüfung](docs/compliance-v081.md) · [CEA-Tabellen](docs/v083/README.md)
- **Nachweisbare Herkunft.** Build und [Browser](quality.js) prüfen Abrufbelege und Abhängigkeiten. Alte Snapshots und Caches sind keine Eingaben. Widgets und lokale CSV-Auswertungen zählen nicht als integrierte Historien. [Altbestände](docs/cleanup-v081.md) · [Lokale Auswertung](docs/indicators-v07.md)

## Analytische Grenzen

- **Zeitbezug.** Beobachtungsdatum, Ausgabemonat, Veröffentlichung und Abruf sind getrennt. Revidierte Historien belegen keinen damaligen Informationsstand. Historische Ränge verwenden nur frühere Beobachtungen. [Datenwörterbuch](docs/methods-v081.md)
- **Vergleichbarkeit.** M2 misst breite Geldmenge. Net Liquidity verlangt gemeinsame Mittwochstände und unterscheidet sich vom früheren TGA-Wochenmittel. Tagesgeldspreads, Anleiherisiko, FDIC-Kreditqualität und Zinsvolatilität bleiben getrennt. [FDIC und TGA](docs/v082/README.md) · [Makromethoden](docs/v083/README.md)
- **Modellabdeckung.** Im [Regime-Modell](model.js) kann derzeit allein der Treasury-Realzins bis zu 15 % abdecken. Die Zielgewichte bleiben unverändert. Die CFTC-Modelle teilen Eingaben und liefern keine unabhängige Bestätigung. Neue Proxys und experimentelle Composites bleiben bis zur Validierung außerhalb des Scores. [Positionierung](docs/indicators-v07.md) · [Modellannahmen](docs/methods-v081.md)
