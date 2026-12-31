# Flood Gen4 (shellyplusflood)

<!-- KEYWORDS: Flood, Flood Gen4, isFlood, shellyplusflood, S4SN-0071A, floodAlarmMode, reportHoldoff, CHANNEL_CONTROL_ALARM_MODE, CHANNEL_CONTROL_REPORT_HOLDOFF, Flood.SetConfig, Flood.GetStatus, setFloodConfig, ALARM_TYPE_FLOOD, ALARM_TYPE_MUTED, ALARM_MUTED, device#alarm -->

Water-leak sensor, Gen2 RPC API. Thing type `shellyplusflood`; no dedicated handler class —
uses the shared sensor path in `ShellyComponents`/`ShellyBaseHandler` alongside H&T, Smoke, Door
Window, Sense (same as every other sensor-group device).

API docs:
- Flood component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Flood

## Device Constants

```java
THING_TYPE_SHELLYPLUSFLOOD              // ThingTypeUID, id "shellyplusflood"
SHELLYDT_PLUSFLOODG4 = "S4SN-0071A"      // model ID in THING_TYPE_BY_DEVICE_TYPE
```

mDNS: `"shellyplusflood"` (canonical alias) + `"shellyfloodg4"` (real firmware name) — both keys
registered in `THING_TYPE_BY_SERVICE_NAME`, all-lowercase per the general mDNS rule. See
`devices/registry.md` for the full model-ID/mDNS/UID row and the Gen1 `shellyflood` (`SH-FLOOD `,
note the trailing space in the constant) sibling — `GROUP_FLOOD_THING_TYPES` contains both the
Gen1 and Gen4 thing types.

## Profile Flags

`profile.isFlood = GROUP_FLOOD_THING_TYPES.contains(thingTypeUID)` — true for both Gen1
`shellyflood` and Gen4 `shellyplusflood`. The alarm-mode/report-holdoff config channels are gated
additionally on `profile.isGen2` (`profile.isFlood && profile.isGen2`), since Gen1 Flood has no
`Flood.SetConfig` RPC.

## Channels

| Group | Channel | Java constant | Item type | Notes |
|---|---|---|---|---|
| `sensors` | `flood` | `CHANNEL_SENSOR_FLOOD` | Switch | ON = water detected. Also updated on Gen1 via CoAP events `SHELLY_EVENT_FLOOD_DETECTED`/`SHELLY_EVENT_FLOOD_GONE` in `ShellyBaseHandler` |
| `control` | `alarmMode` | `CHANNEL_CONTROL_ALARM_MODE` | String | Gen4 only. Options: disabled/normal/intense/rain — see `floodAlarmMode` i18n note below |
| `control` | `reportHoldoff` | `CHANNEL_CONTROL_REPORT_HOLDOFF` | Number:Time (seconds) | Gen4 only, unconditional once `isFlood && isGen2` (unlike `alarmMode`, which is only pushed when non-empty — cable-unplugged state) |

Flood has **no `sensors#mute` channel**, unlike Smoke (which keeps its pre-existing read-only
`sensors#mute`). This was a deliberate 2026-07-28 redesign after review discussion (see
`branches.md`'s `shelly_floodg4` entry) — the two devices share `ShellyComponents.updateSensors()`
and `ShellyChannelDefinitions.createSensorChannels()`, branched on `profile.isSmoke` vs
`profile.isFlood`.

## Mute/Unmute — `device#alarm` Trigger, Not a Channel

Flood Gen4 reports mute/unmute via the existing `device#alarm` trigger channel instead of a
dedicated channel: `ShellyComponents` posts `ALARM_TYPE_MUTED` (string value `"ALARM_MUTED"` —
deliberately keeps the `ALARM_` prefix even though sibling `ALARM_TYPE_*` constants' string values
drop it, a literal review-fix precedent) on mute, `ALARM_TYPE_NONE` (silently discarded — no
trigger fires) on unmute. `ALARM_MUTED` is also a `device.xml` `alarmTrigger` enum option
alongside `FLOOD`/`SENSOR_ERROR`. See `developer.md` §`postEvent()` / `device#alarm` Trigger
Semantics for the generic dispatch rules this relies on.

## Config: `Flood.SetConfig` / `Flood.GetStatus`

`ShellyApiInterface.setFloodConfig(int id, @Nullable String alarmMode, int reportHoldoff)` —
implemented in `Shelly2ApiClient`/`Shelly2ApiRpc` via the RPC methods; `Shelly1HttpApi` has a
stub throwing `ShellyApiException("Request not supported")` since Gen1 Flood has no config RPC
(see `api-gen2.md` §Gen2-Only Interface Methods for the general stub pattern). No `Flood.Mute`
RPC exists (confirmed from API docs 2026-06-22) — mute state arrives only as a status/event field,
never sent as a command.

**Sensor config channel guard pattern:** `alarmMode` is empty when the cable is unplugged;
`reportHoldoff` is always valid — each gets its own `if`, never a shared guard on
`!alarmMode.isEmpty()`. See `developer.md` §Common Pitfalls for the full snippet this is extracted
from.

## Events (Gen2 NotifyEvent)

`Shelly2ApiRpc.onNotifyEvent()` dispatches Flood-specific events to `ALARM_TYPE_*` constants —
`SHELLY2_EVENT_FLOOD_ALARM` → `ALARM_TYPE_FLOOD`, `SHELLY2_EVENT_FLOOD_ALARM_OFF` →
`ALARM_TYPE_NONE` (discarded), `SHELLY2_EVENT_FLOOD_CABLE_UNPLUGGED` → `ALARM_TYPE_SENSOR_ERROR`.
See `api-gen2.md` §NotifyEvent Handling for the full switch and the general event-dispatch rules.

## Null Safety

`Shelly2DeviceStatusFlood`/`Shelly2ConfigFlood` fields are all `@Nullable`; the sentinel fields
`Shelly2DeviceStatusResult.flood0`/`Shelly2GetConfigResult.flood0` are `@Nullable` too — extract to
a local before null-checking (`Shelly2DeviceStatusFlood flood0 = result.flood0; if (flood0 !=
null) {...}`), ECJ cannot narrow field reads inside a null-check block on the field itself. See
`oh-generic/references/topics/null-safety.md` §Common Pitfalls for the generic version of this rule.

## i18n Gotcha — `floodAlarmMode` Option Labels

The i18n `.properties` bundle silently overrides XML `<option>` text at runtime for **any** XML
text, regardless of `@text/` usage — so an improved XML `<option>` description with a stale
`.properties` translation never reaches the UI. Keep `shelly.properties`'
`floodAlarmMode.state.option.*` labels in sync with `device.xml` whenever either changes (bug
found and fixed 2026-07-28, see `branches.md`).
