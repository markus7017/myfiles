# Backlog Index (Tier 1)

<!-- KEYWORDS: backlog index, backlog summary, tier 1, BACK-001, issue index, open items, PR scope check, PR bundles -->

The backlog is an **index**: one row per topic, the text lives in the linked issue. Details of items without an issue are in `backlog.md` (features) and `backlog-channel-audit.md` (channel and bug findings).
**Rules:** an entry is removed when its issue or PR is merged; when an issue exists, the entry only links to it (research that isn't in the issue stays in the detail file until it is moved); new findings get an issue first if they will not be fixed in a planned PR bundle right away.
**Before every PR:** scan this index for rows whose *Area* or *Bundle* matches the PR and fold in what fits the scope, without widening it (`branches.md §PR bundles`).

---

## Tracked in an issue

| ID | Issue | Topic | Area | Bundle / status |
|---|---|---|---|---|
| BACK-002 | #23162 (parked, closed 2027-01-01) | Model IDs and registrations: Plug CN Gen3 (confirmed), Plug M US, Plug C/C PM Gen4, Alarm Bridge, Plug IT/UK, AZ H&T, 3EM/EM/EM63/i4 Gen4, Pro 1/1PM/1PM 40A/2/2PM Gen4 (2, 3, 4, 10, 18-20, 23, 26-28, 30, 34-38) | `ShellyDevices`, thing types | B: confirmed IDs only; rest waits for `Shelly.GetDeviceInfo` |
| BACK-008 | #20155 (parked, closed 2027-01-01) | EM Data records / `GetRecords` (stored time series) | EMData, Gen2 notify | later |
| BACK-013 | #17756 | BLU TRV via BLU Gateway | BLU, gateway script | later; build plan in the private notes |
| BACK-015 | #19007 | Virtual components | branch `shelly_vcomponents` | own PR after B; research in `backlog.md` |
| BACK-016 | #21207 (closed 2027-01-01) | Powered by Shelly (deps #21206) | new handler | Declined by the user: very specific, nobody reacted; reopen if someone asks |
| BACK-021 | #15403 | Pro Dual Cover PM | branch `shelly_procover2pm` | later |
| BACK-025 | #21874 | The Pill | branch `shelly_pill` | B |
| BACK-040 | #23176 (parked, closed 2027-01-01) | Undervoltage and EM limit conditions as alarms | Gen2 status, `device#alarm` | after A/B |
| BACK-042 | #23177 (closed 2027-01-01) | Dimmer gamma correction and warmup (42, 43) | `Light.SetConfig` | Declined by the user: very specific, nobody reacted; reopen if someone asks |
| BACK-044 | #23178 (parked, closed 2027-01-01) | Switch lifecycle counters | `Switch.GetStatus.counts` | after A/B |
| BACK-045 | #21204 (parked, closed 2027-01-01) | Local Network Messaging (LNM) push transport | new receiver | hold: wire protocol still preview; plan in the private notes |
| BACK-065 | #20351 | `ShellyUtils.getTimestamp()` time zone | `ShellyUtils` | B (`shelly_fixtimestamp`); research in `backlog-channel-audit.md` |
| BACK-071 | #21851 | Virtual Number: map `meta.ui.unit` | vcomponents | after the vcomponents PR; research in `backlog-channel-audit.md` |
| BACK-072 | #21865, #23155 | Camera | `ShellyCameraHandler` | C; plan in `devices/camera.md` |
| BACK-073 | #23179 (parked, closed 2027-01-01) | Gen1 basic auth activation fails the triggering request | `ShellyHttpClient` | A |
| BACK-079 | #22336 (closed, duplicate of #21620) | Gen2 mDNS announcements handled twice | discovery | D |
| BACK-080 | #21620 | mDNS probes already configured devices on every announcement | discovery | D |
| BACK-082 | #23180 (parked, closed 2027-01-01) | Failed commands: restore Item (82), timeout refresh (83), `IllegalArgumentException` (84), dimmer REFRESH (85), rejected command keeps the Thing online (86) | `ShellyBaseHandler.handleCommand()` | A; 82 on `shelly_fix_cmdrestore` |

## Parked issues (closed 2027-01-01, text in `backlog-parked-issues.md`)

Reopen or recreate when the PR is planned. Bundles as in `branches.md §PR bundles`.

| Issue | Topic | Bundle |
|---|---|---|
| #23163 | Shelly Nolus series | new device, later |
| #23158 | Wall Display: trigger channel for motion events | later |
| #23149 | Button events for Flood Gen4 and Virtual Components (trigger channel) | later |
| #23129 | Gen1 roller position wrong after a quick reversal | A |
| #23127 | BLU scanner log level: KVS keys with a dot | B |
| #21852 | Tutorial: Virtual Components with openHAB | documentation, later |

## No issue yet

| ID | Topic | Pri | Cmx | Bundle / note |
|---|---|---|---|---|
| BACK-014 | KVS (Key-Value Store) integration | P3 | C3 | Dynamic keys, polling-only |
| BACK-017 | `channelsCreated` flag: incomplete first poll | P2 | C2 | after A/B |
| BACK-039 | Auto-detect `numMeters` via `Shelly.GetComponents` | P3 | C3 | Replace `THING_TYPE_CAP_NUM_METERS` static map |
| BACK-041 | Pro RGBWW PM `hf_mode` (fw 2.0) | P3 | C2 | see detail file |
| BACK-047 | Consolidate meter/emeter channel-update code | P3 | C3 | Cross-cutting refactor |
| BACK-050 | DW2 temp-over/under trigger channel never created | P3 | C1 | after A/B, only if a DW2 user needs it |
| BACK-051 | itemType mismatches: `uptime`/`sensorSleepTime`/`sensorPPM` | P3 | C1 | A (decided: Java to `Number:Time`/`Number:Dimensionless`, possible breaking change) |
| BACK-052 | Unguarded `ds.ison = value.output` in dimmer/RGBW WS parsers | P2 | C1 | A |
| BACK-053 | CoIoT `case "6103"` missing `break;`, falls into `case "6106"` | P2 | C1 | A |
| BACK-054 | Dead/orphaned XML channel-types (12 found) | P4 | C1 | A (decided: after checking the migration tables) |
| BACK-056 | Shelly2RpcSocket null-guard + ShellyApiConfigurationTest SAT fix | P3 | C1 | A |
| BACK-059 | `device#alarm` missing from Point-creation UI (maybe core, not binding) | P3 | C1 | check core first |
| BACK-060 | Shelly EM Gen3 missing meter1/meter2 channels | P2 | C2 | needs `GetStatus` of an EM Gen3 (`S3EM-002CXCEU`, registered as `shellyemg3`), no issue found |
| BACK-061 | Unsynchronized poll vs. WS-notify access to `profile.status`/`relayStatus` | P2 | C3 | after A/B |
| BACK-062 | `GEN2_VERSION_PATTERN` regex `[a-fh-z0-9]` drops `-g<hash>` suffix | P2 | C1 | A after re-check (#20948 closed by #21228) |
| BACK-068 | `oh-blu-scanner.js` silently drops truncated known-type buffer, no log/alarm | P3 | C2 | Inconsistent with unknown-type branch which logs + sets `BTH_UNKNOWN_TYPE`; found during `shelly_relayg4` @Nullable hardening |
| BACK-069 | README: `firmware` row missing from BLU H&T/Distance/Remote tables | P3 | C1 | H&T also missing `device` group entirely; found during `shelly_bluweather` hardening, doc-only, out of PR scope |
| BACK-070 | BLU watchdog fallback is one wrong hardcoded value for every device type | P3 | C2 | see detail file |
| BACK-074 | `ShellyHttpClient.innerRequest()` loses the thread interrupt on `cancel(true)` | P3 | C1 | A (`shelly_fixshutdown`) |
| BACK-076 | BLU button index not bounds/null-checked in `onNotifyEvent()` | P3 | C1 | A |
| BACK-077 | RuntimeException in status poll cancels polling silently | P2 | C2 | A (`shelly_fix_pollingstop`) |
| BACK-078 | Plus Smoke (fw 2.0.3) never connects outbound WebSocket | P2 | C2 | needs `Ws.GetConfig`; PR #21960 merged, no issue |
| BACK-081 | Hardening follow-ups | P2 | C2 | Details only in the private project notes (`.claude/security-review.md`, `SEC-xx`), never here |
| BACK-087 | Gen2 `errors` loop in `Shelly2ApiClient` overwrites the flags per entry, with several errors only the last one counts | P2 | C1 | A (mentioned in #23176) |

Dropped on 2027-01-01: BACK-049 (won't fix, only the UI options of the roller `event` trigger are wrong), BACK-066 (obsolete, #21015 closed, the raw packets carry no lux value).

---

## Relevance check 2027-01-01 (against `origin/main` 420b75a2e1)

- **Still open, confirmed in code:** BACK-002/003/004/010/018/019/020/023/026/027/028/030/034-038 (mDNS names and model IDs not registered; #23162), 013 (no BLU TRV), 021, 025 (Pill not on main), 039 (`THING_TYPE_CAP_NUM_METERS` still used), 040 (no EM over/under alarms), 042/043 (no warmup/gamma), 044 (no `switchCount`/`totalOnTime`), 045 (CoIoT multicast only, no LNM), 051 (Java `Number`, XML `Number:Time`/`Number:Dimensionless`), 052 (`Shelly2ApiClient.java:1415`), 053 (missing `break` at `case "6103"`), 073 (Gen1 auth 401 after a successful retry), 076 (`ShellyBluApi` `inputs.get(bttnIdx)` unchecked), 077 (`refreshStatusSerialized()` catches only `ShellyApiException`), 079/080 (two mDNS participants, probe on every announcement), 082-086.
- **Obsolete or changed:** BACK-066 (obsolete, #21015 closed, no lux in the raw packets), BACK-049 (won't fix), BACK-062 (#20948 closed by #21228, re-check the `-g<hash>` case first).
- **Not re-verified in depth:** BACK-008, 014, 015 (branch `shelly_vcomponents`), 016, 017, 047, 054, 056, 059 (needs a core check), 060 (no open issue found, EM Gen3 `S3EM-002CXCEU` is registered as `shellyemg3`), 061, 068, 069 (BLU H&T README table has no `firmware` row), 071, 072, 078 (PR #21960 merged, no open issue found), 081.
