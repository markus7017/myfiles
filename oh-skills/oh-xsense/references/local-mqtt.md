# SBS50 local MQTT and community integrations

Checked 2026-12-30 from source and READMEs; nothing tested on our own hardware.

## Projects

| Project | Path to the device | Notes |
|---|---|---|
| `Jarnsen/ha-xsense-component_test` | cloud, local MQTT optional per detector | `readme/LOCAL_MQTT.md`, `local_transport.py`, `python_xsense/` |
| `mbe81/homey-xsense` (MIT) | local only, built-in broker | `lib/HaDiscovery.js`, `lib/commands.js`, packet fixtures in `test/` |
| `Darklance-nl/homebridge-xsense-local` (MIT) | local only, built-in broker | reuses the Homey broker and fixtures |
| `jogiesp/XSense_IoBroker` (MIT) | local only, MQTT adapter | thermo and station values, commands |
| `theosnel/python-xsense` (no license) | cloud only | `docs/protocol.rst`, `docs/code-list.txt` |

## Firmware

- Feature gate in the Android app and HA client: SBS50 1.7.0 (Homey/Homebridge say 1.7.1).
- Thermo-hygrometer over MQTT: 1.8.7.
- Plain MQTT without TLS, own broker login, broker address must be an IPv4 address.

## Topics

- `<node>` = `SBS50<stationSn>_<deviceSn>`, both 8 hex characters.
- The HA client matches these against the cloud serials exactly, so cloud and local ids are the same.
- `homeassistant/<component>/<node>/<node>_<entity>/config` and `.../state`
- `homeassistant/siren/SBS50<sn>/SBS50<sn>_fire_drill/config` (station)
- `xsense/sbs50/SBS50<sn>/availability` = `online`/`offline`
- The station subscribes to `homeassistant/status`. The binding's birth message `online` is published not retained (Home Assistant convention; a retained message would be delivered to every new subscriber and trigger re-publishing in other integrations); the reaction of the SBS50 is unverified (option `requestLocalReports`, default off).
- It subscribes to command topics about 40 s after connecting.
- Status repeats every 15 min; Homey marks a device stale after 35 min.

## Entities

`online`, `battery` (Low/Normal), `lifeend` (EOL/Normal), `smokealarm`, `coalarm`, `heatalarm`,
`smokefault`, `cofault`, `heatfault`, `muted`, `co_ppm`, `wifi_rssi`, buttons `self_test`, `mute`,
`fire_drill`.
Smoke/heat alarm payloads `Detected`/`Cleared`; some state payloads are JSON with `value_json.status`.

Command payload: `{"requestId":"ha-<yyyyMMddHHmmssSSSsss>","cmd":"self_test","params":{}}`, topic from the discovery config.

## Verified against real packets (HA client)

XS0B-MR, XS01-M (smoke, end of life), XH02-M (heat).
XC01-M and XP0A-MR: parsed from discovery, tested with synthetic messages only.
Water leak detectors are not published (Homey, Homebridge).

## Rules the HA client applies

- Retained state may raise an alarm but never clear one.
- Alarm clear counts only while the detector reports online.
- A cloud alarm wins over a local clear.
- Binding freshness rule: a report repeating a retained one counts as live only if it changed, arrives >= 60 s later, or arrives >= 3 s (grace period) after the PUBACK of the report request; Paho delivers messages and completed tokens on separate queues, so the PUBACK can overtake queued retained messages. A station going `offline` drops its topics from the request.
- Behaviour without internet is not established by the HA client; Homebridge claims it works offline.

## Provisioning the broker through the cloud

No app needed: shadow POST `2nd_haparam` on the station with `state.desired` =
`{shadow:"appHaParam", stationSN, deviceSN:<stationSn>, userId, userParam:"source=1", haEnable:"1"|"0",
haIp, haMqttPort, haUserName, haPassword, time}`.
Saved settings: shadow `2nd_haparamup` (response contains secrets, never log it).
Connection status: shadow `2nd_halinkup`.
Saving does not prove that the station connected.

## openHAB

The `homeassistant` add-on already discovers these topics; do not generate its things.
Decided 2026-12-30: the binding opens its own `MqttBrokerConnection` (host, port, user, password in the binding; feature `openhab-transport-mqtt`), as meross, dreame and bmwcardata do.
