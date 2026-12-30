# Dimmers — Gen1 / Gen2 / Gen3 / Gen4

<!-- KEYWORDS: isDimmer, GROUP_DIMMER_THING_TYPES, hasRelays, Plus Dimmer, Pro Dimmer, dimmer, 0-10V, DALI, ShellyRelayHandler dimmer, numInputs, Gen1 dimmer, Gen2 dimmer, THING_TYPE_CAP_NUM_METERS, aenergy, Shelly2DeviceStatusLight, button label numbering, relay#button1, resetCountersMethod, resetTotals, Light.ResetCounters, Switch.ResetCounters -->

API docs:
- Light component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Light
- Input component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Input
- Switch `in_mode`/`btnType` mapping table: see `relay.md §inButtonMode`

All dimmers use **`ShellyRelayHandler`**. No dimmer type is in `GROUP_LIGHT_THING_TYPES`. `isDimmer=true` makes `hasRelays=true` so relay-centric code paths apply.

---

## Handler Routing

`ShellyHandlerFactory` routes on the else-branch of `GROUP_LIGHT_THING_TYPES`: if a thing type is not in that set, it falls to `ShellyRelayHandler`. Every dimmer type is absent from `GROUP_LIGHT_THING_TYPES`.

---

## Profile Flags

| Flag / Field | Type | Notes |
|---|---|---|
| `isDimmer` | `boolean` | Set via `GROUP_DIMMER_THING_TYPES.contains(thingTypeUID)` in `ShellyDeviceProfile.initFromThingType()` |
| `hasRelays` | `boolean` | `= (numRelays > 0) \|\| isDimmer` — always `true` for dimmers |
| `numRelays` | `int` | Always `0` for dimmers (outputs counted from `device.numOutputs`, not set for pure dimmers) |
| `numInputs` | `int` | 2 for Gen1; device-specific for Gen2+ |
| `numMeters` | `int` | 0 for non-PM dimmers; explicit entry in `THING_TYPE_CAP_NUM_METERS` required for Pro Dimmer PM |
| `settings.dimmers` | `List<ShellySettingsDimmer>` | One entry per dimmer channel; `name`, `autoOn`, `autoOff`, `btnType` |
| `status.dimmers` | `List<ShellyShortLightStatus>` | One entry per channel; `brightness`, `ison`, `hasTimer`, `timerDuration` |

---

## Dimmer Taxonomy

| Generation | Thing Type | Device ID | Model | PM |
|---|---|---|---|---|
| Gen1 | `shellydimmer` | SHDM-1 | Shelly Dimmer 1 | no |
| Gen1 | `shellydimmer2` | SHDM-2 | Shelly Dimmer 2 | no |
| Plus EU | `shellyplusdimmer` | SNDM-0011EU | Plus Dimmer EU (not in API docs; user-confirmed, keep) | no |
| Plus G3 | `shellyplusdimmer` | S3DM-0A101WWL | Plus Dimmer G3 | no |
| Plus G4 | `shellyplusdimmer` | S4DM-0A101WWL | Plus Dimmer G4 | no |
| Plus US | `shellypluswdus` | SNDM-0013US | Plus Wall Dimmer US | no |
| Plus 0-10V G2 | `shellyplus10v` | SNDM-00100WW | Plus Dimmer 0-10V | no |
| Plus 0-10V G2b | `shellyplus10v` | SNGW-0A11WW010 | Plus 0/1-10V (alt SKU) | no — no mDNS alias mapped |
| Plus 0-10V G3 | `shellyplus10v` | S3DM-0010WW | Plus 0/1-10V G3 | no |
| Plus 0-10V G4 | `shellyplus10v` | S4DM-0010WW | Plus 0/1-10V G4 | no |
| Plus DALI G3 | `shellyplusdalidimmer` | S3DM-0A1WW | Plus DALI Dimmer G3 | no |
| Plus DALI G4 | `shellyplusdalidimmer` | S4DM-0A1WW | Plus DALI Dimmer G4 | no |
| Pro 1-ch | `shellyprodimmer1pm` | SPDM-001PE01EU | Pro Dimmer 1PM | yes (embedded in `light:0`) |
| Pro 2-ch | `shellyprodimmer2pm` | SPDM-002PE01EU | Pro Dimmer 2PM | yes (embedded in `light:0` + `light:1`) |
| Pro 0-10V | `shellyprodimmer10v` | SPCC-001PE10EU | Pro Dimmer 0/1-10V PM | yes (embedded in `light:0`) |

XML locations:
- Gen1: `shellyGen1_relay.xml`
- Plus dimmers: `shellyGen2_relay.xml`
- Pro dimmers: `shellyGen2_lights.xml`
- Config desc: `dimmer` (Gen1), `dimmer-gen2` (Gen2+)

---

## Service Name → Thing Type Mappings

All keys must be **lowercase**. Capital letters silently prevent mDNS discovery.

| Service Name | Thing Type |
|---|---|
| `shellydimmer` | `shellydimmer` |
| `shellydimmer2` | `shellydimmer2` |
| `shellyplusdimmer` | `shellyplusdimmer` |
| `shellydimmerg3` | `shellyplusdimmer` |
| `shellydimmerg4` | `shellyplusdimmer` |
| `shellypluswdus` | `shellypluswdus` |
| `shellyplus10v` | `shellyplus10v` |
| `shellyplus010v` | `shellyplus10v` |
| `shelly0110dimg3` | `shellyplus10v` |
| `shelly0110dimg4` | `shellyplus10v` |
| `shellyplusdalidimmer` | `shellyplusdalidimmer` |
| `shellyddimmerg3` | `shellyplusdalidimmer` |
| `shellyddimmerg4` | `shellyplusdalidimmer` |
| `shellyprodimmer1pm` | `shellyprodimmer1pm` |
| `shellyprodm1pm` | `shellyprodimmer1pm` (legacy alias) |
| `shellyprodimmer2pm` | `shellyprodimmer2pm` |
| `shellyprodm2pm` | `shellyprodimmer2pm` (legacy alias) |
| `shellyprodimmer10v` | `shellyprodimmer10v` |
| `shellypro0110pm` | `shellyprodimmer10v` (legacy alias) |

---

## Gen1 API Path

**Transport:** HTTP / CoAP (no WebSocket). Handled by `Shelly1HttpApi`.

**Status endpoint:** `GET /light/0` → `ShellySettingsStatus.lights[0]`

**JSON quirk:** Gen1 `Shelly.GetStatus` puts brightness under `lights[]`, not `dimmers[]`. `ShellyComponents.updateDimmers()` detects this and copies `status.lights` → `status.dimmers` before iterating.

**Typical layout:**
- 1 dimmer channel, control group = `"relay"`
- 2 inputs (both map to the same dimmer channel)
- 1 power meter group

**Settings:** `GET /settings` → `ShellySettingsGlobal.dimmers[0]` — provides `name`, `autoOn`, `autoOff`, `btnType`.

---

## Gen2+ API Path

### Profile Initialisation (`Shelly2ApiClient.initProfile()`)

**Critical:** `initProfile()` must call `profile.initFromThingType(thingTypeUID)` at the top (before `profile.isRoller = ...`). Without it the `if (profile.isDimmer)` block is dead code on the discovery path — `getDeviceProfile()` constructs the profile with `SHELLYUNKNOWN` so all type flags (`isDimmer`, `isBulb`, `isRGBW2`, …) are `false` until `initFromThingType` sets them. The handler path already calls `initFromThingType()` before entering `initProfile()`; the call is idempotent so calling it twice is safe.

```java
profile.initFromThingType(thingTypeUID);  // MUST be first — sets isDimmer/isBulb/isRGBW2/…
// …
if (profile.isDimmer) {
    int numDimmers = Math.max(1, countDimmers(dc));  // 1 or 2
    // fill settings.dimmers and status.dimmers with numDimmers entries
    fillDimmerSettings(profile, dc);
}
```

**`countDimmers(dc)`**: returns the count of non-null `dc.light0`, `dc.light1`. Currently supports max 2 channels — future devices with 3+ channels need additional checks here.

**`fillDimmerSettings()`**: maps `dc.light0.autoOnDelay/autoOffDelay/name` into `settings.dimmers[0]`, same for `dc.light1` → `settings.dimmers[1]`.

### Status Updates (`Shelly2ApiClient.updateDimmerStatus()`)

Called twice in `updateStatus()`:
```java
updated |= updateDimmerStatus(0, status, result.light0, channelUpdate);
updated |= updateDimmerStatus(1, status, result.light1, channelUpdate);
```

Per call:
1. Guard: `profile.isDimmer && value != null`
2. `status.dimmers[id]`: set `brightness`, `ison`, `hasTimer`, `timerDuration`
3. **Pro Dimmer PM only**: if `status.emeters != null && value.id < status.emeters.size()` → copy `value.apower/voltage/current` into `status.emeters[id]`
4. Call `updateDeviceInnerTemp(status, value.temperature)` (see below)
5. Trigger `ShellyComponents.updateDimmers()` if `channelUpdate`

**`updateDeviceInnerTemp()`**: extracts temperature from `light:x` response and stores in `status.tmp` / `status.temperature`. Must use local-var pattern — `temperature.tC` is `@Nullable`:
```java
Double tC = temperature.tC;
if (tC == null) return;
// ... use tC, not temperature.tC
```

---

## Pro Dimmer PM — Embedded Power Readings

Pro Dimmer devices embed power data directly in the `light:x` response — there is **no `pm1:x` component**.

`dc.pm10 == null` → `numMeters` auto-detection returns 0 → `status.emeters` stays `null` → PM channel updates silently skipped.

**`THING_TYPE_CAP_NUM_METERS` entries are mandatory for every PM-capable dimmer thing type, not just Pro Dimmer** — a device with an embedded (not standalone `pm1:x`) power meter still needs the explicit entry, or `resolveNumMeters()` falls through to 0 and no meter channels are ever created. Current full set:
```java
Map.entry(THING_TYPE_SHELLYPRODIMMER1PM, 1),
Map.entry(THING_TYPE_SHELLYPRODIMMER2PM, 2),
Map.entry(THING_TYPE_SHELLYPRODIMMER10V, 1),
Map.entry(THING_TYPE_SHELLYPLUSDIMMER, 1),
Map.entry(THING_TYPE_SHELLYPLUSDIMMERUS, 1),
Map.entry(THING_TYPE_SHELLYPLUSDIMMER10V, 1),
Map.entry(THING_TYPE_SHELLYPLUSDALIDIMMER, 1),
```
When adding a new dimmer thing type, always add its `THING_TYPE_CAP_NUM_METERS` entry in the same commit — don't assume a sibling PR or a later pass will cover it.

DTO fields on `Shelly2ApiJsonDTO.Shelly2DeviceStatusLight` (the `light:N` RPC status DTO shared by **all** Plus/Pro dimmers, not just PM ones):
```java
public @Nullable Double apower;
public @Nullable Double voltage;
public @Nullable Double current;
public @Nullable Shelly2DeviceStatusTemp temperature;
public @Nullable Shelly2DeviceStatusAenergy aenergy;
```

These fields are absent on non-PM dimmers (Plus Dimmer, etc.) and deserialise to `null` — always null-check before use. When adding a new PM field to a device status DTO, grep sibling DTOs (`Shelly2DeviceStatusRelay`, `Shelly2DeviceStatusPM1`) for fields this one is still missing, not just the ones already in use — a field can be wired for reading (`apower`/`voltage`/`current`) while the DTO simply has nowhere to deserialise a related one (e.g. `aenergy`), silently dropping that data with no error.

---

## Multi-Channel Routing (Pro Dimmer 2PM)

`ShellyDeviceProfile` has three routing methods. For multi-channel dimmers, all three split inputs and control groups by dimmer index.

### `getControlGroup(int i)` — for `ShellyComponents.updateDimmers()`

```java
if (isDimmer) {
    List<ShellySettingsDimmer> dimmers = settings.dimmers;
    return dimmers == null || dimmers.size() <= 1
            ? CHANNEL_GROUP_DIMMER_CONTROL          // → "relay"
            : CHANNEL_GROUP_DIMMER_CONTROL + (i+1); // → "relay1", "relay2"
}
```

### `getInputGroup(int i)` — for `addInputStatus()`

```java
} else if (isDimmer && settings.dimmers != null) {
    int numDimmer = settings.dimmers.size();
    if (numDimmer <= 1) return CHANNEL_GROUP_RELAY_CONTROL;
    int numChannels = numInputs / numDimmer;
    return CHANNEL_GROUP_RELAY_CONTROL + (1 + (i / numChannels)); // "relay1" or "relay2"
```

### `getInputSuffix(int i)` — for `CHANNEL_INPUT + suffix`

```java
} else if (isDimmer && settings.dimmers != null) {
    int numDimmer = settings.dimmers.size();
    return String.valueOf(numDimmer <= 1 ? i+1 : (i % numDimmer) + 1);
} else if (isDimmer) {
    return String.valueOf(i+1); // Gen1 fallback
```

### Pro Dimmer 2PM Example

With `numInputs=2`, `settings.dimmers.size()=2`:
- Input 0 → group `"relay1"`, suffix `"1"`
- Input 1 → group `"relay2"`, suffix `"2"`

XML channel groups: `relay1`, `relay2`, `meter1`, `meter2`, `device`.

---

## `updateDimmers()` in `ShellyComponents`

Entry guard: `profile.isDimmer`.

**Gen1 quirk:** for non-Gen2, runs `Shelly1ApiJsonDTO.fixDimmerJson(orgStatus.json)` to re-parse the status — Gen1 returns brightness under `lights[]` in the raw JSON; `fixDimmerJson` rewrites the tag to `dimmers[]` so `ShellySettingsStatus.dimmers` is populated. On Gen2+, `orgStatus` is used as-is.

**Key loop variable name:** the iteration variable is `statusDimmers` (= `dstatus.dimmers`), **not** `dimmers`. The inner `dimmers` variable is `profile.settings.dimmers`. Shadowing the outer name causes subtle bugs in settings lookups — always use `statusDimmers` for the status list.

**`CHANNEL_TIMER_ACTIVE`** is updated in this loop (`dimmer.hasTimer != null` guard). It is **not** updated by `updateRelay()` (which dimmers bypass).

**Brightness mapping:** `dimmer.ison=true` → `$Switch=ON` + `$Value=brightness%`; `dimmer.ison=false` → `$Switch=OFF` + `$Value=0`. The device's actual brightness is only reflected when powered on.

```java
List<ShellyShortLightStatus> statusDimmers = dstatus.dimmers;
if (statusDimmers == null) return updated;
int l = 0;
for (ShellyShortLightStatus dimmer : statusDimmers) {
    String groupName = profile.getControlGroup(l);
    // ... outputName, brightness, timerActive, autoOn, autoOff ...
    if (dimmer.hasTimer != null) {
        updated |= handler.updateChannel(groupName, CHANNEL_TIMER_ACTIVE, getOnOff(dimmer.hasTimer));
    }
    l++;
}
```

---

## Channel Creation (`ShellyChannelDefinitions.createDimmerChannels()`)

Called per dimmer index. Group = `profile.getControlGroup(idx)`.

| Channel | Condition |
|---|---|
| `brightness` | always (gate: `profile.isDimmer`) |
| `outputName` | `ds.name != null` |
| `autoOn` | `ds.autoOn != null` |
| `autoOff` | `ds.autoOff != null` |
| `timerActive` | `dss.hasTimer != null` |

Standard relay channels (`output`, `input`, `lastEvent`, etc.) are created by the shared relay channel factory and gated via `profile.isDimmer` or `profile.hasRelays`.

---

## Temperature Channel Guard (`ShellyChannelDefinitions.createDeviceChannels()`)

```java
if (hasTemp && profile.isGen2 && (!profile.isDimmer && profile.numMeters > 0 && !profile.hasRelays)) {
    hasTemp = false;  // suppress for Plus PM Mini (pure meter, no relay/dimmer)
}
```

The `!profile.isDimmer` guard is required. Without it, Pro Dimmer PM devices (`numMeters > 0`, `hasRelays = false`) would have their `CHANNEL_DEVST_ITEMP` channel incorrectly suppressed.

---

## Do-Not-Repeat

- **`Shelly2ApiRpc.resetCountersMethod(profile)` needs an explicit `isDimmer` branch before the `hasRelays` fallback.** Dimmers set `hasRelays=true` unconditionally (`isDimmer` implies it), so without the branch, resetting the `resetTotals` channel on a PM dimmer called `Switch.ResetCounters` — but dimmers meter power on their `light:N` RPC component, not `switch:N`, so the call failed (`Light.ResetCounters` is the real Gen2 API method). Fix is a dispatch branch, not removing the channel: `profile.isDimmer ? SHELLYRPC_METHOD_LIGHT_RESETCOUNTERS : profile.hasRelays ? ...`. Non-PM dimmers never reach this code at all — `numMeters=0` means `updateMeters()` returns early before any meter/resetTotals channel is created.
- **All dimmers → `ShellyRelayHandler`**. Never add a dimmer type to `GROUP_LIGHT_THING_TYPES`.
- **`THING_TYPE_CAP_NUM_METERS` is mandatory for every PM-capable dimmer thing type** — not just Pro Dimmer; without an entry, `numMeters=0` and all PM channel updates are silently skipped.
- **`@Nullable` on `Shelly2DeviceStatusLight` PM fields** (`apower`, `voltage`, `current`, `temperature`, `aenergy`) — they are absent for non-PM dimmers.
- **`@Nullable` on `Shelly2DeviceStatusLight.id`** — older firmware omits the field. Always null-check `value.id` before unboxing; fall back to the loop index when null.
- **`Shelly2DeviceStatusLight` field coverage must be checked against sibling PM DTOs, not assumed complete** — a field wired for reading elsewhere can still be missing from this DTO, silently dropping that data with no error.
- **A core ESH channel type (e.g. `system:button`) needs a binding-owned i18n label override before `createChannel()`'s digit-suffix logic will ever apply to it** — the whole branch is gated on a non-empty label, and core types have no binding translation key by default (empty label → gate never opens). See `developer.md` §`createChannel()` Label Digit Suffix.
- **`updateDeviceInnerTemp()` must use local-var for `tC`**. Compound-condition `temperature.tC != null` in the body triggers JDT field-access warnings. Always: `Double tC = temperature.tC; if (tC == null) return;`.
- **`initProfile()` must call `profile.initFromThingType(thingTypeUID)` first** — the entire dimmer init block is dead code otherwise on the discovery path.
- **`countDimmers()` only checks `light0` and `light1`**. A future device with 3+ channels needs new `dc.light2` entries in that method and in `fillDimmerSettings()`.
- **Service name keys must be fully lowercase** in `THING_TYPE_BY_SERVICE_NAME`. A capital letter silently prevents mDNS discovery from matching.
- **Legacy service name aliases must stay in the map**: `shellyprodm2pm`, `shellyprodm1pm`, `shellypro0110pm` — removing them breaks discovery for devices already paired with the old names.
- **Gen1 JSON quirk**: `status.lights` is not the same as `status.dimmers`; Gen1 `Shelly.GetStatus` returns brightness under `lights[]`. The reparse in `updateDimmers()` is intentional — do not remove it.
- **`CHANNEL_TIMER_ACTIVE` is only updated by `updateDimmers()`** — not by `updateRelay()`. Dimmers skip `updateRelay()` (`hasRelays && !isDimmer` guard), so adding `CHANNEL_TIMER_ACTIVE` to the relay update path only does not work for dimmers.
- **`updateBrightnessChannel()` group must be `profile.getControlGroup(lightId)`** — never `CHANNEL_COLOR_WHITE` (`"white"`) or any hardcoded group. No dimmer thing type has a `"white"` channel group; using it silently drops all brightness feedback.
- **`getInputGroup()` divide-by-zero guard**: when `numInputs < numDimmer`, integer division `numChannels = numInputs / numDimmer` gives 0; guard with `if (numChannels == 0) return CHANNEL_GROUP_RELAY_CONTROL` before using it as a divisor.
- **`inButtonMode(idx)` for dimmers must use `Math.min(idx, dimmers.size()-1)`** — never hardcode index 0. On a single-channel dimmer `idx=1` from a two-input scan must still safely return the (only) channel's button type.
- **`updateDimmers()` loop variable naming**: use `statusDimmers` for `dstatus.dimmers` list; reserve `dimmers` for `profile.settings.dimmers`. Shadowing the outer name causes wrong settings to be read inside the loop.
- **`MAP_INPUT_EVENT_ID` must include `SHELLY2_EVENT_HOLDING`:** removing this entry breaks "hold" events for all Gen2 devices.
- **`message.roller.calibrating` key:** `ShellyBaseHandler` calls `messages.get("roller.calibrating")`. The i18n key is `message.roller.calibrating`. Never rename or collapse it.
- **`status.relays` and `status.rollers` in `updateRelays()` are `@Nullable`** — null-check both before iterating. They are absent on dimmer/sensor responses.
- **Duplicate `<thing-type id>` in XML** is not caught by the build validator — it silently uses whichever definition loads last. Always grep before adding.
- **Gen4 "Shelly Dimmer US" (ShellyDimmerG4US) is NOT registered** — API docs list the device but publish neither model code nor mDNS name; left out until real device data confirms the identifiers. If it announces `shellydimmerg4` it is already covered; a different name (e.g. `shellydimmerg4us`) needs a new map entry.
- **`createInputChannels()`'s `lastEventN`/`eventCountN` gate must not be data-driven** — gating on `input.event != null`/`input.eventCount != null` (the value from the *first* status snapshot) means an input in button mode whose button hadn't fired yet at channel-creation time never gets these channels created; on a multi-input device this shows up as an asymmetric bug (one input's channels present, another's missing) since only already-pressed inputs happen to have a value. Fix: create both channels unconditionally once `profile.inButtonMode(i)` is true, matching how `button1`/`button2` are created. General rule: when a creation-time `addChannel()` condition is reachable before the first real value exists, gate on structural/capability state, not on the value itself.
