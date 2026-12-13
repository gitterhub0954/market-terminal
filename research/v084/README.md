# V0.8.4 · Was leisten die bestehenden Indikatoren?

**Kein belastbarer Prognosevorteil für BTC/USD.** In keinem der 44 Renditevergleiche lag der mittlere absolute Prognosefehler (MAE) unter beiden einfachen Referenzen. Das Ergebnis gilt für den untersuchten Markt, die Zeiträume und die linearen Prüfmodelle. Für US-Aktien und Anleihe-Gesamtrenditen fehlt eine freigegebene Zielhistorie. Hier endet die Prüfung dieser beiden Fragen. Die Modellgewichte und die maximale Regime-Abdeckung von 15 % bleiben unverändert.

[Vorab festgelegter Prüfplan](PLAN.md) · [Alle 99 Vergleiche](results.csv) · [Datenerhebung](https://github.com/gitterhub0954/market-terminal/actions/runs/49096692014)

## Primärvergleich und Robustheit

Der CFTC Positioning Composite prognostizierte die BTC-Dreimonatsrendite mit einem MAE von **35,48 Prozentpunkten**. Der bis dahin beobachtete Mittelwert erreichte 33,72 und die Prognose null 29,04. Der Vorteil gegenüber dem Mittelwert war **−1,75 Punkte** mit einem 95-%-Blockbootstrap-Intervall von **−5,37 bis +1,48**. Von Januar 2018 bis August 2026 gab es 94 Prognosen, davon 33 mit disjunkten Zielfenstern. Die erste Schätzung nutzte 42 abgeschlossene Trainingspaare. Die positive Korrelation im Testzeitraum (r = 0,25) genügte für eine bessere Prognose nicht.

| BTC-Dreimonatsrendite | Vorteil in Prozentpunkten | 95-%-Intervall | Nach positivem Halbjahr (58) | Sonst (36) |
| --- | ---: | ---: | ---: | ---: |
| Composite, 14 Tage Mindestabstand | −1,75 | −5,37 bis +1,48 | −2,63 | −0,34 |
| Asset Manager | −0,06 | −1,06 bis +0,98 | −0,55 | +0,74 |
| Nicht meldepflichtige Teilnehmer | −1,26 | −5,70 bis +2,91 | −0,23 | −2,92 |
| Leveraged Funds in VIX-Futures | −0,55 | −1,12 bis −0,02 | −0,39 | −0,81 |
| Composite, 91 Tage Mindestabstand | −1,50 | −4,08 bis +0,86 | −3,14 | +1,14 |

Jede Zeile verwendet ein separates Modell. Die drei Einzelbeiträge stammen aus demselben Composite. Der längere Puffer ändert das Ergebnis je nach Marktphase. Er liefert keine stabile Verbesserung. Die Phase folgt nur aus den sechs Monaten bis zur jeweiligen Entscheidung.

## Horizonte und Verlustrisiko

Je Feld stehen der **MAE-Vorteil zur Mittelwertprognose in Prozentpunkten** und in Klammern **Prognosen / disjunkte Fenster**. Positive Werte bedeuten geringere Fehler. Disjunkte Fenster können gemeinsame Randtage haben und statistisch abhängig bleiben. Die Reihen haben unterschiedliche Testperioden.

| Ziel und Prädiktor | 1 Monat | 3 Monate | 6 Monate | 12 Monate |
| --- | ---: | ---: | ---: | ---: |
| BTC · CFTC 14 Tage | −0,64 (96/96) | −1,75 (94/33) | −9,04 (91/16) | −13,96 (87/8) |
| BTC · inverser Realzinsrang | −0,26 (46/46) | −2,04 (44/15) | −4,80 (41/7) | −50,06 (34/3) |
| BTC · FDIC | −1,29 (35/35) | −6,06 (34/34) | −12,75 (33/17) | −80,08 (31/8) |
| Maximaler Drawdown · CFTC 14 Tage | −0,06 (96/96) | −0,15 (94/33) | +0,16 (91/16) | −0,34 (87/8) |
| Maximaler Drawdown · inverser Realzinsrang | +0,32 (46/46) | −0,67 (44/15) | +0,07 (41/7) | +1,31 (34/3) |
| Maximaler Drawdown · FDIC | −0,12 (35/35) | −0,43 (34/34) | −1,13 (33/17) | −3,11 (31/8) |

**Treasury.** Beim einmonatigen BTC-Drawdown erreichte das Realzinsniveau (`TC10`) 4,93 Punkte MAE gegenüber 6,19 für den Mittelwert und 5,64 für den Median. Der Vorteil von +1,26 Punkten (95 % von +0,17 bis +2,40) war in beiden Phasen positiv (+1,07 bei 33 und +1,75 bei 13 Fällen). Das war das einzige vollständig positive von 68 berechenbaren Intervallen in 99 Vergleichen. Die Intervalle sind unbereinigt für Mehrfachtests. Die kurze Testphase ab 2023 und r = 0,02 erlauben keine stabile Richtungsaussage. Der tatsächlich verwendete inverse Rang (`Rates`) verfehlte den Median. Bei der Änderung des nominalen Zehnjahreszinses über drei Monate lag sein Vorteil zum Mittel bei −0,58 Basispunkten (44 Fälle, 95 % von −2,42 bis +0,97). Zinsänderungen messen keine Anlageperformance.

**FDIC.** Der quartalsweise Kreditstress verfehlte bei der BTC-Dreimonatsrendite den Mittelwert in beiden Phasen (−7,55 bei 19 und −4,17 bei 15 Fällen). Für die Veränderung des Anteils notleidender Kredite über ein Quartal betrug der MAE 0,086 Prozentpunkte gegenüber 0,094 beim Mittelwert und 0,042 bei unveränderter Quote (32 Fälle, Vorteil +0,007, 95 % von −0,024 bis +0,036). Auch über zwei und vier Quartale blieb die Nulländerung besser. Der Anteil stammt aus derselben Bankenstatistik und ist wirtschaftlich eng mit den Eingaben verwandt.

## Daten und Grenzen

**Explorative Auswertung eines revidierbaren Stands.** Abruf am 13.12.2026, Daten bis 30.11.2026. Es fehlen historische Erststände mit belegten Verfügbarkeitszeiten. Die Wartefristen und Ausschlüsse des [Prüfplans](PLAN.md) reduzieren das Risiko vorweggenommener Informationen. Spätere Korrekturen und verspätete Veröffentlichungen können weiterhin enthalten sein. Eine echte Point-in-Time-Validierung bleibt offen.

| Quelle und verarbeitete Historie | Verwendung und Grenzen |
| --- | --- |
| U.S. CFTC TFF Futures Only · 662 gemeinsame Scores vom 25.03.2014 bis 24.11.2026 | [Positioning](../../positioning.py) mit mindestens 250 früheren gemeinsamen Wochen in fünf Jahren. Ränge der Nettopositionen relativ zum Open Interest. Beiträge 0,8 × (A − 50), 0,8 × (50 − B), 0,2 × (100 − 2V). A und B betreffen S&P-Futures, V betrifft VIX-Futures. Vertragsauswahl und Ausschlüsse begrenzen die Übertragbarkeit. |
| U.S. Treasury · 1.728 Werte je Kurve vom 02.01.2020 bis 30.11.2026 | Realzins und sein inverser Rang sowie nominaler Zins, jeweils zehn Jahre. [Rangregel](../../model.js) mit mindestens 30 früheren Werten. Bis Anfang 2025 ist das Fünfjahresfenster verkürzt. |
| FDIC Quarterly Banking Profile · 107 Quartale ab Q1 2000, davon 67 Scores ab Q1 2010 bis Q3 2026 | [Structural Credit Stress](../../economy.py) mittelt den Rang der Nettoabschreibungsquote und den inversen Deckungsrang. Vergleich mit 40 vorherigen Quartalen. Veränderungen der Bankenpopulation, Revisionen und wenige Kreditzyklen begrenzen den Test. |
| [Coin Metrics Community](https://github.com/coinmetrics/data) · 5.980 UTC-Tagespreise vom 18.07.2010 bis 30.11.2026 | BTC/USD ab 2014 als eigenständiges Ziel. Eigene Renditen, Phasen und tägliche Verlustpfade aus PriceUSD. [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), nur nichtkommerziell. Das Ergebnis hängt stark von einzelnen BTC-Zyklen ab. |

[Quellen, Nutzungsumfang und Abrufwege](../../sources.py) · [Berechnung der Stichprobe](prepare.py). Keine neuen Freigaben. Der Prüfplan wurde mit Commit `bc24527` vor dem Abruf festgehalten. Der Prüfworkflow war einmalig. Dashboard und Produktionsdaten verwenden keine Studienergebnisse.

## Reproduktion

Im Repository mit Python 3.12 lassen sich alle Prognosen und Vergleiche ohne Netz, Schlüssel oder neue Pakete aus dem [fixierten Panel](panel.json) berechnen.

```sh
python3 -m research.v084.evaluate
git diff --exit-code -- research/v084/results.csv
python3 -m unittest discover -s tests -p test_validation.py -v
```

Die SHA-256-Prüfung in [evaluate.py](evaluate.py) bindet die Auswertung an den dokumentierten Stand. Jede der 618 Zeilen unter `records` enthält Entscheidungsdatum, Horizont in Monaten, vorangegangene BTC-Phase, Signale mit Beobachtungsdatum und Zielwerte. Die Monatsdaten reichen für den Prognosetest. Die ursprünglichen Tagespfade und Wochenberichte werden nicht mitgeliefert. Eine neue Erhebung mit `python3 -m research.v084.prepare` in einer separaten Arbeitskopie ohne Panel benötigt die [Build-Pakete](../../requirements-fundamentals.txt) und kann durch Revisionen abweichen.

In der CSV zählen `windows` alle Paare, `n` die chronologisch simulierten Prognosen und `disjoint` die überschneidungsfreien Zielfenster. `first`, `last` und `min_train` geben die Testtermine und die anfängliche Trainingsgröße an. `BTC` und `MDD` messen Rendite und maximale Verlusttiefe in Prozent, `YieldBP` die nominale Zinsänderung in Basispunkten und `CreditPP` die Veränderung der Noncurrent Loan Rate in Prozentpunkten. `mae`, `mean_mae` und `naive_mae` gehören zum Modell, historischen Mittel und zur Nulländerung bzw. zum Drawdown-Median. `gain` ist `mean_mae − mae`. `r` ist die Pearson-Korrelation von Signal und Ziel. Leere Intervall- und Phasenfelder folgen den Mindestgrößen im Prüfplan oder betreffen nicht anwendbare Phasen. Der Blockbootstrap erfasst die Unsicherheit der beobachteten Fehlerdifferenzen, keine Unsicherheit über Datenrevisionen oder eine künftige Kalibrierung.
