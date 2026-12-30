# Gen1 API — Representative JSON Samples

<!-- KEYWORDS: Gen1 JSON sample, /status, /settings, /shelly, blk, sen, CoIoT description, ShellySettingsStatus, ShellySettingsRelay, ShellySettingsEMeter, relay status, roller status, EM status, RGBW2 status, H&T status, TRV status -->

Curated, anonymized excerpts from real Gen1 device captures, kept only where they show a
DTO/channel-relevant shape. For the conceptual protocol overview (endpoints, DTO structure,
CoIoT, meter units) see [`api-gen1.md`](../api-gen1.md) — this file is the raw-shape companion
to it. MAC addresses are `1234XXXXXXXX`, IPs are mapped into `172.16.x.y`, SSIDs are `MyWiFi`.

## Relay device — `/status/relay/0` (Shelly1)

```json
{
  "wifi_sta": {"connected":true,"ssid":"MyWiFi","ip":"192.168.1.10","rssi":-70},
  "cloud": {"enabled":false,"connected":false},
  "mqtt": {"connected":true},
  "time":"15:36","serial":1,"has_update":false,"mac":"1234XXXXXXXX",
  "relays": [{"ison":false,"has_timer":false}],
  "meters": [{"power":0.00,"is_valid":"true"}],
  "update": {"status":"idle","has_update":false,"new_version":"...","old_version":"..."},
  "ram_total":51104,"ram_free":40356,"fs_size":233681,"fs_free":175951,"uptime":3455
}
```

Maps to `ShellySettingsStatus.relays[]` (→ relay `ShellyRelayHandler.updateRelays()`, channel `OutputSwitch`)
and `meters[].power` (→ `currentPower`, `CHANNEL_METER_CURRENTPOWER`). Root-level `wifi_sta.rssi` →
`wifiSignal` (`CHANNEL_DEVST_RSSI`), `uptime` → `CHANNEL_DEVST_UPTIME`.

## Roller device — `/status` (Shelly 2.5 in roller mode)

```json
{
  "wifi_sta": {"connected":true,"ssid":"MyWiFi","ip":"192.168.1.10","rssi":-54},
  "time":"12:42","serial":16,"has_update":false,"mac":"1234XXXXXXXX",
  "relays": [
    {"ison":false,"has_timer":false,"overpower":false,"overtemperature":false,"is_valid":true},
    {"ison":false,"has_timer":false,"overpower":false,"overtemperature":false,"is_valid":true}
  ],
  "rollers": [
    {"state":"stop","power":0.0,"is_valid":true,"safety_switch":false,"overtemperature":false,
     "stop_reason":"normal","last_direction":"open","current_pos":100,"calibrating":false,"positioning":true}
  ],
  "meters": [
    {"power":0.0,"is_valid":true,"timestamp":1575117766,"counters":[0.0,0.0,0.0],"total":44},
    {"power":0.0,"is_valid":true,"timestamp":1575117766,"counters":[0.0,0.0,0.0],"total":44}
  ],
  "inputs": [{"input":0},{"input":0}],
  "temperature": 63.62, "overtemperature": false,
  "voltage": 231.83, "uptime": 237263
}
```

`rollers[0]` is the roller-mode counterpart of `relays[]` (both are populated — the device still
reports two physical relay channels underneath). `current_pos` → roller position channel,
`state`/`stop_reason` drive `ShellyRelayHandler.updateRollerStatus()`. Note **two** `meters[]`
entries for one logical roller (one per underlying relay channel) — `resolveNumMeters()` must not
naively assume 1 meter per roller.

## Energy meter devices — `/status` (Shelly EM, single-phase pair)

```json
{
  "mac":"1234XXXXXXXX",
  "relays": [{"ison":true,"has_timer":false,"overpower":false,"is_valid":true}],
  "emeters": [
    {"power":98.55,"reactive":-159.32,"voltage":239.38,"is_valid":true,"total":9188.8,"total_returned":16477.0},
    {"power":0.00,"reactive":0.00,"voltage":239.38,"is_valid":true,"total":0.0,"total_returned":0.0}
  ]
}
```

`emeters[]` (not `meters[]`) → `ShellySettingsEMeter`, feeds `updateEMeters()`. `total`/`total_returned`
are **Wh** (divide by 1000 for kWh) — contrast with the plain `meter.total` on relay-only devices,
which is Watt-minutes (divide by 60000). See `api-gen1.md` → Meter Units.

### 3-phase meter — `/status` (Shelly 3EM)

```json
{
  "mac":"1234XXXXXXXX",
  "relays": [{"ison":false,"has_timer":false,"overpower":false,"is_valid":true}],
  "emeters": [
    {"power":30.63,"pf":0.32,"current":0.40,"voltage":236.41,"is_valid":true,"total":26560.9,"total_returned":0.0},
    {"power":316.27,"pf":0.69,"current":1.92,"voltage":237.27,"is_valid":true,"total":67514.3,"total_returned":0.0},
    {"power":-56.44,"pf":-0.20,"current":1.21,"voltage":237.57,"is_valid":true,"total":21726.1,"total_returned":33183.2}
  ]
}
```

Three `emeters[]` entries, one per phase, each with its own `pf`/`current`/`voltage`/`power`
(negative `power`/`total_returned` on phase C shows import/export both occurring — normal for a
3-phase feed with unbalanced or bidirectional load). `updateEmPhase()` fans these into the
per-phase channels; `computePF()` derives power factor when a device omits `pf` (this sample has it).

**Data quality note (3-phase meter devices, general):** single-phase captures of a 3-phase meter
(only one CT clamp connected during testing) are common in the wild and show two phases pinned at
`0.00`/`voltage` still populated — don't treat that as a parsing bug when reviewing real-world logs.

## Dimming/light devices

### Simple dimmer — `/status` shape

Relay-like: `lights[]` replaces `relays[]`, each entry carries `brightness` in addition to `ison`.
See `devices/dimmer.md` for the full DTO/channel mapping; the shape itself is a straightforward
sibling of the relay `/status` above.

### RGBW2 (color mode) — `/status`, `/settings`, `/shelly` (Shelly RGBW2, `SHRGBW2`)

Live capture (2026-09-27, fw `v1.14.0`) — `/shelly`:

```json
{"type":"SHRGBW2","mac":"1234XXXXXXXX","auth":true,"fw":"20230913-113259/v1.14.0-gcb84623","discoverable":true,"num_outputs":1,"mode":"color"}
```

`/status`:

```json
{
  "mode":"color","input":0,
  "lights":[{"ison":false,"source":"http","mode":"color","red":0,"green":0,"blue":0,"white":255,
    "gain":0,"effect":0,"transition":0,"power":0.00,"overpower":false}],
  "meters":[{"power":0.00,"is_valid":true,"overpower":false,"timestamp":1790542626,
    "counters":[0.000,0.000,0.000],"total":0}]
}
```

`/settings` (color mode, `num_outputs:1`):

```json
{
  "device":{"type":"SHRGBW2","mac":"1234XXXXXXXX","hostname":"shellyrgbw2-XXXXXX","num_outputs":1,"mode":"color"},
  "mode":"color","alt_modes":["white"],"dcpower":1,"fw_mode":"SHRGBW2!color",
  "lights":[{"name":null,"ison":false,"red":0,"green":0,"blue":0,"white":255,"gain":0,
    "transition":1000,"effect":0,"default_state":"switch","auto_on":0.00,"auto_off":0.00,
    "schedule":false,"btn_type":"momentary","btn_reverse":0,
    "night_mode":{"enabled":false,"start_time":"00:00","end_time":"00:00","brightness":0},
    "schedule_rules":[]}],
  "night_mode":{"enabled":false,"start_time":"00:00","end_time":"00:00","brightness":0}
}
```

Contrasting `/settings` from the same device family in **white mode** (`num_outputs:4`,
`fw_mode:"SHRGBW2!white"`, different physical unit than the color-mode capture above):

```json
{
  "device":{"type":"SHRGBW2","mac":"...","hostname":"shellyrgbw2-...","num_outputs":4,"mode":"white"},
  "mode":"white","dcpower":1,"fw_mode":"SHRGBW2!white",
  "lights":[
    {"name":null,"ison":false,"brightness":27,"transition":1000,"default_state":"switch",
      "auto_on":0.00,"auto_off":0.00,"schedule":false,"btn_type":"momentary","btn_reverse":0,
      "night_mode":{"enabled":false,"start_time":"00:00","end_time":"00:00","brightness":0},
      "schedule_rules":[],"out_on_url":"","out_off_url":""},
    {"...":"3 more entries, one per W channel, same shape"}
  ],
  "night_mode":[
    {"enabled":false,"start_time":"00:00","end_time":"00:00","brightness":0},
    {"...":"3 more entries, one per W channel"}
  ]
}
```

Top-level `"mode"` (`"color"` vs `"white"`) decides both the `/status` and `/settings` shape, not
just which `lights[]` fields are populated:
- **color mode**: `num_outputs:1`, a single `lights[]` entry carrying `red`/`green`/`blue`/`white`/
  `gain`/`effect`, and a single `night_mode` **object**.
- **white mode**: `num_outputs:4`, four independent `lights[]` entries (one per W channel) carrying
  only `brightness`/`transition`, and `night_mode` becomes an **array** of 4 objects instead of a
  single object — a real shape change on the same top-level key, not just an empty/populated
  difference. A DTO or manual parse expecting `night_mode` to always be a JSON object will fail (or
  silently misparse) against a white-mode capture.
- `device.mode` (nested) and the top-level `mode` field always agree; `fw_mode` (`"SHRGBW2!color"` /
  `"SHRGBW2!white"`) is a third, redundant confirmation of the same setting.

`ShellyLightHandler.updateLightMode()` / `isRGBW2` branch on this. `meters[0]` is present and
data-driven in color mode as shown above (all-zero here because the light was off); see
`devices/light.md` for the RGBW2 aggregated-meter path (`updateAggregatedMeter()`), which is
architecturally separate from the Duo/Vintage simple-meter path documented above.

### Duo/Vintage bulb — `/status` (Shelly Duo, `SHBDUO-1`)

```json
{
  "wifi_sta":{"connected":true,"ssid":"...","ip":"192.168.1.13","rssi":-41},
  "cloud":{"enabled":true,"connected":true}, "mqtt":{"connected":false},
  "lights":[{"ison":false,"source":"cloud","has_timer":false,"brightness":40,"white":0,"temp":2700,"transition":0}],
  "meters":[{"power":0.00,"is_valid":true,"timestamp":1790536567,"counters":[0.000,0.000,0.000],"total":125}]
}
```

Confirmed live capture (2026-09-27, fw `v1.14.0`): the Duo (`SHBDUO-1`) genuinely reports a
populated `meters[0]` (power/counters/total) — it has real onboard power-metering hardware, same
data shape as a Gen1 relay-PM. `ShellyComponents.updateSimpleMeters()`/`createMeterChannels()`
already handle this generically (any `isLight` device with `status.meters` gets meter channels;
only `profile.isBulb` — the plain Gen1 Bulb, `SHBLB-1` — is explicitly excluded because its JSON
carries a `meters[0]` entry that never updates). No resetTotals channel either way — the Gen1
`/meter` endpoint has no reset API, same as every other simple-meter Gen1 device. `SHCB-1`
(Duo RGBW / Duo Color, thing-type `shellycolorbulb`) is not excluded either, so it's expected to
behave the same as Duo, though not separately confirmed against a live device this session.
`SHVIN-1` (Vintage) is grouped the same way in code. An earlier version of this note speculated,
based on general product-spec research (no live device available at the time), that Vintage lacked
the metering hardware — **that speculation was wrong**, see the confirmed live capture below.
Channel creation is fully data-driven regardless (gated on `meter.power` etc. actually being
non-null), so this was always going to be harmless either way — no special-case code needed.

Second live capture (2026-09-27, different device, fw `v1.11.8`, white mode) — `/status`:

```json
{
  "lights":[{"ison":true,"source":"http","has_timer":false,"brightness":66,"white":30,"temp":3853,"transition":0}],
  "meters":[{"power":3.92,"is_valid":true,"timestamp":1790539864,"counters":[3.920,0.000,0.000],"total":3}]
}
```

`/settings`:

```json
{
  "device":{"type":"SHBDUO-1","mac":"1234XXXXXXXX","hostname":"ShellyBulbDuo-XXXXXX","num_outputs":1},
  "mode":"white","transition":1000,
  "lights":[{"name":null,"ison":true,"brightness":66,"white":30,"temp":3853,"transition":1000,
    "default_state":"on","auto_on":0.00,"auto_off":0.00,"schedule":false,"schedule_rules":[]}],
  "night_mode":{"enabled":false,"start_time":"00:00","end_time":"00:00","brightness":0}
}
```

`/shelly`:

```json
{"type":"SHBDUO-1","mac":"1234XXXXXXXX","auth":false,"fw":"20220209-092526/v1.11.8-g8c7bb8d","discoverable":true,"num_outputs":1}
```

Confirms the meter is live and updating across two different physical devices, two firmware
versions (`v1.11.8` and `v1.14.0`), and both operating modes (white-only here, CCT-capable on the
first capture) — the power/counters/total values differ between captures, ruling out a stuck/static
JSON field. `/settings` top-level `mode` (`"white"` here) is the same field `ShellyDeviceProfile`
reads to set `inColor`; `device.num_outputs` (1) matches `resolveNumMeters()`'s expectation for a
white-mode Duo. No `resetTotals`-relevant fields appear in `/settings` either (no per-meter reset
config exists for Gen1 `/meter` devices, confirming the architecture note above from a second
angle).

### Vintage bulb — `/status`, `/settings`, `/shelly` (Shelly Vintage, `SHVIN-1`)

Live capture (2026-09-27, fw `v1.7.0`) — `/shelly`:

```json
{"type":"SHVIN-1","mac":"1234XXXXXXXX","auth":false,"fw":"20200601-122717/v1.7.0@d7961837","num_outputs":1}
```

`/status`:

```json
{
  "lights":[{"ison":true,"has_timer":false,"brightness":100}],
  "meters":[{"power":6.00,"is_valid":true,"timestamp":1790541087,"counters":[6.000,0.000,0.000],"total":6}]
}
```

`/settings`:

```json
{
  "device":{"type":"SHVIN-1","mac":"1234XXXXXXXX","hostname":"ShellyVintage-XXXXXX","num_outputs":1},
  "mode":"white","transition":1000,
  "lights":[{"ison":true,"brightness":100,"default_state":"on","auto_on":0.00,"auto_off":0.00,
    "schedule":false,"out_on_url":"","out_off_url":"","schedule_rules":[]}],
  "night_mode":{"enabled":false,"start_time":"00:00","end_time":"00:00","brightness":0}
}
```

Confirms the Vintage genuinely has working power-metering hardware, contradicting the earlier
(pre-live-data) speculation that it likely didn't — see the correction note above. Same shape as
the Duo captures: `mode: "white"` (Vintage is white-only, no CCT/color lights array entry beyond
`brightness`), `num_outputs: 1`, `meters[0]` populated with real, non-zero, incrementing values.
Routes through the identical `updateSimpleMeters()`/`createMeterChannels()` Gen1 simple-meter path
as Duo — no code changes needed, this was already handled correctly.

## Battery/sleepy sensor devices — `/status` (Shelly H&T)

```json
{
  "wifi_sta":{"connected":true,"ssid":"MyWiFi","ip":"192.168.1.11","rssi":-59},
  "time":"","unixtime":0,"serial":1,"has_update":false,"mac":"1234XXXXXXXX",
  "is_valid":true,
  "tmp": {"value":24.62,"units":"C","tC":24.62,"tF":76.32,"is_valid":true},
  "hum": {"value":39.0,"is_valid":true},
  "bat": {"value":97,"voltage":2.93},
  "act_reasons": ["button"], "connect_retries":0
}
```

`tmp.value`/`hum.value` → `CHANNEL_SENSOR_TEMP`/`CHANNEL_SENSOR_HUM`; `bat.value` (percent) →
`CHANNEL_SENSOR_BAT_LEVEL`, with `CHANNEL_SENSOR_BAT_LOW` derived from a threshold, not carried
directly in the payload. `act_reasons` (`"button"`/`"periodic"`/`"poweron"`/`"sensor"`) explains
*why* this particular sleepy-device wakeup happened — useful for diagnosing missed pushes, since
a battery device is silent between wakeups and this is the only place that context appears.
`"time":""`/`"unixtime":0` here is normal: a freshly-woken sleepy device hasn't synced its clock
via SNTP yet at the moment it posts status.

**Data quality note (battery/sleepy sensor devices, general):** schema drift across firmware betas
is common — e.g. `bat` gaining/losing a `voltage` sub-field, `tmp` gaining `tC`/`tF` convenience
aliases alongside `value`/`units` in later firmware. Treat missing optional sub-fields on these
devices as expected, not as a malformed capture.

## TRV (thermostatic radiator valve) — `/status`

```json
{
  "wifi_sta": {"connected":true,"ssid":"MyWiFi","ip":"192.168.1.12","rssi":-60},
  "time":"16:05","unixtime":1639267551,"serial":0,"has_update":false,
  "mac":"1234XXXXXXXX","cfg_changed_cnt":0,
  "thermostats": [
    {"pos":0,
     "target_t": {"enabled":true,"value":31,"units":"C"},
     "tmp": {"value":29.2,"units":"C","is_valid":true}}
  ],
  "calibrated": false, "bat": {"value":100,"voltage":3.931}, "charger": false
}
```

`thermostats[0]` is TRV-specific — `pos` (valve position %), `target_t.value` (setpoint),
`tmp.value` (measured room temp). `calibrated` gates whether `pos`/`target_t` are trustworthy yet
(a freshly-paired or just-repositioned TRV reports `false` until its calibration run completes).

## CoIoT (`blk`/`sen`) description — Shelly1

```json
{
  "blk": [
    {"I":0,"D":"Relay0"},
    {"I":1,"D":"Sensors"}
  ],
  "sen": [
    {"I":111,"T":"P","D":"Power","R":"0/3500","L":0},
    {"I":112,"T":"S","D":"Switch","R":"0/1","L":0},
    {"I":113,"T":"tC","D":"Temperature C","R":"-40/300","L":0},
    {"I":114,"T":"tF","D":"Temperature F","R":"-40/300","L":0},
    {"I":115,"T":"S","D":"Overtemp","R":"0/1","L":0},
    {"I":118,"T":"S","D":"Input","R":"0/1/2","L":0},
    {"I":211,"T":"S","D":"Energy counter 0 [W-min]","L":0},
    {"I":214,"T":"S","D":"Energy counter total [W-min]","L":0}
  ]
}
```

`blk[]` enumerates the device's physical blocks (one per relay/roller/sensor group); `sen[]`
enumerates individual sensor IDs within those blocks, each tagged with a type letter (`P`=power,
`S`=generic state/enum, `tC`/`tF`=temperature) and a `D` human description that `Shelly1CoapHandler`
pattern-matches on (not the numeric `I`, which is not stable across firmware) to route an incoming
CoIoT push to the right `ShellyComponents` update call. `L` is the block index the sensor belongs to.

## Data Quality Summary

- **Battery/sleepy sensor devices** (H&T, Door/Window, Flood, Smoke, Button): schema drift across
  firmware betas on optional sub-fields; `time`/`unixtime` can be blank/zero on a just-woken device.
- **3-phase meter devices** (3EM): field captures with only 1-2 CT clamps connected are common and
  show legitimate `0.00` phases, not a bug.
- **Multi-mode light devices** (RGBW2, Bulb, Duo): the `lights[]` array shape itself changes
  depending on the device's configured mode (color vs white) — don't assume a fixed field set.
