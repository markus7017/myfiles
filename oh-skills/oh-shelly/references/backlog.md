# Shelly Binding — Feature / Bug Backlog

<!-- KEYWORDS: backlog, feature backlog, research notes, implementation notes, BACK items, out of scope -->

Items researched or discussed but **out of scope** for the current PR.
Each entry preserves research findings, source URLs, and implementation notes.

**Priority scale:** P1 = critical (breakage) · P2 = important · P3 = nice-to-have · P4 = cosmetic/docs  
**Complexity:** C1 = add mapping to existing thing type only · C2 = new thing type + fewer than 3 new channels · C3 = more than 3 channels or new handler logic required  
**Timestamps:** `created` = date entry was added · `researched` = date research was last updated (may differ)

---

## Device Registrations — Missing Model IDs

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

### BACK-083 · Command restore: stale value can overwrite a newer state after a timeout · P3 · C2

`created: 2027-01-01`

`handleCommand()` captures the channel value before the command and republishes it (forced) when the API call fails.
If the call times out but the device executed it, or a status update arrives meanwhile, the restored old value overwrites the newer state until the next poll.
Existed before the restore fix (`shelly_fix_cmdrestore`); found in the camera pr3 review.
**Idea:** skip the restore when the cache changed since the capture (compare against the captured value), or request a status refresh instead of restoring on a timeout.

---

### BACK-084 · Command restore: IllegalArgumentException leaves the Item on the command · P3 · C1

`created: 2027-01-01`

The `IllegalArgumentException` branch of `ShellyBaseHandler.handleCommand()` only logs at debug level, so an invalid command (e.g. unparsable value) keeps the Item on the commanded value.
**Fix:** restore the captured value there as in the `ShellyApiException` branch.

---

### BACK-085 · REFRESH returns nothing for the dimmer brightness · P3 · C1

`created: 2027-01-01`

`RefreshType` reads `cache.getValue(channelId)`, but the dimmer brightness is cached as the split channels `brightness$Value`/`brightness$Switch`, so a REFRESH on `brightness` publishes nothing.
**Fix:** fall back to `brightness$Value` as the command restore does since `shelly_fix_cmdrestore`.

---

### BACK-086 · A command rejected by the device takes the whole Thing offline · P2 · C2

`created: 2027-01-01`

`handleApiException()` treats HTTP 4xx/5xx, 401 and invalid JSON from a command like a failed status poll and calls `setThingOfflineAndDisconnect()`, so one rejected command (e.g. an unsupported parameter) sets the Thing OFFLINE.
**Idea:** for command errors, keep the Thing online for 4xx/5xx responses to a single command, log a warning and restore the Item; go offline only for 401 or connection errors.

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
Button channels, commands, README, tests; pushed, no PR yet) —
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

### BACK-023 · Shelly AZ H&T (Gen3) — add to existing H&T thing type · P3 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyAZHT` (Gen3) · components: Temperature, Humidity, DevicePower  
**Thing type candidate:** `THING_TYPE_SHELLYPLUSHT` (identical component set to H&T Gen3)  
**mDNS service name:** ⚠️ unconfirmed — likely `shellyazht`; "AZ" = Amazon variant  
**Model ID:** ⚠️ unknown — not in aioshelly as of 2026-06-20; Amazon-market device  
**API doc:** `docs/Devices/Gen3/ShellyAZHT.md`

---

### BACK-025 · The Pill by Shelly (Gen3) — new thing type · P3 · C3

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ThePill` (Gen3) · components: System, WiFi, Cloud, Modbus, Pill, Input, Voltmeter, Switch, Temperature, Humidity, Serial, MbRtuClient, Script  
**Status (2026-12-30):** implemented on branch `shelly_pill` (#21874), no PR yet; the notes below are the original research.  
**Device:** Modbus RTU gateway with integrated sensors. Has a proprietary `Pill` component type and `MbRtuClient` (Modbus RTU master). No existing thing type can cover this.  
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

### BACK-030 · Shelly I4 Gen4 — registration in existing I4 thing type · P2 · C1

`created: 2026-06-20` · `researched: 2026-06-20`

**API model:** `ShellyI4G4` (Gen4) · components: Input, Script, Modbus, Zigbee  
**Thing type candidate:** `THING_TYPE_SHELLYPLUSI4` or `THING_TYPE_SHELLYPLUSI4DC` — identical component set to I4 Gen3  
**Status:** Model ID and mDNS service name unknown. Likely a pure registration addition.  
**mDNS service name:** ⚠️ unconfirmed — likely `shellyi4g4`  
**Model ID:** ⚠️ unknown  
**API doc:** `docs/Devices/Gen4/ShellyI4G4.md`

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

Moved to `backlog-channel-audit.md`.

---

## Model ID gap check (2026-12-31)

Sources: all KB Gen2+ Wi-Fi device pages (`https://kb.shelly.cloud/knowledge-base/devices`, ~100 pages read), MCP `shelly-api-docs`, `home-assistant-libs/aioshelly` `const.py` (HEAD 2026-12-28) against `ShellyDevices.java` (166 IDs). Tracked in issue #23162.
mDNS names are derived from the SSID and **unconfirmed** until a `Shelly.GetDeviceInfo` capture exists (registry change gate: ask before adding).

| Model ID | Device | mDNS (derived) | Action | Source |
|---|---|---|---|---|
| `S3PL-00110CN` | Plug CN Gen3 | `shellyplugcng3` | add → `shellyplusplugs`; BLE `0x1867`; page exists, only reachable by slug (BACK-002) | KB, API docs |
| `S4PL-00415US` | Power Strip 4 US Gen4 | `shellypstripg4` | add → `shellyplusstrip`; BLE `0x1862`; not in KB | aioshelly |
| `SPSW-202XE12UL` | Pro 2 UL | `shellypro2` | add → `shellypro2`; not in KB | aioshelly |
| `S4SW-002X16EU` | Shelly 2 Gen4 (no PM) | `shelly2g4` | decision: no Thing type without PM; not in KB (2PM page prints `S4SW-002P16EU`) | aioshelly |
| `SPSH-002PE16EU` | Pro Dual Cover PM | `shellypro2cover` | needs `cover:1` support (only `cover:0` is read) | KB, aioshelly |
| `SAWD1` | Wall Display (original 4") | not on page | KB prints `SAWD1`, binding has `SAWD-0A1XX10EU1`: verify on a device | KB |
| `S4CC-0A1XX16EU0` | Fil Pilote Gen4 | `shellyfpg4` | new function, BLE `0x6003` | KB |
| `S4CC-0D1XX1WW1` | IR Controller Gen4 | `shellyirctrlg4` | new function, BLE `0x6002` | KB, aioshelly |
| `S4PB-00CU000002` | Cury | unknown | new function | aioshelly |
| `S4NL-*`, `S4IC-*` | Nolu (7 models) | see `devices/nolu.md` | new LedStrip component | KB, aioshelly |
| `S3MX-0A`, `S3XT-0S` | X MOD1, X-C | n/a | third-party, not planned | aioshelly |

Verified equal to the binding: all other model IDs printed on the KB pages (Plus, Pro, Gen3, Gen4 incl. UL/ANZ pages).
No model ID in KB or aioshelly (wait for a capture): Plug M US, Plug C Gen4, Plug S/UK/Outdoor Plug Gen4, 3EM Gen4, EM-63 Gen4, Shutter Gen4, i4DC Gen3, H&T Gen4, Pro 1PM 40A.
KB slug quirks: model IDs of Pro 1/1PM/2/2PM/Plug S sit on the `-v1`/`-v2` sub-pages; Gen4 KB slugs end in `-gen4`; Nolu pages need `-gen4`.
