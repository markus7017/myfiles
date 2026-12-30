# Architecture — Handler Hierarchy, Transport, Discovery

<!-- KEYWORDS: ShellyBaseHandler, ShellyHandlerFactory, ShellyApiInterface, ShellyDiscoveryInterface, handler hierarchy, update flow, polling, WebSocket, CoAP, ShellyThingTable, push update, ShellyProtectedHandler, updateAllChannels, full channel push, initializeThing, refreshStatus, BACK-055 -->

_Living document. Update when handler structure, transport design, or key decisions change._

---

## API Layer — Gen1 vs Gen2

`ShellyApiInterface extends ShellyDiscoveryInterface`. The discovery sub-interface carries `initialize()`, `getDeviceInfo()`, `getDeviceProfile()`, and `close()` — the four methods the discovery service needs. Full device control is in `ShellyApiInterface`. `Shelly2ApiClient` (discovery only, no WebSocket) implements `ShellyDiscoveryInterface` and requires an empty `initialize()` override.

| Generation | Protocol | Key classes |
|---|---|---|
| Gen1 | REST/HTTP polling + optional CoIoT (CoAP multicast) | `Shelly1HttpApi`, `Shelly1CoapHandler`, `Shelly1CoapServer` |
| Gen2/3/4 | JSON-RPC over WebSocket + HTTP fallback | `Shelly2ApiRpc`, `Shelly2RpcSocket`, `Shelly2ApiClient` |
| BLU | Bluetooth via Gen2 gateway | `ShellyBluApi` routed through `ShellyThingTable` |

The handler layer never calls Gen1/Gen2 classes directly — always via `ShellyApiInterface`.

---

## Handler Hierarchy

```
ShellyHandlerFactory           createHandler() based on ThingTypeUID
  └── ShellyBaseHandler        (abstract) — polling, state mgmt, command routing
        ├── ShellyRelayHandler      — relay/switch/roller/shutter
        ├── ShellyLightHandler      — dimmer, RGBW2, bulb (Gen1 + Gen3 CCT/RGB)
        ├── ShellyBluHandler        — BLU Bluetooth sensors/buttons
        └── ShellyProtectedHandler  — placeholder until credentials provided
```

`ShellyHandlerFactory` also holds the `Shelly1CoapServer` singleton and the `WebSocketClient`.

---

## Update Flow

```
Push (CoAP/WebSocket) → handler callback → ShellyComponents → updateState()
Polling job (60s)     → API query        → ShellyComponents → updateState()
Command               → handler          → ShellyApiInterface → device
```

`ShellyComponents` is the only place that converts API DTOs to openHAB `State` objects. Never put DTO-to-state logic in handlers.

### `updateAllChannels()` — Shared Full Channel Push

`ShellyBaseHandler.updateAllChannels(ShellySettingsStatus status)` is a private helper called from both `initializeThing()` and `refreshStatus()`. It pushes device name, `updateDeviceStatus()`, `ShellyComponents.updateDeviceStatus()`, `fillDeviceStatus()`, `updateInputs()`, `updateMeters()`, `updateSensors()`, then sets `channelsCreated = true`.

**Why it exists (BACK-055):** before this fix, `initializeThing()` only pushed device-status channels (uptime, WiFi, temperature) immediately; relay/meter/input/sensor channels waited for the next poll cycle (up to ~60s). A disabled-then-re-enabled Thing showed stale/default switch state during that window. Calling `updateAllChannels()` from both call sites closes the gap — a Thing shows correct state immediately on init, not just on the next poll.

`fillDeviceStatus(status, updated)`'s `updated` parameter is dead code (never read in the method body) — passing a real computed value here instead of a hardcoded `false` is behaviorally risk-free.

---

## Transport Layer — Detail

### Gen2 WebSocket

`Shelly2RpcSocket` manages the WebSocket session. On `onNotifyStatus()` / `onNotifyEvent()`:
- Use `instanceof Shelly2ApiRpc` pattern-match before calling `getRpcHandler()` — avoids ClassCastException when a BLU gateway also drives the socket.
- Never modify the shared `handler` variable during event routing — use a local variable.

### Gen1 CoAP

`Shelly1CoapServer` is an OSGi singleton shared across all Gen1 handlers. `Shelly1CoapHandler` attaches to it per-device.

---

## Device Profile (`ShellyDeviceProfile`)

`ShellyDeviceProfile` is the central device descriptor, populated at initialization by probing the device. Profile drives dynamic channel creation via `ShellyChannelDefinitions` — channels are **not** statically defined in XML.

Key flags:

| Flag | Meaning |
|---|---|
| `isGen2` | Gen2/Gen3/Gen4 device (uses RPC API) |
| `isRoller` | Cover/roller device |
| `isEMeter` | Has energy meter (set `true` unconditionally for all Gen2 devices) |
| `isDimmer` | Dimmer device |
| `isBulb` | Gen1 Bulb |
| `isDuo` | Duo Bulb (Gen1 Duo/Vintage, Gen3 Duo Bulb, or Gen3 Multicolor Bulb) |
| `isRGBW2` | RGBW2 or Plus/Pro RGBW(W) PM |
| `isRGBCCT` | Gen3 Multicolor Bulb (`rgbcct:0` component) — always true for `shellypluscolorbulb`, always false for `shellyplusduobulb` |
| `isBlu` | BLU sensor/button |
| `isCB` | Circuit breaker (Pro CB) |
| `hasBattery` | Battery-powered (affects sleep mode, watchdog) |
| `alwaysOn` | Keeps WebSocket permanently connected |
| `inColor` | RGBCCT mode: `mode="rgb"` → true; `mode="cct"` → false |

`initProfile()` (`Shelly2ApiClient.initProfile(profile, thingTypeUID, devInfo)`) is called by both the discovery path and the thing-handler path. Returns `Shelly2GetConfigResult` so callers can inspect `dc` for post-processing.

**`isCB` must be set BEFORE calling `fillRelaySettings` / `fillBreakerSettings`:**
```java
profile.isCB = dc.cb0 != null || ...;     // BEFORE the conditional
profile.settings.relays = !profile.isCB
        ? fillRelaySettings(...)
        : fillBreakerSettings(...);
```
Reversed order means CB detection never fires.

---

## Range Extender Mode

Device A (gateway, e.g. Pro 1PM) and Device B (client) share the same IP; Device B has a virtual port.

`ShellyApiConfiguration.getDeviceHostAddress()` returns:
- Device A: `"192.168.1.100"`
- Device B: `"192.168.1.100:8080"`

`ShellyThingTable.findThing(InetSocketAddress)` two-step lookup:
1. Exact IP:port match → range extender client (Device B)
2. Fall back to IP-only → normal device / gateway (Device A)

---

## Key Supporting Classes

| Class | Purpose |
|---|---|
| `ShellyThingTable` | OSGi singleton registry of all active handlers; used by Manager UI, CoAP routing, BLU gateway, range extender lookup |
| `ShellyChannelCache` | Deduplication cache — skips `updateState()` when value unchanged |
| `ShellyBindingConstants` | Central constants for all channel UIDs, property keys, timing |
| `ShellyDevices` | Maps `ThingTypeUID` to device capabilities / thing-type groups |
| `ShellyUtils` | Null-safe conversions: `getBool()`, `getDouble()`, `getString()` |
| `ShellyDeviceStats` | Per-device counters (reconnects, comm errors, last update) |

---

## DTOs

All JSON payloads map to static inner classes:
- `Shelly1ApiJsonDTO` — Gen1 responses (`/settings`, `/status`, `/relay/N`, …)
- `Shelly2ApiJsonDTO` — Gen2/3/4 RPC responses

Always use existing DTO fields. When adding a new field, add it to the existing DTO class — never create a new DTO class for a single field.

`Shelly2RGBStatus`, `Shelly2RGBCCTStatus`, and `Shelly2RGBWStatus` must be **static** inner classes of `Shelly2DeviceStatusResult`, not of `Shelly2DeviceStatus`.

---

## Discovery

Two paths:
1. **mDNS** (`ShellyMDNSDiscoveryParticipant`) — listens for `_http._tcp.local.` / `_shelly._tcp.local.`, probes device via `ShellyBasicDiscoveryService.createResult()`
2. **BLU gateway** — Gen2 device pushes BLU scan results; handler calls `ShellyThingTable.discoveryResult()`

`ShellyThingCreator.getThingUID()` maps device model strings (e.g. `"shelly1pm"`, `"SHDM-2"`) to `ThingTypeUID`.

**ThingTypeUID gotcha:** `THING_TYPE_SHELLY3EM` has id `"shellyem3"` (not `"shelly3em"`). Always check `ShellyDevices` constants before guessing IDs.

**`ShellyThingCreator.getThingTypeUID()` resolution order (2026-08):** service-name special cases first (`shellyplug*`, `shellyrgbw2*` prefixes) → then, only if `deviceType` is non-empty, a mode-aware device-type map (`RELAY_THING_TYPE_BY_DEVICE_TYPE`/`ROLLER_THING_TYPE_BY_DEVICE_TYPE` selected only when `mode` literally equals `"relay"`/`"roller"`; `THING_TYPE_BY_DEVICE_TYPE` otherwise) → final fallback `THING_TYPE_BY_SERVICE_NAME` keyed by the service-name prefix. The service-name map is NOT redundant with the device-type maps even for a device whose model is otherwise known there — two real call paths reach it with `mode` empty and never touch the mode-aware maps: mDNS's preliminary UID (`ShellyMDNSDiscoveryParticipant.getThingUID()`, called before any HTTP probe, both `deviceType`/`mode` empty) and the Gen1 auth-401 discovery fallback (`ShellyBasicDiscoveryService.createResult()` — `deviceType` known from the unauthenticated `/shelly` response, but `mode` requires the auth-gated `/settings` call and stays empty). This is why `shelly2`/`shelly25` need their own `THING_TYPE_BY_SERVICE_NAME` entries (defaulting to relay) even though `RELAY_THING_TYPE_BY_DEVICE_TYPE` also maps their model IDs — the relay map is structurally unreachable in both paths above.

**`changeThingType()` does NOT auto-correct a relay/roller mode mismatch:** its only call site is the `THING_TYPE_SHELLYPROTECTED` placeholder-resolution case. When a Thing's configured type doesn't match the device's actual mode, the general path instead calls `setThingOfflineAndDisconnect(ThingStatusDetail.CONFIGURATION_ERROR, "offline.conf-error-wrong-mode", ...)` — the Thing goes OFFLINE and stays that way until the user deletes and re-discovers it. Don't describe a mode-default fallback (e.g. defaulting `shelly2`/`shelly25` to relay) as "self-correcting" in comments or PR text — say what actually happens (offline + config-error, needs re-discovery).

---

## Package Layout

```
internal/
├── ShellyHandlerFactory.java      — OSGi DS component, thing factory
├── ShellyBindingConstants.java    — all channel UIDs, property keys, constants
├── ShellyDevices.java             — thing-type ↔ device-capability mapping
├── api/                           — ShellyApiInterface + ShellyDeviceProfile
├── api1/                          — Gen1 HTTP/CoAP
├── api2/                          — Gen2 WebSocket/RPC
├── config/                        — ShellyBindingConfiguration, ShellyBindingRuntimeConfig,
│                                    ShellyThingConfiguration, ShellyApiConfiguration
├── discovery/                     — mDNS + basic discovery
├── handler/                       — ShellyBaseHandler and subclasses
├── manager/                       — /shelly web UI (ShellyManagerServlet, ShellyManagerPage)
└── provider/                      — ShellyChannelDefinitions, ShellyTranslationProvider
```

---

## Key Design Decisions

| Decision | Rule / Rationale |
|---|---|
| `reactivePower` channel | Named `reactivePower`, unit VAR. Previous name `reactiveWatts` was a breaking rename. |
| `powerFactor` channel | Type `Number` (dimensionless), range `-1.0..+1.0`. Not `Number:Dimensionless`. |
| Plus 1PM frequency channel | Only created for Gen4+ devices (firmware exposes `freq` in `dc.pm10`). Guarded in `ShellyComponents.updateSimpleMeters()` — do not create unconditionally. |
| Duo G3 API component | Uses `cct:0` (or `rgbcct:0`), **not** `light:0`. `Light.GetStatus` returns HTTP 404 on Duo G3. Always verify component name from a real `Shelly.GetStatus` trace. |
| CCT temperature range | Duo Bulb uses `whiteTempDuo` channel type (2700–6500K). Standard `whiteTemp` starts at 3000K — wrong for Duo. |
| `setLightParms()` structure | Must use `if / else if / else` — fall-through to `throw` after a successful RGBW/RGB API call is a bug (returns without action). |
| `initProfile()` consolidation | Both discovery path (`Shelly2ApiClient`) and handler path (`Shelly2ApiRpc`) share one `protected initProfile()`. Do not duplicate the relay-count fallback elsewhere. |
| Mockito | Inherited from root pom (5.23.0). Never add `mockito-core` to the binding's own `pom.xml`. |

## Sleeping-Device Watchdog (2026-10, #21690)

- `ShellyDeviceProfile.updateWatchdogPeriod()` is the single place computing `updatePeriod`: sleep period (or 24h `MAX_WAKEUP_PERIOD_SECONDS` if unknown) `* 1.1 + 60`, Smoke `+1800`; always-on/TRV use CoIoT/default.
- Initialized sleeping devices are not polled in `refreshStatus`; the watchdog expiry is detected there instead, and a pending settings refresh waits for the next wakeup-triggered update (no 3s retry loop).
- `setThingOfflineAndDisconnect` clears `initialized` only for always-on devices, otherwise sleeping devices would drop to `CONFIGURATION_PENDING`.
- `restartWatchdog` learns a longer real wakeup interval (`learnWakeupInterval`); the learned value is only discarded when the device-reported (Gen2 `sys.wakeup_period`) period changes, never on a settings refresh — Gen2 `initProfile` falls back to 720min when config lacks `sys.sleep`, so comparing configured values would flip-flop.
- `isEventDriven` (buttons/remotes except BLU Distance) is exempt from the watchdog; `ShellyBluApi.close()` resets `connected` so the next advertisement calls `setThingOnline()`.
- `api.getDeviceProfile` reuses the same profile instance (Gen1/Gen2), so profile fields like `learnedWakeupPeriod` survive `getProfile(true)`.

## Wake-up on mDNS Announcement (2026-11, PR #21960, ErikDB87)

- A sleeping battery device announces itself via mDNS on each wake-up; `ShellyMDNSDiscoveryParticipant.handleAnnouncement` finds the Thing with `ShellyThingTable.findAnnouncedThing(serviceName, ip)` and calls `onDeviceWakeup()`. The Thing decides; the participant holds no policy.
- `findAnnouncedThing` matches the service-name property or the profile hostname. The IP is only matched for a Thing that has neither (file-defined, never initialized), because the IP may belong to another device by now. A different announced IP is logged at info, since polls keep using the configured address.
- A sleeping device whose init timed out stays ONLINE/CONFIGURATION_PENDING ("waiting for device"): `handleApiException` sets no status for timeouts of non-always-on devices. That state, not `isInitialized()`, is the trigger, otherwise the original use case (never-initialized Thing) is dropped.
- The announcement does not restart the watchdog; only a successful update does, so a device that announces but never reports still goes OFFLINE.
- Always-on and BLU Things are skipped (flags come from the Thing type, valid before init). `refreshStatus` is serialized with the `statusRefreshRunning` AtomicBoolean, so an overlapping wake-up returns early without consuming a pending `scheduledUpdates`.
- Gen2 devices announce under `_http._tcp` and `_shelly._tcp`; each participant handles it, so every wake-up arrives twice (see BACK-079).
- Core also calls `createResult` from Inbox scans with cached entries, so an announcement alone does not prove the device is awake; notifying only after the discovery HTTP call answered filters these (latency +0.1–1.7 s of a ~20 s awake window).
