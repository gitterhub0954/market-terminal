# Bestehende Entscheidungen

Stand der Anwendung V0.8.3. Historische Berichte erklären frühere Entscheidungen. Maßgeblich für den zulässigen Betrieb ist die aktuelle [Quellenregistrierung](sources.py).

## Architektur und Compliance

- **Statischer Betrieb.** Der [Python-Build](build.py) erzeugt in `_site_direct/` die freigegebenen Dateien einschließlich `direct-v1.json`. GitHub Actions und Pages genügen für den Betrieb. Ein erfolgreicher Abruf belegt noch keine [Veröffentlichung](README.md#betrieb).
- **Freigabe je Datenweg.** Urheberrechte und Vertragsbedingungen des Abrufwegs gelten gemeinsam. FRED und ALFRED sind einschließlich Speicherung und Weitergabe ausgeschlossen. Eine amtliche Tabelle bei GPO hat einen eigenen, eng begrenzten Freigabeumfang. [Rechteprüfung](docs/compliance-v081.md) · [CEA-Tabellen](docs/v083/README.md)
- **Nachweisbare Herkunft.** Build und [Browser](quality.js) prüfen Abrufbelege und Abhängigkeiten. Alte Snapshots und Caches sind keine Eingaben. Widgets und lokale CSV-Auswertungen zählen nicht als integrierte Historien. [Altbestände](docs/cleanup-v081.md) · [Lokale Auswertung](docs/indicators-v07.md)

## Analytische Grenzen

- **Zeitbezug.** Beobachtungsdatum, Ausgabemonat, Veröffentlichung und Abruf sind getrennt. Revidierte Historien belegen keinen damaligen Informationsstand. Historische Ränge verwenden nur frühere Beobachtungen. [Datenwörterbuch](docs/methods-v081.md)
- **Vergleichbarkeit.** M2 misst breite Geldmenge. Net Liquidity verlangt gemeinsame Mittwochstände und unterscheidet sich vom früheren TGA-Wochenmittel. Tagesgeldspreads, Anleiherisiko, FDIC-Kreditqualität und Zinsvolatilität bleiben getrennt. [FDIC und TGA](docs/v082/README.md) · [Makromethoden](docs/v083/README.md)
- **Modellabdeckung.** Im [Regime-Modell](model.js) kann derzeit allein der Treasury-Realzins bis zu 15 % abdecken. Die Zielgewichte bleiben unverändert. Die CFTC-Modelle teilen Eingaben und liefern keine unabhängige Bestätigung. Neue Proxys und experimentelle Composites bleiben bis zur Validierung außerhalb des Scores. [Positionierung](docs/indicators-v07.md) · [Modellannahmen](docs/methods-v081.md)
