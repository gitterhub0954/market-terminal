# Bereinigungsplan für PR 6

**Die produktive V0.8 kann bis zur Bereinigung weiterhin betroffen sein.** Der Patch schützt nur neu erzeugte Builds des Entwicklungszweigs. Er stoppt weder das veröffentlichte Dashboard noch den bisherigen Zeitplan auf main. Ein erfolgreicher PR-Test bereinigt keine Kopien.

## Inventur am 12.12.2026 UTC

- GitHub meldete Pages als `built` aus einem Workflow, zuletzt auf main in Lauf 48988434632 (4b99c5f). Der erzeugende Code schreibt `_site/data.json` einschließlich Reihen, Ableitungen und `fundamentals.editions`. Betroffen sein können der Pfad `/market-terminal/data.json`, alte Skripte und HTML-Einstiege, Pages-Artefakte, CDN-Kopien und Browsercaches. Kein erneuter Abruf des alten Dateninhalts.
- Actions-Inventar vor der Umstellung um 18:40 UTC über die Repository-API. 79 Artefakte, davon 19 Pages, 20 Echtdaten-Bildpakete und 40 gesonderte Simulationspakete. Null Actions-Caches bei der Abfrage, keine Releases. Die im ersten PR-Entwurf vorgesehene Cache-Familie `observations-081-*` und `observations-*`-Archive waren an main gebunden und im Inventar nicht vorhanden. Das schließt abgelaufene oder lokale Kopien nicht aus.
- 77 frühere Workflow-Läufe vor Beginn der Sperre sind unten als Prüfmenge erfasst. Alte Diagnosen können Reihenkennungen, Frequenzen, Einheiten, Datumsgrenzen, Endwerte, Beitragswerte und Fälle mit mehreren Datenständen enthalten. Auch Check-Annotationen, Berichte, PR-Beschreibungsverlauf und Workflow-Zusammenfassungen prüfen. Die Tabelle klassifiziert nach Erzeugercode und Metadaten. Keine Behauptung, dass jeder Lauf geschützte Inhalte enthielt. Ein vollständiger Zugriff auf historische ZIPs und Protokolle war hier nicht möglich. Sie wurden nicht erneut kopiert.
- Historische Git-Dateinamen enthalten keine versionierten Markt-CSV- oder Snapshot-JSON-Dateien. Die zwölf PR-Aufnahmen in Commit `2c442b9` für 390, 820 und 1180 Pixel wurden im neuen Dateistand aus der Versionierung genommen. `creditStress` und `momentum` können Altwerte zeigen, `quality` abhängige Metadaten, `fear` das frühere Label und ggf. Statusinformationen. Objekte und frühere Links können erreichbar bleiben. Die Bitcoin-Bilder laut Herkunft Coin Metrics und die markierten Simulationen getrennt bewerten. Alte HTML-Dateien und Branches auf Einbettungen prüfen.
- Lokaler Altordner `_site/` mit `data.json` vorhanden und ausgeschlossen. Ebenso `.observations/`, `audit.json`, `test-results/` und frühere Downloads auf Entwicklergeräten oder selbst verwalteten Runnern berücksichtigen. Keine Übernahme in den neuen Snapshot. Die frühere Implementierung konnte zudem Browserdaten anderer Anbieter speichern, etwa Shiller. Diese getrennt beurteilen.

## Maßnahmen in Reihenfolge

1. **Betreiberentscheidung zum laufenden Betrieb vorziehen.** Bis zur Freigabe weder alte Jobs erneut starten noch alte Artefakte als Rollback einsetzen. Durch den Repository-Inhaber den bisherigen Zeitplan aussetzen und gegebenenfalls Pages vorübergehend sperren lassen. Auch alte Tags, PR- und manuelle Workflows kontrollieren. Bestehenden API-Schlüssel nach Prüfung anderer Verwendungen sperren bzw. entfernen lassen. Kein Zugriff auf seinen Wert erforderlich.
2. **Umfang festhalten.** Vor Maßnahmen Inventar erneut abfragen und die seit diesem Stichtag auf main entstandenen Läufe ergänzen. Nur IDs, Erzeugercode, Status, Fristen und Verantwortliche dokumentieren. Keine Sicherung von Marktinhalten anfertigen. Vertrags- und Aufbewahrungspflichten einschließlich der gesonderten Bestimmungen bei einer Beendigung der API-Lizenz prüfen. Keine Beendigung oder erfolgte Vernichtung unterstellen.
3. **Nach gesonderter Freigabe ersetzen.** Ausschließlich aus geprüftem main mit leerem Ziel und deaktivierten Altwegen neu veröffentlichen. Verifizieren, dass nur `build.ASSETS` und `direct-v1.json` vorhanden sind. Per HEAD auf den alten Datenpfad einen 404/410 prüfen, bei Bedarf CDN-Invalidierung über GitHub veranlassen. Keine alten Snapshots zur Gegenprobe laden. Deploy-Job, Commit, Datum und Ergebnis festhalten.
4. **Nach Löschfreigabe bereinigen.** Priorität bei öffentlich erreichbaren Pages-Artefakten, Echtdaten-Screenshots und betroffenen Protokollen. Nach IDs gezielt entfernen beziehungsweise Ablauf verifizieren. Check-Annotationen, alte Deployment-Verweise, PR-Historie und Raw-/CDN-Links gesondert nachprüfen. Falls GitHub keine gezielte Entfernung erlaubt, Betreiber über Support klären lassen. Keine pauschale Löschung von Simulationen. Caches erneut inventarisieren, lokale Altdateien und bekannte Kopien einbeziehen. Browser- und Drittkopien sind nicht zentral widerrufbar.
5. **Git separat entscheiden.** Alte Bildobjekte, Branches, Forks und Klone bleiben nach einem normalen Commit bestehen. Ein eventuelles Umschreiben der Historie einschließlich Abstimmung mit Fork-Betreibern und GitHub benötigt eine ausdrückliche zusätzliche Zustimmung. Kein Force-Push. Abschluss erst nach dokumentierter Kontrolle einschließlich verbliebener Ausnahmen und eventuell erforderlicher Bestätigungen gegenüber dem Anbieter.

## Prüfverzeichnis

Erste Spalte ist die Run-ID für Logs und Check-Annotationen. Ein Strich bezeichnet kein zugeordnetes Artefakt im Inventar. Die letzte Spalte nennt die damalige Artefakt-ID mit Ablauf in UTC. Ein abgelaufenes Artefakt belegt keine Löschung weiterer Kopien.

| Run | Branch | Ereignis | Pages | Echtbilder | Simulation |
| --- | --- | --- | --- | --- | --- |
| 49008013216 | feature/quality-v0.8.1 | pull_request | – | – | 16631415616 (2026-12-17 18:09) |
| 49007643416 | feature/quality-v0.8.1 | workflow_dispatch | – | 16630788291 (2026-12-17 18:06) | 16630608332 (2026-12-17 18:05) |
| 49007301439 | feature/quality-v0.8.1 | workflow_dispatch | – | 16630897885 (2026-12-17 18:03) | 16630529159 (2026-12-17 18:02) |
| 48997338936 | feature/quality-v0.8.1 | workflow_dispatch | – | 16626756249 (2026-12-17 16:27) | 16626317109 (2026-12-17 16:26) |
| 48996904132 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48996804053 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48996707876 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48996563245 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48996409788 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48996272788 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48996239138 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48996165980 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48996100550 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48995998054 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48995906001 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48995862255 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48995740902 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48995666678 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48995597714 | feature/quality-v0.8.1 | workflow_dispatch | – | – | – |
| 48988434632 | main | push | 16622602822 (2026-12-13 15:01) | 16623085871 (2026-12-17 15:00) | 16622722670 (2026-12-17 14:58) |
| 48983352696 | feature/fundamentals-v0.8 | pull_request | – | – | 16620562246 (2026-12-17 14:07) |
| 48983302372 | feature/fundamentals-v0.8 | workflow_dispatch | – | 16620602425 (2026-12-17 14:08) | 16620890566 (2026-12-17 14:06) |
| 48982772078 | feature/fundamentals-v0.8 | workflow_dispatch | – | 16620098803 (2026-12-17 14:03) | 16620397631 (2026-12-17 14:01) |
| 48982161710 | feature/fundamentals-v0.8 | workflow_dispatch | – | – | 16619947438 (2026-12-17 13:54) |
| 48982055930 | feature/fundamentals-v0.8 | workflow_dispatch | – | – | – |
| 48981873323 | feature/fundamentals-v0.8 | workflow_dispatch | – | – | 16620330486 (2026-12-17 13:50) |
| 48981767450 | feature/fundamentals-v0.8 | workflow_dispatch | – | – | 16620101289 (2026-12-17 13:49) |
| 48981671453 | feature/fundamentals-v0.8 | workflow_dispatch | – | – | 16619697113 (2026-12-17 13:48) |
| 48981604498 | feature/fundamentals-v0.8 | workflow_dispatch | – | – | 16619901020 (2026-12-17 13:47) |
| 48981482885 | feature/fundamentals-v0.8 | workflow_dispatch | – | – | 16619583386 (2026-12-17 13:46) |
| 48981392805 | feature/fundamentals-v0.8 | workflow_dispatch | – | – | 16620155086 (2026-12-17 13:45) |
| 48975885761 | main | push | 16617067723 (2026-12-13 12:49) | 16617451949 (2026-12-17 12:49) | 16617885870 (2026-12-17 12:47) |
| 48975205856 | feature/positioning-v0.7.2 | pull_request | – | – | 16617301786 (2026-12-17 12:40) |
| 48975200417 | feature/positioning-v0.7.2 | workflow_dispatch | – | 16616669752 (2026-12-17 12:42) | 16617201974 (2026-12-17 12:40) |
| 48974718321 | feature/positioning-v0.7.2 | pull_request | – | – | 16617036004 (2026-12-17 12:34) |
| 48974673178 | feature/positioning-v0.7.2 | workflow_dispatch | – | – | 16616469058 (2026-12-17 12:34) |
| 48974192024 | feature/positioning-v0.7.2 | workflow_dispatch | – | 16616443982 (2026-12-17 12:31) | 16616558406 (2026-12-17 12:29) |
| 48972993843 | main | push | 16616690469 (2026-12-13 12:18) | 16615859667 (2026-12-17 12:18) | 16616695032 (2026-12-17 12:16) |
| 48972215883 | feature/cftc-v0.7.1 | pull_request | – | – | 16616291028 (2026-12-17 12:07) |
| 48972176865 | feature/cftc-v0.7.1 | workflow_dispatch | – | 16616510015 (2026-12-17 12:09) | 16616355470 (2026-12-17 12:07) |
| 48970902684 | main | push | 16615715959 (2026-12-13 11:54) | 16615825658 (2026-12-17 11:54) | 16614534686 (2026-12-17 11:53) |
| 48967646453 | feature/terminal-v0.7 | pull_request | – | – | 16614485727 (2026-12-17 11:17) |
| 48967447984 | feature/terminal-v0.7 | workflow_dispatch | – | 16613643346 (2026-12-17 11:16) | 16613941938 (2026-12-17 11:15) |
| 48967083600 | feature/terminal-v0.7 | workflow_dispatch | – | 16613513653 (2026-12-17 11:12) | 16613810821 (2026-12-17 11:11) |
| 48966776011 | feature/terminal-v0.7 | workflow_dispatch | – | 16613617196 (2026-12-17 11:09) | 16613830786 (2026-12-17 11:07) |
| 48966595744 | feature/terminal-v0.7 | workflow_dispatch | – | 16613363421 (2026-12-17 11:06) | 16613860351 (2026-12-17 11:05) |
| 48966503492 | feature/terminal-v0.7 | workflow_dispatch | – | – | 16613536987 (2026-12-17 11:04) |
| 48964994776 | main | push | 16612462759 (2026-12-13 10:49) | 16612737061 (2026-12-17 10:49) | 16612877691 (2026-12-17 10:47) |
| 48962418140 | feature/terminal-v0.6 | pull_request | – | – | 16611404503 (2026-12-17 10:19) |
| 48962413952 | feature/terminal-v0.6 | workflow_dispatch | – | 16611323333 (2026-12-17 10:21) | 16612046991 (2026-12-17 10:20) |
| 48962231496 | feature/terminal-v0.6 | pull_request | – | – | 16611213033 (2026-12-17 10:17) |
| 48962225656 | feature/terminal-v0.6 | workflow_dispatch | – | 16612075683 (2026-12-17 10:19) | 16611279544 (2026-12-17 10:17) |
| 48962103585 | feature/terminal-v0.6 | pull_request | – | – | 16611901622 (2026-12-17 10:16) |
| 48962097423 | feature/terminal-v0.6 | workflow_dispatch | – | – | 16612060850 (2026-12-17 10:16) |
| 48960692105 | feature/terminal-v0.6 | pull_request | – | – | 16611251369 (2026-12-17 10:00) |
| 48960483498 | feature/terminal-v0.6 | workflow_dispatch | – | 16610836646 (2026-12-17 09:59) | 16610484124 (2026-12-17 09:58) |
| 48960436040 | feature/terminal-v0.6 | workflow_dispatch | – | – | – |
| 48960294199 | feature/terminal-v0.6 | workflow_dispatch | – | – | – |
| 48960171348 | feature/terminal-v0.6 | workflow_dispatch | – | – | – |
| 48960109807 | feature/terminal-v0.6 | workflow_dispatch | – | – | – |
| 48956007630 | main | push | 16609211425 (2026-12-13 09:08) | – | – |
| 48955327947 | main | push | 16609080912 (2026-12-13 09:01) | – | – |
| 48954866888 | main | push | 16608107904 (2026-12-13 08:55) | – | – |
| 48954491475 | main | push | 16608371679 (2026-12-13 08:51) | – | – |
| 48951324769 | main | schedule | 16606567832 (2026-12-13 08:16) | – | – |
| 48916417454 | main | push | 16589849576 (2026-12-13 02:00) | – | – |
| 48915959218 | main | push | 16590817322 (2026-12-13 01:55) | – | – |
| 48915452174 | main | push | 16590960847 (2026-12-13 01:51) | – | – |
| 48915141078 | main | push | 16590777136 (2026-12-13 01:48) | – | – |
| 48914579172 | main | push | 16589213857 (2026-12-13 01:43) | – | – |
| 48914549083 | main | push | – | – | – |
| 48914416544 | main | push | – | – | – |
| 48914398179 | main | push | – | – | – |
| 48914144838 | main | push | 16589633360 (2026-12-13 01:38) | – | – |
| 48913506948 | main | push | 16590566592 (2026-12-13 01:33) | – | – |
| 48912811201 | main | push | 16589251279 (2026-12-13 01:26) | – | – |
| 48910906592 | main | dynamic | 16587973505 (2026-12-13 01:10) | – | – |
