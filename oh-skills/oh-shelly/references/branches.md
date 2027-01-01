# Active Branches

<!-- KEYWORDS: open branches, open issues, issue follow-up, open PRs, branch status, shelly_camera_pr1, shelly_camera_pr2, shelly_camera_pr3, shelly_fix_alarm, shelly_fix_relaycha, shelly_fix_trv_targettemp, shelly_fixlowbat, shelly_vcomponents, shelly_pill, shelly_unipc, xsense-pr1, fork branches, branch clean-up -->

Last verified 2026-12-31 (`main` = 5.4.0-SNAPSHOT, 5.3 in upstream `5.3.x`).
**Re-verify before acting on a row:** PR state with `gh pr view <N> --json state,mergeable`, content with `git diff origin/main...<branch> --stat -- bundles/org.openhab.binding.shelly`.
Keep only current, actionable state here; history lives in git and the PR threads.

**Rebased onto `main` f802c002c1 and pushed 2026-12-29:** `shelly_camera_pr1..pr3`, `shelly_fix_alarm`, `shelly_fix_relaycha`, `shelly_pill`, `shelly_vcomponents`, `shelly_unipc`. Later commits are on top, see the rows below. The published 5.4.0 + 5.2.6 jars match these tips; testers were asked in each issue. No new PRs until the user says so.
All other branches are still on the 5.3 line and identical to the fork; rebase before the next push (seime's #22905 changed the init path in `ShellyBaseHandler`, expect conflicts).

## PR bundles (user decision 2027-01-01)

The maintainers are the bottleneck: group the finished work into four themed PRs, one commit per fix, and keep at most 5 PRs open at the same time (user decision 2027-01-01, overrides the earlier cap of 2; camera pr1 #22788 counts). No PR is opened before the user says so.

| Order | Bundle | Content | Branch |
|---|---|---|---|
| 1 | **B** Device fixes | `shelly_fix_blugwscript` (#23109/#23103), `shelly_pill` (#21874), `shelly_fixlowbat` (#22429), `shelly_fixtimestamp` (#20351), confirmed model IDs only (`S3PL-00110CN`, BACK-002; the rest waits for a real `Shelly.GetDeviceInfo`), README rows BACK-069 | new `shelly_bundle_devices`; BLU candidates: #23127 (KVS keys with a dot, same script as `blugwscript`) and #23016 (BLU readings of batched events applied to the wrong Things) if the fix stays small |
| 2 | **A** Robustness (issues #23179, #23180, #23176 in part) | `shelly_fix_pollingstop` (077), `shelly_fixshutdown` (074), `shelly_fix_cmdrestore` (082, 084, 085), BACK-083 (timeout: don't restore, request a status refresh; restore only for HTTP 4xx/5xx/401/invalid JSON), BACK-086 (rejected command keeps the Thing ONLINE, own commit and own issue), null guards 052/053/056/076, fwversion 062, Gen1 auth 073, BACK-051 (Java to `Number:Time`/`Number:Dimensionless`, mention the possible breaking change in the PR body), BACK-054 (remove unused channel types only after checking the migration tables) | new `shelly_bundle_robust` |
| 3 | **D** mDNS | BACK-079 + 080 (#21620, #22336) | new `shelly_fix_mdns` |
| after #22788 | **C** Camera | pr2 then pr3 (`devices/camera.md`) | `shelly_camera_pr2/pr3` |

Postponed until A and B are merged: BACK-017 (`channelsCreated`), BACK-061 (poll vs. WebSocket access to `profile.status`); both C3 with design work.
BACK-049 is dropped (won't fix); BACK-050 (DW2 trigger channel) follows after A and B, only if a DW2 user needs it.
Before asking users for data in an issue, re-check the backlog item on `origin/main` and the issue thread (BACK-066 was obsolete, #21015 closed).
The source branches stay as they are (fork, no PR) until their content is carried into the bundle branch; `shelly_fix_cmdrestore` also stays in the `camerapr3` jars until A is merged.

## Open PRs

| Branch | PR (issue) | State 2026-12-30 | Next step |
|---|---|---|---|
| `shelly_camera_pr1` | #22788 (#21865) | dk8pn confirmed part 1 (2026-12-30); CodeRabbit-reviewed, marked ready, lsiepel re-requested 2026-12-31 (head bfc898c2cf, 2027-01-01: new commit reverts the unrelated light cleanups) | Wait for lsiepel's review; rebase `shelly_camera_pr2/pr3` onto the new pr1 tip |
| `shelly_fix_alarm` | #22487 (#20467) | 2026-12-31: partial status updates keep the alarm state (mute sends only the changed field), first alarm after a restart triggers, Flood Gen4 Rain Mode doesn't trigger `FLOOD`; PR head 9acce32f18, jars `fixalarm` updated | matmai retest (mute, restart, Rain Mode), then lsiepel re-review of the two open threads; scheuerer to post the `STATUS_UPDATE` startup alarm log; Flood Gen4 buttons → separate issue |
| `shelly_fix_relaycha` | #22486 (#21205) | lsiepel approved, alaub81 confirmed the latest build (2026-12-30) | CodeRabbit clean; LGTM comment posted, lsiepel re-requested 2026-12-31; wait for merge |
| `shelly_fix_trv_targettemp` | #22488 (#16410) | CodeRabbit fix 2026-12-31 (head 7082d1dbe9, pending target sent before the status poll); no tester since 2026-11-28 | Find a TRV tester; rebuild `fixtrv_targettemp` jars before asking |
| `20313-battery-level-unit` | #23114 (#20313) | Draft, documentation only; CodeRabbit fixes (head e1d1af68f0) | Author feedback, then review |

## Issues needing action

| Issue | Topic | Open point |
|---|---|---|
| #21865 | Camera part 2 | `camerapr2` jars with the zone fix published; dk8pn tests multiple zones |
| #23109 / #23103 | BLU gateway script removed or failing | Fix on `shelly_fix_blugwscript`, confirmed by scheuerer and tomilsb (jars `fixblugwscript`); PR once new PRs are allowed. `combined` jars posted for scheuerer |
| #23116 | BLU messages missing | tomilsb keeps observing with device debug logging |
| #16727 | Plus UNI pulse counter | 5.4.0 + 5.2.6 `unipc` jars posted 2026-12-29, waiting for test results from ajaysanan / hal295; then PR (once new PRs are allowed) |
| #22429 | H&T low battery | dk8pn confirmed; rebase `shelly_fixlowbat`, open PR |
| #21874 | The Pill | matmai confirmed the re-plug fix (2026-12-30); open PR once new PRs are allowed |
| #19007 | Virtual Components | `vcomponents` jars with Wall Display XL `sensors#motion` posted 2026-12-30, ThaDaVos tests; later unify `Shelly.GetComponents` DTOs with camera zone DTOs |
| #20351 | getTimestamp | alaub81 confirmed; rebase `shelly_fixtimestamp`, open PR |
| #21166 | X-Sense | See the oh-xsense skill |
| #23096 | Gen2+ firmware update / local install | webcharlyx asks whether you work on it, else he writes a PR; answer (relates to #21272) |
| #21620 | mDNS probes | GraV1337y measured socket leaks from repeated probes on 5.1.3 (BACK-079/080); planned mDNS PR also fixes scheuerer's discovery load |
| #22130 | IP change | `shelly_dyniprestart`, field test of the offline symptom missing |
| #15403 | Pro Dual Cover PM | Compare seimenb's `Shelly.GetStatus` (2026-11-11) with `shelly_procover2pm` |
| #21915 | "RPC connection closed abnormally" | Analyse ErikDB87's logs in community thread t/170650 |
| #23101 | Dimmer Gen3 brightness | sainot12 confirmed: Brightness Auto-ON was off; close (README text in #23128) |
| #22496 | Plug-S no consumption | Reporter: OK after restart → close |

**Default jar set** when publishing: 5.4.0 only; 5.3.1, 5.2.x, 5.1 and 4.x only on explicit request (`dev-builds.md`).

## Issue consolidation (proposal 2027-01-01, nothing closed or merged yet)

lsiepel's concern in #20528 is the number of parallel PRs, long threads and conflicts, so new issues and PRs are kept to a minimum. Open `[shelly]` issues: 56 before 2027-01-01.

| Proposal | Issues | Reason |
|---|---|---|
| Done 2027-01-01 | #22336 closed as duplicate of #21620 (bundle D) | Same root cause: two participants, probe on every announcement; the unique information was carried over to #21620 |
| Cross-linked, not merged (2027-01-01) | #21272 (core `FirmwareUpdateHandler` integration) and #23096 (Gen2+ update check, download proxy, local install) | Different designs; #21272 has an unfinished discussion, a member also pointed to #21262/#21278. Webcharlyx's question in #23096 is still unanswered |
| Done 2027-01-01 | #23082 (zone switches) closed, tracked in #23155 part 4; #23081 (WS90 gaps) closed into #23116; #23148 (Flood Gen4 buttons) closed into #23149 (retitled, covers both) | Same topic, context kept in the carried-over comment |
| Not merged | #23178 (counters) into #19640 (auto on/off timers) | #19640 is unresolved (`autoOn`, `autoOff`, `timerActive` exist on `main`, the reset channels are unclear); the counters are a different status block |
| Follow-ups after the vcomponents PR | #21851, #21852, #23149 under #19007 | Same component family |
| One "roller fixes" PR after A/B | #23129 (Gen1 quick reversal), #21932 (Plus 2PM end stop) | Roller position handling, no fix prepared yet |
| One "light fixes" PR after A/B | #22509 (Gen1 dimmer jumps to 100 %), #23068 (time-dependent brightness), #21897 (Plus RGBW PM light profile 404), #22514 (RGBW2 modes) | Light handler; no fix prepared yet, #23068 is a regression of PR #21286 |
| Switch settings features, later | #19640 (reset auto on/off timers), #22537 (enable/disable inputs), #21798 (RSSI in dB), #20355 (add-on) | New channels, no PR slot now |
| Investigation only | #23116 (BLU script and WS90 gaps), #21915 (RPC connection closed), #22130 (IP change, branch `shelly_dyniprestart`) | Waiting for logs or a field test |
| No action | #21651 (constants instead of quoted texts, big diff, conflict risk), #20953 (LoRa) closed 2027-01-01, Shelly offers its own secure LoRa protocol | |

## Fork branches without a PR (code kept on purpose)

| Branch | Issue | State | Note |
|---|---|---|---|
| `shelly_camera_pr2` | #21865 | On top of pr1: snapshot, activity, motion zones (updated from device status); head 2ce718e876 (2027-01-01, rebased onto the new pr1, commit titles without `[shelly]`) | No PR until #22788 is merged (user decision). Jars `camerapr2` published |
| `shelly_camera_pr3` | #21865 | On top of pr2: WebRTC live view (`webrtcUrlMain/Sub`, talk via `sendAudio` documented, untested), `visionState`, RTSP/ONVIF guard, offer size limit, image settings, `onvifEnabled`, live view URL masked in the debug log; reviewed by CodeRabbit CLI and Claude; head 723bb638dc (2027-01-01, rebased onto the new pr1; earlier 944b4fa1cc: cmdrestore commit replaced by `ee400009c8`, review findings 3-6 and CodeRabbit findings fixed, jars `camerapr3` updated, commit titles without `[shelly]`). Jars `camerapr3` published, test request in #23155 | Stacked workflow in `devices/camera.md` |
| `shelly_fix_mgrsession` | #23102 | Manager login kept in the binding (own `HttpOnly` cookies `ShellyManagerLogin`/`ShellyManagerSession`, no `HttpSession`), idle timeout 10 min unchanged; root cause is Pax Web 11 dropping the root context's `SessionHandler` from the ID manager (alaub81 analysis); head ec8d22e850 (2027-01-01), jars `fixmgrsession` posted in #23102 | Wait for tester results (alaub81, Larsen-Locke, dk8pn), then PR. Login duration 10 min idle / 60 min token kept for now (user 2027-01-01); options (idle timeout setting, token check only at login via `UserRegistry`, refresh token, core `TOKEN_LIFETIME`) asked to lsiepel in #23102 comment 8282146637; own credential login screen rejected |
| `shelly_fix_blugwscript` | #23109, #23103 | BLU gateway script is only removed when the option changes from on to off | Confirmed by testers, open PR when allowed |
| `shelly_camera` | #21865 | Pre-PR state of the camera (2026-10-09), superseded by `shelly_camera_pr1` | Candidate for deletion once #22788 is merged |
| `shelly_fixlowbat` | #22429 | Gen1 CoIoT battery update re-evaluates `lowBattery`; dk8pn confirmed on Gen1 H&T (2026-12-15) | Rebase on 5.4 main, open PR |
| `shelly_unipc` | #16727 | Plus UNI pulse counter; rebased and reviewed 2026-12-29, pushed (e126d94930) | Wait for test results, open PR |
| `shelly_pill` | #21874 | The Pill, re-plugged sensors get their channels back; 1690 tests green, pushed 2026-12-30 | Confirmed by matmai, open PR when allowed |
| `shelly_vcomponents` | #19007 | Virtual Components + Wall Display XL motion; 1694 tests green, pushed 2026-12-30 | Wait for test results; follow-ups #21851, #21852 |
| `shelly_dyniprestart` | #22130 | Reconnect a Thing when its device reports a new IP, 4 commits | Field test of the offline symptom still open |
| `shelly_fix_pollingstop` | BACK-077 | Keep retrying when a status update fails unexpectedly | Review, open PR |
| `shelly_fixshutdown` | BACK-074 | Keep the thread interrupt, don't retry Gen1 after interrupt | Reviewed, open PR |
| `shelly_fix_cmdrestore` | BACK-082 | Restore the Item state after a failed command (forced publish past the channel cache), also for HTTP 4xx/5xx/401/invalid JSON and the dimmer brightness (`brightness$Value`), with tests; head ee400009c8 (2027-01-01) | Also cherry-picked onto `shelly_camera_pr3` and in the `camerapr3` jars (2026-12-31); drop it there once merged separately |
| `shelly_fixtimestamp` | #20351 | Motion timestamp UTC, Gen1 meter local epoch DST-safe; alaub81 confirmed BLU Motion (2026-10-10) | Rebase, open PR; supersedes fork branch `shelly_fixtz` |
| `shelly_thermostat_schedule` | — | Wall Display thermostat schedule and profile, 3 commits | Continue or open PR |
| `shelly_procover2pm` | #15403 | Pro Dual Cover PM; seimenb posted `Shelly.GetStatus` (2026-11-11) | Check the posted data, confirm UID/mDNS |
| `shelly_extaddon` | #20355 | Sensor/Plus Addon channels for Dimmers | Rebase, open PR |
| `shelly_fixfw20` | — | Carve-out source; only unique commit: dedicated thread pool | Pick the thread pool commit or drop |
| `shelly_local_ip_subnet` | — | Per-device local IP on multi-homed hosts (PR #20322 was closed unmerged) | Design reference only |
| `xsense-pr1` | #21166 | X-Sense PR 1, open as #23104 | See the oh-xsense skill |
| `xsense_beta` | #21166 | Full X-Sense feature set (security, manager view) | Source for later X-Sense PRs |

Local only (not mine): `pr21444` = review checkout of Nadahar's open PR #21444, delete when that PR is done.

## Old fork branches without PR (from before 2026-09)

Kept on the fork because they have no PR and their code is not in `main`; check with the user before deleting any of them:
`shelly_cachemdns`, `shelly_channeldef`, `shelly_fix_sleepreinit`, `shelly_fixblubtn0`, `shelly_fixbuttonactivate`, `shelly_fixem50totalkwh`, `shelly_fixgetconfig`, `shelly_fixpro3em`, `shelly_fixtz` (superseded by `shelly_fixtimestamp`), `shelly_newoffline`, `shelly_plusrgbw`, `shelly_refrpcsocket2`, `shelly_rpc2socketsync`, `shelly_vcomponents_vgroups_backup`, `mqtt_fix_rollershutter_formatbeforepublish`, and the pre-PR variants `shelly_fixalarm`, `shelly_fixrelaycha`, `shelly_fixtrv_targettemp` (older versions of the PR branches with an underscore).
Non-Shelly leftovers from 2019–2022 (`appletv_snapshot`, `connectedcar_*`, `dreamscreen_snapshot3`, `rachio_pr6345`, `master`) are untouched.

## Clean-up rule

Delete a local or fork branch only when its PR is merged or closed **and** its tip equals the PR head SHA (`gh pr view <N> --json headRefOid`), or when `git cherry origin/main <branch>` shows no `+` commit.
GitHub keeps `refs/pull/<N>/head` for every PR, so the code stays reachable after the branch is deleted.
openHAB squash-merges, so `git cherry` shows merged PR commits as unique; use the PR head SHA for those.
Remove the matching myfiles jars and READMEs in the same pass.
