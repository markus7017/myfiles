# Übergabe: Wechsel auf openHAB-5.4-Entwicklung

Stand: 2026-12-29.
Quelle: die 5.3-Umgebung (`~/Dev/openhab-5.3`, im ESACA-Sandbox als `/home/esaca/workspace/openHAB`).
Ziel: die 5.4-Umgebung `~/Dev/openhab-5.4`.
Diese Datei liegt in `myfiles/oh-skills/` und ist damit in beiden Umgebungen verfügbar.
Nach der Übernahme kann sie gelöscht werden; alles Dauerhafte steht in den Skills (`oh-shelly`, `oh-xsense`, `oh-generic`).

## 1. Versionen und Branches upstream

| Linie | Upstream-Branch | Version | Verwendung |
|---|---|---|---|
| 5.4 | `main` | 5.4.0-SNAPSHOT | Entwicklung, alle neuen PRs |
| 5.3 | `5.3.x` | 5.3.1-SNAPSHOT | Legacy-Build; Bugfixes werden von den Maintainern zurückportiert |
| 5.2 | `5.2.x` | 5.2.6-SNAPSHOT | Legacy-Build |
| 4.3 | `4.3.x` | 4.3.12-SNAPSHOT | Legacy-Build (unverändert, bei Bedarf bestätigen) |

Die Legacy-Builds gelten für das Shelly- und das X-Sense-Binding.
Das komplette Rezept steht in `oh-shelly/references/dev-builds.md`.
Kurz:
- **5.3.x:** Build vom Branch-Tip mit `-Dohc.version=5.3.1-SNAPSHOT`. Core hat diese Version noch nicht veröffentlicht (jfrog 404 am 2026-12-29), bis dahin `5.3.0`.
- **5.2.x:** `-Dohc.version=5.2.6-SNAPSHOT` (verfügbar), dazu Jakarta-Revert, `patch_status.py` und `oldtags.sh`.
- **4.3:** wie bisher.
- **Jar-Namen:** `org.openhab.binding.shelly-<5.4.0|5.3.1|5.2.6|4.3.12>-SNAPSHOT[-<buildname>].jar`.
- **Nur 5.2.x-Jars:** Gson-Import `[2.13,3)`.

## 2. Einrichtung der 5.4-Umgebung (Checkliste)

1. Repo `~/Dev/openhab-5.4/git/openhab-addons`: `origin` fetch = `openhab/openhab-addons`, push = Fork `Markus7017/openhab-addons`, so wie bisher.
2. Fork-Branches holen: `git fetch https://github.com/Markus7017/openhab-addons.git '+refs/heads/*:refs/remotes/fork/*'`. Dann lokale Branches für die aktiven Themen anlegen (Liste unten), Backup-Tags mit `git fetch <fork> 'refs/tags/*:refs/tags/*'`.
3. `git config --global rerere.enabled true` setzen, das braucht der gestapelte Kamera-Workflow.
4. Die Skill-Symlinks `~/.claude/skills/oh-{generic,shelly,xsense}` zeigen auf `~/Dev/myfiles/oh-skills/...`. Ein `git pull` in myfiles reicht.
5. Den Arbeitspfad im Skill (`oh-shelly/references/personal.md`) habe ich schon auf `~/Dev/openhab-5.4/git/openhab-addons/...` gesetzt. Falls das Layout anders ist, bitte dort korrigieren.
6. Aus dem 5.3-Workspace übernehmen:
   - `security-review-shelly.md`: Der Skill verweist jetzt auf `~/Dev/openhab-5.4/security-review-shelly.md`.
   - `security-issue-core-draft.md`: vertraulich, gehört nicht in öffentliche Issues.
7. Claude-Projekt-Memory: Die Memory-Datei hängt am Projektpfad. Es gab nur einen Eintrag, „Channel trade-off: nur Einstellungen, die man zur Laufzeit ändert, werden Channels“. Der steht auch in `oh-shelly/references/devices/camera.md`. Bei Bedarf in die neue Projekt-Memory übernehmen.
8. In der Sandbox die Access-Rules prüfen: `github.com` (POST für Push), `api.github.com` (POST/PATCH), `openhab.jfrog.io`, `storage.googleapis.com`, `repo.maven.apache.org`, `repo1.maven.org`, `registry.npmjs.org`. Den Fork-Owner immer als `Markus7017` schreiben, weil der Proxy die kleingeschriebene Variante schwärzt.
9. Eclipse/openhab-distro: Im Demo-Launcher die Versionsranges auf 5.4.0 umstellen, z. B. X-Sense `[5.4.0,5.4.1)`, siehe `oh-xsense/references/architecture.md`.

## 3. Offene PRs (alle gegen `main`)

| PR | Branch (Fork) | Stand | Nächster Schritt |
|---|---|---|---|
| #22788 Shelly Camera + Window Camera (closes #21865) | `shelly_camera_pr1` @518340c66e | Draft, im Feld getestet (scheuerer, SeveranExp/Pedro, dk8pn) | scheuerers Bericht vom 27.12. (PR 2) und Pedros Bericht vom 26.12. beantworten (Discovery-Fehlschlag bei Pedro, 3 statt 5 Stufen bei der Motion-Sensitivity); danach Ready for Review |
| #22487 Alarm-Kanal bei Aufwachgründen (closes #20467) | `shelly_fix_alarm` @87e6c79ce8 | Am 29.12. gepusht: Smoke-NotifyEvents `alarm`/`alarm_test`/`alarm_off` werden behandelt, Events ohne Präfix von smoke/flood werden qualifiziert, kein doppeltes `ALARM_TEST` mehr | Jars `fixalarm` neu bauen und veröffentlichen, PR-Body aktualisieren (Abschnitt „Changes“ ist veraltet, M5-Zeile entfernen), Antwort an matmai posten (Entwurf in Abschnitt 6) |
| #22486 lastEvent/eventCount bei Multi-Relay (closes #21205) | `shelly_fix_relaycha` @01afbfb97f | alaub81 hat es am 21.12. auf 5.3.0.RC1 bestätigt | `work in progress` entfernen, M5-Zeile aus dem Body entfernen, Review anfragen |
| #22488 TRV-Zieltemperatur nach Wake-up (closes #16410) | `shelly_fix_trv_targettemp` @0031fa86e1 | Kein Tester-Feedback seit 28.11. | TheTrueRandom erinnern oder einen anderen Tester suchen |

Alle vier Branches basieren noch auf der 5.3-Linie.
Vor dem nächsten Push auf `origin/main` rebasen.
Seimes #22905 (Relay-States und dynamische Channels bei Re-Init, seit 29.12. in `main`) ändert den Init-Pfad in `ShellyBaseHandler`, dort sind Konflikte wahrscheinlich.

## 4. Issues mit Handlungsbedarf

| Issue | Thema | Offen |
|---|---|---|
| #21865 | Shelly Camera | Zonen-Fix (`Shelly.GetComponents`, 94918105f0 auf `shelly_camera_pr2`) ist noch in keinem veröffentlichten Jar; `camerapr2` neu bauen und dk8pn um einen Retest bitten (Entwurf in Abschnitt 6) |
| #16727 | Plus UNI Pulse Counter | ajaysanan fragt am 29.12. erneut nach einem PR und bietet Hilfe an. Branch `shelly_unipc` rebasen, PR öffnen, antworten |
| #22429 | H&T Low-Battery | dk8pn hat es bestätigt („ready to merge“); Branch `shelly_fixlowbat` rebasen, PR öffnen |
| #21874 | The Pill | matmai fragt nach dem Merge; Branch `shelly_pill` rebasen, PR öffnen; Antwort zu getrennten Sensoren (UNDEF) ist entworfen, aber nicht gepostet |
| #19007 | Virtual Components | Branch `shelly_vcomponents` ist PR-reif (Review ohne Befunde); rebasen und PR öffnen; die `Shelly.GetComponents`-DTOs mit den Kamera-Zonen-DTOs vereinheitlichen |
| #20351 | getTimestamp | alaub81 hat es bestätigt; `shelly_fixtimestamp` rebasen, PR öffnen |
| #21166 | X-Sense | SirDocBrown (eigener Fork mit Live-States aus dem Shadow, Robustheit, weiteren Thing-Typen) möchte einen WIP-Stand sehen; du hast „back next week“ geantwortet. Entscheiden, wie sich die Arbeiten zusammenführen lassen (siehe `oh-xsense/pr-plan.md`) |
| #23096 | Firmware-Update/lokale Installation Gen2+ (webcharlyx, 29.12.) | Fragt, ob du daran arbeitest, sonst würde er einen PR schreiben. Antworten; Bezug zu #21272 |
| #21620 | mDNS-Probes | GraV1337y hat gemessen, dass die wiederholten Probes auf 5.1.3 Sockets leaken (BACK-079/080); der geplante mDNS-PR löst auch scheuerers Discovery-Last |
| #22130 | IP-Wechsel | Branch `shelly_dyniprestart`, Feldtest des Offline-Symptoms fehlt |
| #15403 | Pro Dual Cover PM | seimenb hat am 11.11. `Shelly.GetStatus` geliefert; mit `shelly_procover2pm` abgleichen |
| #21915 | „RPC connection closed abnormally“ | ErikDB87s Logs im Community-Thread t/170650 auswerten |
| #22496 | Plug-S ohne Verbrauch | Reporter: nach Neustart ok → schließen |
| #20953 | LoRa | lsiepel bittet zu bestätigen, dass #19006 alles umsetzt, oder zu sagen, was fehlt |

## 5. Branches

Die vollständige, verifizierte Tabelle steht in `oh-shelly/references/branches.md`.
Jeder lokale Branch liegt mit identischem Tip auf dem Fork.
Fork-Branches ohne PR (Auszug):
- **Kamera:** `shelly_camera_pr2`/`pr3`, gestapelt auf `pr1`. Kein PR, bis #22788 gemergt ist; das ist deine Entscheidung.
- **Fixes und Features:** `shelly_fixlowbat`, `shelly_unipc`, `shelly_pill`, `shelly_vcomponents`, `shelly_fixtimestamp`, `shelly_fixshutdown`, `shelly_fix_pollingstop`, `shelly_dyniprestart`, `shelly_thermostat_schedule`, `shelly_procover2pm`, `shelly_extaddon`, `shelly_fixfw20`, `shelly_local_ip_subnet`.
- **X-Sense:** `xsense-pr1`, `xsense_beta`.

Ältere Fork-Branches ohne PR (vor 2026-09) habe ich behalten, weil ihr Code nicht in `main` ist. Die Liste steht in `branches.md`; vor dem Löschen bitte jeweils entscheiden.

## 6. Ausstehende Beiträge (Entwürfe)

Die Antworten sind noch nicht gepostet, weil die verlinkten Jars erst gebaut und veröffentlicht werden müssen.

**#22487 an matmai** (nach dem Veröffentlichen von `fixalarm` 5.4.0/5.3.1/5.2.6):

> @matmai thanks a lot for testing and for the log, both findings were real bugs.
> The Plus Smoke reports the alarm test twice: as NotifyEvent `alarm_test` (which the binding didn't handle) and, two seconds later, as wake-up reason.
> Smoke events are handled now (`alarm` → `ALARM`, `alarm_test` → `ALARM_TEST`, `alarm_off` clears silently), and the wake-up reason no longer triggers the same alarm a second time.
> Flood Gen4: the binding expected `flood.alarm`, but the device most likely sends `alarm` with component `flood:0`, like the Smoke. Both forms are accepted now, so `FLOOD` and `SENSOR_ERROR` should be reported again.
> Could you please re-test the smoke alarm test and a flood alarm with the new jar? If the flood alarm is still missing, please post the `NotifyEvent received` DEBUG line of the Flood.

**#21865 an dk8pn** (nach dem Veröffentlichen von `camerapr2`):

> @dk8pn thanks, that was exactly the missing piece! `CameraZone` is a dynamic component, and the device doesn't include dynamic components in `Shelly.GetConfig`. The binding now reads them with `Shelly.GetComponents`.
> After installing the new `camerapr2` jar, a `zones#motion200` channel labelled `Zone_Total` should appear (plus one per further enabled motion zone), and motion in the zone switches it ON.

Danach in myfiles die `5.3.0`-Jars durch `5.3.1`-Builds ersetzen und `5.2.5` durch `5.2.6`, sobald die jeweiligen Branches neu gebaut sind.

## 7. Bereinigung am 2026-12-29 (zur Nachvollziehbarkeit)

- **Gepusht (vorher nur lokal):** `shelly_fix_alarm` (+2 Commits), `shelly_camera_pr2`, `shelly_camera_pr3`, `shelly_dyniprestart`, `shelly_fix_pollingstop`, `shelly_fixlowbat`, `shelly_local_ip_subnet`, `shelly_thermostat_schedule`. Dazu alle lokalen Backup-Tags (`backup/*`, `cam-pr1-base`, `cam-pr2-base`).
- **Gelöscht, lokal und auf dem Fork (PR gemergt, Tip = PR-Head, Code bleibt über `refs/pull/<N>/head` erreichbar):** `shelly_fix_plugusg4` (#22485), `shelly_refnullable` (#22416), `shelly_wdscreen` (#22490).
- **Nur auf dem Fork gelöscht:** `shelly_debuglog` (#21881), `shelly_debugstats` (#21883), `shelly_fixg2error` (#22128), `shelly_walldisplay_media` (#21653), außerdem `shelly_fix_bluscript`, `shelly_fixplugusg4` und `shelly_fixfloodg1`, deren Commits vollständig in `main` sind.
- **Nur lokal gelöscht:**
  - `shelly_camera_pr1_squashed`: Tree identisch mit 537e0e79c0, ist in `pr1` enthalten.
  - `shelly_fixalarm`, `shelly_fixrelaycha`, `shelly_fixtrv_targettemp`: gleicher Patch wie der erste Commit des jeweiligen PR-Branches. Die älteren Varianten auf dem Fork bleiben.
  - `pr20800`: Review-Checkout von Holgers gemergtem Jakarta-PR.
- **Gelöschte SHAs zur Wiederherstellung:** c7cc32564e, 3f38c4390e, 9b8c2d2d52, babc838bc6, 31fec250b2, 15cdaa0b70, 0031fa86e1, 700f90db83, e728f2e7fe, 2d9ccbf1bb, e37946adec, a92a430b21, c484d6c58c, 1ce415df79, b0e810666d. Holen lassen sie sich z. B. mit `git fetch origin pull/<N>/head`.
- **myfiles:** Entfernt habe ich die M5-Jars (`5.3.0.M5-SNAPSHOT`, `…-fixtrv_targettemp`) und die überholten DEV-Jars `5.2.1-SNAPSHOT.jar` und `5.2.3-SNAPSHOT.jar`. Die übrigen Jars gehören zu offenen Themen. Die Jars gemergter PRs waren schon vorher entfernt.
- **Skills:** `branches.md` neu geschrieben, `dev-builds.md` auf 5.4/5.3.x/5.2.x/4.3 umgestellt, Backlog um erledigte Punkte bereinigt, X-Sense-Versionen und -Status aktualisiert, `scripts/m5-settings.xml` gelöscht, veraltete Einträge in `cross-cutting-rules.md` entfernt.

## 8. Was in der 5.3-Umgebung bleibt (nicht übertragbar)

- **Lokaler Tag `backup/presence-prerebase`:** Der Push wurde abgelehnt, weil er eine Workflow-Datei enthält und das Token keinen `workflow`-Scope hat. Das Thema (#20992) ist gemergt, der Tag zeigt einen Stand vor dem Rebase. Wenn du ihn behalten willst, auf dem Mac mit einem Token mit `workflow`-Scope pushen.
- **Stash `stash@{0}` auf `shelly_fix_wakeup_test`:** Debug-Ausgaben in `onDeviceWakeup`, der PR #21960 ist gemergt. Wahrscheinlich entbehrlich.
- **Scratch-Worktrees unter `/tmp/claude-…`** (Legacy-Build `wt525` mit Revert-Patches, Kamera-Worktrees): Sie enthalten keinen ungesicherten Commit-Code.
