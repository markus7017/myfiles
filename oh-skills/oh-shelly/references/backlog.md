# Shelly Binding — Feature / Bug Backlog

<!-- KEYWORDS: backlog, feature backlog, research notes, implementation notes, BACK items, out of scope -->

Items researched or discussed but **out of scope** for the current PR.
Each entry preserves research findings, source URLs, and implementation notes.

**Priority scale:** P1 = critical (breakage) · P2 = important · P3 = nice-to-have · P4 = cosmetic/docs  
**Complexity:** C1 = add mapping to existing thing type only · C2 = new thing type + fewer than 3 new channels · C3 = more than 3 channels or new handler logic required  
**Timestamps:** `created` = date entry was added · `researched` = date research was last updated (may differ)

---

## Device Registrations — Missing Model IDs

### BACK-001 · Plug PM Gen3 — add model ID to existing thing type · P2 · C1 (DONE on `shelly_plugpmg3`: own thing type `shellyplusplugpm`; mDNS aliases `shellyplugpmg3` + `shellyplugpmgen3`)

`created: 2026-06-20` · `researched: 2026-06-20`

**Model ID:** `S3PL-30116EU`  
**Thing type:** `THING_TYPE_SHELLYPLUSPLUGCPM` (same pm1:0 architecture as Plug C PM Gen4)  
**Component:** `pm1:0` — PM-only, no relay  
**SSID prefix:** `ShellyPlugPMGen3-` (note: full "Gen3", not abbreviated "G3" like other Gen3 plugs)  
**mDNS service name:** ⚠️ unconfirmed — likely `shellyplugpmgen3` based on SSID; possibly `shellyplugpmg3`; needs real-device `Shelly.GetDeviceInfo` (`app` field) to verify

**Implementation:**
```java
// ShellyDevices.java
public static final String SHELLYDT_PLUGPMG3 = "S3PL-30116EU"; // Shelly Plug PM Gen3
Map.entry(SHELLYDT_PLUGPMG3, THING_TYPE_SHELLYPLUSPLUGCPM),
Map.entry("shellyplugpmgen3", THING_TYPE_SHELLYPLUSPLUGCPM), // mDNS — verify first
```

**Sources:**
- aioshelly `const.py`: `MODEL_PLUG_PM_G3 = "S3PL-30116EU"` — https://raw.githubusercontent.com/home-assistant-libs/aioshelly/main/aioshelly/const.py
- KB: https://kb.shelly.cloud/knowledge-base/shelly-plug-pm-gen3
- API doc: `docs/Devices/Gen3/ShellyPlugPMG3.md`

---

### BACK-002 · Plug CN Gen3 — add model ID to existing thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**Model ID:** `S3PL-00110CN`  
**Thing type:** `THING_TYPE_SHELLYPLUSPLUGS` (switch:0 — same architecture as other EU/region plugs)  
**Component:** `switch:0` — relay + PM  
**SSID prefix:** `ShellyPlugCNG3-`  
**mDNS service name:** `shellyplugcng3` (derived from SSID, consistent with Gen3 naming pattern)  
**BLE ID:** `0x1867`

**Implementation:**
```java
public static final String SHELLYDT_PLUGCNG3 = "S3PL-00110CN"; // Shelly Plug CN Gen3
Map.entry(SHELLYDT_PLUGCNG3, THING_TYPE_SHELLYPLUSPLUGS),
Map.entry("shellyplugcng3", THING_TYPE_SHELLYPLUSPLUGS),
```

**Sources:**
- KB: https://kb.shelly.cloud/knowledge-base/shelly-plug-cn-gen3 (not in aioshelly as of 2026-06-20)
- API doc: `docs/Devices/Gen3/ShellyPlugCNG3.md`

**Note:** China-market device; not listed on the Gen3 KB index page. Regional availability limited.

---

### BACK-003 · Plug M US Gen3 — add model ID to existing thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**Model ID:** ⚠️ **unknown** — no KB page, not in aioshelly as of 2026-06-20  
**Thing type:** `THING_TYPE_SHELLYPLUSPLUGUS` (US plug, switch:0)  
**Component:** `switch:0` + `PLUGS_UI`  
**mDNS service name:** likely `shellyplugmusg3` (derived from API model name `ShellyPlugMUSG3`)

**Research status:** API doc exists (`docs/Devices/Gen3/ShellyPlugMUSG3.md`) but device may not yet be publicly sold.  
KB pages tried (all 404): `shelly-plug-m-us-gen3`, `shelly-plug-m-us-gen-3`, `shelly-plug-m-us`, `shelly-plug-m-us-gen3-1`

**Action needed:** Await community report with `Shelly.GetDeviceInfo` output, or wait for KB page to be published.

---

### BACK-004 · Plug C Gen4 — add model ID to existing thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**Model ID:** ⚠️ **unknown** — no KB page, not in aioshelly as of 2026-06-20  
**Thing type:** `THING_TYPE_SHELLYPLUSPLUGS` — MCP confirms components are Switch only (no Illuminance, no PM); same as Plus Plug S  
**Component:** `switch:0` — relay, no PM  
**mDNS service name:** likely `shellyplugcg4`

**Research status:** API doc exists (`docs/Devices/Gen4/ShellyPlugCG4.md`). No KB page found — likely pre-release or limited market. Gen4 KB index does NOT list this device as of 2026-06-20.

**Note:** Earlier research incorrectly assumed Illuminance component (like Plug US Gen4). MCP-confirmed component list: Switch only → pure registration addition.

---

### BACK-005 · Power Strip 4 Gen4 EU v2 — add model ID to existing thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**Model ID:** `S4PL-10416EU`  
**Thing type:** `THING_TYPE_SHELLYPLUSSTRIP` (same as EU v1 `S4PL-00416EU`)  
**Note:** Hardware revision 2 of the EU strip; same firmware and channels as v1.

**Implementation:**
```java
public static final String SHELLYDT_PLUSSTRIP_2 = "S4PL-10416EU"; // Power Strip Gen4 EU v2
Map.entry(SHELLYDT_PLUSSTRIP_2, THING_TYPE_SHELLYPLUSSTRIP),
```

**Source:** aioshelly `const.py`: `MODEL_POWER_STRIP_4_G4_V2 = "S4PL-10416EU"`

---

### BACK-006 · Power Strip US Gen4 — add model ID to existing thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**Model ID:** `S4PL-00415US`  
**Thing type:** `THING_TYPE_SHELLYPLUSSTRIP` (4× switch:0 — same architecture as EU version)  
**mDNS service name:** ⚠️ unconfirmed — likely `shellypstripusg4` or `shellypowerstripusg4`; check `app` field via `Shelly.GetDeviceInfo`

**Implementation:**
```java
public static final String SHELLYDT_PLUSSTRIPUS = "S4PL-00415US"; // Power Strip US Gen4
Map.entry(SHELLYDT_PLUSSTRIPUS, THING_TYPE_SHELLYPLUSSTRIP),
Map.entry("<service-name-tbd>", THING_TYPE_SHELLYPLUSSTRIP),
```

**Source:** aioshelly `const.py`: `MODEL_POWER_STRIP_US_4_G4 = "S4PL-00415US"`

---

## Meter Features

### BACK-008 · Energy consumption history — GetRecords (stored time-series only) · P3 · C3

`created: 2026-06-20` · `researched: 2026-06-20` · `updated: 2026-07-16`

**Status:** API 1 (live rolling buffer) is **DONE** — implemented in `shelly_extmeters` as `energyHistMin1`/`energyHistMin2`/`energyHistMin3` (independent per-minute samples) + `energyAvgLast3Min` (the true 3-minute average), sourced from `aenergy.by_minute[0..2]` on both the RPC live-status path and the polling path. Remaining scope is API 2 only (stored time-series records), which is a materially different feature — historical/persisted data export rather than a live rolling-average channel.

**Context:** Shelly Gen2+ devices store energy history at regular intervals. Two distinct APIs exist.

**API 1 — Live rolling buffer (switch:0 devices) — DONE, see Status above:**
- `Switch.GetStatus` returns `aenergy.by_minute` — array of 3 elements (indices 0-2), last 3 completed minutes of Wh consumption, `by_minute[0]` = most recent
- `aenergy.minute_ts` — Unix timestamp of the oldest entry
- Available on: any device with `switch:0` (Plus 1PM, 2PM, plugs, etc.)
- Useful for: short-term trending, sparkline charts

**API 2 — Stored time-series records (EM/EMData devices) — remaining open scope:**
- `EMData.GetRecords` / `EM1Data.GetRecords` — returns timestamped energy records
- `EMData.GetData` — CSV export
- `EMData.GetNetEnergies` — net import/export summary
- Storage interval: 1 minute (Pro 3EM), 5 minutes (3EM Gen3/4)
- Retention: depends on device flash capacity

**Implementation approach:**
- Could expose as `Number:Energy` channels with timestamp: `lastMinuteWh`, `lastHourWh`
- Alternatively, trigger a `GetRecords` poll and push into openHAB persistence directly
- `by_minute[0]` = most recent completed minute (trivial to expose as a channel)
- Hourly/daily aggregation requires client-side summing

**Sources:**
- `docs/ComponentsAndServices/Switch.mdx` → `Switch.GetStatus` → `aenergy.by_minute`
- `docs/ComponentsAndServices/EMData.mdx` → `EMData.GetRecords`, `EMData.GetData`, `EMData.GetNetEnergies`
- `docs/ComponentsAndServices/EM1Data.mdx` → `EM1Data.GetRecords`

---

## Bugs & Integration Gaps

### BACK-010 · Plug C PM Gen4 — verify mDNS service name · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**Current binding:** `Map.entry("shellyplusplugcpm", THING_TYPE_SHELLYPLUSPLUGCPM)`  
**Concern:** Plug C PM Gen4 (`S4PL-00116EU`) is not in aioshelly; no KB page exists. The `shellyplusplugcpm` service name was added without real-device verification. If firmware reports a different name (e.g. `shellyplugcpmg4`), mDNS auto-discovery silently fails.

**Action needed:** Confirm via `Shelly.GetDeviceInfo` → `app` field on a real Plug C PM Gen4 device.

---

## Planned Features

### BACK-013 · BLU TRV — Gen3 Gateway support · P2 · C3

`created: 2026-06-20` · `researched: 2026-07-20`

**Build plan (canonical — use this, not the plan text in issue #19861):**
`bundles/org.openhab.binding.shelly/.claude/plans/blu-trv-build-plan.md` (project-local, gitignored).
Full phased implementation plan grounded in a real device API dump from issue #17756 (`Shelly.ListMethods`,
`Shelly.GetComponents`, `BluTrv.GetRemoteStatus`/`GetRemoteConfig`), covering DTOs, the `ShellyBluTrvApi`/
`ShellyBluTrvHandler` hierarchy, the async/scheduler + per-Gateway-lock design for `BluTrv.Call` (which can
block several seconds up to ~1 min), discovery, channels, and a Phase 6 backlog of deferred features (pairing,
boost/override, schedules, external temp). MVP scope = discovery + status display + target-temp command only;
everything else is explicitly deferred. **Delete this plan file once the MVP PR has fully landed** — it's a
working doc, not permanent documentation.

**Context:** The Shelly BLU TRV (SBTR-001AEU) is a Bluetooth thermostatic radiator valve routed through a Shelly BLU Gateway. The binding has partial BLU support via `ShellyBluApi` and `api-blu.md`. Gen3 Gateway (ShellyBluGwG3, `S3GW-1DBT001`) is registered as a thing type but TRV channel handling may need updates for Gen3-specific BTHome payloads or ZB protocol variants.

**Corrected understanding (2026-07-20, see build plan's "Research Findings" section for full detail):**
- Issue #19861's originally-reported "unknown device null" symptom predates a routing fix (commit `6243babac3`,
  2026-06-05) and is very likely already resolved. The real current blocker is simply that `SBTR-001AEU` has no
  entry in `THING_TYPE_BY_DEVICE_TYPE` — standard device-registry work, not a routing bug.
- RPC sub-methods are `Trv.*` (not `TRV.*`); pairing call is `BLE.StartBluTrvAssociations`.
- `BluTrv.GetRemoteStatus`/`GetRemoteConfig` responses are nested under `trv:0`/`temperature:0` keys, not flat.

**What still needs research (see build plan Phase 0 for full list):**
- Whether the Gateway's `rsv` component-revision counter is ever live-pushed via its own WebSocket, or is poll-only
- Differences in BTHome payload between BLU TRV via Gen2 vs Gen3 gateway
- BLU TRV ZB (Zigbee) variant — separate model from the BLU version

**Key reference files:**
- `bundles/org.openhab.binding.shelly/.claude/plans/blu-trv-build-plan.md` — canonical build plan (see above)
- `~/.claude/skills/oh-shelly/references/api-blu.md` — existing BLU TRV implementation notes
- Issue #17756 — real device API dump, primary schema source (API-docs MCP unavailable as of 2026-07-20)
- Issue #19861 — tracking issue, has a "Planned implementation" summary posted for community review

---

### BACK-014 · KVS (Key-Value Store) integration · P3 · C3

`created: 2026-06-20` · `researched: 2026-06-20`

**Context:** Gen2+ devices have a persistent Key-Value Store accessible via RPC. Users and Shelly Scripts use KVS to store custom state that the binding could surface.

**API:**
- `KVS.Set` / `KVS.Get` / `KVS.GetMany` / `KVS.List` / `KVS.Delete`
- Keys are strings; values are any JSON value (string, number, boolean, object, array)
- Persists across reboots; limited total storage (device-dependent)
- No push notifications — must be polled

**Integration options:**
1. **Read-only channel bridge:** expose named KVS keys as openHAB channels (configured via thing config); poll on `refreshInterval`
2. **Scriptable:** allow rules to call `KVS.Get` / `KVS.Set` via binding action
3. **Internal use:** binding could use KVS to persist per-device metadata (e.g. calibration offsets) on the device itself

**Design concern:** Keys are dynamic (user-defined); channels would need to be configured per-thing rather than auto-discovered. Could use the Virtual Component pattern as a model.

**Sources:**
- `docs/ComponentsAndServices/KVS.mdx`
- HA inspiration: `~/.claude/skills/oh-shelly/references/ha-inspiration.md`

---

### BACK-015 · Virtual Component integration · P2 · C3

`created: 2026-06-20` · `researched: 2026-06-20` · `planned: 2026-07-20`

**Status update (2026-09-13): implementation has progressed well past this design sketch.** A
substantial build exists on branch `shelly_vcomponents` (discovery, Boolean/Number/Text/Enum/Group/
Button channels, commands, README, tests — not yet pushed to its latest state or opened as a PR) —
see `devices/vcomponents.md` for current design/status and `branches.md` for push/PR/cleanup status.
Tracking issue is **#19007** (original report) — #21206 below was closed as a duplicate in favor of
it, don't file or link against #21206 going forward. The research below (component types, API
pattern, sources) remains accurate background; treat `devices/vcomponents.md` as authoritative for
anything about what's actually implemented.

**Build plan:** `.claude/plans/powered_by_shelly/` (canonical, delete after this phase's PR lands) ·
Tracking issue: ~~[#21206](https://github.com/openhab/openhab-addons/issues/21206)~~ superseded by
#19007 (see status update above) · Phase 1 of 4, separate PR.

**Context:** Gen3+ (and some Gen2 Pro) devices support user-configurable virtual components that appear as first-class components in `Shelly.GetStatus` / `Shelly.GetComponents`. These are used by Shelly Scripts and the device web UI. HA already implements this.

**Component types:**
- `Boolean` — true/false, maps to openHAB `Switch`
- `Number` — numeric with unit config, maps to `Number`
- `Text` — string, maps to `String`
- `Enum` — fixed set of string values, maps to `String` with options
- `Button` — momentary trigger, maps to openHAB `Trigger Channel`
- `Group` — logical grouping, metadata only

**API pattern:** Each type follows the standard component interface:
- `{Type}.GetConfig` — label, unit, min/max (Number), values (Enum)
- `{Type}.GetStatus` — current value
- `{Type}.Set` — write new value
- Pushed via `NotifyStatus` on change

**Implementation approach:**
- `Shelly.GetComponents` → enumerate all virtual components on first poll
- Dynamically create `Thing` channels named by component key (e.g. `boolean:200`, `number:201`)
- Similar pattern to how PresenceZone dynamic keys were handled (TypeAdapterFactory in DTO)
- Breaking: channel IDs change if user adds/removes virtuals → re-discovery needed

**Sources:**
- `docs/DynamicComponents/Virtual/Virtual.md`
- `docs/Scripts/APIs/Virtual.mdx`
- Individual types: `docs/DynamicComponents/Virtual/{Boolean,Number,Text,Enum,Button,Group}.md`
- HA reference: https://github.com/home-assistant/core/tree/dev/homeassistant/components/shelly

---

### BACK-016 · "Powered by Shelly" — generic device integration · P3 · C3

`created: 2026-06-20` · `researched: 2026-06-20` · `planned: 2026-07-20`

**Build plan:** `.claude/plans/powered_by_shelly/` (canonical, delete after Phases 2-4 land) ·
Tracking issue: [#21207](https://github.com/openhab/openhab-addons/issues/21207) (Phases 2-4,
depends on #21206) · Confirmed real PBS model-ID prefixes found during planning: `S4PB-` (Cury scent
diffuser, `S4PB-00CU000002`, via `kb.shelly.cloud/knowledge-base/cury`) and `S3XT-` (XT family,
`S3XT-0S`).

**Context:** Shelly's "Powered by Shelly" (formerly "by Shelly") program lets third-party manufacturers embed Shelly Wi-Fi modules with custom firmware. These devices use the standard Gen2+ RPC API but have vendor-specific model IDs, component sets, and sometimes custom components (e.g. XT1 "Virtual Object").

**Known "Powered by Shelly" devices in API docs:**
- `docs/Devices/ShellyX/XT1/` — LinkedGo Smart HVAC Thermostat (XT1 platform, adds "Virtual Object" component type)
- KB: https://kb.shelly.cloud/knowledge-base/by-shelly

**Integration options:**
1. **Per-device explicit support:** add model IDs as needed when users report them (same as any new device)
2. **Generic fallback thing type:** auto-discover unknown model IDs using standard components (switch, pm1, sensor channels); expose as `shellyunknown` thing type; requires `Shelly.GetComponents` introspection
3. **Virtual Component integration (BACK-015) as base:** if virtual components are supported, most Powered by Shelly sensors/actuators can be represented automatically

**XT1-specific note:** XT1 adds a "Virtual Object" component beyond the standard virtual types. Would require dedicated handling if XT1 support is desired.

**Sources:**
- `docs/Devices/ShellyX/XT1/XT1.mdx`
- KB: https://kb.shelly.cloud/knowledge-base/by-shelly

---

### BACK-017 · `channelsCreated` flag — incomplete first-poll leaves channels permanently missing · P2 · C2

`created: 2026-06-20` · `researched: 2026-06-20`

**Symptom:** Manually-added Things show missing channels (no energy/meter groups) even after the binding initializes successfully. The same device added via Scan, or an OLD Thing reactivated with the new binding JAR, shows all channels correctly.

**Root cause:**
- Old Things: previously-persisted channel definitions survive in the openHAB registry. Even if dynamic channel creation doesn't fire, the channels are already there and the binding writes values to them.
- New Things: channels must be created from scratch on the first poll. If the first poll completes but some data is missing (e.g. `emdata:0` not yet available, device still booting), the channels aren't created.
- **Critical:** `channelsCreated = true` is set unconditionally at `ShellyBaseHandler.updateStatus()` line 621, regardless of whether all expected channels were actually created. Once set, the channel-creation guards in `updateEMeters()` and `createDeviceChannels()` never fire again.

**Proposed fix — reset `channelsCreated` on `startScan()`:**

When the user triggers "Scan" in the openHAB UI, `ShellyDiscoveryService.startScan()` is called. Resetting `channelsCreated = false` on all active handlers at that point causes them to re-run channel creation on their next poll cycle. Channel creation is additive (existing channels are preserved; only missing ones are added), so this is safe for all active Things.

```java
// ShellyDiscoveryService.startScan()
// After the existing scan init code:
handlerFactory.getActiveHandlers().forEach(h -> h.resetChannelsCreated());

// ShellyBaseHandler:
public void resetChannelsCreated() {
    channelsCreated = false;
}
```

**Benefits:**
1. Solves "new manually-added Thing missing channels" — user runs Scan after adding → channels re-evaluated
2. Solves "addon sensor added while Thing is running" — attach sensor → run Scan → new addon channels appear without Thing deletion
3. No overhead on normal poll cycles

**Limitation:** Does not auto-fix the initial manual-add case unless user explicitly runs Scan. Workaround until fixed: document "run Scan once after manually adding a Shelly Thing."

**Enhancement (future):** Additionally, auto-reset `channelsCreated` when the binding detects a mid-run device config change (e.g. `dc.addonValues != null` where it was null on previous poll). This would handle hot-plug addons without any user action.

**Related:** same channel-creation-gap family as BACK-060 (EM Gen3 missing meter channels), BACK-066 (BLU H&T illuminance)

---

### BACK-018 · Shelly Alarm Bridge (Gen2) — registration in existing smoke thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyAlarmBridge` (Gen2) · components: System, WiFi, Cloud, MQTT, DevicePower, Smoke  
**Status:** Not registered in binding. Has `Smoke` component — may share `shellyplussmoke` thing type or need its own.  
**Action:** Verify mDNS service name and whether Smoke API is identical to ShellyPlusSmoke; if so, add service name entry only.  
**API doc:** `docs/Devices/Gen2/ShellyAlarmBridge.md`

---

### BACK-019 · Shelly Plus Plug IT (Gen2) — add to existing plug thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyPlusPlugIT` (Gen2) · components: Switch, Script  
**Thing type candidate:** `THING_TYPE_SHELLYPLUSPLUGS` (same Switch-only component set as Plug S)  
**mDNS service name:** ⚠️ unconfirmed — likely `shellyplusplugit`; verify via `Shelly.GetDeviceInfo` on real device  
**API doc:** `docs/Devices/Gen2/ShellyPlusPlugIT.md`

---

### BACK-020 · Shelly Plus Plug UK (Gen2) — add to existing plug thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyPlusPlugUK` (Gen2) · components: Switch, Script  
**Thing type candidate:** `THING_TYPE_SHELLYPLUSPLUGS` (same Switch-only component set as Plug S)  
**mDNS service name:** ⚠️ unconfirmed — likely `shellypluspluguk`; verify via `Shelly.GetDeviceInfo` on real device  
**API doc:** `docs/Devices/Gen2/ShellyPlusPlugUK.md`

---

### BACK-021 · Shelly Pro Dual Cover PM (Gen2) — new thing type · P2 · C3

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyProDualCoverPM` (Gen2 Pro) · components: Cover, Input, Switch, Script (Ethernet, WiFi)  
**Status:** 2-channel roller/cover with PM. No existing thing type handles dual Cover; binding has `shellypro2pm-roller` but that's 2× Switch in Cover mode (different component).  
**Complexity:** Needs new thing type XML and handler coverage for 2× Cover component with PM. Non-trivial.  
**mDNS service name:** ⚠️ unconfirmed  
**API doc:** `docs/Devices/Gen2/ShellyProDualCoverPM.md`

---

### BACK-022 · Pro RGBWW PM — **DONE** (merged via PR #19227, `shelly_rgbw`)

Model ID `SPDC-0D5PE16EU`, service name `shellyprorgbwwpm`, thing type `shellyprorgbwwpm`. See
`devices/registry.md` §Pro Series (moved out of §In-Progress 2026-09-13 — PR #19227 merged some time
ago, this entry's "In PR" annotation had just never been updated).

---

### BACK-023 · Shelly AZ H&T (Gen3) — add to existing H&T thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyAZHT` (Gen3) · components: Temperature, Humidity, DevicePower  
**Thing type candidate:** `THING_TYPE_SHELLYPLUSHT` (identical component set to H&T Gen3)  
**mDNS service name:** ⚠️ unconfirmed — likely `shellyazht`; "AZ" = Amazon variant  
**Model ID:** ⚠️ unknown — not in aioshelly as of 2026-06-20; Amazon-market device  
**API doc:** `docs/Devices/Gen3/ShellyAZHT.md`

---

### BACK-024 · Shelly D Dimmer Gen3 (DALI) — **In PR #19226** (`shelly_plus_pro_dimmer`)

Covered by PR [#19226](https://github.com/openhab/openhab-addons/pull/19226), still open as of
2026-09-13. DALI bus dimmer; new thing type `shellyplusdalidimmer`. **Confirmed from branch source
(2026-09-13):** model ID `S3DM-0A1WW`, mDNS `shellyddimmerg3` — both correct, no longer unconfirmed.
Ships together with the Gen4 DALI sibling (`S4DM-0A1WW`, `shellyddimmerg4`) on the same new thing type.

---

### BACK-025 · The Pill by Shelly (Gen3) — new thing type · P3 · C3

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ThePill` (Gen3) · components: System, WiFi, Cloud, Modbus, Pill, Input, Voltmeter, Switch, Temperature, Humidity, Serial, MbRtuClient, Script  
**Status:** Very unique device — Modbus RTU gateway with integrated sensors. Has a proprietary `Pill` component type and `MbRtuClient` (Modbus RTU master). No existing thing type can cover this.  
**Complexity:** High — requires `Pill` and `MbRtuClient` component support not present in the binding.  
**mDNS service name:** ⚠️ unconfirmed — likely `thepill`  
**API doc:** `docs/Devices/Gen3/ThePill.md`

---

### BACK-026 · Shelly 3EM Gen4 — registration in existing 3EM thing type · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `Shelly3EM` (Gen4) · components: EM, EM1, EMData, EM1Data, Modbus, Script, Zigbee  
**Thing type candidate:** `THING_TYPE_SHELLYPLUS3EM63` or new type (depends on ampere rating and EM component layout vs 3EM63 Gen3)  
**Status:** Model ID and mDNS service name unknown. Components match 3-phase EM. Likely just a model ID + service name addition.  
**mDNS service name:** ⚠️ unconfirmed — likely `shelly3emg4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/Shelly3EM.md`

---

### BACK-027 · Shelly EM Gen4 — registration in existing EM thing type · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyEMG4` (Gen4) · components: Switch, EM1, EM1Data, Modbus, Script, Zigbee  
**Thing type candidate:** maps to existing EM Gen3 thing type (`shellyemg3` service name already registered); likely same handler  
**Status:** Single-phase EM with controllable relay. Model ID and Gen4 service name unknown.  
**mDNS service name:** ⚠️ unconfirmed — likely `shellyemg4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/ShellyEMG4.md`

---

### BACK-028 · Shelly EM63 Gen4 — registration in existing EM63 thing type · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyEM63G4` (Gen4) · components: EM1, EM1Data, Modbus, Script, Zigbee  
**Thing type candidate:** `THING_TYPE_SHELLYPLUSEM63` or `THING_TYPE_SHELLYPLUS3EM63` — single-phase 63A clamp EM (3× EM1 components). Binding already has `shellypro3em3ct63` service name.  
**Status:** Model ID and mDNS service name unknown.  
**mDNS service name:** ⚠️ unconfirmed — likely `shellyem63g4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/ShellyEM63G4.md`

---

### BACK-029 · Shelly Flood S Gen4 — second model ID for `shellyplusflood` · DONE, merged · C1

**Status update (2026-09-13): merged** via PR [#21627](https://github.com/openhab/openhab-addons/pull/21627) (branch `shelly_floodsg4`) — confirmed in `origin/main`. Model ID `S4SN-0071Z` and mDNS name `"shellyfloodsg4"` (originally a **guess** from the device SSID pattern, not confirmed from a real device at the time this was written 2026-08-26) shipped as-is, added as a second entry alongside Flood Gen4's `S4SN-0071A`/`"shellyfloodg4"` on the existing `shellyplusflood` thing type — user chose reuse over a new ThingTypeUID via `AskUserQuestion`. If a real device later reports a different mDNS name, this will need a follow-up fix.

---

### BACK-030 · Shelly I4 Gen4 — registration in existing I4 thing type · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyI4G4` (Gen4) · components: Input, Script, Modbus, Zigbee  
**Thing type candidate:** `THING_TYPE_SHELLYPLUSI4` or `THING_TYPE_SHELLYPLUSI4DC` — identical component set to I4 Gen3  
**Status:** Model ID and mDNS service name unknown. Likely a pure registration addition.  
**mDNS service name:** ⚠️ unconfirmed — likely `shellyi4g4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/ShellyI4G4.md`

---

### BACK-031 · Shelly Dimmer Gen4 — **In PR #19226** (`shelly_plus_pro_dimmer`)

Covered by PR [#19226](https://github.com/openhab/openhab-addons/pull/19226), still open as of
2026-09-13. **Confirmed from branch source (2026-09-13):** model ID `S4DM-0A101WWL`, mDNS
`shellydimmerg4` — both correct, no longer unconfirmed. Shares the existing `shellyplusdimmer` thing
type with the Gen2/Gen3 variants.

---

### BACK-032 · Shelly Dimmer US Gen4 — **DONE, already in `main`** · C1

**Correction (2026-09-13): this shipped independently of PR #19226 and is already merged** — verified
directly against `origin/main` source: `SHELLYDT_PLUSDIMMERG4US = "S4DM-0A102US"` maps to the existing
`shellypluswdus` thing type, with mDNS alias `shellydimmerg4us`. Don't wait on PR #19226 for this one;
it shipped separately. (PR #19226 itself is still open, covering BACK-024/031/033.)

---

### BACK-033 · Shelly Dimmer 0-10V PM Gen4 — **In PR #19226** (`shelly_plus_pro_dimmer`)

Covered by PR [#19226](https://github.com/openhab/openhab-addons/pull/19226), still open as of
2026-09-13. **Confirmed from branch source (2026-09-13):** model ID `S4DM-0010WW`, no separate Gen4
mDNS alias — shares the existing `shellyplus10v` service name (same reuse pattern as Gen2/Gen3). Gen3
(`S3DM-0010WW`, `ShellyDimmer0110VPMG3`) is already merged in `main` separately from this PR.

---

### BACK-034 · Shelly Pro 1 Gen4 — registration in existing Pro 1 thing type · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyPro1G4` (Gen4) · components: Switch, Input, Script, Matter, Zigbee (Ethernet + WiFi)  
**Thing type candidate:** `THING_TYPE_SHELLYPRO1` (identical component set, adds Zigbee/Matter vs Gen2)  
**mDNS service name:** ⚠️ unconfirmed — likely `shellypro1g4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/ShellyPro1G4.md`

---

### BACK-035 · Shelly Pro 1PM Gen4 — registration in existing Pro 1PM thing type · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyPro1PMG4` (Gen4) · components: Switch, Input, Script, Matter, Zigbee (Ethernet + WiFi)  
**Thing type candidate:** `THING_TYPE_SHELLYPRO1PM`  
**mDNS service name:** ⚠️ unconfirmed — likely `shellypro1pmg4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/ShellyPro1PMG4.md`

---

### BACK-036 · Shelly Pro 1PM 40A Gen4 — registration in existing Pro 1PM thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyPro1PM40AG4` (Gen4) · components: Switch, Input, Script, Zigbee (Ethernet + WiFi) — no Matter  
**Thing type candidate:** `THING_TYPE_SHELLYPRO1PM` (same Switch+PM, higher ampere rating only)  
**mDNS service name:** ⚠️ unconfirmed — likely `shellypro1pm40ag4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/ShellyPro1PM40AG4.md`

---

### BACK-037 · Shelly Pro 2 Gen4 — registration in existing Pro 2 thing type · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyPro2G4` (Gen4) · components: Switch, Input, Script, Matter, Zigbee (Ethernet + WiFi)  
**Thing type candidate:** `THING_TYPE_SHELLYPRO2` — no PM, same as existing Pro 2  
**Note:** Must add to `THING_TYPE_CAP_NUM_METERS` with 0 (no PM), matching Pro 2 Gen2 pattern.  
**mDNS service name:** ⚠️ unconfirmed — likely `shellypro2g4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/ShellyPro2G4.md`

---

### BACK-038 · Shelly Pro 2PM Gen4 — registration in existing Pro 2PM thing type · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyPro2PMG4` (Gen4) · components: Cover, Switch, Input, Script, Zigbee (Ethernet + WiFi) — no Matter  
**Thing type candidate:** `THING_TYPE_SHELLYPRO2PM_RELAY` / `_ROLLER` (relay/roller mode, same as Gen2)  
**mDNS service name:** ⚠️ unconfirmed — likely `shellypro2pmg4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/ShellyPro2PMG4.md`

---

### BACK-039 · Auto-detect numMeters via `Shelly.GetComponents` loop — replace static CAP_NUM_METERS map · P3 · C3

`created: 2026-06-20`

**Problem:** `THING_TYPE_CAP_NUM_METERS` is a static map that must be manually updated every time a no-PM multi-relay device is registered. Omitting an entry causes `numMeters = numRelays` fallback → spurious `device#accumulated*` channels. Discovered on Plus 1L/2L Gen4.

**Proposed solution:** At profile init time (`Shelly2ApiClient.initProfile()`), call `Shelly.GetComponents` and count components to derive `numMeters` dynamically:

- `switch:x` with `apower` in config → PM-capable relay (each counts as 1 meter)
- `pm1:x` → standalone PM component (1 meter per component)
- `em1:x` → single-phase EM clamp (1 meter per component)
- `em:x` → 3-phase EM block (3 meters per component)

No-PM relays have no `apower` config → `numMeters=0` automatically, eliminating the relay-count fallback.

**Scope:** `Shelly2ApiClient.initProfile()` — add `Shelly.GetComponents` RPC call (new DTO). `THING_TYPE_CAP_NUM_METERS` map becomes optional override only (kept for Pro Dimmer PM where PM readings are embedded in `light:x` status, not a `pm1:x` component).

**Complexity:** C3 — new RPC call + DTO, rework of profile init sequencing, must not regress existing PM devices.

---

### BACK-040 · EM/EM1/PM1 over/under alarms — new meter alarm channels · P2 · C2

`created: 2026-06-21` · `researched: 2026-06-21`

**Firmware:** 2.0.0-beta1 (2026-04-23)  
**Devices:** All PM1/EM1/EM-based: Plus 1PM, Plus 2PM, plugs with PM, Pro 3EM, EM Gen3/4, EM50  
**API:** New alarm state fields in `Switch.GetStatus` / `PM1.GetStatus` / `EM1.GetStatus` — threshold breaches for power, current and voltage. Webhooks also available but **out of scope** (no webhook handling).

**What to add:**
- New read-only channels per meter channel group: `powerAlarm` (Switch: over/under), `currentAlarm`, `voltageAlarm`
- Map from new `aenergy.alarm` (or equivalent) fields in status DTO — exact field names need MCP lookup when implementing
- Channel type: `Contact` (OPEN = alarm active, CLOSED = normal) or `String` (alarm type)
- `THING_TYPE_CAP_*` changes: none expected (additive channels on existing meter groups)

**Sources:**
- fw 2.0.0-beta1 changelog: `https://shelly-api-docs.shelly.cloud/gen2/changelog/#unreleased`

---

### BACK-041 · Pro RGBWW PM `hf_mode` — standalone follow-up (PR #19227 merged without it) · P3 · C2

**Correction (2026-09-13):** PR #19227 (`shelly_rgbw`) has been merged for some time and did **not**
include this — verified `enableHfMode`/`hfMode` absent from `ShellyThingConfiguration` in `origin/main`.
No longer a "candidate to fold into" an open PR; this is now its own standalone task. fw 2.0 feature:
`RGBWW.SetConfig` `hf_mode` boolean (high-freq PWM). Needs `enableHfMode` in `ShellyThingConfiguration`,
gated on `THING_TYPE_SHELLYPRORGBWWPM`. See `knowledge-fw2.md`.

---

### BACK-042 · Dimmer warmup feature — t.b.d. · P3 · C2

`created: 2026-06-21`

**Firmware:** 2.0.0-beta1 (2026-04-23)  
**Devices:** ProDimmer1PM, ProDimmer2PM, Dimmer Gen3, Dimmer Gen4, Dimmer Gen4 US  
**API:** Warmup feature — pre-heats filament before ramping to target brightness. Likely a duration config + warmup brightness config in `Light.SetConfig`.

**Status:** TBD — need to look up exact API fields via MCP before implementing.  
**Research needed:** `Light.GetConfig` on a supported device; check `warmup_time` and `warmup_brightness` fields.

**Sources:**
- fw 2.0.0-beta1 changelog: `https://shelly-api-docs.shelly.cloud/gen2/changelog/#unreleased`

---

### BACK-043 · Dimmer gamma correction — config flag · P3 · C1

`created: 2026-06-21` · `researched: 2026-06-21`

**Firmware:** 2.0.0-beta1 (2026-04-23)  
**Devices:** ProDimmer1PM, ProDimmer2PM, Dimmer Gen3, Dimmer Gen4, Dimmer Gen4 US  
**API:** Boolean `gamma_correction` flag in `Light.SetConfig` / `Light.GetConfig` — applies perceptual brightness curve so 50% input feels like 50% visual brightness.

**What to add:**
- `enableGammaCorrection` boolean field in `ShellyThingConfiguration.java`
- Config param in `config:dimmer` thing type config XML
- On initialization: if flag set, call `Light.SetConfig` with `{gamma_correction: true/false}` for each light channel

**Sources:**
- fw 2.0.0-beta1 changelog: `https://shelly-api-docs.shelly.cloud/gen2/changelog/#unreleased`

---

### BACK-044 · Switch operational counters — new relay channels · P2 · C2

`created: 2026-06-21` · `researched: 2026-06-21`

**Firmware:** 2.0.0-beta1 (2026-04-23)  
**Devices:** All switch-based devices (Switch component, fw 2.0+)  
**API:** New fields in `Switch.GetStatus` — exact names TBD (likely `counters.total_switching` and `counters.total_on_time` or similar). `Switch.ResetCounters` is already implemented (per-channel reset, shipped in PR #21190).

**What to add:**
- New read-only channels per relay channel group: `switchCount` (Number, total on/off cycles), `totalOnTime` (Number:Time, cumulative on-duration)
- Map from new `counters.*` fields in `Shelly2DeviceStatusResult`
- Gate channel creation on `counters != null` (fw 2.0+ only)
- MCP lookup needed for exact field names before implementing

**Related:** could add a reset button channel alongside the counters, reusing the existing `Switch.ResetCounters` wiring.

**Sources:**
- fw 2.0.0-beta1 changelog: `https://shelly-api-docs.shelly.cloud/gen2/changelog/#unreleased`

---

### BACK-045 · LNM (Local Network Messaging) — UDP multicast push transport · P2 · C3

`created: 2026-06-21` · `researched: 2026-07-20`

**⚠️ Hold — LNM wire protocol itself is still Preview/unstable per official docs (re-verified 2026-07-20). Fw 2.0 general availability is no longer the blocker — fw 2.0.0 went stable 2026-07-13 — but Shelly's own LNM docs still say "not yet stable and may change in future firmware updates." Do not ship parser/DTO code until that note is gone.**

**Full design doc (canonical, detailed — use this, not any issue summary):** `bundles/org.openhab.binding.shelly/.claude/plans/lnm-build-plan.md` (project-local, gitignored). Delete this plan file once LNM support has fully landed.

**Tracking issue (user-facing summary, feedback invited):** https://github.com/openhab/openhab-addons/issues/21204

**Summary:** UDP-multicast push transport for Gen2+ (analogous to Gen1 CoIoT), integrating alongside — not replacing — CoIoT/WebSocket-push/HTTP-poll. New `ShellyLnmReceiver` OSGi singleton, `Shelly2LnmStatusPayload` DTO, `findThingByDeviceName()` in `ShellyThingTable`, binding-level config default off plus a thing-level opt-in, both surfaced dynamically once fw 2.0+ is detected on a device.

**Corrected/re-verified (2026-07-20):**
- Wire header format cross-checked against official docs and confirmed correct: 12 bytes = magic `"SL"`(2) + version(1) + `payload_type`(1) + `payload_len`(2, LE) + `meta_len`(2, reserved) + `reserved`(4).
- A conflicting, non-official "reverse-engineered" spec (4-byte `payload_len`, generic "Flags" byte) surfaced separately — verified **incorrect**, discarded.
- Firmware 2.0.0 is stable since 2026-07-13 (rolling out in phases).

**Sources:**
- fw 2.0.0 changelog: `https://shelly-api-docs.shelly.cloud/gen2/changelog/`
- LNM API docs: `https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/LNM/`
- fw 2.0 stable release announcement: `https://community.shelly.cloud/announcement/44-firmware-200-for-gen2-shelly-devices-released-firmware-200-f%C3%BCr-gen2-shelly-ger%C3%A4te-ver%C3%B6ffentlicht/`

---

### BACK-046 · "Handler tried updating thing status after dispose" on Thing recreation · DONE, merged · C2

`created: 2026-06-26`

**Status update (2026-09-15): merged** via PR [#21641](https://github.com/openhab/openhab-addons/pull/21641) "Ignore thing status updates after dispose" — guards added in `ShellyApiInterface`, `Shelly2ApiRpc`, `Shelly2RpcSocket`, `ShellyBaseHandler`, confirmed on `origin/main` (`f164620c83`).

**Symptom** (from alaub81 PR #20805 testing):
```
[WARN] [.core.thing.binding.BaseThingHandler] - Handler ShellyRelayHandler tried updating
the thing status although the handler was already disposed.
```
Appears repeatedly (~60s apart, matching the poll interval) when Things are deleted and re-created in rapid succession.

**Root cause (analysis):**
The binding uses a `ScheduledExecutorService` for polling. When a Thing is deleted, `dispose()` is called but any already-submitted `ScheduledFuture` may have already been submitted to the thread pool and can't be cancelled before it runs. The runnable calls `updateStatus()` → `BaseThingHandler.updateStatus()` checks if the handler is still initialized; it's not → logs the WARN.

This is a race between the scheduler and the dispose lifecycle. The current poll task cancellation in `dispose()` cancels the future but can't prevent a task that's already executing or was queued and is about to execute.

**Severity:** Cosmetic warning only. No data loss, no functionality impact. The warning fires during Thing recreation and stops once the scheduler fully settles (~1 minute).

**Fix options:**
1. **Guard in poll task**: wrap the poll method body in `if (!isDisposed()) { ... }` — simplest, avoids scheduling anything on a disposed handler
2. **Cancel with interrupt**: `scheduledFuture.cancel(true)` with `mayInterruptIfRunning=true` (already done in most paths?) — reduces but doesn't eliminate the window
3. **No fix needed**: the warning is expected behavior during Thing lifecycle transitions; openHAB core logs it at WARN intentionally to surface potential leaks, but it's harmless here

**Recommendation:** Add `if (isDisposed()) return;` guard at the top of the scheduled poll lambda. Low risk, eliminates the noise.

**Context:** Reported by alaub81 during PR #20805 testing after deleting and re-discovering all Things at once. Not reproducible during normal operation.

---

### BACK-047 · Consolidate meter/emeter channel-update code — P3 · C3

`created: 2026-06-29`

**Problem:**
Three parallel update paths in `ShellyComponents.java` contain overlapping channel-write logic:
- `updateSimpleMeters()` — Gen1 relay-PM (`status.meters`, watt-minutes)
- `updateEMeters()` — Gen1 3EM + all Gen2 (`status.emeters`, Wh)
- `updateAggregatedMeter()` — Gen1 roller/RGBW2 (`status.meters`, aggregated sum)

Each path manually writes the same set of channels (currentWatts, totalKWH, lastPower1,
lastEnergy1, lastUpdate) with slightly different unit conversions and null guards, making
future changes (e.g., adding a new meter channel) require edits in three places.

Channel creation has the same problem: `createMeterChannels()` and `createEMeterChannels()`
in `ShellyChannelDefinitions` are separate code paths that must be kept manually in sync
(as demonstrated by the `lastEnergy1` creation bug fixed in PR #20805 — the new channel
was added to one function but not the other).

**Proposed approach:**
1. Extract a `writeMeterChannels(handler, group, watts, totalWh, lastMinWh, timestamp)` helper
   that handles unit conversion and null guards uniformly.
2. Unify `createMeterChannels` / `createEMeterChannels` into a single function that accepts
   a `MeterData` value object (or reuse `ShellySettingsEMeter` after normalizing Gen1 data).
3. Move the Gen1 unit conversion (watt-minutes → W/Wh) into the Gen1 fill path
   (`Shelly1HttpApi` / `Shelly1CoIoTVersion1`) rather than in the update path.

**Related bug (do NOT repeat):**
In PR #20805, `createEMeterChannels()` was updated to create `CHANNEL_METER_LASTMIN1`
when `lastMinuteWh != null`, but `CHANNEL_METER_LASTENERGY1` was not added alongside it.
The dual-write from `updateChannel(LASTMIN1)` could not reach `LASTENERGY1` because the
channel did not exist in the Thing. Fixed in commit `0402a0d824`.

---

## Channel Definition & Wiring Audit Findings (2026-07-10)

Found via the full-binding cross-check documented in the `oh-shelly` skill's
`channel-audit.md`. Out of scope for `shelly_fixmeters` (#20805, meter-only) —
each needs its own branch. See `channel-audit.md` for the general audit
methodology these were found with.

### BACK-049 · Roller `#event` trigger wired to `system:button` instead of `eventTrigger` · P2 · C1

`created: 2026-07-10`

**Problem:** `ShellyChannelDefinitions.java` registers `CHANNEL_EVENT_TRIGGER` for
`CHGR_ROLLER` against typeId `"system:button"` (core Button-trigger type), while
`ShellyBaseHandler.java` posts raw string payloads `ROLLER_OPEN`/`ROLLER_CLOSE`/
`ROLLER_STOP` to it. A purpose-built type `eventTrigger` already exists in
`shellyGen1_relay.xml` declaring exactly those option values, but is never
referenced from Java — dead code sitting right next to the bug.

**Fix:** change the `.add()` call for `CHGR_ROLLER`/`CHANNEL_EVENT_TRIGGER` to use
typeId `"eventTrigger"` instead of `"system:button"`. Compiles either way (no
exception), so this needs an actual rule/trigger test on a roller Thing to verify
the corrected payload options are exposed, not just a build pass.

**Impact:** rules bound to roller open/close/stop events likely never fire
correctly today since the payload doesn't match what a `system:button` trigger
channel's UI/rule tooling expects.

---

### BACK-050 · DW2 temp-over/under alarm trigger channel never created · P2 · C1

`created: 2026-07-10`

**Problem:** `ShellyBaseHandler.java` (~line 1000) dispatches
`SHELLY_EVENT_TEMP_OVER`/`SHELLY_EVENT_TEMP_UNDER` (DW2 sensor) via
`triggerChannel(group#event, ...)` using the shared `CHANNEL_EVENT_TRIGGER`
constant — but `ShellyChannelDefinitions.java` only ever `.add()`s that channel
for `CHGR_ROLLER`. DW2's sensor group never gets an `#event` channel created, so
the trigger silently targets a channel that doesn't exist on that Thing.

**Fix:** add a `.add(new ShellyChannel(m, CHGR_SENSOR, CHANNEL_EVENT_TRIGGER,
"eventTrigger", ...))`-style entry (paired with BACK-049's typeId fix) gated on
the DW2 capability flag, plus a channel-type block (or reuse of `eventTrigger`
with TEMP_OVER/TEMP_UNDER as valid options — check whether `eventTrigger`'s
existing `<options>` need extending or whether DW2 needs its own trigger type).

**Impact:** DW2 temperature alarm rules are currently unreachable — no error
logged, the event is just dropped.

---

### BACK-051 · itemType mismatches: `uptime`/`sensorSleepTime`/`sensorPPM` · P3 · C1

`created: 2026-07-10`

**Problem:** `ShellyChannelDefinitions.java` builds these three channels with
plain `ITEMT_NUMBER`, but their XML `<channel-type>` declares a dimensioned type:
- `uptime` (`device.xml`) → XML says `Number:Time`
- `sensorSleepTime` (`shellyGen1_sensor.xml`) → XML says `Number:Time`
- `sensorPPM` (`shellyGen1_sensor.xml`) → XML says `Number:Dimensionless`

**Fix:** add/use `ITEMT_TIME`/`ITEMT_DIMENSIONLESS`-style constants (check
`method-signatures.md` for existing item-type constants before adding new ones)
and update the three `.add()` calls. Low risk, but changes the item type that
existing linked Items expect — verify whether this requires a re-discovery note
or if openHAB tolerates a channel-type item-type widening without breaking
existing links (likely fine since dimensioned Number types are compatible with
plain Number links, but confirm before shipping as non-breaking).

---

### BACK-052 · Unguarded `ds.ison = value.output` in dimmer/RGBW WS status parsers · P2 · C1

`created: 2026-07-10`

**Problem:** `Shelly2ApiClient.java` `updateDimmerStatus()` and
`updateRGBWStatus()` both assign `ds.ison = value.output;` with no null check,
unlike sibling parsers `updateRelayStatus()`/`updateBreakerStatus()`, which guard
with `if (rs.output != null) { ... }`. A partial WS `NotifyStatus` delta for
`dimmer:0`/`rgbw:0` that omits the `output` key nulls the previously-cached
`ison` value.

**Effect today:** for dimmers, this is currently masked by
`ShellyComponents.updateDimmers()`'s own `if (dimmer.ison != null)` guard, so no
wrong value reaches the channel — but the brightness/switch refresh for that
event is silently dropped, and the cached on/off state is corrupted until the
next full update. For RGBW, `updateRGBW()` doesn't read `ison` at all, so it's
currently inert but still a latent trap if `ison` is ever wired to a channel.

**Fix:** add the same `if (value.output != null)` guard used by the relay/breaker
parsers before assigning `ds.ison`.

---

### BACK-053 · CoIoT `case "6103"` missing `break;`, falls into `case "6106"` · P2 · C1

`created: 2026-07-10`

**Problem:** `Shelly1CoIoTVersion2.java` `case "6103"` (roller `rollerStopReason`)
has no `break;` before `case "6106"` (flood alarm), so every CoIoT roller-stop-
reason update also executes the flood-sensor channel write using the value
parsed for 6103.

**Effect today:** low real-world impact — roller and flood are mutually
exclusive device classes, so the off-target `updateChannel(CHANNEL_SENSOR_FLOOD,
...)` call targets a channel that doesn't exist on a roller Thing and is
swallowed. Still a genuine fall-through bug, not something to rely on staying
harmless.

**Fix:** add `break;` after the `case "6103"` body.

---

### BACK-054 · Dead/orphaned XML channel-types (12 found) — cleanup, not urgent · P4 · C1

`created: 2026-07-10`

**Problem:** 12 `<channel-type>` definitions in `OH-INF/thing/*.xml` have zero
Java references (superseded by a rename to a different typeId, or a switch to a
`system:*` core type, without deleting the old custom type): `externalPower`,
`deviceTemp` (`device.xml`); `rollerDirection`, `inputState1`, `inputState2`,
`totalKWH` (relay-group name collision with the live `meterTotal` typeId),
`meterResetTotals`, `timestamp` (`shellyGen1_relay.xml`); `sensorTemp`,
`sensorHumidity`, `sensorExtTemp`, `sensorExtHum` (`shellyGen1_sensor.xml`).

**Explicitly deferred per user instruction (2026-07-10): do not delete yet.**
Before removing any of these, double check none is referenced by a user's
existing linked Item via a persisted channel instance from an old binding
version (deleting a `<channel-type>` definition doesn't retroactively remove
already-created Channel instances on existing Things, but does mean
`getDefinition()` can no longer resolve it for any future dynamic
create/refresh — verify via `ShellyChannelMigration` whether any of these are
still targets of a live migration rule before deleting each one).

**Fix:** once confirmed unreferenced by any migration rule, delete each
`<channel-type>` block and its XML comment references, in a dedicated cleanup PR
— not bundled with functional changes.

---

### BACK-055 · Switch channel shows OFF for ~1min after Thing disable/enable, self-corrects on next poll · DONE, merged · C2

`created: 2026-07-10`

**Status update (2026-09-16): merged** via PR [#21140](https://github.com/openhab/openhab-addons/pull/21140) "Fix meter migration gap and channel state on Thing re-init" — `updateAllChannels()` helper (described in the Fix section below) confirmed present in `ShellyBaseHandler.java` on `origin/main`, called from both `initializeThing()` and `refreshStatus()`. Live-device confirmation was still outstanding as of the original write-up; no report of a regression since the 2026-07 merge.

**Symptom** (community thread `56862` posts #5675, #5680–5682, 2026-07-10):
`alaub81` reported that switching a relay ON, then disabling/re-enabling the
Thing, shows the switch channel as OFF right after re-enable; it self-corrects
to ON about a minute later. `dk8pn` reproduced it on a Shelly Plug S Gen3
(disable → enable → OFF for ~1 min → back to ON).

**Root cause:** `ShellyBaseHandler.initializeThing()` only ever called
`fillDeviceStatus(tmpPrf.status, false)` (uptime/WiFi/temp/alarm channels
only) before setting the Thing online. The actual relay/meter/input/sensor
channel push only happened in `refreshStatus()`'s periodic poll — so a freshly
(re)initialized Thing had no relay/switch state pushed until the next full
poll cycle fired (up to `skipCount * UPDATE_STATUS_INTERVAL_SECONDS` = 20*3 =
60s later in the worst case). Confirmed by diffing against the pre-fixmeters
version of `ShellyBaseHandler.java` that this gap pre-dates `shelly_fixmeters`
— it's a long-standing architecture gap, not a meters-work regression.

**Fix:** extracted the full channel-push block (`updateChannel` for device
name, `this.updateDeviceStatus()`, `ShellyComponents.updateDeviceStatus()`,
`fillDeviceStatus()`, `updateInputs()`, `updateMeters()`, `updateSensors()`,
setting `channelsCreated = true`) out of `refreshStatus()` into a new private
`updateAllChannels(ShellySettingsStatus status)` helper, and call it from
both `refreshStatus()` (unchanged behavior) and `initializeThing()` (new) —
right after `profile = tmpPrf` and before `setThingOnline()`. This makes a
freshly initialized/re-enabled Thing show correct relay/meter/input/sensor
state immediately instead of waiting for the next poll.

**Not meter-related** in the topical sense, but fixed as part of
`shelly_fixmeters2` per explicit instruction, since it was suspected (and
partially confirmed by the shared symptom timing) to interact with the
meters refactor's polling paths.

**Verification:** fix compiles clean; no live-device confirmation yet — no
handler-lifecycle test harness exists in this codebase (only DTO/unit-level
tests), so this needs confirmation from alaub81/dk8pn on the community thread
after a test build.

**2026-07-15 update:** `alaub81`/`dk8pn` kept reproducing a *different* flip
after this fix shipped — not the original ~60s gap, but a transient
~2-3s wrong-value blip right after re-enable that self-corrects on the next
regular poll. Root-caused as two separate, more specific defects — see
BACK-061 (the race) and the `initProfile()` fix landed 2026-07-15 (the
`device#updateAvailable` flip). This item's original fix stands; it did not
fully close the disable/enable symptom family.

---

### BACK-056 · Shelly2RpcSocket BLU-routing null-guard + logging tweak · P3 · C1

`created: 2026-07-11`

**Context:** reviewer `lsiepel` asked to remove "excess changes that are not
directly related to the WS90 support" from PR #19893 (`shelly_bluweather`).
Two small unrelated hunks were bundled into that branch's `2f315f2075`
("Harden WS90/BLU changes") commit:

1. `Shelly2RpcSocket.java` (~line 363-398): simplifies a comment
   (`// known device — route to the BLU thing's own handler` → `// known
   device`), extracts `bluApi.getRpcHandler()` into a local `handler`
   variable before calling `onNotifyEvent()`, adds a null-guard
   `e.blu != null ? e.blu.addr : "unknown"` in a debug log call, and adds the
   exception object `e` to another debug log call's format args
   (`logger.debug("{}: Unable to process Rpc message ({}): {}", thingName,
   e.getMessage(), receivedMessage, e)`).
2. `ShellyApiConfigurationTest.java` (line 252): `RuntimeException` →
   `AssertionError` in a test helper's catch block (SAT-motivated). This one
   turned out to be moot — `main`'s own `274d43f0ff` (#20805) independently
   made the identical change, so after rebasing `shelly_bluweather` onto
   `main` the file already matches; nothing left to drop for this file.

**Fix:** dropped hunk 1 from `shelly_bluweather` during the 2026-07-11
rebase (`git checkout main -- Shelly2RpcSocket.java`). The null-guard and
exception-in-log-call are legitimate small hardening improvements on their
own merits — worth a tiny standalone PR (touches only
`Shelly2RpcSocket.java`, no functional/behavioral risk) rather than being
reintroduced silently into an unrelated branch.

---

### BACK-057 · Pro Dimmer channel goes NULL / stops updating on external control · P2 · C2

`created: 2026-07-11`

**Context:** found in issue #16409 comments (nommy68) while auditing PR #19226
(`shelly_plus_pro_dimmer`) linkage. Dimmer-group items go `NULL` and stop
tracking state when the device is switched via the physical wall switch or
the Shelly app instead of openHAB — suggests an event/notify path gap
specific to externally-sourced state changes on the Pro Dimmer, not covered
by the regular poll/RPC status flow.

**Fix:** not investigated yet — needs a DEBUG log capturing an external
toggle to see whether a `NotifyStatus`/`NotifyEvent` is received at all and
whether it's being parsed/routed to the dimmer channel.

---

### BACK-058 · Pro Dimmer 2PM flashes on/off + `/web/about` log flood + COMMUNICATION_ERROR on discovery · P3 · C2

`created: 2026-07-11`

**Context:** found in issue #16409 comments (fd0cwp) while auditing PR #19226
(`shelly_plus_pro_dimmer`) linkage. Two symptoms reported together: (1) lights sporadically flash on
for ~1s then off, (2) device log floods with `No handler for '/web/about'`
and discovery/pairing returns `COMMUNICATION_ERROR`. Possibly two separate
issues (a spurious status push causing the flash, and an unrelated probe
path hitting a non-existent endpoint on this firmware).

**Fix:** not investigated yet — needs firmware version + DEBUG log around a
flash event, and a check of what in the binding calls `/web/about`.

---

### BACK-059 · `device#alarm` trigger channel missing from Point-creation UI flow · P3 · C1

`created: 2026-07-11`

**Context:** found in issue #19984 comments (alaub81) while auditing PR
#20966 (`shelly_floodg4`, merged 2026-07-28) linkage. When using the "select all channels →
create items" / model Point-creation flow in the UI, the `device#alarm`
trigger channel doesn't get offered, even though it exists on the Thing.
Reporter notes this reproduces on other Shelly device types too, not just
Flood Gen4 — may be an openHAB core UI/model gap around trigger channels
generally, not a binding-specific bug. Needs confirming against core before
assuming this is fixable here.

---

### BACK-060 · Shelly EM Gen3 missing meter1/meter2 channels · P2 · C2

`created: 2026-07-11`

**Context:** found in issue #19984 comments (ajaysanan) while auditing PR
#20966 (merged 2026-07-28) linkage. Shelly EM Gen3 (`S3EM-002CXCEU`) only shows Relay and Device
Status channel groups; no `meter1`/`meter2` (`currentPower`, `voltage`,
etc.) appear even under Advanced. Likely a channel-creation gating gap for
this specific EM Gen3 model — same family of bug as BACK-017.

**Fix:** not investigated yet — needs a `GetDeviceInfo`/`GetStatus` dump from
an EM Gen3 device to check what `ShellyDeviceProfile`/`createMeterChannels()`
sees for this model.

---

### BACK-061 · Unsynchronized concurrent access to `profile.status`/`relayStatus` (Gen2 poll vs. WS notify) · P2 · C3

`created: 2026-07-15`

**Context:** requested "intense review" of `Shelly2ApiClient`/`Shelly2ApiRpc`
caching, triggered by continued community reports (PR #21140,
`alaub81`/`dk8pn`, device `shellyplugsg3-54320465f2e4`, build
`5.3.0.202607110712`) of a relay/output channel briefly flipping to the wrong
value ~2-3s after Thing disable→enable, then self-correcting ~60s later on
the next regular poll — a *different, more specific* symptom than the one
BACK-055 originally fixed.

**Findings, two distinct defects:**

1. **Fixed 2026-07-15** — `Shelly2ApiClient.initProfile()` unconditionally
   reset `status.hasUpdate`/`status.update.hasUpdate` to `false` on *every*
   profile refresh, not just first init, wiping the correct value `getStatus()`
   had just computed moments earlier in the same `refreshStatus()` cycle.
   Exactly reproduced dk8pn's `device#updateAvailable` ON→OFF flip. Fix: only
   default the flag when it's still unset (`null`), never blindly overwrite
   an already-known value.

2. **Open — root cause of the relay/output ON→OFF flip.** `onNotifyStatus()`
   and `onNotifyEvent()` run on the WebSocket message thread and mutate
   `profile.status` (including `status.relays`, via
   `fillDeviceStatus(..., channelUpdate=true)`, which pushes channels
   directly). This races, completely unsynchronized, against the scheduler
   thread's `refreshStatus()` → `api.getStatus()` /
   `getDeviceProfile()` → `initProfile()` path, which mutates — and on a
   relay-count change, rebuilds — the same `ArrayList`s
   (`profile.status.relays`, `relayStatus.relays`). No `synchronized`/lock
   anywhere in `ShellyBaseHandler`, `Shelly2ApiClient`, or `Shelly2ApiRpc`
   protects this shared mutable state across the two threads. This is a
   genuine data race (not just a logic/ordering bug): whichever thread's
   write lands last wins, so a stale or partially-applied value can
   transiently reach the channel. Matches the user's original hypothesis
   ("cached structures... uninitialized") — the mechanism is concurrent
   unlocked access rather than a lost `Shelly.GetStatus` call specifically.

**Proposed fix (not yet implemented):** add synchronization around the
read-modify-write sections of `profile.status`/`relayStatus` shared between
`refreshStatus()`/`initProfile()` (poller thread) and
`onNotifyStatus()`/`onNotifyEvent()` (WebSocket thread) — e.g. a single lock
object guarding those critical sections. Deliberately deferred: this is a
bigger, more invasive change than the two bugs above and touches core
threading behavior on a PR already mid-review; needs its own scoped pass.

**Also hardened while investigating (2026-07-15, low-risk, no behavior
change):** `Shelly2ApiClient.initProfile()`'s relay-list preserve/rebuild
guard now also checks `relayStatus.relays` size, not just
`profile.status.relays`, closing a latent (currently unreachable, but
reviewer-flagged) NPE risk if the two lists were ever assigned independently
in a future change.

---

### BACK-062 · `GEN2_VERSION_PATTERN` regex silently drops `-g<hash>` firmware suffix · P2 · C1

`created: 2026-07-16`

**Context:** [Issue #20948](https://github.com/openhab/openhab-addons/issues/20948) —
firmware version displayed as `1.7.5-` (trailing dash, hash missing) instead
of `1.7.5-g9979d16`.

**Root cause — confirmed by direct regex trace.**
`ShellyDeviceProfile.java:58`:
```java
private static final Pattern GEN2_VERSION_PATTERN = Pattern.compile("\\d+\\.\\d+\\.\\d+(-[a-fh-z0-9]*)?");
```
The suffix character class is `[a-fh-z0-9]` — **`g` is missing** (`a-f`,
then `h-z`, skipping `g`). Shelly firmware suffixes are `git describe`
short-hashes, virtually always prefixed with `g` (`g9979d16`, `g99f7e0b`,
`gfd4cc10`, `g623b41ec0` — all appear elsewhere in this same file's own
comments as examples). Tracing the regex against `1.7.5-g9979d16`: `-`
matches literally, then `[a-fh-z0-9]*` fails on the very first character
(`g`) and matches zero-width, so the whole optional group collapses to just
`-`. Result: `1.7.5-`, exactly reproducing the report.

`extractFwVersion()` (same file, line 443) is the single choke point used
for both Gen1 (`GEN1_VERSION_PATTERN`, which correctly uses `[a-z0-9]` — no
bug there) and Gen2 version strings, and also for `available_updates`
stable/beta version extraction (`Shelly2ApiRpc.java:671,676`) and the
ShellyManager overview page. A truncated suffix breaks any comparison that
relies on the suffix (e.g. beta/RC detection in
`ShellyVersionDTO.checkBeta()`), which may also explain the second symptom
in the same issue report (firmware-update switch staying ON after updating
to the latest stable).

**Fix:** change `[a-fh-z0-9]` → `[a-z0-9]` in `GEN2_VERSION_PATTERN`. One
character-class edit; add a unit test asserting
`extractFwVersion("1.7.5-g9979d16")` returns the full string, not `"1.7.5-"`.

---

### BACK-063 · Addon reed-contact channel never created when `relay_num == -1` · DONE, merged · C2

`created: 2026-07-16`

**Status update (2026-09-16): merged** via PR [#21612](https://github.com/openhab/openhab-addons/pull/21612) "Create Sensor Addon input channel for standalone reed contact" — fixes issue #18913 as described below, plus a second related bug (channel-lookup collision between `input1`→`input` normalization and indexed status/relay input channels).

**Context:** [Issue #18913](https://github.com/openhab/openhab-addons/issues/18913)
(follow-up to #11970) — the ext-switch/reed-contact status channel for a
temperature-addon used as a standalone reed contact on a Shelly 1 never
appears in the Thing.

**Root cause — confirmed, reporter pre-diagnosed and it checks out.**
`ShellyChannelDefinitions.addAddonChannels()` (line ~453):
```java
boolean addon = profile.settings.extSwitch != null && profile.settings.extSwitch.input0 != null
        && idx == getInteger(profile.settings.extSwitch.input0.relayNum);
```
When the addon's reed contact is *not* tied to any relay (device reports
`"ext_switch":{"0":{"relay_num":-1}}`, per the reporter's own device dump),
`relayNum` is `-1`. `addAddonChannels()` is called with `idx = 0` (single
relay device, or the fixed slot for `createSensorChannels`/addon path at
line 564: `addAddonChannels(thing, profile, 0, add)`). `0 == -1` is always
false, so `addon` is always false and the channel is never created — matches
the report exactly.

**Fix (not yet scoped in detail):** treat `relayNum == -1` as "not
relay-bound, addon is standalone" and create the channel whenever
`extSwitch.input0 != null`, regardless of `idx`/`relayNum` match — OR keep
the match but special-case `-1` to mean "matches any idx on a single-relay
device" (`profile.numRelays == 1`). Needs a quick check of whether
multi-relay Shelly 1-family devices exist at all (if not, the match logic
can be simplified rather than special-cased) before picking the fix shape.

---

### BACK-065 · `ShellyUtils.getTimestamp(zone, timestamp)` may double-apply timezone offset · P3 · C2 · needs device data

`created: 2026-07-16`

**Context:** [Issue #20351](https://github.com/openhab/openhab-addons/issues/20351)
— raised during #20347 (SAT/DST cleanup) as a design question, not a
reproduced bug report; flagging here so it isn't lost, not because it's
confirmed broken.

**The method (`ShellyUtils.java:309`):**
```java
public static DateTimeType getTimestamp(String zone, long timestamp) {
    try {
        ZoneId zoneId = zone.isEmpty() ? ZoneId.systemDefault() : ZoneId.of(zone);
        Instant instant = Instant.ofEpochSecond(timestamp);
        int delta = zoneId.getRules().getOffset(instant).getTotalSeconds();
        return new DateTimeType(Instant.ofEpochSecond(timestamp - delta));
    } catch (DateTimeException e) {
        return getTimestamp(); // falls back to *now*, not UNDEF
    }
}
```
Callers (all three in `ShellyComponents.java:260,446,704`) pass
`profile.settings.timezone` and a Gen1 `meter.timestamp`/similar field. If
that device field is already a normal UTC Unix epoch (the standard
assumption, and what `Instant.ofEpochSecond(timestamp)` treats it as), then
subtracting `delta` a second time shifts the result by a full timezone
offset — wrong by up to ±14h depending on zone. The method only makes sense
if Shelly Gen1 devices report meter timestamps as a "local epoch" (seconds
since 1970 *as if* in local civil time) — plausible given Gen1's
long-documented quirky time handling, but **not confirmed from a real device
payload** in this pass. Two more design smells noted by the original
reporter: (1) invalid zone silently falls back to `now()` instead of
`UNDEF`/`null`, which could mask a bad `timezone` setting as a plausible
timestamp; (2) truncation to whole seconds is inherent to
`Instant.ofEpochSecond` and not actually a bug.

**Before touching this:** capture a real Gen1 device's `/status` meter
`timestamp` field alongside its wall-clock time and `settings.timezone`, to
confirm whether the value is UTC epoch or local-epoch. Fixing blindly risks
trading one timestamp bug for another (this already happened once per
#20347's DST fix).

---

### BACK-066 · BLU H&T Display ZB never gets a numeric illuminance channel · P2 · C2 · work in progress

`created: 2026-07-16` · `updated: 2026-07-16`

**Context:** [Issue #21015](https://github.com/openhab/openhab-addons/issues/21015)
(related: #20317) — only `sensors#illuminance` (string category) shows up
for the H&T Display ZB; no `sensors#lux` (numeric) channel.

`ShellyBluApi.java:251-258`:
```java
if (e.blu.illuminance != null) {
    sensorData.lux.isValid = true;
    sensorData.lux.value = (double) e.blu.illuminance;   // → numeric sensors#lux channel
}
if (e.blu.lightLevel != null) {
    sensorData.lux.isValid = true;
    sensorData.lux.illumination = ... "dark"/"twilight"/"bright"/"unknown";  // → string sensors#illuminance channel
}
```
Both channels are wired and gated independently on `sdata.lux.isValid`
(`ShellyComponents.java:595-599`) — the numeric-channel code path itself
works for other BLU devices.

**2026-07-16 correction — my first pass was too quick to blame the device.**
BLU/BTHome advertisements are payload-size-constrained: a single event does
**not** necessarily carry every field the device supports, and Shelly BLU
devices are known to rotate which optional fields are included across
successive advertisements/events rather than sending a full snapshot every
time. So "field absent in the event(s) captured so far" does **not**
distinguish "device doesn't have this sensor" from "device has it but this
batch of events didn't happen to include it." Channel creation
(`ShellyChannelDefinitions`, gated by the same `channelsCreated` mechanism
as BACK-017) only runs off whatever fields happen to be present in the
event(s) seen up to that point — if `illuminance` simply never coincided
with a channel-creation pass, the channel is permanently missing even
though the hardware may genuinely support it. This is the same family of
bug as BACK-017, but specific to BLU's fundamentally event-partial (not
full-poll) update model.

**Two fix directions to weigh once data comes back (not yet decided):**
1. **Static/capability-based:** create the numeric lux channel whenever
   `isBLU && isSensor` (or a per-model capability flag, if H&T Display ZB
   is the only BLU sensor type with a light sensor) regardless of whether
   any event has shown `illuminance` yet — channel exists from discovery,
   simply stays `UNDEF` until the first real reading arrives. Simple, but
   risks a per-model capability list if not all BLU sensors have a light
   sensor.
2. **Sticky/latching flag (preferred direction, pending confirmation):**
   track "have we ever seen `illuminance` from this device" as a
   persistent flag (like `channelsCreated` itself, or similar to the addon
   hot-plug case in BACK-017's "Enhancement" note) and create the channel
   the first time it's seen, on any event — not just the specific event
   that happens to run channel creation. Self-adapts to whatever the
   device actually sends, no per-model table needed, but needs a home for
   the sticky state (per-Thing, survives across polls/events).

**Data needed before implementing either:** multiple TRACE-level captures
of `NotifyEvent`/`e.blu.*` payloads over time (not just one) from a real
H&T Display ZB, to see whether `illuminance` ever appears across a longer
window, and confirm the rotating-field hypothesis generally. Requested from
the reporter on the issue.

---

### BACK-068 · `oh-blu-scanner.js` silently drops a truncated known-type BTHome buffer with no log/alarm · P3 · C2

`created: 2026-07-21`

**Context:** found during the same BLU DTO/NPE hardening pass, reading
`BTHome_Decode()`'s object-parsing loop (`oh-blu-scanner.js:198-255`) while
cross-checking event-handling null-safety in `ShellyBluApi.java`.

**Root cause — confirmed by direct code read.** The loop has two distinct
early-exit paths for a malformed payload, and they behave inconsistently:
```js
let _bth = BTH[bthIdx];
if (typeof _bth === "undefined") {
  console.log("BTH: unknown type", bthIdx);
  result["alarmCode"] = "BTH_UNKNOWN_TYPE";
  break;
}

let valueSize = getByteSize(_bth.t);
let rawBuffer = buffer.slice(0, valueSize);
let _value = this.getBufValue(_bth.t, rawBuffer);

if (_value === null) {
  break;
}
```
- **Unknown object ID** (`BTH[bthIdx]` undefined): logs via `console.log`,
  sets `result["alarmCode"] = "BTH_UNKNOWN_TYPE"` (surfaced to the binding
  as `oh-blu.alarm`, handled by `ShellyBluApi`'s `SHELLY2_EVENT_BLUALARM`
  case), then `break`.
- **Known object ID but truncated buffer** (`getBufValue()` returns `null`
  because `buffer.length < getByteSize(type)`, i.e. the payload was cut
  short mid-value): silently `break` — no `console.log`, no `alarmCode`,
  no signal to the binding at all. The event is simply emitted with
  whatever fields were decoded before the truncation, indistinguishable
  from a legitimately short/partial BTHome packet.

This makes a real decode failure (corrupt/truncated advertisement) silently
indistinguishable from BTHome's intentionally-partial multi-packet model
(the same partial-payload behavior BACK-066 investigates) — anyone
debugging a "field X never shows up" report has no log line to rule out
truncation as the cause.

**Fix (not yet scoped):** mirror the unknown-type branch — add a
`console.log("BTH: truncated buffer for type", bthIdx, "need", valueSize,
"got", buffer.length)` (or similar) before the `break`. Whether it also
deserves its own `alarmCode` (e.g. `BTH_TRUNCATED`) vs. staying log-only is
an open question — the unknown-type case reaching the binding as a visible
`oh-blu.alarm` event says something meaningfully different than a merely
truncated read.

---

### BACK-069 · README: `firmware` channel row missing from BLU H&T/Distance/Remote tables · P3 · C1

`created: 2026-07-21`

**Context:** found while hardening PR #19893 (`shelly_bluweather`, WS90
support). WS90's `device` group table in the README lists a `firmware`
row; the sibling BLU device tables directly above it (H&T, Distance,
Remote) don't — H&T is missing its entire `device` group, including
`gatewayDevice`. The creation condition in
`ShellyChannelDefinitions.createDeviceChannels()`
(`!profile.fwVersion.isEmpty() || profile.isBlu`, and the identical
gate on `gatewayDevice`) applies to **every** BLU device class equally,
not just WS90, so this is a genuine README gap, not WS90-specific
documentation. Predates `shelly_bluweather` — the gating code was
introduced in `91c2251df6`/`3034465f6c`, both on `main` already.

A fix was drafted and briefly committed on `shelly_bluweather`
(commit `730a286322`) but dropped per explicit scope-discipline
feedback: this branch's PR should only touch what it itself introduces
or changes, and fixing pre-existing sibling-table gaps — even a
same-file README edit — is out of scope for a WS90-focused PR. Belongs
in its own small doc-only PR instead.

**Fix:** add a `firmware` row (and, for H&T, a full `device` group with
`gatewayDevice` + `firmware`) to the H&T, Distance, and Remote channel
tables in `README.md`, matching WS90's existing row wording
("Firmware version (may be empty — not all firmware versions
report it)"). Pure doc change, no code change needed — verify table
column alignment (one sentence per line, aligned columns) and run
`markdownlint-cli2` with `.github/markdownlint.yaml` before commit.

---

### BACK-070 · BLU watchdog fallback is a single wrong hardcoded value for every device type · P3 · C2

`created: 2026-09-08` · `researched: 2026-09-08`

**Context:** found while extending `shelly_fix_sleepreinit` (Gen1/Gen2+
sleep-device watchdog timeout fix, issue #21289) to ask whether BLU
devices have the same "watchdog never matches the real report interval"
problem. They do, but the fix is not a drop-in of the Gen2+ approach —
BLU devices have no queryable settings/status at all (no HTTP/RPC config
endpoint reaches the device itself), so any interval has to come from
the official spec, not from the device.

`ShellyBluApi.getDeviceProfile()` (`ShellyBluApi.java:167`) sets the
same fallback for **every** BLU device type with `hasBattery`:

```java
profile.settings.sleepMode.period = 720 + 10; // device should report fw + battery every 3h
```

The comment itself is wrong on its face — `720 + 10` minutes is 12h10m,
not 3h — but the real problem is deeper. Checked
`shelly-api-docs.shelly.cloud/docs-ble/Devices/BLU/*` per currently
supported type:

| Type | Unconditional periodic report | Interval | Configurable? |
|---|---|---|---|
| BLU H&T | yes, always on, doc says "there are no device specific settings" | fixed 1 minute | no |
| BLU TRV | yes, always on | fixed 8s | no — but the binding doesn't create Things for BLU TRV yet (`ShellyBluApi.java:309`, "we don't support BLU TRV yet"), so not actionable today |
| BLU Motion / DW / Button / WallSwitch4 / RCButton4 / Distance / Remote | only if the optional **Beacon mode** is turned on via the Shelly app (BLE GATT characteristic) | **undocumented** — not stated anywhere, default on/off state also undocumented | yes, opaquely — set only from the phone app, invisible to the gateway/binding |

So only H&T (and TRV, moot for now) have a real fixed number to use. For
every other type, "no report for N hours" is not evidence of a dead
device — it may just mean nothing happened (a Door/Window sensor that
hasn't opened in days is normal, not offline) — a period-based watchdog
is the wrong model for these unless/until beacon-mode state and its
interval become queryable.

Also confirmed while researching: `oh-blu-scanner.js`'s only dedup is by
BTHome `pid` (drops a literal retransmission of the same packet); it
does not suppress genuine unchanged-value periodic reports, so any
beacon that reaches a hub — event-triggered or periodic — does reach
`ShellyBluApi.onNotifyEvent()` → `restartWatchdog()` correctly. The gap
is purely in what fallback period `getDeviceProfile()` seeds before any
report has arrived, not in event delivery.

**Decision (2026-09-08):** explicitly deferred, not fixed. Presented as
a per-type split (real value for H&T, corrected/labeled conservative
fallback for the rest) — user declined: "skip, information is too
sloppy, could break the whole BLU support." Leave the existing
(stale-commented) fallback as-is; do not touch `ShellyBluApi.java:167`
without new information.

**If revisited:** the H&T-only case is the safe subset (single
documented, non-configurable, always-on interval) — start there rather
than attempting all BLU types at once. Confirm the 1-minute claim
against a second source (real device capture) before changing behavior,
since this session's evidence is docs-only (a `WebFetch`-summarized
page, not a primary-source quote).

---


### BACK-071 · Virtual Number: map `meta.ui.unit` to UoM item types · P3 · C2

`created: 2026-10-03` · `researched: 2026-10-03` (feasibility check only, nothing implemented) · issue #21851

**Scope extended (issue):** also map the display type (`meta.ui.view`: Field/Slider/Progress bar/Label/Hidden per device UI) — Label/Progress bar → read-only, Slider → min/max/step (Dimmer for % 0..100), Hidden → still create the channel as advanced. JSON values beyond `field` unconfirmed, capture from a device first.

**Idea:** a Virtual Number component with a unit (e.g. °C) should become a `Number:Temperature` channel, `%` a Dimmer, and other simple units their matching dimension, instead of the plain `Number` (`vcompNumber`) created today on branch `shelly_vcomponents`.

**Findings:**
- No new XML channel types are needed: openHAB core 5.2.1 `ChannelBuilder.withAcceptedItemType(String)` sets the item type per channel. Keep `vcompNumber` and set e.g. `Number:Temperature` in `createVirtualComponentChannels`. Main UI linking uses the channel's item type. Not yet verified on a running instance.
- The API docs (`/gen2/DynamicComponents/Virtual/Number`) list `meta.ui.unit` as a plain string (example `"$"`). They don't say whether it is free text and don't list the `view` values (only `field` documented; captures show `button`, `dropdown`). No real device sample with a unit exists. Treat the unit as user text and map through an explicit whitelist (trim, ignore case), never by trusting the openHAB unit parser.
- Trap: openHAB parses bare `C` as coulomb and `F` as farad. Special-case them to °C/°F. `°C`, `°F`, `%`, `W`, `kW`, `Wh`, `kWh`, `V`, `A`, `lx`, `s`, `min`, `h` parse correctly. Currency (`$`, `€`) stays plain `Number`.
- `%` → Dimmer only when min/max fit 0..100 (1:1), otherwise `Number:Dimensionless`. Don't scale an arbitrary min/max range onto Dimmer: the existing state description (min/max/step) already gives a slider in Main UI, and scaling hides the real value (a 15..30 set point of 22 would show as 47 %) and can drift on round-trip.

| Device unit   | Item type                                  |
| ------------- | ------------------------------------------ |
| °C, C         | Number:Temperature                         |
| °F, F         | Number:Temperature                         |
| % (0..100)    | Dimmer                                     |
| % (other)     | Number:Dimensionless                       |
| W / kW        | Number:Power                               |
| Wh / kWh      | Number:Energy                              |
| V / A         | Number:ElectricPotential / ElectricCurrent |
| lx            | Number:Illuminance                         |
| s / min / h   | Number:Time                                |
| anything else | Number (as today)                          |

**Touch points:**
- `ShellyChannelDefinitions.createVirtualComponentChannels`: set the item type from the unit.
- `ShellyVirtualComponents.updateVirtualComponents`: today replaces a channel only on a label change. Also replace it when the item type changes (unit edited on the device). Linked items must then be relinked; no migration, since Things are re-created.
- `updateVirtualComponentChannel`: publish `QuantityType`/`PercentType` instead of `DecimalType`.
- `handleVirtualComponentCommand`: convert the command to the device unit (`toUnit`) before the min/max check and `Number.Set`.
- `getStateDescription`: pattern `%.2f %unit%` for mapped types, literal unit for plain Number.
- README table plus parameterized tests for mapping, state publishing and command conversion.

**Placement:** fold into C3 ("Provide Enum options and Number range of Virtual Components") or add a separate C6.

### BACK-073 · Gen1 basic-auth auto-activation fails the request that succeeded · P2 · C1

`created: 2026-10-09` · `researched: 2026-10-09`

**Context:** found while reviewing `ShellyHttpClient` for PR #20386 (`shelly_refapi2rc`); out of that PR's thread-safety scope.

`ShellyHttpClient.httpRequest()` catches a 401 from a Gen1 device, sets `basicAuth = true` and retries with `innerRequest()`.
When the retry succeeds, the following rethrow condition still holds (`!e.isTimeout() && !apiResult.isHttpServerError() && !apiResult.isNotFound()`), so the original 401 exception is thrown.
The first request after auto-activation (after restart or password change) therefore fails; the next poll works because `basicAuth` stays set.

**Fix:** return `apiResult.response` directly after the successful basic-auth retry.

### BACK-074 · `ShellyHttpClient.innerRequest()` swallows the thread interrupt · P3 · C1

`created: 2026-10-09` · `researched: 2026-10-09`

**Context:** found in the same `ShellyHttpClient` review (PR #20386), not a thread-safety issue.

`innerRequest()` catches `InterruptedException` together with `ExecutionException | TimeoutException | IllegalArgumentException` and wraps it in `ShellyApiException` without `Thread.currentThread().interrupt()`.
`ShellyBaseHandler` cancels the poll job with `cancel(true)` on dispose; the interrupt is lost, so a running cycle keeps issuing HTTP calls until it ends by itself.

**Fix:** restore the interrupt flag in that catch block (separate `catch (InterruptedException e)` or `if (e instanceof InterruptedException)`).

### BACK-075 · Malformed Gen2 error body escapes as unchecked `JsonSyntaxException` · P3 · C1

`created: 2026-10-09` · `researched: 2026-10-09`

**Context:** found in the same `ShellyHttpClient` review (PR #20386).

`innerRequest()` parses any response containing `"error":{` with `gson.fromJson(response, Shelly2RpcBaseMessage.class)` without a guard.
Invalid JSON throws `JsonSyntaxException`, which is not a `ShellyApiException` and bypasses the callers' error handling.

**Fix:** catch `JsonSyntaxException` there and continue with the HTTP status as the result (or throw `ShellyApiException` with the response).

### BACK-076 · BLU button index not bounds-checked · P3 · C1

`created: 2026-10-09` · `researched: 2026-10-09`

**Context:** found in the `ShellyBluApi` robustness review (PR #20386).

`onNotifyEvent()` reads `deviceStatus.inputs.get(bttnIdx)` without checking the index against the list size or the element for null.
A multi-button packet with more buttons than the profile created inputs for throws `IndexOutOfBoundsException` and drops the whole event.

**Fix:** skip (and log at debug) indexes outside `deviceStatus.inputs`, and null elements.

### BACK-077 · RuntimeException in the status poll cancels polling for good · P2 · C2

`created: 2026-10-09` · `researched: 2026-10-09`

**Context:** found in the `Shelly1HttpApi` robustness review (PR #20386).

`Shelly1HttpApi.getSensorStatus()` uses `status.tmp.units.equals(...)` for Sense devices without a null guard, so a missing `tmp`/`units` throws an NPE.
`ShellyBaseHandler.refreshStatus()` catches only `ShellyApiException`, and the status job is a plain `scheduleWithFixedDelay(this::refreshStatus, ...)`.
Any `RuntimeException` therefore suppresses all further runs silently; the Thing stays ONLINE with frozen values.

**Fix:** null-guard `tmp`/`units` in `getSensorStatus()`; catch `RuntimeException` in `refreshStatus()` (log + mark Thing offline/retry) so the scheduled job survives.

### BACK-078 · Plus Smoke never connects its outbound WebSocket · P2 · C2

`created: 2026-11-05` · `researched: —`

**Context:** reported by ErikDB87 in PR #21960 (comment 6642673055) for two Plus Smoke detectors, fw 2.0.3.

`Ws.GetStatus` shows `connected:false`; a tcpdump on :8080 stays empty on button and natural wake-up, and no NotifyStatus arrives. An initialized ONLINE Thing is not polled while asleep, so its data never refreshes and the watchdog takes it OFFLINE after about 27 h. The Gen1 Flood does push (CoIoT ~0.2 s before the announcement).

**Next:** get `Ws.GetConfig` (enable, server URL/port, ssl_ca) from the device and compare with what the binding installs during init. Fix the root cause first; "poll an ONLINE battery Thing on wake-up if no push arrived" is only a workaround.

### BACK-079 · Gen2 mDNS announcements are handled twice · P3 · C1

`created: 2026-11-05`

**Context:** PR #21960. Gen2 devices announce under `_http._tcp` and `_shelly._tcp`, each with its own participant, so `createResult` runs twice per announcement: two discovery HTTP calls and two `onDeviceWakeup()` calls (the second refresh is dropped by `statusRefreshRunning`).

**Fix:** handle the announcement in one participant only, or dedupe per service name within a short window.

### BACK-080 · mDNS discovery probes already-added Things on every announcement · P3 · C2

`created: 2026-12-12`

**Context:** PR #22788 field test (scheuerer, Shelly Camera fw 2.3.99-cam14): repeated `EOFException` on `GET /shelly` / `POST /rpc` and `Connection reset by peer` during discovery, camera Thing stays online. `ShellyMDNSDiscoveryParticipant.createResult` → `ShellyBasicDiscoveryService.createResult` runs `getDeviceInfo()` + `getDeviceProfile()` for each announcement, also when a Thing for the service name already exists; the inbox ignores that result anyway. Busy devices with little RAM (camera with RTSP + WebSocket) close the extra connection. EOF is classified by `isConnectionError()` and never retried. Analysis from code; tester's TRACE log pending.

**Fix idea:** when `thingTable` already has a Thing for the service name, skip the HTTP probe and only call `handleAnnouncement()`/`onDeviceWakeup()` (today it runs only when a result was built). Check that core doesn't need the result for known Things. Handle together with BACK-079 (double announcement). Separate PR, not camera scope; wait for user go.

