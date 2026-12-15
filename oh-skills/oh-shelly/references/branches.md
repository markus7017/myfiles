# Active Branches

<!-- KEYWORDS: open branches, open PRs, branch status, shelly_fixdispose, disposed handler, shelly_fix_nometers, shelly_fixi18ntypos, shelly_plus_pro_dimmer, shelly_walldisplay_media, Wall Display, shelly_ws90, WS90, shelly_bluweather, media player, X2i, XL, shelly-core-light-model, shelly_vcomponents, Virtual Components -->

Last live-verified against `gh api`/`git for-each-ref`: 2026-12-14 (#22485, #22490 merged; jars of merged #22416 `refnullable` removed from myfiles; DEV build 5.3.0/5.2.5 from main 662f423a36) (local branches of merged PRs #21881/#21883/#22128/#21653/#21946/#21960 deleted with their myfiles builds; branches without a PR are kept, since they relate to an issue) (rows `shelly_plugpmg3` and `shelly-core-light-model` updated 2026-09-26; `shelly-core-light-model` row content updated again 2026-09-27, not re-verified against `gh api`). **Always re-verify before trusting an entry** — this table drifts from reality between sessions (PRs merge/close, branches get created/rebased/deleted) and no automation keeps it in sync. Before acting on a row: `gh pr view <N> --json state,merged,mergeable` for PR status; `git diff main...<branch> --stat -- bundles/org.openhab.binding.shelly` (path relative to repo root) for actual content — a branch/commit-message name is not proof of what it contains, and a local branch can carry unrelated-binding commits mixed into its history that need a rebase/cleanup pass before a PR.

Merged/closed branches get **one line** — git/PR history already holds the full session-by-session detail. Open branches keep only current-state, actionable information (unanswered threads, dirty/conflicting state, "no PR yet"), not narrative. Update this table when switching or creating a branch.

## Open — actionable

| Branch | Status | PR | Topic |
|---|---|---|---|
| `shelly_fix_relaycha` | PR open 2026-11-27; 2026-12-12 rebased, built green (1655 tests), pushed 01afbfb97f, 5.3 jar `fixrelaycha` published, alaub81 answered — awaiting tester/review. PR body still lists the M5 jar (PATCH blocked by egress, prepared text in session scratchpad) | #22486 (#21205) | lastEvent/eventCount for multi-relay Gen2+ devices with fewer inputs than relays 2026-12-12 full build green in sandbox (spotless clean, tests 0 failures, markdownlint 0); push blocked (github.com rule GET-only) — push, 5.3 jar publish, PR body update and drafted comments still pending. |
| `shelly_fix_alarm` | PR open 2026-11-27; 2026-12-12 matmai's request implemented (`alarm`/`alarm_test` trigger the alarm channel again, like Flood), built green (1677 tests), pushed 9c65757fba, 5.3 jar `fixalarm` published, matmai answered — awaiting re-review. PR body "Changes" still outdated + M5 line (PATCH blocked) | #22487 (#20467) | Don't trigger alarm channel for routine battery wake-up reasons 2026-12-12 full build green in sandbox (spotless clean, tests 0 failures, markdownlint 0); push blocked (github.com rule GET-only) — push, 5.3 jar publish, PR body update and drafted comments still pending. |
| `shelly_fix_trv_targettemp` | PR open 2026-11-27, test requested from TheTrueRandom | #22488 (#16410) | Queue TRV target temperature while asleep, apply on next wake-up |
| `shelly_fixlowbat` | 2026-12-14: local only (worktree scratchpad/wt-lowbat), commit 4bb42a24a6 on main 662f423a36, full build 1662 green; jars 5.3.0 + 5.2.5 `fixlowbat` published, test requested from dk8pn (issue comment 7715782031, 5.2.5 link added 2026-12-15); no push, no PR | — (#22429) | Gen1 CoIoT battery update also re-evaluates `lowBattery` (threshold, charger, -1 unknown), alarm on OFF→ON; `ShellyComponentBattery.isLowBattery` shared with the HTTP path |
| `shelly_dyniprestart` | Local only (2026-10-30), 4 commits, no push or PR yet. Review fixes done (config move, identity check, init retry). Open: field test of the offline symptom | — (issue #22130) | Reconnect a thing when its device reports a new IP |
| `shelly_camera` | Rebased on main 952ec41867 (2026-10-09), commits 2f27297ec5/be708a0410/50b8dca8f3 (PR 1 scope of #21865), pushed to fork, no PR yet | — | Shelly Camera: thing type shellypluscamera, ShellyCameraHandler, camera group, events, RTSP URL properties; build -Dohc.version=5.2.1, build id `camera` |
| `shelly_camera_pr1` | 2026-12-12: rebased on origin/main f8d24491d0, re-organized into 5 commits (thing type → DTO/RPC → handler → Media guard → Window Camera, tip 537e0e79c0, each built), pushed to fork; draft PR #22788 (enhancement, WIP, no reviewers); camera jars 5.3.0 + 5.2.5 in myfiles; issue comment #21865; PR body `Closes #21865` (linked, 2026-12-12); PR comment with jars + test checklist; community post t/56862 #6002 (public thread, #66/#67 in t/169418 went to a private message by mistake); first field test by scheuerer (Camera S1CM-0DXW00 fw 2.3.99-cam14, OH 5.2.5): all tested functions PASS, reply 7661369528 (EOF analysis, TRACE log requested); 2026-12-14: +2 commits f71be1199d (camera config_changed → settings refresh) and 518340c66e (storage:0 channels device#storageState/Size/Free), tip 518340c66e pushed, 1679 tests green, new camera jars 5.3.0/5.2.5, PR comment 7682233970 (trace results, double mDNS → separate PR, questions to dk8pn on event channel) | #22788 | Camera PR 1 for #21865 (Camera + Window Camera) |
| `shelly_camera_pr2` | 2026-12-14: rebased onto shelly_camera_pr1 518340c66e as one commit b596c99d1c (+ zone `config_changed` → settings refresh, 2 zone notify tests), full build 1693 green. **Local only (user decision 2026-12-14): no PR until #22788 is merged**, draft PR #22828 opened by mistake and closed, fork branch deleted. Plan table posted in issue #21865 (comment 7707761858); test jars 5.3.0/5.2.5 build id `camerapr2` (contain PR 1, replace `camera`) published, linked in issue comment 7707992470 | — | Camera PR 2: snapshot + takeSnapshot, lastEvent*/lastEventImage, camerazone motion channels (zones group), GET Digest auth; build id `camera` |
| `shelly_camera_pr3` | 2026-12-15: local only (worktree scratchpad/wt-pr3), on top of shelly_camera_pr2 b596c99d1c; commits d571be6153 WebRTC live view (servlet /shelly/camera/<token>/<stream>, camera#webrtcUrlMain/Sub), be6b2c6f9e visionState, a1122241db RTSP/ONVIF guard (no video.*/onvif.* channels, by decision); full build 1714 green; no push, no PR, no jar yet | — | Camera PR 3: live view + talk |
| `shelly_pill` | Pushed to origin 2026-10-10 (d36734a93b, 3 commits on main, rebased incl. Lighting model), full review done, no PR yet; #21874: disconnected-sensor UNDEF reply drafted, not posted | — | The Pill: peripheral mapping, pin-aligned I/O groups, button-mode triggers, sensor UNDEF/lastUpdate; Pill mapping kept out of shared hunks to avoid conflicts with vcomponents/debuglog; default (5.3) build only, -Dohc.version=5.2.1 no longer compiles; build id `pill` |
| `shelly_debuglog` | PR #21881 open. 2026-10-10: merged `origin/main` (b3372df951, no force-push; conflicts in ShellyHttpClient/Shelly2ApiRpc resolved onto per-nonce nc counter), full review done (1 MINOR: device ERROR/WARN lines logged at WARN vs. docs DEBUG/TRACE; 1 NIT test warning), PR body updated to template; 0105a5808e+23d68fafbb pushed: DTO renamed to `Shelly2DeviceJsonDTO` (Sys config structs, no per-category DTO classes), auth header via `ShellyHttpClient.buildAuthHeader` (reuses digest core), socket URI from `config.getDeviceSocketAddress()` like Shelly2RpcSocket, insertions relocated → trial merges clean vs #20386/#21653/#21883/#21911 | — | Gen2+ Debug Log WebSocket streaming via `device#deviceDebug` + Shelly Manager actions; contains Lighting model now, default (5.3) build only; build id `debuglog` |
| `shelly_fixdispose` | Open, pushed to `ErikDB87:shelly-fix-disposed-handler-status-warning`, reviewed by lsiepel, awaiting ErikDB87 re-test + log confirmation | #21641 | Ignore thing status updates after dispose — TOCTOU dispose-race fixes in `ShellyBaseHandler`/`Shelly2RpcSocket`/`Shelly2ApiRpc`. |
| `shelly_walldisplay_media` | Open, mergeable=CONFLICTING (needs rebase), opened 2026-09-13, labels `enhancement`+`work in progress` | #21653 | Wall Display media player, thermostat, attached sensor battery. |
| `shelly_procover2pm` | Pushed, no PR (deliberately); test build `-procover2pm` posted on issue #15403 asking participants for `/status`, `Shelly.GetStatus`, `Shelly.GetConfig` | #15403 | Pro Dual Cover PM (`SPSH-002PE16EU`, `shellypro2cover`): 2 covers + 2 meters, per-index roller groups. Awaiting real device data to confirm UID, mDNS name, input pairing. |
| `shelly_refapi2rc` | Open, re-implemented on main 2026-10-03 (head 4f43f43e63, build with -Dohc.version=5.2.1), labels `bug`+`additional testing preferred`+`work in progress` | #20386 | RpcSocket stale-session/dispose hardening, rpcSocket lock guard, safe list publish, rollerStatus removed. authInfo left to #21857. |

## Branch only, no PR yet

| Branch | Status | PR | Topic |
|---|---|---|---|
| `shelly_fixfw20` | No PR. Rebased onto `origin/main` 2026-10-09 and pushed (76adc1dbeb): dropped commits already upstream (nonce/429 → #21857, immediate-429-retry superseded by #21857 delayed retry, multi-switch temp → #21725, watchdog → #21690). 6 commits left, 28 files, +1376/−49, build green (1487 tests). Remaining content duplicates open PRs: stale-session → #20386, diagnostics/HEALTH/timeout-correlation → #21883, debug log → #21881; only unique commit is the dedicated thread pool. Backup: local `shelly_fixfw20_prerebase`. | — | Firmware 2.0 fixes; now mostly a carve-out source. |
| `shelly_extaddon` | No PR opened yet. Last commit 2026-09-06, 1 behind `origin/main` | — | Create Sensor/Plus Addon channels for Dimmer devices. |
| `shelly_fixrelaycha` | No PR opened yet. **Stale — last commit 2026-08-17, 167 ahead/1 behind `origin/main`** | — | Fix missing lastEvent/eventCount channels on multi-relay Gen2+ devices. |
| `shelly_fixtrv_targettemp` | No PR opened yet. **Stale — last commit 2026-08-17, 167 ahead/1 behind `origin/main`** | — | Queue TRV target temperature while device is sleeping. |
| `shelly_fixtimestamp` | Pushed to fork 2026-10-09, commit f1c0ec579b, no PR (waiting for alaub81 test), 5.2.1 jar build id `fixtimestamp` | #20351 | Motion timestamp is UTC (was shifted by tz offset); Gen1 meter local-epoch conversion DST-safe; invalid tz → UNDEF. Supersedes `shelly_fixtz`. |
| `shelly_fixalarm` | Pushed to fork 2026-10-09, commit a7ad27ed1c, no PR (waiting for matmai test), 5.2.1 jar build id `fixalarm` | #20467 | Alarm filter uses uppercased constant set: all Gen2 Sys wake-up causes (incl. `alarm`/`alarm_test`) filtered; lowercase `roller_calibrating`/`ota_*` entries were dead in the old uppercased switch. |
| `shelly_vcomponents` | No PR opened yet. Force-pushed 2026-10-03 (head 19987c3002): 5 feature commits (channels → commands → Enum/Number state description → Button → push updates), each with its tests and README part. Gated on Gen2+ always-on fw >= 1.6.1; all review MINORs fixed and folded into their feature commits. Full Large-profile review 2026-10-03: no findings; backup branches deleted. Follow-ups: #21851 (unit/display type), #21852 (tutorial). | — | Virtual Components (Gen3/Gen4/Gen2 Pro) — see `devices/vcomponents.md`. Tracked by #19007. |

## Merged

| Branch | PR | Topic |
|---|---|---|
| `shelly_fix_plugusg4` | #22485 | Fix Plug US Gen4 initialized with the Gen1 API; myfiles jars removed 2026-12-14 |
| `shelly_wdscreen` | #22490 | Wall Display `device#screen` channel (Ui.Screen.Set); myfiles jars removed 2026-12-14 |
| `shelly_multicb` | #21869 | Pro 2CB/3CB/4CB + new `shellyprocb` thing type for all CB models (1CB now discovered as shellyprocb, shellypro1cb kept for existing things); |
| `shelly_newmodels` | #21871 | Model IDs → existing types: AZ H&T S3SN-1U12A→shellyplusht, i4 G4 S4SN-0A24X→shellyplusi4, EM G4 S4EM-002CXCEU→shellyplusem, Strip G4 V2 S4P |
| `shelly_plus_pro_dimmer` | #19226 | Gen2/3/4 Plus+Pro Dimmers: 1PM, 2PM, 10V, DALI. |
| `shelly_fix_nometers` | #21617 | Remove phantom meter channels from existing non-PM relay Things. |
| `shelly_fixi18ntypos` | #21600 | Fix various grammar/typo issues; |
| `shelly-core-light-model` | #21286 | Implement OH Lighting Convention — on/off channel convention + CCT-as-Dimmer presentation fixes, split out of `shelly_duog3`/#20909. |
| `shelly_fix_battery_watchdog` | #21690 | Fix watchdog/re-init handling for sleeping battery devices — previously flipped to `CONFIGURATION_PENDING` between wakeups. |
| `shelly_fix_wakeup_test` (= ErikDB87 `shelly-battery-wakeup-handling`) | #21960 | Contributor PR: poll a waiting battery Thing on mDNS wake-up. Our commit d576eff43a (decision in handler, `findAnnouncedThing`, no watchdog restart) pushed onto his branch 2026-11-03; lsiepel LGTM 2026-11-04; Erik added 3 commits after (OFFLINE COMM_ERROR/CONFIG_ERROR/DUTY_CYCLE trigger, heartbeat on every announcement, notify only after discovery answered). Assessment 2026-11-05: keep 1+3, drop heartbeat. Backup of old local commits: `backup/shelly_fix_wakeup_test_old`. |
| `shelly_fixhttp429` | #21857 | HTTP 429 throttling + WebSocket auth on password-protected Gen2+ devices. |
| `shelly_plugpmg3` | #21858 | Shelly Plug PM Gen3 (`S3PL-30116EU`), own thing type `shellyplusplugpm`, power meter only. |
| `shelly_floodg4` | #20966 | Flood Gen4 (`shellyplusflood`) — shared `sensors#mute` (r/o for Flood), alarmMode/reportHoldoff config. |
| `shelly_presence` | #20992 | Presence Gen4 — mmWave radar, `presencezone:NNN` dynamic keys, `sensors#presence`/`sensors#objectCount`, `control#sensorEnable`. |
| `shelly_rgbw` | #19227 | Pro RGBWW PM — `rgbcct`/`cctx2`/`rgbx2light`/`light` profile dispatch. |
| `shelly_fixrgbwpm` | #21256 | Plus RGBW PM bugfixes — profile RPC dispatch, brightness=0 turn-off, light-profile channels, autoOn/NPE/watchdog fixes. |
| `shelly_duog3` | #20909 | Duo Bulb E27 G3 + Multicolor Bulb E27 G3. See `devices/bulb.md` for design notes. |
| `shelly_relayg4` | #20975 | Plus 1L/2L/2PM Gen4 — pure device registration. |
| `shelly_gen1bulb` | #21593 | Gen1 Shelly Bulb (SHBLB-1) — color/white mode switching fixes, whiteTemp Number-item workaround documented. |
| `shellyg1fix` | #21027 | Gen1 discovery fix — resolve correct thing type on HTTP 401. |
| `shelly_bluweather` | #19893 | WS90 BLU weather station. **Alias:** no branch named `shelly_ws90` exists — this is it. |
| `shelly_fixmeters` | #20805 | Meter fixes — reactivePower, apparentPower, accumulatedApparent. |
| `shelly_fixmeters2` | #21140 | BACK-048 migration collision fix + BACK-055 full-channel-push-on-init fix + EM1Data test coverage. |
| `shelly_fixdimmers` | #21226 | 3 backportable Gen1 Dimmer 1/2 bugfixes (wrong channel group, missing `CHANNEL_TIMER_ACTIVE` push, rollback-on-error value bug). |
| `shelly_fixfwid` | #21228 | Firmware version/ID detection fix for Gen2+ devices. |
| `shelly_lora` | #19006 | LoRa Addon (Pro LoRa) — `Virtual`/component RPC integration, `LORA_RECEIVED` alarm option. |
| `shelly_extmeters` | #21190 | Extended meter channel support. |
| `shelly_floodsg4` | #21627 | Flood S Gen4 device support. |
| `shelly_fixohscanner` | #21287 | Fix for the `oh-blu-scanner.js` BLU scanning tool. |
| `shelly_ws90ext` | #21548 | WS90 extensions — additional channels explored; `rainSwitch`/`gustDirection` later removed per PR-thread decision. |
| `shelly_reedcontact` | #21612 | Sensor Addon input channel for standalone reed contact. |

## Closed, not merged

| Branch | PR | Topic |
|---|---|---|
| `shelly-local-ip` | #20322 | Local-IP auto-detection — pushed to Nadahar's fork, not merged upstream. |
| `shelly_local_ip_subnet` | #20322 | Same-subnet local-IP reimplementation: `ShellyBindingRuntimeConfig.isLocalIpConfigured()`/`refreshLocalIp()`. Design retained here since the PR never merged upstream. |

## Local branch not found — verify before resuming

| Branch | Reference | Topic |
|---|---|---|
| `shelly_fixdimmers2` | no PR (was: pushed, none opened) | **Local branch gone as of 2026-09-13** — verify before resuming, may be folded elsewhere or abandoned. Was: `system:button` trigger-channel numbering fix (shared `ShellyChannelDefinitions.createInputChannels()`), same bug class as #21226. |
| `shelly_fixaddontemp` | no PR | **Local branch gone as of 2026-09-13** — verify before resuming. Addon temperature handling; detail not recorded before the branch disappeared. |
| `shelly_conapi2init` | no PR | **Local branch gone as of 2026-09-13** — verify before resuming. Config/API init handling; detail not recorded before the branch disappeared. |
| `shelly_dimmer_521` | no PR | **Local branch gone as of 2026-09-13** — verify before resuming. Dimmer firmware 5.2.1-related fix; detail not recorded before the branch disappeared. |
| `shelly_fwupdate` | issue #21272 (open, type Feature — not a PR) | **Local branch gone as of 2026-09-13.** Firmware update handling — verify current relevance against the issue before resuming. |
