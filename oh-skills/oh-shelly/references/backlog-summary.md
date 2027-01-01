# Backlog Summary (Tier 1)

<!-- KEYWORDS: backlog summary, tier 1, P1, P2, P3, BACK-001, plug PM, backlog overview -->

Quick-scan overview. For full research notes, API sources, and implementation details see `backlog.md` (channel-audit findings: `backlog-channel-audit.md`).

**Priority:** P1 = critical · P2 = important · P3 = nice-to-have · P4 = cosmetic  
**Complexity:** C1 = add mapping only · C2 = new channels · C3 = new handler logic / major

---

## Open Items

| ID | Topic | Pri | Cmx | Key note |
|---|---|---|---|---|
| BACK-002 | Plug CN Gen3 (`S3PL-00110CN`) add model ID | P3 | C1 | China market; not in aioshelly |
| BACK-003 | Plug M US Gen3 — add model ID | P3 | C1 | Model ID unknown; no KB page yet |
| BACK-004 | Plug C Gen4 — add model ID | P3 | C1 | Model ID unknown; no KB page yet |
| BACK-008 | Energy history — `GetRecords` (stored time-series) | P3 | C3 | Live rolling-buffer part (`by_minute`/energyAvg1/2/3Min) shipped; remaining scope is EMData/EM1Data.GetRecords only |
| BACK-010 | Plug C PM Gen4 mDNS verify | P2 | C1 | `shellyplusplugcpm` service name unconfirmed |
| BACK-083 | Command restore overwrites newer state after timeout | P3 | C2 | Decided: on timeout request a status refresh instead of restoring; bundle A (`branches.md §PR bundles`) |
| BACK-084 | IllegalArgumentException doesn't restore the Item | P3 | C1 | Pre-existing |
| BACK-085 | REFRESH returns nothing for dimmer brightness | P3 | C1 | Split channel `brightness$Value` |
| BACK-086 | Rejected command takes the Thing offline | P2 | C2 | Decided: keep the Thing ONLINE for 4xx/5xx on a command; bundle A, own commit + issue |
| BACK-087 | Failed light command leaves other channels and the light model changed | P2 | C2 | Duo/bulb/RGBW: power and brightness show the failed values, the same command again sends nothing; roll the model back |
| BACK-088 | Camera commands with a wrong type or value aren't rejected | P3 | C1 | Anything but ON counts as OFF (also `armed`); night vision mode and motion sensitivity pass any string |
| BACK-089 | Camera config change restored although it was applied | P3 | C1 | `SetConfig` succeeds, following `GetConfig` fails; handle with BACK-083 |
| BACK-013 | BLU TRV Gen3 gateway support | P2 | C3 | Build plan: `.claude/plans/blu-trv-build-plan.md` (canonical, delete after MVP lands) |
| BACK-014 | KVS (Key-Value Store) integration | P3 | C3 | Dynamic keys, polling-only |
| BACK-015 | Virtual Component integration | P2 | C3 | Plan: `.claude/plans/powered_by_shelly/`; issue #19007; implemented on `shelly_vcomponents`, no PR yet |
| BACK-016 | Powered by Shelly generic support | P3 | C3 | Plan: `.claude/plans/powered_by_shelly/`; issue #21207 (deps #21206); Phases 2-4/4 |
| BACK-017 | `channelsCreated` flag: incomplete first poll | P2 | C2 | Reset on Scan; additive channel creation |
| BACK-018 | Shelly Alarm Bridge (Gen2) registration | P3 | C1 | Smoke component; mDNS unconfirmed |
| BACK-019 | Plus Plug IT Gen2 registration | P3 | C1 | mDNS unconfirmed; likely `shellyplusplugit` |
| BACK-020 | Plus Plug UK Gen2 registration | P3 | C1 | mDNS unconfirmed; likely `shellypluspluguk` |
| BACK-021 | Pro Dual Cover PM — new thing type | P2 | C3 | Branch `shelly_procover2pm` (fork, no PR); waiting for device data in #15403 |
| BACK-023 | AZ H&T Gen3 registration | P3 | C1 | Amazon market; model ID unknown |
| BACK-025 | The Pill by Shelly | P3 | C3 | Implemented on `shelly_pill` (#21874), no PR yet |
| BACK-026 | 3EM Gen4 registration | P2 | C1 | Model ID + mDNS unknown |
| BACK-027 | EM Gen4 registration | P2 | C1 | Model ID + mDNS unknown |
| BACK-028 | EM63 Gen4 registration | P2 | C1 | Model ID + mDNS unknown |
| BACK-030 | I4 Gen4 registration | P2 | C1 | Model ID + mDNS unknown |
| BACK-034 | Pro 1 Gen4 registration | P2 | C1 | Model ID + mDNS unknown |
| BACK-035 | Pro 1PM Gen4 registration | P2 | C1 | Model ID + mDNS unknown |
| BACK-036 | Pro 1PM 40A Gen4 registration | P3 | C1 | Model ID + mDNS unknown |
| BACK-037 | Pro 2 Gen4 registration | P2 | C1 | Model ID + mDNS unknown; needs CAP_NUM_METERS=0 |
| BACK-038 | Pro 2PM Gen4 registration | P2 | C1 | Model ID + mDNS unknown; relay/roller |
| BACK-039 | Auto-detect `numMeters` via `Shelly.GetComponents` | P3 | C3 | Replace `THING_TYPE_CAP_NUM_METERS` static map |
| BACK-040 | EM/EM1/PM1 over-under alarms (fw 2.0) | P2 | C2 | New alarm channels; see `knowledge-fw2.md` |
| BACK-042 | Dimmer warmup feature (fw 2.0) | P3 | C2 | `Light.SetConfig` warmup fields; TBD via MCP |
| BACK-043 | Dimmer gamma correction (fw 2.0) | P3 | C1 | `Light.SetConfig gamma_correction`; `enableGammaCorrection` config |
| BACK-044 | Switch operational counters (fw 2.0) | P2 | C2 | `switchCount` + `totalOnTime` channels; fw 2.0 only |
| BACK-045 | LNM UDP multicast push transport (fw 2.0) | P2 | C3 | Hold: wire protocol still Preview (fw 2.0 itself is stable since 2026-07-13); plan: `.claude/plans/lnm-build-plan.md` |
| BACK-047 | Consolidate meter/emeter channel-update code | P3 | C3 | Cross-cutting refactor |
| BACK-049 | Roller `#event` trigger typed `system:button` | P4 | C1 | Decided 2027-01-01: won't fix. Triggers fire, only the UI options are wrong; a type change needs a builder change and may affect existing Things |
| BACK-050 | DW2 temp-over/under trigger channel never created | P3 | C1 | Decided 2027-01-01: after bundles A/B, and only if a DW2 user needs it (re-check the issue state first); new `sensor#event` trigger channel + README + test |
| BACK-051 | itemType mismatches: `uptime`/`sensorSleepTime`/`sensorPPM` | P3 | C1 | Java uses plain `Number`, XML wants `Number:Time`/`Number:Dimensionless` |
| BACK-052 | Unguarded `ds.ison = value.output` in dimmer/RGBW WS parsers | P2 | C1 | Missing null guard vs relay/breaker siblings |
| BACK-053 | CoIoT `case "6103"` missing `break;`, falls into `case "6106"` | P2 | C1 | `Shelly1CoIoTVersion2.java` |
| BACK-054 | Dead/orphaned XML channel-types (12 found) | P4 | C1 | Cleanup only; do not delete until migration-rule refs re-checked |
| BACK-056 | Shelly2RpcSocket null-guard + ShellyApiConfigurationTest SAT fix | P3 | C1 | Split out of `shelly_bluweather` per lsiepel review; small standalone PR candidate |
| BACK-061 | Unsynchronized poll vs. WS-notify access to `profile.status`/`relayStatus` | P2 | C3 | Root cause of relay `ison` ~2-3s flip; `hasUpdate` reset part FIXED in #21140, sync fix still open |
| BACK-062 | `GEN2_VERSION_PATTERN` regex `[a-fh-z0-9]` drops `-g<hash>` suffix | P2 | C1 | Issue #20948; one-char-class fix, trivial |
<!-- 2027-01-01: #20948 is closed by #21228 (merged); re-check whether the `-g<hash>` case of GEN2_VERSION_PATTERN (ShellyDeviceProfile:62) still misbehaves before treating BACK-062 as open -->
| BACK-065 | `ShellyUtils.getTimestamp()` may double-apply timezone offset | P3 | C2 | Issue #20351; fixed on `shelly_fixtimestamp`, PR pending |
| BACK-066 | BLU H&T Display ZB illuminance | P3 | C1 | Obsolete (2027-01-01 check): #21015 closed, alaub81 found no lux value in the raw BLE packets, the dark/bright/twilight String channel works. Remove on the next clean-up |
| BACK-068 | `oh-blu-scanner.js` silently drops truncated known-type buffer, no log/alarm | P3 | C2 | Inconsistent with unknown-type branch which logs + sets `BTH_UNKNOWN_TYPE`; found during `shelly_relayg4` @Nullable hardening |
| BACK-069 | README: `firmware` row missing from BLU H&T/Distance/Remote tables | P3 | C1 | H&T also missing `device` group entirely; found during `shelly_bluweather` hardening, doc-only, out of PR scope |
| BACK-059 | `device#alarm` missing from Point-creation UI (maybe core, not binding) | P3 | C1 | Found auditing merged PR #20966 (`shelly_floodg4`); needs confirming against core before assuming fixable here |
| BACK-060 | Shelly EM Gen3 missing meter1/meter2 channels | P2 | C2 | Found auditing merged PR #20966 (`shelly_floodg4`); needs a `GetStatus` dump from an EM Gen3 device |
| BACK-071 | Virtual Number: map `meta.ui.unit` to UoM item types (°C/°F → Number:Temperature, `%` 0..100 → Dimmer, W/kWh/V/A/lx/time) | P3 | C2 | Per-channel `withAcceptedItemType`, no new channel types; bare `C`/`F` parse as coulomb/farad; no generic min/max→Dimmer; issue #21851, details in `backlog.md` |
| BACK-072 | Shelly Camera (`S1CM-0DXW00`) integration — #21865 | P2 | C3 | PR 1 #22788 open; PR 2/3 on fork branches `shelly_camera_pr2/pr3` (no PR until #22788 merges); PR 4 microSD, PR 5 AudioSink open; see `devices/camera.md` |
| BACK-073 | Gen1 basic-auth auto-activation throws the 401 although the retry succeeded | P2 | C1 | `ShellyHttpClient.httpRequest()`: return `apiResult.response` after successful retry; found in #20386 review |
| BACK-074 | `ShellyHttpClient.innerRequest()` loses the thread interrupt on `cancel(true)` | P3 | C1 | Branch `shelly_fixshutdown` (fork, reviewed, no PR yet) |
| BACK-076 | BLU button index not bounds/null-checked in `onNotifyEvent()` | P3 | C1 | `deviceStatus.inputs.get(bttnIdx)`; found in #20386 review |
| BACK-077 | RuntimeException in status poll cancels polling silently | P2 | C2 | Gen1 Sense `tmp.units` NPE + `refreshStatus()` catches only `ShellyApiException`; found in #20386 review |
| BACK-078 | Plus Smoke (fw 2.0.3) never connects outbound WebSocket | P2 | C2 | `Ws.GetStatus connected:false`, no TCP to :8080, no NotifyStatus → ONLINE Thing never refreshed, OFFLINE after ~27h; root-cause via `Ws.GetConfig` before any poll-on-wake workaround |
| BACK-079 | Gen2 announcements handled twice (`_http._tcp` + `_shelly._tcp`) | P3 | C1 | Two participants → two discovery HTTP calls + two `onDeviceWakeup` per wake-up; dedupe at the source |
| BACK-080 | mDNS discovery probes already-added Things over HTTP on every announcement | P3 | C2 | EOFException/connection reset on busy devices (Camera, PR #22788 field test); skip probe when the Thing exists, still call `onDeviceWakeup`; combine with BACK-079 |
| BACK-081 | Hardening follow-ups | P2 | C2 | Details only in the private project notes (`.claude/security-review.md`, `SEC-xx`), never here |
| BACK-082 | Failed command doesn't restore the Item state | P3 | C1 | Fixed on `shelly_fix_cmdrestore` (no PR yet): `ShellyBaseHandler.handleCommand()` restores `oldValue` without force, the channel cache suppresses the unchanged value; use `updateChannel(id, value, true)`; affects all devices, found in the camera part 3 review |

## Relevance check 2027-01-01 (against `origin/main` 420b75a2e1)

- **Still open, confirmed in code:** BACK-002/003/004/010/018/019/020/023/026/027/028/030/034-038 (mDNS names and model IDs not registered; #23162), 013 (no BLU TRV), 021, 025 (Pill not on main), 039 (`THING_TYPE_CAP_NUM_METERS` still used), 040 (no EM over/under alarms), 042/043 (no warmup/gamma), 044 (no `switchCount`/`totalOnTime`), 045 (CoIoT multicast only, no LNM), 051 (Java `Number`, XML `Number:Time`/`Number:Dimensionless`), 052 (`Shelly2ApiClient.java:1415`), 053 (missing `break` at `case "6103"`), 073 (Gen1 auth 401 after a successful retry), 076 (`ShellyBluApi` `inputs.get(bttnIdx)` unchecked), 077 (`refreshStatusSerialized()` catches only `ShellyApiException`), 079/080 (two mDNS participants, probe on every announcement), 082-086.
- **Obsolete or changed:** BACK-066 (obsolete, #21015 closed, no lux in the raw packets), BACK-049 (won't fix), BACK-062 (#20948 closed by #21228, re-check the `-g<hash>` case first).
- **Not re-verified in depth:** BACK-008, 014, 015 (branch `shelly_vcomponents`), 016, 017, 047, 054, 056, 059 (needs a core check), 060 (no open issue found, EM Gen3 `S3EM-002CXCEU` is registered as `shellyemg3`), 061, 068, 069 (BLU H&T README table has no `firmware` row), 071, 072, 078 (PR #21960 merged, no open issue found), 081.

---

Merged/done items are removed from both backlog files (last clean-up 2026-12-29); their history is in the myfiles git log.
