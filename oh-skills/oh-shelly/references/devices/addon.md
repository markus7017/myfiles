# Shelly Sensor Addon

<!-- KEYWORDS: sensor addon, Plus Addon, Pro Addon, extTemperature, ShellyAddon, DS18B20, AM2301, temperature1, temperature2, temperature3, temperature4, temperature5, addon shared dispatch, ShellyComponents dispatch, handleDeviceCommand shared path -->

## Hardware Variants

| Generation | Name | Host devices |
|---|---|---|
| Gen1 | Sensor Addon | Shelly 1, 1PM, Dimmer 1/2 |
| Gen2+ | Plus Addon | Shelly Plus 1, Plus 1PM, and other Plus/Pro relay devices |
| Gen2+ | Pro Addon | Shelly Pro 1, Pro 1PM, Pro 2, Pro 2PM |
| (future) | LoRa Addon | Separate PR — not covered here |

All addons expose the same logical sensor types; the wire protocol differs by generation (Gen1 = HTTP+CoIoT, Gen2+ = RPC/WS).

---

## Sensor Types

| Type | Channel | DTO field | Notes |
|---|---|---|---|
| External temperature (up to 5) | `temperature1`..`temperature5` | `extTemperature.sensor1`..`sensor5` | DS18B20 or AM2301; Gen1 maps JSON keys `"0"`.."4" |
| External humidity | `humidity` | `extHumidity.sensor1` | AM2301 only (combi sensor with temp) |
| External voltage | `voltage` | `extVoltage.sensor1` | Analog voltage input |
| Digital input | `digitalInput` | `extDigitalInput.sensor1` | On/Off state |
| Analog input | `analogInput` | `extAnalogInput.sensor1` | Percentage |
| Last update | `lastUpdate` | — | Written as heartbeat every poll/CoAP event |

All channels live in the `sensors` channel group (`CHANNEL_GROUP_SENSOR = "sensors"`).

---

## Invalid / Missing Readings

### Gen1 — INVTEMP sentinel

`SHELLY_API_INVTEMP = 999.0` — device reports this when a sensor is physically present but
unreadable (broken wire, init). **Do not silently skip**: publish `UnDefType.UNDEF` so that
the `ShellyChannelCache` stores `UNDEF`. When the sensor recovers at the same temperature,
the cache sees `UNDEF ≠ 22.5°C` and the update goes through. If you skip the update the
cache retains the last valid value, and the recovery update is silently deduplicated.

### Gen2 — `errors: ["read"]` (firmware-reported read error)

When a Gen2 addon sensor has a transient read failure the firmware sends a NotifyStatus with
`errors: ["read"]` and null value fields, e.g.:
```json
{"temperature:100":{"errors":["read"],"tC":null,"tF":null}}
{"humidity:100":{"errors":["read"],"rh":null}}
```

**Handling in `Shelly2ApiClient.updateAddonStatus()`:**

- `Shelly2DeviceStatusTemp`, `Shelly2DeviceStatusHumidity`, `Shelly2DeviceStatusVoltage`, and
  `Shelly2InputStatus` all carry `@Nullable ArrayList<String> errors` (present only when non-empty).
- `hasReadError(errors)` helper checks `errors != null && errors.contains("read")`.
- `updateExtTempSensor()` returns `null` on read error (logged at DEBUG) — no value written.
- For temperature: all five sensor slots (100–104) are collected first; if all return null the
  entire `status.extTemperature` is set to `null` so `hasAddon()` returns false and
  `sensors#lastUpdate` is NOT written for this error cycle.
- For humidity / voltmeter / input: read error clears the corresponding status field
  (`extHumidity = null`, `extVoltage = null`, `extDigitalInput = null`, `extAnalogInput = null`)
  for the same reason.
- On recovery the status fields are recreated from the next valid notification — no special
  handling required; channel cache deduplication and heartbeat resume normally.

**Do NOT** convert null tC to 0.0 via `getDouble(null)` — that produces a false `0 °C` spike.
**Do NOT** post `UNDEF` for read errors (would disrupt rules); instead skip the channel update.
**Do NOT** update `sensors#lastUpdate` during a read-error cycle — the timestamp should reflect
the last time valid sensor data arrived.

---

## Key DTOs

### Gen1 — `Shelly1ApiJsonDTO`

```java
// in ShellySettingsStatus (also duplicated in ShellyStatusSensor + ShellyStatusRelay)
// @Nullable annotation uses qualified-type syntax (before the last simple name):
public ShellyStatusSensor.@Nullable ShellyExtTemperature  extTemperature;
public ShellyStatusSensor.@Nullable ShellyExtHumidity     extHumidity;
public ShellyStatusSensor.@Nullable ShellyExtVoltage      extVoltage;
public ShellyStatusSensor.@Nullable ShellyExtAnalogInput  extAnalogInput;
public ShellyStatusSensor.@Nullable ShellyExtDigitalInput extDigitalInput;

// NOT: public @Nullable ShellyStatusSensor.ShellyExtTemperature extTemperature; ← COMPILE ERROR
// JDT rule: @Nullable goes immediately before the last simple name in a qualified type.
```

All leaf fields inside these classes are `@Nullable`:
`ShellyShortTemp.hwID` (`@Nullable String`), `.tC`, `.tF` (`@Nullable Double`).
`ShellyShortHum.hum`, `ShellyShortVoltage.voltage`, `ShellyShortAnalogInput.percent` — `@Nullable Double`.
`ShellyShortDigitalInput.state` — `@Nullable Boolean`.
`sensor1`..`sensor5` slot fields — `@Nullable`.

Absent = `null`, invalid = `999.0` (`SHELLY_API_INVTEMP`).

### Gen2 — `Shelly2ApiJsonDTO`

`Shelly2DeviceStatusResult.temperature100`..`temperature104` (type `Shelly2DeviceStatusTempId`,
`@SerializedName("temperature:100")` etc.).  
`Shelly2ApiClient.updateAddonStatus()` maps these onto `status.extTemperature.sensor1`..`sensor5`
so the rest of the pipeline is shared with Gen1.

**`Shelly2InputStatus` nullability:** all numeric/boolean fields are `@Nullable`.
Detection of digital vs analog addon input:
- `is.state != null` → digital input → `status.extDigitalInput`
- `is.percent != null` → analog input → `status.extAnalogInput`
(Both in `addInputStatus()` inside `Shelly2ApiClient`.)

---

## Presence Detection

```java
// ShellyComponents — never add this to the DTO class
public static boolean hasAddon(ShellySettingsStatus status) {
    return status.extTemperature != null || status.extHumidity != null || status.extVoltage != null
            || status.extDigitalInput != null || status.extAnalogInput != null;
}
```

**Do-Not-Repeat:** `hasAddon` is a static method on `ShellyComponents`, not a method on
`ShellySettingsStatus`. DTOs are plain data containers — no logic.

---

## Channel Creation

Addon channels are created dynamically (data-driven) in `ShellyChannelDefinitions.addAddonChannels()`.

Call sites: `createRelayChannels()`, `createRollerChannels()`, and `createDimmerChannels()`
(added by `shelly_extaddon`, #20355 — Dimmer 1/2 and Plus/Pro Dimmer devices host the same
Sensor/Plus Addon hardware and previously never got their addon channels created).

`addAddonChannels()` creates:
- `CHANNEL_ESENSOR_TEMP1`..`5` — gated on `sensor1`..`5 != null`
- `CHANNEL_ESENSOR_HUMIDITY` — gated on `extHumidity.sensor1 != null`
- `CHANNEL_ESENSOR_VOLTAGE`, `CHANNEL_ESENSOR_DIGITALINPUT`, `CHANNEL_ESENSOR_ANALOGINPUT`
- `CHANNEL_LAST_UPDATE` — always added when `hasAddon()` is true

The `externalSensors` channel-group-type in `shellyGen1_relay.xml` (and Gen2 equivalent) is
an empty placeholder; all channels in it are added dynamically.

---

## Update Paths

### Gen1 HTTP (`ShellyComponents.updateSensors`)

Runs for **all** devices. The `isSensor || hasBattery` block runs first (for H&T, Flood, etc.),
then the addon block runs unconditionally:

```java
boolean hasAddon = hasAddon(status);
if (status.extTemperature != null) {
    updated |= updateTempChannel(status.extTemperature.sensor1, thingHandler, CHANNEL_ESENSOR_TEMP1);
    ...
}
...
if (hasAddon && !(profile.isSensor || profile.hasBattery)) {
    thingHandler.updateChannel(CHANNEL_GROUP_SENSOR, CHANNEL_LAST_UPDATE, getTimestamp());
    updated = true;  // force true so caller knows something happened
}
```

`lastUpdate` is written **unconditionally** when addon is present (heartbeat), even if all
temperature values were cache-deduplicated. Do NOT move it inside `if (updated)`.

### Gen1 CoAP (`Shelly1CoIoTVersion2` + `Shelly1CoapHandler`)

CoIoT sensor IDs for external temperature (Celsius only; Fahrenheit IDs are skipped):

| ID | Sensor slot |
|---|---|
| `"3101"` | sensor 0 (→ `temperature1`) |
| `"3201"` | sensor 1 (→ `temperature2`) |
| `"3301"` | sensor 2 (→ `temperature3`) |

`getExtTempId(sensorId)` in `Shelly1CoIoTProtocol` iterates `sensorMap` (LinkedHashMap,
insertion order). Increments a 1-based counter for every `extTemp` / `external_temperature`
entry with a non-Fahrenheit unit, then returns the count when the queried ID is found.

After `Shelly1CoapHandler.handleStatusUpdate` processes the `updates` map, it sets
`sensors#lastUpdate` via a separate `sensorGroupUpdated` flag:

```java
boolean sensorGroupUpdated = false;
for (Map.Entry<String, State> u : updates.entrySet()) {
    if (key.startsWith(CHANNEL_GROUP_SENSOR + "#")) sensorGroupUpdated = true;
    updated += thingHandler.updateChannel(key, u.getValue(), false) ? 1 : 0;
}
if (updated > 0 && (profile.isSensor || profile.isRoller)) {
    thingHandler.updateChannel(profile.getControlGroup(0), CHANNEL_LAST_UPDATE, getTimestamp());
}
if (sensorGroupUpdated && !profile.isSensor && !profile.isRoller) {
    // Heartbeat: outside the updated>0 guard so it fires even when values are cache-deduplicated
    thingHandler.updateChannel(CHANNEL_GROUP_SENSOR, CHANNEL_LAST_UPDATE, getTimestamp());
}
```

### Gen2 WebSocket (`Shelly2ApiRpc.onNotifyStatus` → `Shelly2ApiClient.fillDeviceStatus`)

`onNotifyStatus` resets `status.temperature = SHELLY_API_INVTEMP` but does **not** reset
`status.extTemperature`. If a WS push lacks `temperature:100`, stale extTemperature persists.
HTTP polling is the safety net; do not rely on WS pushes being complete.

`fillDeviceStatus` calls `ShellyComponents.updateSensors()` unconditionally (regardless of
`channelUpdate` flag); `ShellyBaseHandler.refreshStatus()` calls it again. The cache
deduplicates the second call — no functional bug, but redundant work.

---

## `updateTempChannel` Contract

```java
// sensor == null  → sensor slot not connected → return false, no channel touch
// sensor.tC == null → absent reading → return false
// sensor.tC == SHELLY_API_INVTEMP → publish UnDefType.UNDEF, return true
// otherwise → publish QuantityType<Temperature> (Celsius), return true
```

Always returns `true` for INVTEMP so the `updated` flag propagates correctly and `lastUpdate`
is refreshed even during a sensor fault.

---

## Decouple Addon from Relay (done — branch `shelly_extaddon`, #20355)

`createDimmerChannels()` now calls `addAddonChannels()` directly (mirroring `createRelayChannels()`
and `createRollerChannels()`) — no shared helper or new profile flag was needed since the existing
`addAddonChannels(thing, profile, idx, add)` signature already worked unchanged for the dimmer's
`idx`. The update path (`ShellyComponents.updateSensors()`) already ran unconditionally for all
device types before this fix; only channel *creation* was missing for Dimmer 1/2 and Plus/Pro
Dimmer devices, so no Gen2-specific `addAddonChannels2()` was needed either.

**Do-Not-Repeat:**
- `ShellyComponents.hasAddon(status)` is the single source of truth for detecting addon
  presence — use it everywhere, do not re-inline the condition.
- Channel group `"sensors"` is shared between pure sensor devices and relay+addon devices;
  channel creation must be additive (`updateChannelDefinitions` merges, never replaces).
- `addAddonChannels` must be called **before** `updateSensors` in the update cycle — channels
  must exist before the first value is written.

---

## Do-Not-Repeat

- **`hasAddon()` location:** `ShellyComponents.hasAddon(ShellySettingsStatus status)` — static method on the service class, never on the DTO. Checks all five `ext*` fields.
- **`@Nullable` on DTO fields causes downstream unboxing warnings:** whenever a field like `tC`, `tF`, `rh` is declared `@Nullable Double`, every site that does `field > otherValue` or `field.doubleValue()` without a local null check will warn. Pattern: `Double x = obj.field; if (x != null) { ... use x ... }` — JDT narrows the local, eliminates the warning. `getDouble(field)` also works for numeric comparisons.
- **`sensors#lastUpdate` heartbeat must be written OUTSIDE any `if (updated > 0)` guard** for relay+addon devices. The timestamp always changes; it must fire even when all temperature values are cache-deduplicated. Moving it inside the guard silently breaks the heartbeat.
- **BLU ZB regression after rebase:** branches created before `shelly_bluzb` (PR #20967) merged to upstream will lose BLU ZB code during rebase. After rebase, always run `git diff upstream/main HEAD --name-only` and check BLU files (`ShellyBluApi.java`, `ShellyBluJsonDTO.java`, `ShellyBluZbTest.java`, `ShellyThingCreatorTest.java`, `oh-blu-scanner.js`) for unexpected removals.
- **`git checkout upstream/main -- <file>` path must be relative to repo root** — not to the binding directory. Always use the full `bundles/org.openhab.binding.shelly/src/...` path.
- **Battery `value` null guard in `ShellyComponents`:** `sdata.bat` can be initialized with only the `batteryLow` flag (no `value`) when the device reports only a BatteryLow BTHome object. Guard: `if (sdata.bat.value != null) { updateChannel(...) }`. Also guard the threshold fallback: `sdata.bat.value != null && !charger && getDouble(sdata.bat.value) < lowBattery`. Without these guards, `getDouble(null)` returns `0.0`, incorrectly publishing 0% and triggering low-battery alarm.
- **Compile warnings are part of review:** when asked to "review PR scope and harden changes", run `mvn clean install` and fix ALL `[WARNING]` lines in Shelly source files before reporting done. Do NOT report clean if warnings remain.
- **Addon/addon-feature logic must be shared across handler types:** put command handling and channel/property lifecycle logic where every device profile and thing handler that can carry the add-on reaches it (a shared dispatch path in `ShellyBaseHandler`/`ShellyComponents`), never a `case` added only to one subclass's `handleDeviceCommand()`. An add-on is a transport/hardware capability orthogonal to device type — gating its logic to one handler silently breaks it on every other handler that can host the same add-on (found via a LoRa-equipped light handler silently dropping TX commands).

---

## Branch

`shelly_fixaddontemp` — fixes merged into this branch:
- `sensors#lastUpdate` channel created for relay+addon in `addAddonChannels`
- `sensors#lastUpdate` written as heartbeat in HTTP + CoAP paths
- INVTEMP → `UnDefType.UNDEF` in both `updateTempChannel` and `Shelly1CoIoTVersion2`
- `ShellyComponents.hasAddon(ShellySettingsStatus)` — static helper, replaces inline conditions
- Test coverage in `ShellyComponentsTest` (22 tests)
