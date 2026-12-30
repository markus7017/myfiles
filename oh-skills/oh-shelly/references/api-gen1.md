# Gen1 API — HTTP/CoAP

<!-- KEYWORDS: Shelly1HttpApi, Shelly1CoapHandler, Shelly1CoapServer, CoIoT, CoAP, Gen1 API, /shelly, /settings, /status, /relay, ShellySettings, ShellySettingsStatus, getShellyStatus, getShellySettings -->

For real (anonymized) `/status`/`/settings`/CoIoT JSON samples per device shape, with DTO field →
channel annotations, see [`apijson/gen1.md`](apijson/gen1.md).

## Protocol Overview

Gen1 devices use REST/HTTP polling. Push updates arrive via CoIoT (CoAP multicast, port 5683).

| Component | Role |
|---|---|
| `Shelly1HttpApi` | Main API client; all HTTP requests (`/shelly`, `/settings`, `/status`, `/relay/N`, etc.) |
| `Shelly1CoapHandler` | Handles incoming CoAP multicast messages from the device |
| `Shelly1CoapServer` | Singleton CoAP server; created once in `ShellyHandlerFactory` |

## Key Endpoints

| Endpoint | Returns |
|---|---|
| `/shelly` | Device type, firmware version, MAC |
| `/settings` | Full device config (relays, meters, roller, …) |
| `/status` | Current runtime status |
| `/relay/N` | Relay N state |
| `/relay/N?turn=on|off` | Control relay |
| `/roller/0` | Roller position/state |
| `/emeter/N` | Energy meter N reading |
| `/meter/N` | Simple meter N reading |

## DTO: `Shelly1ApiJsonDTO`

Single class with static inner classes for every Gen1 response payload. Key inner types:

- `ShellySettingsStatus` — `/status` root
- `ShellySettingsRelay` — relay config and state
- `ShellySettingsMeter` — simple meter (`/meter/N`)
- `ShellySettingsEMeter` — energy meter (`/emeter/N`)
- `ShellySettingsRoller` — roller config
- `ShellySettingsInput` — input config

Always add new Gen1 fields to the existing inner class — never create a new DTO class.

## Meter Units (Gen1)

| Source | Field | Unit | Conversion to kWh |
|---|---|---|---|
| Simple meter (`/meter/N`) | `meter.total` | Watt-minutes | `/ 60_000` |
| Energy meter (`/emeter/N`) | `emeter.total` | Wh | `/ 1000` |
| Energy meter (`/emeter/N`) | `emeter.totalReturned` | Wh | `/ 1000` |

The simple-meter unit is Watt-minutes (not Wh), which differs from EMeter and all Gen2 devices.

## CoIoT

- CoIoT is a CoAP multicast protocol; devices push status messages to `224.0.1.187:5683`.
- Enabled in `ShellyThingConfiguration.eventsCoIoT` (default `true` for Gen1).
- `Shelly1CoapHandler` decodes the CoAP payload and calls the same `ShellyComponents` update methods as polling.
- `ShellyApiConfiguration.getEnableCoIOT()` — managed via `AtomicBoolean`; can be promoted by `checkVersion()`.

## Profile Initialization (Gen1)

`Shelly1HttpApi.getDeviceProfile()` builds `ShellyDeviceProfile` from `/settings` and `/status`.
`numMeters` is taken directly from `status.meters.size()` (Gen1 devices report it explicitly).
`isEMeter = true` when `status.emeters != null && !status.emeters.isEmpty()`.

## Timestamp Semantics (#20351, 2026-10-09)

- `meters[].timestamp` is documented as "Timestamp of the last energy counter value, with the applied timezone", so it's the device's local time as epoch seconds; convert it with `ShellyUtils.getTimestampFromLocalEpoch(settings.timezone, ts)`.
- Shelly Motion `sensor.timestamp` is documented as "Current device unix time", so it's real UTC epoch; use `getTimestampFromEpoch(ts)` without any timezone offset.
- `/status` `unixtime` is real UTC epoch as well.
