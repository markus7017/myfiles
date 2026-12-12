# Backlog Summary (Tier 1)

<!-- KEYWORDS: backlog summary, tier 1, P1, P2, P3, BACK-001, plug PM, backlog overview -->

Quick-scan overview. For full research notes, API sources, and implementation details see `backlog.md`.

**Priority:** P1 = critical · P2 = important · P3 = nice-to-have · P4 = cosmetic  
**Complexity:** C1 = add mapping only · C2 = new channels · C3 = new handler logic / major

---

## Open Items

| ID | Topic | Pri | Cmx | Key note |
|---|---|---|---|---|
| BACK-001 | Plug PM Gen3 (`S3PL-30116EU`) add model ID | P2 | C1 | mDNS unconfirmed; likely `shellyplugpmgen3` |
| BACK-002 | Plug CN Gen3 (`S3PL-00110CN`) add model ID | P3 | C1 | China market; not in aioshelly |
| BACK-003 | Plug M US Gen3 — add model ID | P3 | C1 | Model ID unknown; no KB page yet |
| BACK-004 | Plug C Gen4 — add model ID | P3 | C1 | Model ID unknown; no KB page yet |
| BACK-005 | Power Strip 4 Gen4 EU v2 (`S4PL-10416EU`) | P3 | C1 | In PR #21871 (shelly_newmodels) |
| BACK-006 | Power Strip US Gen4 (`S4PL-00415US`) | P3 | C1 | In PR #21871 by model ID; mDNS still unconfirmed |
| BACK-008 | Energy history — `GetRecords` (stored time-series) | P3 | C3 | Live rolling-buffer part (`by_minute`/energyAvg1/2/3Min) shipped; remaining scope is EMData/EM1Data.GetRecords only |
| BACK-010 | Plug C PM Gen4 mDNS verify | P2 | C1 | `shellyplusplugcpm` service name unconfirmed |
| BACK-013 | BLU TRV Gen3 gateway support | P2 | C3 | Build plan: `.claude/plans/blu-trv-build-plan.md` (canonical, delete after MVP lands) |
| BACK-014 | KVS (Key-Value Store) integration | P3 | C3 | Dynamic keys, polling-only |
| BACK-015 | Virtual Component integration | P2 | C3 | Plan: `.claude/plans/powered_by_shelly/`; issue #21206; Phase 1/4 |
| BACK-016 | Powered by Shelly generic support | P3 | C3 | Plan: `.claude/plans/powered_by_shelly/`; issue #21207 (deps #21206); Phases 2-4/4 |
| BACK-017 | `channelsCreated` flag: incomplete first poll | P2 | C2 | Reset on Scan; additive channel creation |
| BACK-018 | Shelly Alarm Bridge (Gen2) registration | P3 | C1 | Smoke component; mDNS unconfirmed |
| BACK-019 | Plus Plug IT Gen2 registration | P3 | C1 | mDNS unconfirmed; likely `shellyplusplugit` |
| BACK-020 | Plus Plug UK Gen2 registration | P3 | C1 | mDNS unconfirmed; likely `shellypluspluguk` |
| BACK-021 | Pro Dual Cover PM — new thing type | P2 | C3 | 2× Cover + PM; mDNS unconfirmed |
| BACK-023 | AZ H&T Gen3 registration | P3 | C1 | Amazon market; model ID unknown |
| BACK-025 | The Pill by Shelly | P3 | C3 | Modbus RTU gateway; `Pill` + `MbRtuClient` components |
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
| BACK-049 | Roller `#event` trigger wired to `system:button` not `eventTrigger` | P2 | C1 | Rules on roller open/close/stop likely never fire correctly |
| BACK-050 | DW2 temp-over/under alarm trigger channel never created | P2 | C1 | Shares constant with BACK-049; sensor group needs the channel added |
| BACK-051 | itemType mismatches: `uptime`/`sensorSleepTime`/`sensorPPM` | P3 | C1 | Java uses plain `Number`, XML wants `Number:Time`/`Number:Dimensionless` |
| BACK-052 | Unguarded `ds.ison = value.output` in dimmer/RGBW WS parsers | P2 | C1 | Missing null guard vs relay/breaker siblings |
| BACK-053 | CoIoT `case "6103"` missing `break;`, falls into `case "6106"` | P2 | C1 | `Shelly1CoIoTVersion2.java` |
| BACK-054 | Dead/orphaned XML channel-types (12 found) | P4 | C1 | Cleanup only; do not delete until migration-rule refs re-checked |
| BACK-056 | Shelly2RpcSocket null-guard + ShellyApiConfigurationTest SAT fix | P3 | C1 | Split out of `shelly_bluweather` per lsiepel review; small standalone PR candidate |
| BACK-061 | Unsynchronized poll vs. WS-notify access to `profile.status`/`relayStatus` | P2 | C3 | Root cause of relay `ison` ~2-3s flip; `hasUpdate` reset part FIXED in #21140, sync fix still open |
| BACK-062 | `GEN2_VERSION_PATTERN` regex `[a-fh-z0-9]` drops `-g<hash>` suffix | P2 | C1 | Issue #20948; one-char-class fix, trivial |
| BACK-065 | `ShellyUtils.getTimestamp()` may double-apply timezone offset | P3 | C2 | Issue #20351; needs real Gen1 device timestamp capture before fixing |
| BACK-066 | BLU H&T Display ZB never gets numeric illuminance channel | P2 | C2 | Issue #21015; work in progress — BTHome events are payload-partial, same family as BACK-017; needs multi-event TRACE capture |
| BACK-068 | `oh-blu-scanner.js` silently drops truncated known-type buffer, no log/alarm | P3 | C2 | Inconsistent with unknown-type branch which logs + sets `BTH_UNKNOWN_TYPE`; found during `shelly_relayg4` @Nullable hardening |
| BACK-069 | README: `firmware` row missing from BLU H&T/Distance/Remote tables | P3 | C1 | H&T also missing `device` group entirely; found during `shelly_bluweather` hardening, doc-only, out of PR scope |
| BACK-059 | `device#alarm` missing from Point-creation UI (maybe core, not binding) | P3 | C1 | Found auditing merged PR #20966 (`shelly_floodg4`); needs confirming against core before assuming fixable here |
| BACK-060 | Shelly EM Gen3 missing meter1/meter2 channels | P2 | C2 | Found auditing merged PR #20966 (`shelly_floodg4`); needs a `GetStatus` dump from an EM Gen3 device |
| BACK-071 | Virtual Number: map `meta.ui.unit` to UoM item types (°C/°F → Number:Temperature, `%` 0..100 → Dimmer, W/kWh/V/A/lx/time) | P3 | C2 | Per-channel `withAcceptedItemType`, no new channel types; bare `C`/`F` parse as coulomb/farad; no generic min/max→Dimmer; issue #21851, details in `backlog.md` |
| BACK-072 | Shelly Camera (`S1CM-0DXW00`) integration — design discussion #21865 | P2 | C3 | See `devices/camera.md`; 5-PR split proposed in issue (basic → snapshot/activity → live view+talk → microSD → AudioSink research) |
| BACK-073 | Gen1 basic-auth auto-activation throws the 401 although the retry succeeded | P2 | C1 | `ShellyHttpClient.httpRequest()`: return `apiResult.response` after successful retry; found in #20386 review |
| BACK-074 | `ShellyHttpClient.innerRequest()` loses the thread interrupt on `cancel(true)` | P3 | C1 | Restore `Thread.currentThread().interrupt()`; found in #20386 review — **in progress: branch shelly_fixshutdown reviewed, pushed, no PR yet** |
| BACK-075 | Malformed Gen2 `"error":{` body throws unchecked `JsonSyntaxException` | P3 | C1 | In PR #22128 (`shelly_fixg2error`) |
| BACK-076 | BLU button index not bounds/null-checked in `onNotifyEvent()` | P3 | C1 | `deviceStatus.inputs.get(bttnIdx)`; found in #20386 review |
| BACK-077 | RuntimeException in status poll cancels polling silently | P2 | C2 | Gen1 Sense `tmp.units` NPE + `refreshStatus()` catches only `ShellyApiException`; found in #20386 review |
| BACK-078 | Plus Smoke (fw 2.0.3) never connects outbound WebSocket | P2 | C2 | `Ws.GetStatus connected:false`, no TCP to :8080, no NotifyStatus → ONLINE Thing never refreshed, OFFLINE after ~27h; root-cause via `Ws.GetConfig` before any poll-on-wake workaround |
| BACK-079 | Gen2 announcements handled twice (`_http._tcp` + `_shelly._tcp`) | P3 | C1 | Two participants → two discovery HTTP calls + two `onDeviceWakeup` per wake-up; dedupe at the source |
| BACK-080 | mDNS discovery probes already-added Things over HTTP on every announcement | P3 | C2 | EOFException/connection reset on busy devices (Camera, PR #22788 field test); skip probe when the Thing exists, still call `onDeviceWakeup`; combine with BACK-079 |

---

## Done (merged)

| ID | Topic | PR |
|---|---|---|
| BACK-022 | Pro RGBWW PM registration | Merged — #19227 `shelly_rgbw` |
| BACK-029 | Flood S Gen4 — second model ID for Flood Gen4 thing type | Merged — #21627 `shelly_floodsg4` |
| BACK-046 | "Handler tried updating thing status after dispose" on recreation | Merged — #21641 |
| BACK-055 | Switch shows OFF ~1min after Thing disable/enable, self-corrects | Merged — #21140 (live-device confirmation still outstanding) |
| BACK-063 | Addon reed-contact channel never created when `relay_num == -1` | Merged — #21612, fixed issue #18913 |

## In Open PRs (collapsed in `backlog.md`)

| ID | Topic | PR |
|---|---|---|
| BACK-024 | DALI Dimmer Gen3 | #19226 `shelly_plus_pro_dimmer` |
| BACK-031 | Dimmer Gen4 | #19226 `shelly_plus_pro_dimmer` |
| BACK-032 | Dimmer US Gen4 | #19226 `shelly_plus_pro_dimmer` |
| BACK-033 | Dimmer 0-10V PM Gen4 | #19226 `shelly_plus_pro_dimmer` |
| BACK-041 | Pro RGBWW PM `hf_mode` config (candidate) | Not yet started — `shelly_rgbw` (#19227) merged without it |
| BACK-057 | Pro Dimmer channel goes NULL on external control | #19226 `shelly_plus_pro_dimmer` |
| BACK-058 | Pro Dimmer 2PM flash + `/web/about` log flood + COMMUNICATION_ERROR | #19226 `shelly_plus_pro_dimmer` |
