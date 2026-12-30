# The Pill by Shelly — Device Reference

<!-- KEYWORDS: Shelly Pill, The Pill, shellypill, shellypluspill, :200 component IDs, dynamic_only, GetStatus omits peripherals, S3SN-0U53X, Pill component, Pill.SetConfig, Pill.GetConfig, pin0_mode, onewire, dht22, analog_in, ssr, digital_io, js_uart, mb_client, Voltmeter range, xvoltage, SSR Add-on, Analog 0-30V Add-on, 5-Terminal Add-on, MbRtuClient, Serial component -->

Status: **implemented** on branch `shelly_pill` (commit `2ef78a0809`, 2026-10-04), pushed to the fork, no PR yet and not yet verified live on the testbed `192.168.1.15` (FW 2.0.1).

## Identity

| Item                       | Value                        | Source                        |
| -------------------------- | ---------------------------- | ----------------------------- |
| Model ID (`GetDeviceInfo`) | `S3SN-0U53X`                 | KB                            |
| SSID / AP name             | `ShellyPill-XXXXXXXXXXXXXX`  | KB                            |
| mDNS service name          | `shellypill`                 | KB SSID + device `id`         |
| BLE model ID               | `0x1829`                     | KB                            |
| Generation                 | Gen3 (`gen:3`, app `Pill`)   | device / KB                   |
| Power                      | 5 V USB-C, < 1 W, always on  | KB                            |
| Thing type ID              | `shellypluspill`             | user decision 2026-10-04      |

Model ID and mDNS name come from the KB, so they meet the KB-only rule.
Thing type ID `shellypluspill` was chosen by the user (not `shellypill`), following the `shellyplus*` Gen2+ prefix.

Links:
- KB: https://kb.shelly.cloud/knowledge-base/the-pill-by-shelly
- API device page: https://shelly-api-docs.shelly.cloud/gen2/Devices/Gen3/ThePill
- Pill component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Pill
- Voltmeter component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Voltmeter
- Serial / MbRtuClient: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Serial
- Add-ons (KB): `ssr-add-on`, `analog-0-30v-add-on`, `5-terminal-add-on`

## Components

Always present: Sys, WiFi, BLE, Cloud, MQTT, Modbus (TCP server), Pill.
Mode-dependent: Input, Voltmeter, Switch, Temperature, Humidity, Serial, MbRtuClient.
Also: Virtual components, up to 10 Scripts; FW 2.0.1 (2026-09-23) added the Virtual Components manager and BTHome support.

## Pill Component (peripheral mode)

`Pill.GetConfig` / `Pill.SetConfig` / `Pill.GetStatus` (status is always `{}`).

Config: `mode`, `pin0_mode`, `pin1_mode`, `pin2_mode`.

Captured on the real device (FW `2.0.1`, 2026-10-04); each peripheral is a **dynamic component with instance ID 200 + n**:

| `mode`       | Peripheral                             | Components (verified)                             |
| ------------ | -------------------------------------- | ------------------------------------------------- |
| `onewire`    | up to 5× DS18B20                       | `temperature:200..204` (unverified, no probe)     |
| `dht22`      | 1× DHT22                               | `temperature:200`, `humidity:200`                 |
| `analog_in`  | analog 0–2.5 V (0–30 V with add-on)    | `voltmeter:200`                                   |
| `ssr`        | SSR Add-on, 2 channels                 | `switch:200`, `switch:201` (pin0+pin1 `reserved`) |
| `digital_io` | IO per `pinX_mode`                     | pin *n* → `input:20n` or `switch:20n`             |
| `js_uart`    | raw UART for scripts (FW ≥ 2.0.1)      | `serial:0` (not captured)                         |
| `mb_client`  | Modbus RTU client (FW ≥ 2.0.1)         | `serial:0` + `mbrtuclient:0` (not captured)       |

`pinX_mode`: `none` (default), `digital_in` (active LOW), `digital_out`, `reserved` (pin used by the current mode; writes ignored).
`onewire`, `dht22` and `analog_in` reserve pin0; `ssr` reserves pin0 and pin1.
Example: `digital_io` with pins in/out/in gives `input:200`, `switch:201`, `input:202`.

`Pill.SetConfig` applies immediately (`restart_required: false`); components appear and disappear without a reboot.
Supported modes: `Shelly.GetComponents?keys=["pill"]` → `attrs.modes`.

### Critical: peripherals are missing from `Shelly.GetStatus` / `Shelly.GetConfig`

- `Shelly.GetStatus` and `Shelly.GetConfig` (HTTP and WebSocket) return only `ble, bthome, cloud, mqtt, pill, sys, wifi, ws`; the `:20x` components are never included.
- They are listed by `Shelly.GetComponents?dynamic_only=true` (status + config + attrs per entry; result is paginated, so check `total`/`offset`).
- Per-component RPCs work: `Input.GetStatus?id=200`, `Switch.GetStatus?id=201`, `Voltmeter.GetStatus?id=200`, `Switch.Set {id:201,on:true}`.
- WebSocket push works: `Switch.Set` produced `NotifyStatus {"switch:201":{"output":true,"source":"HTTP_in"}}`. A config change produces `NotifyEvent config_changed` + `NotifyStatus sys.cfg_rev`.
- So the binding's GetStatus poll sees nothing from the peripherals: poll them through `Shelly.GetComponents dynamic_only` (as virtual components already do) and route NotifyStatus `*:20x` keys.

### Real payloads

```json
{"key":"temperature:200","status":{"id":200,"tC":null,"tF":null,"errors":["read"]},"config":{"id":200,"name":null,"report_thr_C":0.1,"offset_C":0.0}}
{"key":"humidity:200","status":{"id":200,"rh":null,"errors":["read"]},"config":{"id":200,"name":null,"report_thr":1.0,"offset":0.0}}
{"key":"voltmeter:200","status":{"id":200,"voltage":0.58},"config":{"id":200,"name":null,"report_thr":0.05,"range":0,"xvoltage":{"expr":null,"unit":null}},"attrs":{"max_report_thr":5.0,"min_report_thr":0.05}}
{"key":"switch:200","status":{"id":200,"source":"init","tag":null,"output":false},"config":{"id":200,"name":null,"initial_state":"match_input","auto_on":false,"auto_on_delay":60.0,"auto_off":false,"auto_off_delay":60.0,"counts":{"enable":true}}}
{"key":"input:200","status":{"id":200,"state":false},"config":{"id":200,"name":null,"type":"switch","enable":true,"invert":false}}
```

`Shelly.GetDeviceInfo`: `{"name":"testbed-pill","id":"shellypill-xxxxxxxxxxxx","model":"S3SN-0U53X","gen":3,"ver":"2.0.1","app":"Pill","auth_en":false,"enhanced_security":false}`.
DHT22 without a sensor reports `errors:["read"]` with null values; the existing `hasReadError()` handling covers that.
Switch status has no power metering (no `apower`/`aenergy`).

## Voltmeter specifics

- `config.range`: `0` = 0–2.5 VDC (default), `1` = 0–30 VDC (Analog 0-30V Add-on).
- `status.voltage` (V or `null`), optional `status.xvoltage` (user JS transform, plus `config.xvoltage.unit`), `errors`: `out_of_range`, `read`.
- Events `voltmeter.change` (when the change exceeds `report_thr`) and `voltmeter.measurement` (every 60 s).

## Add-ons (no model IDs; passive accessories)

| Add-on              | Purpose                                         | Pill mode              |
| ------------------- | ----------------------------------------------- | ---------------------- |
| 5-Terminal Add-on   | screw terminals IO1 (sensor/analog/IO), IO2, IO3 | any                   |
| SSR Add-on          | 2× solid-state relay, 30 V⎓ / 300 mA, via 5-T   | `ssr`                  |
| Analog 0-30V Add-on | analog 0–30 V, ±(2 % + 5d), via 5-T             | `analog_in`, range `1` |
| RS485 / Modbus      | Modbus RTU client                               | `mb_client`            |

The binding cannot detect add-ons; it only sees the resulting components.

## Binding fit

Closest existing device: **Plus Uni** (`shellyplusuni`, `GROUP_UNI_THING_TYPES`): relays + `sensors` group, `isSensor` via `isUNI`.
Reusable code: `Shelly2ApiClient.updateAddonStatus()` maps `temperature:100..104`, `humidity:100`, `voltmeter:100`, `input:100` → `sensors#temperature1..5`, `humidity`, `voltage`, `digitalInput`.
The Pill uses `:200` instead, so generalise that mapping to a base ID (100 for the add-on, 200 for the Pill) rather than duplicating it.
Virtual-component polling (`Shelly.GetComponents dynamic_only`, `devices/vcomponents.md`) is the model for fetching Pill peripheral state, because `Shelly.GetStatus` omits it.

Pitfalls:
- The mode can change while the thing is online, so channels must follow the current component set: re-run init or `changeThingType` on a component-set change (compare with how relay/roller mode changes are handled, `architecture.md §Discovery`).
- `isSensor` must not imply a battery device: the Pill is always on, so `alwaysOn = true`.
- `voltmeter:0..3` DTO fields already exist for the CB breakers (`updateBreakerStatus`); don't route Pill voltmeter data through the breaker path.
- Leave `js_uart` and `mb_client` out of scope (they are for scripts and Modbus; no channels).

## Implementation (2026-10-04)

- `ShellyDevices`: `SHELLYDT_PILL`, `THING_TYPE_SHELLYPLUSPILL`; service names `shellypill` and `shellypluspill` (the thing-type id must also resolve as a service name, `ShellyThingCreatorTest.getThingUIDReturnsThingTypeMatchingServiceName`). Handler is `ShellyRelayHandler`; `profile.isPill`, not `isSensor`.
- `ShellyPillJsonDTO` (`api2/dto`): `Shelly.GetComponents` params/result. `Shelly2ApiClient.getPillComponents()` paginates it and rebuilds `Shelly2DeviceStatusResult`/`Shelly2GetConfigResult` from the component keys, so the existing `switch:20x`/`input:20x`/`temperature:20x` DTO fields are filled by Gson.
- `Shelly2PillMapper`: switches keep id 200+n in slot `switchN` (relays are looked up by id); inputs are compacted into `input0..2` with id = position (inputs are index-based; `onNotifyEvent` remaps the event id the same way); sensors go to the add-on slots (`temperature100..104`, `humidity100`, `voltmeter100`) and reuse `updateAddonStatus`.
- Status of a switch/input not in the configured id lists is skipped: `refreshStatus` calls `getStatus()` before `getProfile(refresh)`, so after a mode change the old profile would otherwise throw "Update for invalid relay index".
- Channels follow the mode: `ShellyRelayHandler.updateDeviceStatus` → `reconcilePillChannels` adds `ShellyChannelDefinitions.createPillChannels()` via the unguarded `updateThingChannels` and removes stale `relay*`/`sensors#` channels via `getObsoletePillChannelIds` + `removeChannels`. Don't touch `channelsCreated`/`reinitializeThing` semantics for this; that changes all devices.
- `getInputSuffix`: Pill without relays suffixes inputs with idx when `numInputs >= 2`.
- Thing XML: groups `relay`, `relay1..3`, `sensors` (`externalSensors`), `device`; config `relay-gen2`.

## Channel Derivation (2026-10-04)

- Derive Pill channels from `profile.pillComponents` (sorted config keys from `Shelly.GetComponents`), never from status values, because a failed DHT22/DS18B20 reading would otherwise remove the sensor channels on the next reconcile.
- Build component keys with `Shelly2PillMapper.getComponentKey(SHELLY2_PILL_KEY_*, index)`; the user rejects hard-coded `"switch:201"`-style literals and bare `200+n` ids, also in tests.
- `resetPillStatus()` in `initProfile` clears relays/inputs/ext* because the regular init only resets on count changes.
- `onNotifyEvent` skips events of inputs missing from `pillComponents` (index -1 would pass the `id < numInputs` guard).

## Tester Feedback Fixes (2026-10-09, #21874)

- Groups are pin-aligned: `getControlGroup`/`getInputGroup` resolve position → pin via `Shelly2PillMapper.getPin`, so switch/input 20n lands in `relay(n+1)` (labels "I/O N"); there is no bare `relay` group, even with a single output. Commands map back with `profile.getPillRelayIdx(pin)` (pin → position in settings.relays) — a pin without a switch returns -1 and the command is dropped.
- Input type `switch` sends no NotifyEvent push events (only webhooks toggle_on/off); only `button` emits btn_down/up and *_push. Create button/lastEvent/eventCount channels only when `inButtonMode(i)`; button type comes from `settings.inputs`, not the relay.
- Sensor read error (`errors:["read"]`) sets the channel UNDEF (Pill only — add-ons keep their channels removed by the poll path instead); lastUpdate is written only when a sensor value changed, because NotifyStatus carries changes.
- NotifyStatus is partial: merge temperature100..104 into the existing `extTemperature`, never clear the slots that are absent.

**Sensor unplug detection (2026-10-17):** unplugging a Pill sensor sends no `errors:["read"]` status; the device sends `NotifyEvent` `sys`/`component_removed` with `target: "temperature:20x"` and drops the component from `Shelly.GetStatus`. `errors:["read"]` arrives only on re-plug, together with `component_added`. Handled via `SHELLY2_EVENT_COMPONENT_REMOVED` → `Shelly2ApiClient.updatePillSensorRemoved(target)`, which clears the cached `profile.status.ext*` sensor (otherwise the next poll rewrites the stale value after the dedup cache holds UNDEF) and sets the channel UNDEF.

**Sensor re-plug (2026-12-30, #21874):** if the I/O mode changed while the sensors were unplugged, `profile.pillComponents` no longer holds their keys, so the re-plugged sensor got values but no channel. `component_added` and a status containing keys missing from `pillComponents` now request a settings refresh, which recreates the channels (`Shelly2ApiRpcPillTest`).
