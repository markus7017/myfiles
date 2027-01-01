# Shelly Binding — Feature / Bug Backlog

<!-- KEYWORDS: backlog, feature backlog, research notes, implementation notes, BACK items, out of scope -->

Items researched or discussed but **out of scope** for the current PR.
Each entry preserves research findings, source URLs, and implementation notes.

**Priority scale:** P1 = critical (breakage) · P2 = important · P3 = nice-to-have · P4 = cosmetic/docs  
**Complexity:** C1 = add mapping to existing thing type only · C2 = new thing type + fewer than 3 new channels · C3 = more than 3 channels or new handler logic required  
**Timestamps:** `created` = date entry was added · `researched` = date research was last updated (may differ)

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

## Planned Features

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

### BACK-041 · Pro RGBWW PM `hf_mode` — standalone follow-up (PR #19227 merged without it) · P3 · C2

**Correction (2026-09-13):** PR #19227 (`shelly_rgbw`) has been merged for some time and did **not**
include this — verified `enableHfMode`/`hfMode` absent from `ShellyThingConfiguration` in `origin/main`.
No longer a "candidate to fold into" an open PR; this is now its own standalone task. fw 2.0 feature:
`RGBWW.SetConfig` `hf_mode` boolean (high-freq PWM). Needs `enableHfMode` in `ShellyThingConfiguration`,
gated on `THING_TYPE_SHELLYPRORGBWWPM`. See `knowledge-fw2.md`.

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

The result (model IDs, derived mDNS names, Thing type candidates, open decisions) lives in #23162; this file keeps only the method.
Sources: all KB Gen2+ Wi-Fi device pages (`https://kb.shelly.cloud/knowledge-base/devices`, ~100 pages), MCP `shelly-api-docs`, `home-assistant-libs/aioshelly` `const.py`.
mDNS names are derived from the SSID and unconfirmed until a `Shelly.GetDeviceInfo` capture exists (registry change gate: ask before adding).
KB slug quirks: model IDs of Pro 1/1PM/2/2PM/Plug S sit on the `-v1`/`-v2` sub-pages; Gen4 KB slugs end in `-gen4`; Nolu pages need `-gen4`.
