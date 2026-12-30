# Gen4 API — Schema Deltas vs Gen2/3

<!-- KEYWORDS: Gen4 JSON sample, matter field, S4SW, S4SN, Presence Gen4 JSON, Shelly.GetConfig presence, Shelly.GetStatus presence, illuminance dark_thr, presencezone -->

Gen4 devices use the identical RPC protocol and `Shelly2ApiJsonDTO`/`ShellyPresenceJsonDTO` as
Gen2/3 — see [`gen2.md`](gen2.md) for the general component samples. This file documents what's
different about Gen4 captures, plus a full annotated Presence sensor sample. MAC addresses are
`1234XXXXXXXX`, IPs are mapped into `172.16.x.y`, device names are genericized.

## New field: `matter` in `/shelly`

```json
{
  "name": "Test - Shelly 1 G4",
  "id": "shelly1g4-XXXXXX",
  "mac":"1234XXXXXXXX",
  "slot": 0,
  "model": "S4SW-001X16EU",
  "gen": 4,
  "fw_id": "20250214-121709/1.5.99-g4prod1-gc32c24b",
  "ver": "1.5.99-g4prod1",
  "app": "S1G4",
  "auth_en": false,
  "auth_domain": null,
  "matter": true
}
```

`matter` (boolean, Matter-over-Thread/WiFi support) is new to Gen4 and absent from Gen2/3
`/shelly`. Model IDs shift prefix again: Gen4 uses `S4SW-*`/`S4SN-*`/… (vs Gen3's `S3SW-*`).

## Shelly Presence (Gen4, mmWave) — full envelope

This is the device family behind `ShellyPresenceJsonDTO` (`Shelly2DevConfigPresence`,
`Shelly2StatusPresence`) — see `devices/presence.md` for the handler/channel side. The samples
below are reformatted for readability from a raw capture; content is otherwise unchanged.

### `/shelly`

```json
{
  "name": "Shelly Presence",
  "id": "shellypresence-XXXXXX",
  "mac": "1234XXXXXXXX",
  "slot": 1,
  "model": "S4SN-0U61X",
  "gen": 4,
  "fw_id": "20260429-095812/g00978d4",
  "ver": "2.0.0-beta1presence0",
  "app": "PresenceG4",
  "auth_en": false,
  "auth_domain": null,
  "matter": false,
  "provision": "complete",
  "enhanced_security": false
}
```

### `Shelly.GetConfig` (relevant components only)

```json
{
  "illuminance:0": {"id": 0, "name": null, "dark_thr": 10, "bright_thr": 50},
  "matter": {"enable": false, "presence": {"zones": 1}},
  "presence": {
    "enable": true, "zmin": 0.00, "zmax": 3.00,
    "sensor": {
      "flipped": false, "height": 2.00, "tilt": 15.00, "points": 40,
      "velocity": 0.01, "snr": 50, "max_velocity": 20.00,
      "position": "center", "power": "high", "sensitivity": "medium",
      "state": {"det_act_thr": 3, "det_free_thr": 3, "act_free_thr": 12, "stat_free_thr": 50, "sleep_free_thr": 100}
    },
    "ui": {"imperial": false},
    "blind": [],
    "leds": {"brightness": 20.00, "night_mode": {"enable": false, "brightness": 20.00, "active_between": []}},
    "main_zone": "presencezone:200"
  },
  "sys": {
    "device": {"name": "Shelly Presence", "mac": "1234XXXXXXXX", "discoverable": true, "eco_mode": false},
    "location": {"tz": "Europe/Berlin", "lat": 0.000000, "lon": 0.000000},
    "cfg_rev": 15
  },
  "wifi": {
    "ap": {"ssid": "ShellyPresence-XXXXXX", "enable": false},
    "sta": {"ssid": "MyWiFi", "enable": true, "ipv4mode": "dhcp"}
  }
}
```

### `Shelly.GetStatus` (relevant components only)

```json
{
  "illuminance:0": {"id": 0, "illumination": "dark"},
  "matter": {"num_fabrics": 0, "commissionable": false},
  "presence": {"sensor_ver": null},
  "sys": {
    "mac": "1234XXXXXXXX", "uptime": 182, "cfg_rev": 15,
    "alt": {
      "PresenceG4ZB": {
        "name": "Shelly Presence Gen4", "desc": "Presence Gen4 withZigbee",
        "beta": {"version": "2.0.1-beta1"}, "stable": {"version": "2.0.0"}
      }
    }
  },
  "wifi": {"sta_ip": "192.168.1.14", "status": "gotip", "ssid": "MyWiFi", "channel": 6, "rssi": -53}
}
```

### `Presence.GetConfig` (the `presence` block in isolation, same content as above)

Field notes:

- `main_zone: "presencezone:200"` is the pointer to the device's primary/default detection zone
  component — zone-specific config/status (per-zone `enable`/geometry/occupancy) lives under its
  own `presencezone:N` component, not inlined into `presence` itself.
- `sensor.*` (`height`, `tilt`, `position`, `power`, `sensitivity`, `points`, `snr`, `velocity`
  thresholds) are mmWave radar tuning parameters — physical mount height/tilt plus detection
  sensitivity — configured once at install time, not polled per update.
- `sensor.state.*_thr` (`det_act_thr`, `det_free_thr`, `act_free_thr`, `stat_free_thr`,
  `sleep_free_thr`) are debounce/hysteresis thresholds (frame counts) the firmware uses internally
  to transition between detection states — informational for the binding, not something it needs
  to replicate client-side.
- `illuminance:0` uses the same `dark_thr`/`bright_thr`/`illumination` shape as the Wall Display's
  `illuminance:0` (see [`gen2.md`](gen2.md)) — this is where the illumination-gating logic reads
  from (`illumination: "dark"` in this capture).
- `matter` here is the device's Matter *pairing* state (`presence.zones` = how many zones are
  exposed as separate Matter occupancy sensors, `num_fabrics`/`commissionable` = live pairing
  status) — distinct from the top-level `/shelly.matter` capability flag.
- `sys.alt.PresenceG4ZB` is an alternate-firmware-variant descriptor (a Zigbee-capable build of
  the same device) — present because this device model ships both WiFi-only and WiFi+Zigbee
  firmware variants; `available_updates` and `alt` together describe what else this specific unit
  could be flashed to.

**Data quality note (Presence/mmWave sensor devices, general):** the source capture this section
was drawn from used unfenced, hard line-wrapped JSON (auto-wrapped by whatever editor pasted it),
which had split several tokens — including a MAC address and the device's real GPS
`lat`/`lon` — across line boundaries in a way that defeated a first-pass regex-based redaction.
When curating any future raw capture for this skill, verify de-wrapped/joined text before
scanning it for sensitive fields, not just the as-pasted text.

## Data Quality Summary

No Gen4-specific data-quality issues beyond the note above (an artifact of how the source notes
were pasted, not of the device/protocol itself) and the general Gen2+ notes in
[`gen2.md`](gen2.md).
