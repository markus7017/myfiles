# BLU/Bluetooth API — ShellyBluApi

<!-- KEYWORDS: ShellyBluApi, ShellyBluHandler, ShellyThingTable, BLU, Bluetooth, hub gateway, onNotifyEvent, MAC routing, GROUP_BLU_THING_TYPES, isBlu, oh-blu-scanner, ShellyBlu, NotifyEvent -->

For a real (anonymized) `Shelly.GetComponents` JSON sample showing how one BLU device (TRV) fans out into `blutrv:N`/`bthomedevice:N`/`bthomesensor:N` components, see [`apijson/blu.md`](apijson/blu.md).

API docs:
- BLE component (hub-side Bluetooth config): https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/BLE

## Architecture

BLU devices have no direct IP connection. Events arrive via a Gen2 hub gateway.

**Event flow:**
```
BLU device → hub (runs oh-blu-scanner.js) → Shelly.emitEvent()
  → binding WebSocket → Shelly2RpcSocket.onNotifyEvent()
  → ShellyBluApi.onNotifyEvent() → channel updates
```

One BLU thing may receive events from **multiple** hub gateways (1:n topology). `ShellyThingTable` routes by device MAC address.

```
ShellyBluHandler extends ShellyBaseHandler
  └── ShellyBluApi extends Shelly2ApiRpc
```

## Connection State

`ShellyBluApi.getStatus()` / `getSensorStatus()` throw `ShellyApiException` with i18n key:
- `"offline.status-error-blu-not-connected"` — when `connected=false`
- `"offline.status-error-blu-sensor-unavailable"` — sensor-specific variant

The `connected` flag is set to `true` on the first `onNotifyEvent()` call. It is reset to `false` (via `setThingOfflineAndDisconnect()`) on WiFi reconnect so a full re-init runs.

## BLU Watchdog

`ShellyBaseHandler.handleError()` uses `profile.isBlu ? "offline.status-error-blu-timeout" : "offline.status-error-watchdog"` when the watchdog expires. BLU devices do not poll — missed events trigger the watchdog.

## WebSocket Event Routing

In `Shelly2RpcSocket.onNotifyEvent()`:
```java
// Use instanceof pattern-match — avoids ClassCastException
if (handler instanceof Shelly2ApiRpc bluApi) {
    bluApi.onNotifyEvent(event);
}
```
Never modify the shared `handler` variable during BLU event routing — use a local variable.

## Script Installation (`installScript()`)

If the same version is already running on the hub:
1. Call `enableScript()` (ensures auto-start is active)
2. Return immediately — do NOT stop/restart; no flash write, no event gap

## `setThingOfflineAndDisconnect()`

Resets `profile.initialized = false` so full re-init runs on next WiFi reconnect. This is critical for the hub to re-register the BLU scanner script after a network outage.

## Test Construction Pattern

```java
// Mock dependencies
Thing thing = mock(Thing.class);
ShellyThingInterface handler = mock(ShellyThingInterface.class);
HttpClient httpClient = mock(HttpClient.class);
ShellyThingTable thingTable = mock(ShellyThingTable.class);
WebSocketClient wsClient = mock(WebSocketClient.class);
ScheduledExecutorService scheduler = mock(ScheduledExecutorService.class);

// Build config with empty host (BLU devices have no IP)
ShellyBindingRuntimeConfig bindingConfig = ...;
ShellyApiConfiguration apiConfig = new ShellyApiConfiguration(bindingConfig, realm, "");

// Set private connected field via reflection
Field connectedField = ShellyBluApi.class.getDeclaredField("connected");
connectedField.setAccessible(true);
connectedField.set(bluApi, true);
```

`Shelly2RpcSocket` calls `findThing()` once per event, not once per routing branch — a duplicate call was a real bug (double lookup for every BLU event); reuse the single result.

## BLU ZB Devices (Zigbee variants)

ZB devices are identified by model IDs with the "1xx" prefix (e.g., `SBMO-103Z` vs non-ZB `SBMO-003Z`).
They all map to **existing** thing types — no new XML thing-type entries needed.

| Model ID | Thing Type | Notes |
|---|---|---|
| `SBBT-102C` | `shellyblubutton1` | Button Tough 1 ZB (pre-existing) |
| `SBBT-104CUS` | `shellyblurcbutton4` | RC Button 4 ZB |
| `SBMO-103Z` | `shellyblumotion` | Motion ZB — uses 0x64, not 0x05 |
| `SBDW-103C` | `shellybludw` | Door/Window ZB — uses 0x64, not 0x05 |
| `SBHT-103C` | `shellybluht` | H&T Display ZB — sends both 0x01 (battery%) and 0x15 (battery low flag) |
| `SBHT-203C` | `shellybluht` | H&T ZB (pre-existing) |

### Key BTHome differences (ZB vs non-ZB)

- **0x05 (Illuminance, lux)** → `sdata.lux.value` (Double, exact lux). Used by Motion/DW non-ZB.
- **0x64 (LightLevel, enum)** → `sdata.lux.illumination` string: 0=dark, 1=twilight, 2=bright. Used by Motion ZB and DW ZB. Raw uint8, no scale factor.
- **0x15 (BatteryLow, uint8)** → `sdata.bat.batteryLow` Boolean: 0=normal, 1=low. Raw uint8, no scale factor. Renamed from "Battery" to "BatteryLow" in the JS script to avoid key collision with 0x01 (Battery%).

### Lux channel guard

`ShellyChannelDefinitions.createSensorChannels()` guards the numeric `sensors#lux` channel on `sdata.lux.value != null`. ZB devices only set `sdata.lux.illumination` (via 0x64), so no empty lux channel is created for them. The `sensors#illumination` channel guard checks `sdata.lux.illumination != null`.

### Two-pass sensor data pattern

`initializeSensorData(sensorData, e.blu)` is called first — it creates sub-objects (`bat`, `lux`, `tmp`, …) whenever the corresponding BTHome fields are non-null. The event-processing block then writes values unconditionally. Do **not** add defensive `if (sensorData.x == null)` re-init guards in the event-processing block — they are redundant and inconsistent with the established pattern.

- `bat` is created when `battery != null` **or** `batteryLow != null` (either field suffices).
- `lux` is created when `illuminance != null` **or** `lightLevel != null`.

### BatteryLow flag priority

`ShellyComponents.updateBattery()` prefers the device-reported flag over the threshold computation. Extract to a local to satisfy JDT (ternary conditions don't flow-analyze `@Nullable`):
```java
Boolean batteryLowFlag = sdata.bat.batteryLow;
boolean isLow = batteryLowFlag != null ? batteryLowFlag.booleanValue()
        : (!charger && getDouble(sdata.bat.value) < lowBattery);
```

### Scalar/array adapter pattern (BTHome multi-value fields)

Some BTHome fields (Button, Temperature, Rotation) can be scalar (single device) or array (multi-channel device). The JS script used to force these to arrays (`FORCE_ARRAY_VALUES`) — fragile. Now handled via `@JsonAdapter` on the DTO fields:

```java
static class IntegerArrayAdapter implements JsonDeserializer<Integer[]> {
    @Override
    public Integer[] deserialize(JsonElement json, Type typeOfT, JsonDeserializationContext ctx) {
        if (json.isJsonArray()) { return ctx.deserialize(json, Integer[].class); }
        return new Integer[] { json.getAsInt() };
    }
}
```

Applied with `@JsonAdapter(IntegerArrayAdapter.class)` on `buttons`, and `@JsonAdapter(DoubleArrayAdapter.class)` on `temperatures` and `rotations`. No Gson instance customization needed — works with plain `new Gson()`.

## BLU Packet ID (PID) Deduplication

BLU devices transmit via Bluetooth advertisement, which is inherently lossy and can be
received by multiple hub gateways. The BTHome payload contains a `pid` field — a uint8
packet sequence counter (0–255, wrapping) that the binding uses to drop duplicates.

**Fields:**
- `ShellyBluJsonDTO.Shelly2NotifyBluEventData.pid` — `@Nullable Integer` — packet counter from the BTHome payload
- `ShellyBluApi.lastPid` — `int`, initialised to `-1` — last accepted PID for this device instance
- `ShellyBluApi.PID_CYCLE_TRESHHOLD = 50` — wrap-around detection window

**Deduplication logic (in `onNotifyEvent()`):**
```java
if (e.blu.pid != null) {
    int pid = e.blu.pid;
    if (lastPid != -1 && pid < (lastPid - PID_CYCLE_TRESHHOLD)) {
        // new cycle — counter wrapped from ~255 back to 0; allow
    } else if (pid <= lastPid) {
        // duplicate packet — already processed; discard
        break;
    }
    lastPid = pid;
}
```

**Invariants:**
- A packet with `pid == null` is treated as inconsistent and skipped entirely (same guard as `addr == null`)
- Cycle detection: if `pid < lastPid - 50`, the counter has wrapped → accept as a new packet, reset sequence
- Threshold of 50 is deliberately conservative: guarantees detection of wrap-around while tolerating up to 50 out-of-order/late packets near the boundary
- `lastPid` is per-instance (not static) — each `ShellyBluApi` instance tracks its own device independently
- The deduplication fires before channel updates; breaking out of the event loop prevents any state change for the duplicate

**Do not bypass the PID check** when adding new BLU event types — duplicate suppression is essential when a BLU device is in range of more than one hub gateway.

## WS90 Weather Station

See `devices/ws90.md` for the full reference: BTHome fields, channel definitions, channel creation guards, key invariants, and planned features (rain 1h/24h, wind direction string, apparent temperature, sea-level pressure).

## BTHome Dynamic Components (Gen2 API)

These are the server-side components on the Gen2 hub device that represent paired BLU hardware.

API docs:
- BTHomeDevice: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/BTHome/BTHomeDevice
- BTHomeSensor: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/BTHome/BTHomeSensor
- BTHomeControl: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/BTHome/BTHomeControl

### BTHomeDevice

Represents one physical BLU device identified by MAC address. Instance IDs typically start at 200.

**Config:** `id`, `name`, `addr` (MAC), `key` (AES key, write-only), `meta`
**Status:** `id`, `rssi`, `battery`, `packet_id`, `last_update_ts`, `key` (bool — key configured), `paired`, `rpc`, `rsv`, `fw_ver`, `errors`
- `errors`: `key_missing_or_bad`, `decrypt_failed`, `parse_failed`, `unencrypted_data`

**Methods:** `SetConfig`, `GetConfig`, `GetStatus`, `GetKnownObjects`
- `GetKnownObjects` returns `objects[]` with `{obj_id, idx, component}` — component is the `bthomesensor:N` key if managed, else null

**Notifications (component `bthomedevice:N`):**
```json
{"component":"bthomedevice:202","id":202,"event":"single_push","idx":1,"channel":0,"ts":...,"sensors":{...}}
```
- Push events: `single_push`, `double_push`, `triple_push`, `long_push`, `long_double_push`, `long_triple_push`
- Dimmer events: `rotate_left`, `rotate_right`
- `idx` = object type index from which event fired; `channel` = BLU Remote channel (-1 if no channel)
- `sensors` = map of BTHomeSensor statuses keyed by obj_id; null if no sensors created
- `new_objects` event fired when new sensors discovered

### BTHomeSensor

Represents a single sensor value (one BTHome object) from a BTHomeDevice.

**Config:** `id`, `name`, `obj_id` (BTHome object id in decimal), `idx` (object index), `addr` (MAC), `meta`
**Status:** `id`, `value` (number/string/boolean), `last_update_ts`

**Webhook events:**
- `bthomesensor.value_change` — for sensor type (continuous value)
- `bthomesensor.state_change` — for binary_sensor type

Use `BTHome.GetObjectInfos` to check whether a sensor is type `sensor` or `binary_sensor`.

### BTHomeControl

Maps BLU device button events to outputs (Switch, Cover, Light) on the hub device.

**Methods:** `List`, `Create`, `Update`, `DeleteAll`, `StartLearning`, `StopLearning`, `SetConfig`, `GetConfig`, `GetStatus`, `Enumerate`

**Supported output actions:**
- Switch: `on`, `off`, `toggle`
- Cover: `open`, `close`, `cycle`, `step_up`, `step_down`
- Light: `on`, `off`, `toggle`, `dim_up`, `dim_down`

**Supported input events:** `single_push`, `double_push`, `triple_push`, `hold_press`, `rotate_left`, `rotate_right`
- Multi-channel devices use `single_push@2` syntax for channel 2

**Config:** `id`, `blu_remote_cover_mode` (0=continuous scroll, 1=step-based 24steps=3s)
**Status:** `learning` object (only during `StartLearning`) with `stage`, `err`, `ts`, `duration`
- `learning.stage`: `pairing` → `press` → `done` / `remove` / `error`

**Learning flow:** `StartLearning(input_id)` → hub blinks once (pairing) → BLU device found → blinks twice → user presses BLU button → blinks 3x (done). BT auto-enabled; stays enabled on success, disabled on failure.

**Supported devices:** Pro 1/1PM/2/2PM/3/4PM, 1L/2L/1/1PM/2PM Gen3/Gen4, Mini 1/1PM Gen3/Gen4, Plug S G3, Outdoor Plug S G3, Pro Dimmer 1PM/2PM/0-10V, Dimmer G3/G4, etc.

## BLU Gateway Config

`ShellyThingConfiguration.enableBluGateway` — enables the hub to act as a BLU gateway (runs the scanner script). `ShellyThingConfiguration.enableRangeExtender` — separate flag for range extender mode.

---

## BLE Firmware 2.0 Breaking Changes

**⚠ Critical for binding compatibility — check before touching any BLE/BLU code.**

### `ble.enable` property REMOVED (fw 2.0)

The top-level `enable` flag is gone from `BLE.GetConfig` / `BLE.SetConfig`. The binding must not read or write it.

- **Before 2.0:** `{"enable": true, "rpc": {"enable": true}}`
- **Since 2.0:** `{"rpc": {"enable": true}}` — only `rpc.enable` remains
- BT scanning now auto-activates when needed by scripts, BLU gateway, or BTHome; stops automatically when idle.
- The `observer.enable` flag was already obsoleted in 1.5.0-beta1; also gone.

### BLE RPC requires bonding (fw 2.0)

RPC over Bluetooth now requires pairing except during the initial provisioning window:
- Provisioning `pending`/`confirmed` states: RPC accepted without pairing
- Provisioning `complete`/`locked` states: bonding required

New pairing methods (all since 2.0.0):
- `BLE.StartPairing(timeout?)` — enable bonding mode (default 180s)
- `BLE.StopPairing()` — disable bonding mode
- `BLE.ListPairedDevices()` → `[{addr, ctime, atime}]` — up to 20 bonded devices
- `BLE.DeletePairedDevice(addr)` — remove bond
- Status change notifications: `{"pairing": {"started_at": ..., "duration": ...}}` / `{"pairing": null}`

### `BLE.StartBluTrvAssociations` deprecated (fw 2.0)

Replaced by the generic `BLE.StartAssociations(target, param?, duration?, rssi_thr?)`:
- `target` = BT model ID of device to associate (0 = wildcard, first device in pairing mode)
- Example: `{"target":8,"param":200,"duration":120,"rssi_thr":-80}` → creates a `BluTrv:200` component
- Status change: `{"ble_assoc":{"duration":30,"started_at":...}}` / `{"ble_assoc":null}`

### BLE status `flags` field (fw 2.0)

`BLE.GetStatus` now returns `flags: ["scanning", "advertising", "connected"]` when active; absent when idle.

### Date/Time Broadcast for BLU devices (fw 2.0-beta1)

Shellies with BTHome devices registered (or enrolled as Cloud BLE Gateway) periodically broadcast a time beacon:
- Manufacturer ID: `0xFCD2`
- Payload: `0x0d` + unix timestamp + tz offset + DST start + DST end + DST shift
- BLU TRV and other time-aware devices use this to sync their clock automatically

### BLE scan filters (fw 2.0, Gen3/Gen4/Pro only)

`BLE.Scanner.start` in scripts now accepts a `filters` array for server-side filtering (addr, name, services, serviceData, manufacturerData). Not exposed via external API — scripts only.

---

## BLU TRV (Shelly BLU Gateway Gen3)

Model: `SBTR-001AEU` | Hardware: thermostatic radiator valve, battery-powered, BLE + Zigbee

### Gateway device: `shellyblugwg3` (mDNS prefix `shellyblugwg3`)

The TRV has **no direct IP** — it is accessed exclusively via a Shelly BLU Gateway Gen3 using the `BluTrv.*` component API.

**Association flow:**
1. Call `BLE.StartAssociations({"target":8,"duration":120})` on the gateway (or press gateway pair button)
2. Put TRV in pairing mode (short press reset button)
3. Gateway creates a `BluTrv:200` (or next free ID) dynamic component
4. TRV state arrives via BTHome advertisements (every 8 s) + gateway RPC

### BluTrv component (on the gateway)

**Methods:**
- `BluTrv.GetStatus(id)` — top-level cached status
- `BluTrv.GetRemoteStatus(id)` — full TRV device status (call when `rsv` changes)
- `BluTrv.GetRemoteConfig(id)` — full TRV config
- `BluTrv.SetConfig(id, config)` — set gateway-side config (name, encryption key, etc.)
- `BluTrv.Call(id, method, params?)` — relay RPC call to TRV (up to ~10 s delay)
  - e.g. `{"id":200,"method":"TRV.SetTarget","params":{"id":0,"target_C":22}}`
- `BluTrv.Delete(id)` — remove TRV association
- `BluTrv.UpdateFirmware(id, url?)` / `BluTrv.CheckForUpdates()` — OTA

**BluTrv.GetStatus response:**
```json
{"id":200,"target_C":22.0,"current_C":24.7,"pos":0,"errors":[],"rssi":-41,"battery":100,"packet_id":64,"last_updated_ts":1736161958,"key":false,"paired":true,"rpc":true,"rsv":19}
```
- `rsv` — 6-bit state counter: when it changes, call `GetRemoteStatus` for full state
- `errors` — e.g. `["not_calibrated","not_mounted","battery_low","ext_temp_missing"]`
- **Note:** `target_C`, `current_C`, `pos`, `errors` are convenience copies for HA — use `GetRemoteStatus` for the authoritative full status.

**BluTrv webhook events:**
- `blutrv.temperature_change` (fires when `current_C` changes >0.5°C) — attrs: `tC`, `tF`
- `blutrv.position_change` (fires when valve position changes >5%) — attr: `position`

### Direct TRV RPC (via BluTrv.Call)

| Method | Key params | Notes |
|---|---|---|
| `TRV.SetTarget` | `id=0, target_C` | Set thermostat target |
| `TRV.SetOverride` | `id=0, target_C, duration` | Temporary temperature override |
| `TRV.ClearOverride` | `id=0` | Cancel override |
| `TRV.SetBoost` | `id=0, duration?` | Open valve to 100% |
| `TRV.ClearBoost` | `id=0` | Cancel boost |
| `TRV.SetPosition` | `id=0, pos` | Manual valve position (only when thermostat disabled) |
| `TRV.SetExternalTemperature` | `id=0, t_C?` | Push room temp from external sensor |
| `TRV.Calibrate` | `id=0` | Run calibration (up to 10 s, device busy) |
| `Trv.SetConfig` | `id=0, config` | flags: `floor_heating`, `accel`, `auto_calibrate`, `anticlog`, `silent_mode` |
| `Trv.AddScheduleRule` | `id=0, rule` | Up to 10 slots, Shelly Cron timespec |

**TRV.GetStatus response:**
```json
{"id":0,"pos":0,"steps":5938,"current_C":24.1,"target_C":22.0,"schedule_rev":0,"errors":["not_calibrated"],"override":{"started_at":1728654567,"duration":200},"boost":{"started_at":...,"duration":300}}
```

### BTHome data from TRV (every 8 s)

| ID | Field | Type | Scale | Description |
|---|---|---|---|---|
| 0x00 | packet_id | uint8 | 1 | revolving counter |
| 0x01 | battery | uint8 | 1 | battery % |
| 0x45 | temperature | sint16 | 0.1 | target_C, then current_C, then ext_C if available |

### TRV association with external sensors (optional)

A `BluTrv` can be linked to a `BTHomeDevice` H&T sensor for external temperature and/or a `BLUDoorWindow` sensor for open-window mode. Run `BLE.StartAssociations({"target":8,"param":<existing_blutrv_id>})` with the TRV already associated — the TRV then scans for BLUHT/BLUDW devices.

`BluTrv.GetConfig` response shows: `trv` (linked `bthomedevice:N`), `temp_sensors` (array, at most 1), `dw_sensors` (array, 0–N)

**BLU `deviceAddress` wording:** label it "Bluetooth Address" / "Bluetooth device address of the Shelly BLU device" in new config descriptions and i18n — it is the BLE device address, not a MAC address. The older `thing-type:shelly:blubattery` entry still says "MAC Address"; don't copy that wording into new BLU config descriptions.
