# Shelly Binding — Feature / Bug Backlog

<!-- KEYWORDS: backlog, feature backlog, research notes, implementation notes, BACK items, out of scope -->

Items researched or discussed but **out of scope** for the current PR.
Each entry preserves research findings, source URLs, and implementation notes.

**Priority scale:** P1 = critical (breakage) · P2 = important · P3 = nice-to-have · P4 = cosmetic/docs  
**Complexity:** C1 = add mapping to existing thing type only · C2 = new thing type + fewer than 3 new channels · C3 = more than 3 channels or new handler logic required  
**Timestamps:** `created` = date entry was added · `researched` = date research was last updated (may differ)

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
