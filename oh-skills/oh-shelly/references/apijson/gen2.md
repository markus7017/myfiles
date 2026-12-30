# Gen2/3/4 RPC API — Representative JSON Samples

<!-- KEYWORDS: Gen2 JSON sample, Shelly.GetConfig, Shelly.GetStatus, /shelly, switch:N, input:N, em:N, devicepower:N, humidity:N, temperature:N, illuminance:N, smoke:N, sys status, Wall Display schema, 3EM em status, media component, media:0, relay_in_thermostat, sensor_in_thermostat, external sensor battery -->

Curated, anonymized excerpts from real Gen2 RPC captures (Plus/Pro series). For the conceptual
protocol overview (`Shelly2ApiJsonDTO` structure, `initProfile()`, `numMeters` resolution,
NotifyEvent handling) see [`api-gen2.md`](../api-gen2.md) — this file is the raw-shape companion
to it. Everything below applies equally to Gen3/Gen4 unless noted in [`gen3.md`](gen3.md) /
[`gen4.md`](gen4.md), since they share the same RPC protocol and `Shelly2ApiJsonDTO`. MAC
addresses are `1234XXXXXXXX`, IPs are mapped into `172.16.x.y`, SSIDs are `SSID`/`MyWiFi`.

## Device identity — `/shelly` (Shelly Plus 1)

```json
{
  "name": "Test - Shelly Plus 1",
  "id": "shellyplus1-XXXXXX",
  "mac":"1234XXXXXXXX",
  "model": "SNSW-001X16EU",
  "gen": 2,
  "fw_id": "20220302-145102/0.10.0-beta6-g15be642",
  "ver": "0.10.0-beta6",
  "app": "Plus1",
  "auth_en": false,
  "auth_domain": null
}
```

`model` drives `ShellyDeviceProfile`/thing-type resolution (`SHELLYDT_*`); `app` is the
human-facing component family name used e.g. by mDNS. `id` carries the mDNS/RPC-source device id
(`<app-slug>-<mac-suffix>`), which is why `Shelly2ApiRpc` matches inbound `src` against it for
NotifyEvent routing.

## Switch component — `Shelly.GetStatus` (Shelly Plus 1)

```json
{
  "id": 1, "src": "shellyplus1-XXXXXX",
  "result": {
    "ble": {}, "cloud": {"connected": true},
    "input:0": {"id": 0, "state": false},
    "mqtt": {"connected": false},
    "switch:0": {
      "id": 0, "source": "init", "output": false,
      "temperature": {"tC": 47.1, "tF": 116.9}
    },
    "sys": {
      "mac":"1234XXXXXXXX", "restart_required": false, "time": "12:18", "unixtime": 1646306284,
      "uptime": 290, "ram_size": 254956, "ram_free": 155244, "fs_size": 458752, "fs_free": 225280,
      "cfg_rev": 1, "available_updates": {"stable": {"version": "0.9.3"}}
    },
    "wifi": {"sta_ip": "192.168.1.2", "status": "got ip", "ssid": "SSID", "rssi": -64}
  }
}
```

Component-keyed status (`switch:0`, `input:0`, …) is the defining Gen2+ shape — contrast with
Gen1's flat `relays[]`/`inputs[]` arrays. `switch:N.output` → relay `OutputSwitch` channel,
`switch:N.temperature.tC` → device internal temp channel, `switch:N.source` explains *why* the
last state change happened (`"init"`, `"button"`, `"WS_in"`, `"loopback"`, …) and feeds event
attribution, not just the raw boolean. `sys.cfg_rev` is the config-revision counter used to detect
out-of-band config changes (app/cloud edits) between polls.

## 3-phase meter component — `em:0` (Shelly Pro 3EM)

```json
{
  "em:0": {
    "id": 0,
    "a_current": 0.027, "a_voltage": 0.1, "a_act_power": -0.0, "a_aprt_power": 0.0, "a_pf": 1.0,
    "b_current": 0.028, "b_voltage": 0.1, "b_act_power": -0.0, "b_aprt_power": 0.0, "b_pf": 1.0,
    "c_current": 0.028, "c_voltage": 233.6, "c_act_power": 0.7, "c_aprt_power": 6.6, "c_pf": 1.0,
    "n_current": null
  },
  "emdata:0": {"id": 0}
}
```

`a_`/`b_`/`c_` prefixes are the per-phase field convention (vs Gen1 3EM's `emeters[]` array of 3
objects with unprefixed field names) — `updateEmPhase()` demultiplexes these into the same
per-phase channels Gen1 uses. `emdata:0` (separate component) carries the accumulated
energy/`total_act_energy` counters, not `em:0` itself — a poll of `em:0` alone gives instantaneous
power only.

**Data quality note (3-phase meter devices, general):** this capture has phases A and B pinned
near-zero (`~0.03 A`, `~0.1 V`) while only phase C carries real voltage/current — i.e. only one CT
clamp/phase was actually wired during capture. Same caveat as the Gen1 3EM: don't read a
near-zero phase pair as a parsing bug when reviewing field logs.

## Battery/sleepy sensor devices — `Shelly.GetStatus` (Shelly Plus H&T)

fw 0.10:
```json
{
  "devicepower:0": {"id": 0, "battery": {"V": 6.08, "percent": 89}, "external": {"present": false}},
  "humidity:0": {"id": 0, "rh": 43.2},
  "temperature:0": {"id": 0, "tC": 26.4, "tF": 79.5},
  "sys": {
    "mac":"1234XXXXXXXX", "uptime": 67, "cfg_rev": 10,
    "wakeup_reason": {"boot": "deepsleep_wake", "cause": "button"}
  }
}
```

fw 0.11beta3 (same device, later firmware):
```json
{
  "devicepower:0": {"id": 0, "battery": {"V": 6.18, "percent": 100}, "external": {"present": false}},
  "humidity:0": {"id": 0, "rh": 42.0},
  "temperature:0": {"id": 0, "tC": 27.8, "tF": 82.0},
  "sys": {
    "mac":"1234XXXXXXXX", "uptime": 19, "cfg_rev": 9, "kvs_rev": 0, "webhook_rev": 0,
    "wakeup_reason": {"boot": "deepsleep_wake", "cause": "button"}, "wakeup_period": 43200
  },
  "ws": {"connected": true}
}
```

`devicepower:N.battery.percent`/`.V` → `CHANNEL_SENSOR_BAT_LEVEL` (+ voltage), `humidity:N.rh` →
`CHANNEL_SENSOR_HUM`, `temperature:N.tC` → `CHANNEL_SENSOR_TEMP`. `sys.wakeup_reason.cause`
(`"button"`/`"periodic"`/`"USB_power_on"`/…) is the Gen2+ equivalent of Gen1's `act_reasons` — the
reason this particular sleepy-device wakeup happened.

**Data quality note (battery/sleepy sensor devices, general):** compare the two captures above —
`kvs_rev`, `webhook_rev`, `wakeup_period`, and the `ws` component all appeared only in the later
firmware. This is the same schema-drift pattern as Gen1's battery devices: treat newly-appearing
optional `sys`/top-level fields on these devices as additive, not something every firmware/device
combination will carry.

## Smoke detector — `Shelly.GetStatus` (Shelly Plus Smoke, battery)

```json
{
  "devicepower:0": {"id": 0, "battery": {"V": 3.0, "percent": 100}},
  "smoke:0": {"id": 0, "alarm": false, "mute": false},
  "sys": {
    "wakeup_reason": {"boot": "poweron", "cause": "setup"}, "wakeup_period": 86400
  }
}
```

`smoke:N.alarm` → `CHANNEL_SENSOR_SMOKE`, `smoke:N.mute` → `CHANNEL_SENSOR_MUTE`.

## Wall Display — `/shelly` (schema anomaly)

```json
{
  "id": "ShellyWallDisplay-XXXXXX",
  "mac":"1234XXXXXXXX",
  "model": "SAWD-0A1XX10EU1",
  "gen": 2, "app": "WallDisplay", "ver": "2.0.0",
  "uptime": 538423, "app_uptime": 538321,
  "cfg_rev": 106, "schedule_rev": 0, "webhook_rev": 0,
  "platform": "vXD110001", "serial": "REDACTED", "batch_id": "38467", "batch_date": 230503,
  "unixtime": 1721726817,
  "relay_in_thermostat": true, "sensor_in_thermostat": false
}
```

...and its `Shelly.GetStatus.sys` block repeats the *entire* `/shelly` identity payload
(`id`/`model`/`fw_id`/`platform`/`serial`/`batch_id`/…) instead of the minimal
`mac`/`restart_required`/`time`/`ram_*`/`cfg_rev` shape every other Gen2/3/4 device's `sys` uses.

**Data quality note (Wall Display, general — flag as an outlier, not a bug):** Wall Display is the
one Gen2 device whose `/shelly` and `sys` responses are unusually rich/flat relative to every
other Gen2/3/4 device sampled — `uptime`, `app_uptime`, `cfg_rev`, `batch_id`, `serial`,
`platform` all sit at the top level of `/shelly` (most devices keep `/shelly` to the 9-field
identity shape shown in the "Device identity" sample above, deferring everything else to
`Shelly.GetConfig`/`GetStatus`). If a schema check assumes a lean `/shelly`, this device will
look "wrong" even though the data itself is correct — it's genuinely a richer payload, not a
malformed one.

## Illuminance component — `illuminance:0` (Wall Display)

```json
{
  "illuminance:0": {"id": 0, "lux": 150, "illumination": "twilight"}
}
```

`lux` → `CHANNEL_SENSOR_LUX`; `illumination` is a qualitative bucket (`"dark"`/`"twilight"`/`"bright"`)
alongside the numeric value — both are exposed as separate channels rather than deriving one from
the other client-side.

## Media + external battery — `Shelly.GetStatus` (Wall Display, firmware 2.7.4)

Real device dump from alaub81 (issue #17714, 2026-09-01), while paused — relevant keys only:

```json
{
  "sys": {
    "...": "...",
    "relay_in_thermostat": false, "relays_in_thermostat": [],
    "sensor_in_thermostat": false
  },
  "media": {
    "playback": {
      "enable": false, "buffering": false, "volume": 6,
      "media_type": "RADIO",
      "media_meta": {"title": "Radio Regenbogen 2", "thumb": "https://..."}
    },
    "total_size": 3885854, "total_size_h": "3.706 MB",
    "item_counts": {"audio": 0, "alert": 0, "ringtone": 10, "photo": 0, "video": 0}
  },
  "devicepower:0": {"id": 0, "external": {"present": true}},
  "devicepower:1": {"id": 1, "device": "XB61819872196631", "battery": {"percent": 99}}
}
```

Two schema points confirmed against this real dump (both were bugs, now fixed):

- **`relay_in_thermostat`/`sensor_in_thermostat` live nested inside `sys`**, not at the top level
  of the `Shelly.GetStatus` result — despite the `/shelly` sample above showing them top-level on
  that (different) endpoint. `Shelly2DeviceStatusSys` (nested) is the correct DTO home; a top-level
  field on `Shelly2DeviceStatusResult` silently stayed unmapped.
- **`media` is a singleton component** — the key is `"media"`, not `"media:0"` — confirmed on this
  firmware. `ShellyMediaJsonDTO`'s `@SerializedName(value = "media", alternate = {"media:0"})`
  accepts both spellings since other firmware/doc samples use the indexed form.
- **`devicepower:0` is the display's own internal power (mains-detect only, no `battery` block)**;
  `devicepower:1` is the attached H&T sensor's battery, mapped to `ShellyStatusSensor.bat1` and
  the `sensors#batteryLevel`/`lowBattery` channels. The channels are (re-)created on every status
  poll, not just at Thing-creation, since the sensor can be paired after the Thing already exists.

## Full config/status pair — Wall Display (fw 2.7.4, media idle, thermostat disabled)

Real device dump (markus7017, 2026-09-18, PR #21653) — `Shelly.GetConfig` and `Shelly.GetStatus` for
the same device class (model `SAWD-0A1XX10EU1`); unlike the `alaub81` dump above, this pair shows the
**config** side, which the other sample didn't cover.

`Shelly.GetConfig`:
```json
{
  "ble": {"observer": {"enable": true}, "enable": true, "rpc": {"enable": false}},
  "wifi": {"sta": {"enable": true, "ipv4mode": "dhcp", "ssid": "SSID", "is_open": false, "ip": "", "netmask": "", "gw": "", "nameserver": ""}},
  "switch:0": {"initial_state": "restore_last", "id": 0, "auto_off": false, "auto_on_delay": 0, "in_mode": "detached", "name": null},
  "input:0": {"type": "disabled", "id": 0, "invert": false, "factory_reset": true, "name": null, "enable": true},
  "temperature:0": {"id": 0, "report_thr_C": 1, "offset_C": 0, "name": null},
  "humidity:0": {"id": 0, "report_thr": 1, "offset": 0, "name": null},
  "illuminance:0": {"dark_thr": "1", "id": 0, "bright_thr": "20", "name": null},
  "ui": {
    "brightness": {"auto": true, "level": 1, "min_level": 1, "auto_off": {"enable": false, "by_lux": false, "timeout": 0}, "auto_dim": {"enable": true, "timeout": 30}},
    "lock_type": "none", "disable_gestures_when_locked": false, "use_F": false,
    "screen_saver": {"enable": true, "timeout": 60, "priority_element": "TEMPERATURE"},
    "relay_state_overlay": {"enable": true, "always_visible": false}
  },
  "sys": {
    "location": {"tz": "Europe/Berlin", "lat": 0.000000, "lon": 0.000000},
    "cfg_rev": 203,
    "device": {"fw_id": "20260803-150127/2.7.4-b7b6bc07", "mac": "1234XXXXXXXX", "discoverable": false, "name": null},
    "sntp": {"server": "time.google.com"},
    "debug": {"websocket": {"enable": true}, "mqtt": {"enable": false}, "logs": {"Generic": true, "...": "... (one bool per subsystem)"}},
    "ext_sensor_id": "XBXXXXXXXXXXXX",
    "media_player_enabled": true,
    "tzdata": "2026a", "icu_version": "2016f",
    "ui_data": {"device_revision": "1-161"}
  },
  "cloud": {"enable": true, "server": "shelly-70-eu.shelly.cloud:6022/jrpc"},
  "mqtt": {
    "enable": true, "client_id": "shelly-wd-XXXXXX", "topic_prefix": "shelly/shelly-wd-XXXXXX",
    "user": "REDACTED", "server": "REDACTED", "status_ntf": true, "rpc_ntf": true, "debug": false,
    "use_v5": false, "enable_rpc": true, "enable_control": true, "pass": "REDACTED"
  },
  "ws": {"enable": false, "ssl_ca": "ca.pem"},
  "media": {"rev": 0}
}
```

`Shelly.GetStatus` (same device class, separate capture — note the differing MAC/serial: field
reports vary between individual units of the same model, which is expected):

```json
{
  "ble": {"mac": "00:00:XX:XX:XX:XX"},
  "cloud": {"connected": true},
  "mqtt": {"connected": true},
  "temperature:0": {"id": 0, "tC": 23.7, "tF": 75},
  "humidity:0": {"id": 0, "rh": 59},
  "illuminance:0": {"id": 0, "lux": 5, "illumination": "twilight"},
  "switch:0": {"id": 0, "output": false, "source": "RPC Set"},
  "input:0": {"id": 0, "state": false},
  "sys": {
    "id": "ShellyWallDisplay-1234XXXXXXXX", "mac": "1234XXXXXXXX", "model": "SAWD-0A1XX10EU1", "gen": 2,
    "fw_id": "20260803-150127/2.7.4-b7b6bc07", "ver": "2.7.4", "app": "WallDisplay", "auth_en": false,
    "uptime": 1903308, "app_uptime": 1903240, "ram_size": 134217728, "ram_free": 47032488,
    "fs_size": 5009186816, "fs_free": 4553719808, "discoverable": false, "cfg_rev": 39,
    "schedule_rev": 0, "webhook_rev": 0, "virtual_rev": 0, "kvs_rev": 0, "platform": "vXD10000M",
    "serial": "REDACTED", "batch_id": "3aa63", "batch_date": 240227, "available_updates": {},
    "restart_required": false, "unixtime": 1789413233, "relay_in_thermostat": false,
    "relays_in_thermostat": [], "sensor_in_thermostat": false, "awaiting_auth_code": false,
    "ch": ["switch:0"]
  },
  "wifi": {"sta_ip": "192.168.1.2", "status": "got ip", "mac": "1234XXXXXXXX", "ssid": "SSID", "rssi": -58, "netmask": "255.255.255.0", "gw": "192.168.1.1", "nameserver": "192.168.1.1"},
  "media": {
    "playback": {"enable": false, "buffering": false, "volume": 5},
    "total_size": 3885854, "total_size_h": "3.706 MB",
    "item_counts": {"audio": 0, "alert": 0, "ringtone": 10, "photo": 0, "video": 0}
  },
  "devicepower:0": {"id": 0, "external": {"present": true}},
  "devicepower:1": {"id": 1, "device": "XBXXXXXXXXXXXX", "battery": {"percent": 94}}
}
```

New details confirmed by this pair (not covered by the `alaub81` dump above):

- **`Shelly.GetConfig`'s `media` is always the bare singleton `{"rev": 0}`** — there is no
  `playback`-shaped config, confirming `playback` is status-only, never config. This is why
  `Shelly2DeviceStatusMedia.playback` models presence/absence on the *status* side only.
- **`sys.media_player_enabled` (GetConfig) is `true` here while `media.playback.enable` (GetStatus)
  is `false`** — these are two different, unrelated flags (device-level media-player feature toggle
  vs. current playback state), neither of which reflects the Shelly App/Cloud "Media Player"
  enable/disable toggle discussed in the PR (see the `alaub81` dump above) — reinforces that no
  config field can be used to gate channel creation on that toggle.
- **`sys.ch` (GetStatus, e.g. `["switch:0"]`)** — a components-with-active-channel-id list not seen
  on other Gen2/3/4 device dumps in this file; not currently consumed by the binding.
- **`ui` block (GetConfig)** — brightness/auto-dim/screen-saver/lock/relay-state-overlay display
  settings, unique to Wall Display's touchscreen; not mapped to channels (display-firmware-side
  config only).
- **GetConfig and GetStatus MAC/serial values differ between captures** even for the same model —
  expected, they're different physical units; don't treat a MAC/serial mismatch between a
  GetConfig and GetStatus sample in this file as a data-integrity bug.

## BLU Gateway component keys (Gen2 API, on a BLU Gateway G3 device)

The BLU Gateway exposes `blugw`/`bthome`/`bthomedevice:N`/`bthomesensor:N`/`blutrv:N` components
over the same Gen2 RPC surface — see [`gen3.md`](gen3.md) (full BLU Gateway envelope) and
[`api-blu.md`](../api-blu.md) for the DTO/handler side.

## Virtual Components — `Shelly.GetComponents` (Pro Dimmer 2PM, fw 2.0.0-beta2)

Real device dump (markus7017, 2026-09-28, testbed `shellyprodm2pm-1234XXXXXXXX`, fw
`20260518-122933/2.0.0-beta2-gfc0edf7`). Device has several Virtual Components configured, some
grouped, some not, some carrying extended attributes (unit/min/max). See
[`devices/vcomponents.md`](../devices/vcomponents.md) for the DTO/handler side.

`Shelly.GetConfig` (relevant keys only — `light:0`/`light:1`/`eth`/`wifi`/`mqtt`/`knx`/`ble` sections
omitted, they follow the standard shapes shown elsewhere in this file):

```json
{
  "sys": {
    "device": {
      "name": "testbed-prodimmer2pm", "mac": "1234XXXXXXXX",
      "fw_id": "20260518-122933/2.0.0-beta2-gfc0edf7", "discoverable": true,
      "eco_mode": false, "addon_type": null, "tls_check_cert_validity_time": true,
      "enhanced_security": false
    },
    "location": {"tz": "Europe/Berlin", "lat": 0.000000, "lon": 0.000000},
    "cfg_rev": 21
  }
}
```

`Shelly.GetComponents` (dynamic Virtual Components only, paginated — `total: 21`, `offset: 0`, this
capture only shows the **first page**, 14 of 21 entries; the binding didn't originally read
subsequent pages, fixed by the "Read all pages of the Virtual Components list" commit on this
branch):

```json
{
  "components": [
    {"key": "button:200", "status": {}, "config": {
      "id": 200, "name": "IchEinButton",
      "meta": {"ui": {"view": "button", "icon": null}},
      "owner": "", "access": "*"
    }},
    {"key": "enum:200", "status": {"value": "red", "source": "", "last_update_ts": 0}, "config": {
      "id": 200, "name": "IchEinEnum", "options": ["red", "type"],
      "meta": {"ui": {
        "view": "dropdown", "titles": {"red": "rote Suppe", "type": "Haus"},
        "icon": "", "images": {"red": null, "type": null}
      }},
      "persisted": true, "default_value": "red", "owner": "", "access": "*"
    }},
    {"key": "group:200", "status": {
      "value": ["text:200", "enum:200"], "source": "rpc", "last_update_ts": 1790594228
    }, "config": {
      "id": 200, "name": "Virtual1", "meta": {"ui": {"icon": null}}, "owner": "", "access": "*"
    }},
    {"key": "group:201", "status": {
      "value": ["enum:200", "number:200"], "source": "rpc", "last_update_ts": 1790594285
    }, "config": {
      "id": 201, "name": "VirtualGroup2", "meta": {"ui": {"icon": null}}, "owner": "", "access": "*"
    }}
  ],
  "cfg_rev": 21, "offset": 0, "total": 21
}
```

Key points confirmed by this capture:

- **`enum:200` is a member of both `group:200` and `group:201` simultaneously** — its id appears in
  both groups' `status.value` membership arrays. This is the real-world case that drove
  `getVirtualComponentChannelGroups()` to return **all** matching `vgroup<cid>` memberships instead
  of just the first one — on the OH side, `enum:200` gets duplicated as both `vgroup200#enum200` and
  `vgroup201#enum200`.
- **A `group:<cid>`'s membership list (`status.value`) can reference a component id
  (`number:200`) that isn't itself present in this same page** of the `Shelly.GetComponents`
  response — another symptom of the pagination gap above, not a dangling reference.
- **`enum:200.config.meta.ui.titles`** maps each raw option value to a display string
  (`"red"` → `"rote Suppe"`, `"type"` → `"Haus"`) — this is the source of the per-option label used
  when building `StateOption`s for the `vcompEnum` channel, distinct from the raw `options` array
  used as the option *values*.
- This capture doesn't include a `number:200`/`text:200` component entry (truncated by the
  pagination gap), so it doesn't itself demonstrate `meta.ui.unit`/`meta.ui.step`/`min`/`max` — see
  `devices/vcomponents.md` for those fields' verified shape from `Number.GetConfig`.

## Data Quality Summary

- **Battery/sleepy sensor devices** (H&T, Smoke, other `devicepower:N`-carrying devices): optional
  `sys` fields (`kvs_rev`, `webhook_rev`, `wakeup_period`, `ws`) appear only in newer firmware —
  treat as additive schema drift, not malformed data.
- **3-phase meter devices** (Pro 3EM and other `em:N` devices): single- or double-phase-only
  captures (near-zero voltage/current on unconnected phases) are common in the field.
- **Wall Display**: its `/shelly` and `sys` payloads are structurally richer/flatter than every
  other Gen2/3/4 device — a deliberate device-specific difference, not a capture error.
- **Wall Display `media`/`sys.media_player_enabled`**: `GetConfig`'s `media` is always the bare
  `{"rev": 0}` singleton (no config-side `playback` shape) and `sys.media_player_enabled` doesn't
  track the Shelly App/Cloud "Media Player" toggle — don't use either field to gate channel
  creation on that toggle.
- **Virtual Components (`Shelly.GetComponents`)**: the response is paginated (`offset`/`total`); a
  single-page capture can show a `group:<cid>` referencing a member id not present on that same
  page — always read all pages before concluding a referenced component is missing.
