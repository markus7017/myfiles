# Shelly Presence — API Reference

<!-- KEYWORDS: shellyplusspresence, S4SN-0U61X, mmWave, Presence Gen4, presenceg4, zone, presencezone, dynamic keys, Shelly.GetDeviceInfo model, Presence component -->

Device: Shelly Presence Gen4 (mmWave radar presence sensor)
Hardware model string (`Shelly.GetDeviceInfo` → `model` field): `S4SN-0U61X`
Service name prefix: `shellypresence` (KB: `ShellyPresence-{MAC}`, lowercase in binding)
Service name prefix (alt/newer firmware): `presenceg4` — register both
Thing type ID: `shellyplusspresence`
Max zones: 10 | Max scripts: 10

API docs:
- Device page: https://shelly-api-docs.shelly.cloud/gen2/Devices/Gen4/ShellyPresenceG4
- Presence component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Presence
- PresenceZone component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/PresenceZone
- KB device page: https://kb.shelly.cloud/knowledge-base/shelly-presence-gen4

---

## Presence Component

Configures the mmWave radar sensor and manages detection zones.

### Methods

| Method | Description |
|---|---|
| `Presence.SetConfig` | Update sensor configuration |
| `Presence.GetConfig` | Read sensor configuration |
| `Presence.GetStatus` | Read live-track status |
| `Presence.AddZone` | Create a new PresenceZone |
| `Presence.DeleteZone` | Delete a PresenceZone by id (default zone cannot be deleted) |
| `Presence.TiltCalibrate` | Auto-calibrate sensor tilt (call after mounting) |
| `Presence.LiveTrack` | Enable live tracking — triggers periodic `track` events while objects present |
| `Presence.SetSensor` | Shortcut to enable/disable the sensor (wraps `config.enable`) |

### Configuration

| Field | Type | Notes |
|---|---|---|
| `enable` | boolean | Enable/disable tracking sensor |
| `zmin` | number or null | Lower detection limit (meters) |
| `zmax` | number or null | Upper detection limit (meters) |
| `sensor.flipped` | boolean | Sensor rotated 180° |
| `sensor.height` | number | Mount height (meters) |
| `sensor.tilt` | number | Vertical tilt; omit to use `TiltCalibrate` |
| `sensor.points` | number | Object recognition threshold |
| `sensor.velocity` | number | Velocity threshold |
| `sensor.snr` | number | SNR threshold |
| `sensor.max_velocity` | number | Max velocity difference |
| `sensor.position` | string | `'left'`, `'center'`, or `'right'` |
| `sensor.power` | string | `'low'`, `'medium'`, or `'high'` |
| `sensor.sensitivity` | string | `'low'`, `'medium'`, or `'high'` — **mutually exclusive** with `points`/`velocity`/`snr`/`max_velocity`/`state` |
| `sensor.state.det_act_thr` | number | Motion activation threshold |
| `sensor.state.det_free_thr` | number | Motion release threshold |
| `sensor.state.act_free_thr` | number | Tracking loss threshold |
| `sensor.state.stat_free_thr` | number | Stillness tracking threshold |
| `sensor.state.sleep_free_thr` | number | Stillness timeout threshold |
| `blind` | array of arrays | Blind zones (same format as zone area — ignored regions) |
| `leds.brightness` | number | Max LED brightness |
| `leds.night_mode.enable` | boolean | Night-mode LED dimming |
| `leds.night_mode.brightness` | number | Brightness cap during night mode |
| `leds.night_mode.active_between` | array of 2 strings | `["HH:MM", "HH:MM"]` — start/end of night mode window |
| `main_zone` | string | Default zone key e.g. `"presencezone:200"` (readonly) |

### Status

| Field | Type | Notes |
|---|---|---|
| `live_track.timer_started_at` | number | Unix timestamp when live tracking started |
| `live_track.timer_duration` | number | Duration before auto-stop (seconds) |
| `live_track.interval` | number | Event interval during live tracking (seconds) |

`live_track` is only present while live tracking is active.

### Notifications

```json
{"component":"presence","event":"track","object":[{"id":9,"x":-0.43,"y":0.63,"z":-0.15,"minz":1.63,"maxz":1.71}],"ts":1756124403.54}
{"component":"presence","event":"no_track","ts":1756124515.49}
```

- `track` — emitted while `LiveTrack` is active and objects are detected; includes array of object positions (x/y/z coords + height range)
- `no_track` — emitted when live tracking is active but no objects present

---

## PresenceZone Component (dynamic)

Represents an individual detection zone within the radar's field of view.
Created via `Presence.AddZone`, deleted via `Presence.DeleteZone`.
Instance IDs start at 200 (default zone is `presencezone:200`).

### Configuration

| Field | Type | Notes |
|---|---|---|
| `id` | number | Instance id |
| `name` | string or null | Display name |
| `enable` | boolean | Activate/deactivate zone |
| `color` | int[3] | Preview color `[R, G, B]` (0–255 each) |
| `presence_delay` | number or null | Time object must be present before triggering (seconds) |
| `absence_delay` | number or null | Time after last detection before reporting absent (seconds) |
| `area` | array of arrays | Zone area — list of segments `[x0, y0, x1, y1]` |

#### Zone Area

Grid cells are 0.5 m × 0.5 m. Each segment is `[x0, y0, x1, y1]` (meters, origin at sensor). Multiple segments per zone allowed.

Example (one 8m × 3m segment): `[[-4, 3, 4, 0]]`

### Status

| Field | Type | Notes |
|---|---|---|
| `value` | boolean | Zone has presence |
| `num_objects` | number | Count of detected objects in zone |

### Webhook Events

| Event | Trigger |
|---|---|
| `presencezone.presence` | Zone presence state changed (after `presence_delay`/`absence_delay`); attribute `value` = bool |
| `presencezone.counter` | Object count changed; attributes `num_objects` (int) and `object` (array of `[x,y]`) |
| `presencezone.enter` | Object crossed into zone |
| `presencezone.leave` | Object crossed out of zone |

---

## Binding Implementation (PR #20992, `shelly_presence` — open, not yet merged)

### Thing Type & Discovery

- Thing type ID: `shellyplusspresence` (`shellyplus` prefix → `isGeneration2()` = true)
- mDNS mappings in `THING_TYPE_BY_SERVICE_NAME`:
  - `"shellypresence"` → primary (firmware reports `ShellyPresence-{MAC}` → lower-cased)
  - `"presenceg4"` → alt firmware variant
  - `"shellyplusspresence"` → alias for test roundtrip
- Device type: `SHELLYDT_PLUSPRESENCE = "S4SN-0U61X"` in `THING_TYPE_BY_DEVICE_TYPE`
- Handler: `ShellyRelayHandler` (no new handler class)

### Profile Flags

```java
profile.isPresence = true          // set in initFromThingType()
profile.isSensor = true            // isSensor |= isPresence (needed for updateSensors())
profile.hasBattery = false         // USB-C powered, not in battery list
profile.alwaysOn = true            // derived from !hasBattery
profile.presenceMainZoneKey = "presencezone:200"  // default; overridden from dc.presence0.mainZone
```

### Channel Groups

| Group ID | Group Type | Channels |
|---|---|---|
| `sensors` | `sensorData` | `presence`, `objectCount`, `lux`, `illumination`, `lastUpdate` |
| `control` | `presenceControl` | `sensorEnable` |
| `device` | `deviceStatus` | standard device channels |

### Channel Constants

| Constant | Value | Type | Source |
|---|---|---|---|
| `CHANNEL_SENSOR_PRESENCE` | `"presence"` | Switch (r/o) | NotifyEvent `"presence"` / `presencezone:200.value` |
| `CHANNEL_SENSOR_OBJECT_COUNT` | `"objectCount"` | Number (r/o) | NotifyEvent `"counter"` / `presencezone:200.num_objects` — INSTANTANEOUS occupancy count, NOT cumulative |
| `CHANNEL_CTRL_SENSOR_ENABLE` | `"sensorEnable"` | Switch (r/w) | `Presence.SetSensor(enable)` |

### DTO Classes (in `Shelly2ApiJsonDTO`)

- `Shelly2DevConfigPresence` — maps `presence:0` in `Shelly2GetConfigResult`; fields: `enable`, `mainZone` (`@SerializedName("main_zone")`)
- `Shelly2SettingsPresence` — maps `presencezone:2xx` in `Shelly2GetConfigResult`; collected via TypeAdapterFactory into `ArrayList<Shelly2SettingsPresence> presence`
- `Shelly2StatusPresence` — maps `presencezone:2xx` in `Shelly2DeviceStatusResult`; collected via TypeAdapterFactory into `ArrayList<Shelly2StatusPresence> presence`; **id injected from key name** (status payload omits `id`)
- `Shelly2NotifyEvent` fields added: `value` (`@Nullable Boolean`), `numObjects` (`@Nullable Integer`, `@SerializedName("num_objects")`)
- `Shelly2RpcRequestParams` field added: `enable` (`Boolean`) — used for `Presence.SetSensor`

### TypeAdapterFactory Pattern

Both `Shelly2GetConfigResult` and `Shelly2DeviceStatusResult` use a static inner `TypeAdapterFactory` to collect dynamic `presencezone:2xx` keys into an `ArrayList`. The factory uses `getDelegateAdapter()` then iterates the JsonObject keys looking for the `presencezone:` prefix.

**Key invariant:** `@JsonAdapter(TypeAdapterFactory.class)` on `Shelly2DeviceStatusResult` does NOT apply to `Shelly2NotifyStatus` (which extends `Shelly2DeviceStatusResult`). This is safe because Presence Gen4 sends zone updates only via NotifyEvent, not NotifyStatus.

### Real-Time Update Flow

- **NotifyEvent `"presence"` event** → `e.component.startsWith("presencezone")` → `updateChannel(CHANNEL_GROUP_SENSOR, CHANNEL_SENSOR_PRESENCE, getOnOff(e.value))`
- **NotifyEvent `"counter"` event** → `e.numObjects != null` → `updateChannel(CHANNEL_GROUP_SENSOR, CHANNEL_SENSOR_OBJECT_COUNT, getDecimal(e.numObjects))`
- Poll cycle (`Shelly.GetStatus`) → `presencezone:200` → `updatePresenceStatus()` → `ShellyComponents.updateSensors()` → both channels updated

### Command Handling

`ShellyBaseHandler.handleCommand()` switch on `channelUID.getIdWithoutGroup()`:
```java
case CHANNEL_CTRL_SENSOR_ENABLE:
    if (profile.isPresence) {
        api.setPresenceSensor(command == OnOffType.ON);
    }
    break;
```
`Shelly2ApiRpc.setPresenceSensor()` calls `Presence.SetSensor` with `params.enable`. Returns `null` — no restart required.

### Channel Creation Timing

For `alwaysOn=true` devices, `getDeviceProfile()` calls `getStatus()` → `fillDeviceStatus()` before returning, so `sdata.presence` is non-null when `createSensorChannels()` runs. The channel guards `sdata.presence != null` / `sdata.objectCount != null` are therefore safe.

### XML Files

- New channel types in `shellyGen1_sensor.xml`: `sensorPresence`, `sensorObjectCount`, `presenceSensorEnable`
- New channel-group-type in `shellyGen1_sensor.xml`: `presenceControl`
- New thing type in `shellyGen2_sensor.xml`: `shellyplusspresence`
- New i18n keys in `shelly.properties`: all labels + descriptions for thing-type, channel-group-type, and channel-types

---

## Implementation Notes

- `Presence.SetConfig` returns `{"restart_required": true}` — device needs restart after config change.
- `Presence.TiltCalibrate` must be called after mounting; otherwise tilt must be set manually in config.
- `sensitivity` and fine-tuning params (`points`, `velocity`, `snr`, `max_velocity`, `state`) are mutually exclusive — do not mix them in `SetConfig`.
- Default zone (`main_zone`) cannot be deleted; its id is returned in `GetConfig`.
- Live tracking auto-stops after `timer_duration` seconds; call `Presence.LiveTrack` again to restart.
