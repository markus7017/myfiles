# Gen2/3/4 API — RPC/WebSocket

<!-- KEYWORDS: Shelly2ApiRpc, Shelly2ApiClient, Shelly2RpcSocket, Shelly2DeviceStatusResult, Shelly2GetConfigResult, Shelly2ApiJsonDTO, Shelly2DeviceInfo, Shelly2DeviceStatusEm, initProfile, getDeviceProfile, fillRelaySettings, fillBreakerSettings, isCB, dc.cb0, isGen2, isGeneration2, ShellyDeviceProfile, shellyplus, shellypro, THING_TYPE_BY_SERVICE_NAME, mDNS service name, shelly1lg4, g3, g4 suffix, profile.initFromThingType, topic JsonDTO, internal.api2.dto, onNotifyEvent cache-then-publish, sensorData relayStatus, component:id key match, presencezone startsWith, rebase conflict Shelly2ApiJsonDTO, structural promotion, dedicated WebSocket endpoint, shared WebSocketClient, default interface method, no-op capability -->

For real (anonymized) `Shelly.GetConfig`/`Shelly.GetStatus` JSON samples per component shape (switch, em, battery sensor, Wall Display anomaly), with DTO field → channel annotations, see [`apijson/gen2.md`](apijson/gen2.md), [`apijson/gen3.md`](apijson/gen3.md), and [`apijson/gen4.md`](apijson/gen4.md) for generation-specific schema deltas.

## Common Component API References

Shared across all Gen2+ devices, regardless of device family:

- Shelly (root/generic component): https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Shelly
- Temperature component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Temperature
- WiFi component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/WiFi
- Sys (System) component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Sys
- Script component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Script
- Storage component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Storage
- DevicePower component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/DevicePower
- Eth (Ethernet) component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Eth
- Schedule component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Schedule
- Cloud component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Cloud
- KVS component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/KVS
- Ws (Outbound Websocket) component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Ws

## Protocol Overview

Gen2/3/4 devices use JSON-RPC over WebSocket with HTTP fallback.

| Component | Role |
|---|---|
| `Shelly2ApiRpc` | Full thing-handler API: RPC calls, WebSocket event handling, device control |
| `Shelly2ApiClient` | Discovery-only subset (no WebSocket); implements `ShellyDiscoveryInterface` |
| `Shelly2RpcSocket` | WebSocket session management; routes incoming events to handlers via `ShellyThingTable` |

`Shelly2ApiClient` and `Shelly2ApiRpc` are **only instantiated for Gen2/Gen3/Gen4 devices**. Therefore `profile.isGen2` is always `true` inside these classes — do NOT add redundant `&& profile.isGen2` guards.

## DTO: `Shelly2ApiJsonDTO`

Single class with static inner classes for every Gen2 RPC response. Key types:

- `Shelly2DeviceStatusResult` — `Shelly.GetStatus` response (contains `relay:0`, `switch:0`, `cover:0`, `em:0`, `pm1:0`, `cct:0`, `rgb:0`, etc.)
- `Shelly2GetConfigResult` — `Shelly.GetConfig` response (contains `dc.relay0`, `dc.em0`, `dc.pm10`, `dc.em10`, `dc.cb0`, etc.)
- `Shelly2DeviceInfo` — `Shelly.GetDeviceInfo` response
- `Shelly2NotifyBluEventData` — BLU BTHome event payload

## `initProfile()` — Shared Profile Initialization

`Shelly2ApiClient.initProfile(profile, thingTypeUID, devInfo)` is called by both:
- **Discovery path:** `Shelly2ApiClient.getDeviceProfile()`
- **Thing-handler path:** `Shelly2ApiRpc.getDeviceProfile()`

Returns `Shelly2GetConfigResult` so callers can inspect `dc` for post-processing.

**Critical order:** `profile.isCB` must be set **before** calling `fillRelaySettings()` / `fillBreakerSettings()`:
```java
profile.isCB = dc.cb0 != null || ...;          // BEFORE the conditional
profile.settings.relays = !profile.isCB
        ? fillRelaySettings(...)
        : fillBreakerSettings(...);
```
Reversed order means CB detection never fires.

**`isEMeter` is set unconditionally `true` for ALL Gen2 devices** in `initProfile()`.

## `numMeters` Resolution Priority

Inside `initProfile()`, priority chain (first match wins):

1. `THING_TYPE_CAP_NUM_METERS` capability map (highest priority for well-known types)
2. `dc.pm10 != null` → `1` (single PM component, e.g. Plus 1PM)
3. `dc.em0 != null` → `3` (3-phase EM component, e.g. Pro 3EM)
4. `dc.em10 != null` → `2` (EM1 clamp component, e.g. Pro EM50)
5. Fallback → `profile.isRoller ? profile.numRollers : profile.numRelays`

The `else` fallback exists only inside `initProfile()`. Do not duplicate it elsewhere.

**Pro Dimmer PM exception:** Pro Dimmer PM devices (`shellyprodimmer1pm`, `shellyprodimmer2pm`, `shellyprodimmer10v`) embed power readings (`apower`, `voltage`, `current`) directly in the `light:x` status response. They have **no `pm1:x` config component**, so `dc.pm10` is null and the fallback yields `numMeters=0`. These types **must** appear in `THING_TYPE_CAP_NUM_METERS`:

```java
Map.entry(THING_TYPE_SHELLYPRODIMMER1PM, 1),
Map.entry(THING_TYPE_SHELLYPRODIMMER2PM, 2),
Map.entry(THING_TYPE_SHELLYPRODIMMER10V, 1),
```

Omitting these entries leaves `status.emeters` null, silently skipping all PM channel updates.

## `isGeneration2()` Naming Rule

Gen3 thing type IDs must use the `shellyplus` prefix (e.g., `shellyplusduobulb`) so `isGeneration2()` activates via the existing `startsWith("shellyplus")` check. No extra group needed. The firmware mDNS name (e.g. `shellyduobulbg3`) and the thing type ID are different — both need entries in `THING_TYPE_BY_SERVICE_NAME`.

## WebSocket Event Routing

`Shelly2RpcSocket.onNotifyStatus()` / `onNotifyEvent()`:
- Use `instanceof Shelly2ApiRpc bluApi` pattern-match before calling `getRpcHandler()` — avoids ClassCastException for BLU devices.
- Never modify the shared `handler` variable during event routing — use a local variable.

## `applyEm1Data()` — Package-Private for Testing

`Shelly2ApiClient.applyEm1Data()` is package-private (not `private`) and `static`, specifically so `Shelly2ApiClientTest` (same package) can call it directly without HTTP/WebSocket setup. Keep this visibility if touching the method — it's the only reason it isn't `private`.

## PR: `shelly_conapi2init`

Consolidates `getDeviceProfile()` between `Shelly2ApiClient` (discovery) and `Shelly2ApiRpc` (thing handler) into a shared `protected initProfile()`. Fixes `numMeters=0` bug in the discovery path (missing `else` fallback). Removes ~160 lines of duplication.

**Test pattern:** `StubApiClient` subclass of `Shelly2ApiClient` overrides `apiRequest()` to return fixed DTOs — no HTTP, no WebSocket. 17 new tests in `Shelly2GetDeviceProfileTest`.

## NotifyEvent Handling

`Shelly2ApiRpc.onNotifyEvent()` receives `Shelly2NotifyEvent` JSON and dispatches on `e.event`:

```java
switch (e.event) {
    case SHELLY2_EVENT_WIFICONNFAILED:   getThing().postEvent(SHELLY2_EVENT_WIFICONNFAILED, false); break;
    case SHELLY2_EVENT_WIFIDISCONNECTED: getThing().postEvent(SHELLY2_EVENT_WIFIDISCONNECTED, false); break;
    case SHELLY2_EVENT_FLOOD_ALARM:      getThing().postEvent(ALARM_TYPE_FLOOD, true); break;
    case SHELLY2_EVENT_FLOOD_ALARM_OFF:  getThing().postEvent(ALARM_TYPE_NONE, true); break;  // silently discarded
    case SHELLY2_EVENT_FLOOD_CABLE_UNPLUGGED: getThing().postEvent(ALARM_TYPE_SENSOR_ERROR, true); break;
    ...
}
```

**Key rules:**
- Event string constants live in `Shelly2ApiJsonDTO` as `public static final String SHELLY2_EVENT_*`.
- Alarm events use `ALARM_TYPE_*` constants (from `ShellyBindingConstants`), not the raw event string.
- `ALARM_TYPE_NONE` is silently discarded by `postEvent()` — no trigger fires. Correct for "alarm cleared".
- `postEvent()` filters non-alarm events through `ShellyBaseHandler.isAlarmEvent()` / `NON_ALARM_EVENTS`, a set of **uppercased** constants (2026-10-09, #20467, branch `shelly_fixalarm`). Add any new informational event or wake-up cause there by constant. The previous `switch (event.toUpperCase())` silently never matched lowercase Gen2 constants (`roller_calibrating`, `ota_*`), so those fired the alarm channel — never compare an uppercased value against raw Gen2 constants.
- Gen2 battery wake-ups reach `postEvent()` via `Shelly2ApiRpc` → `updateWakeupReason` (reason = `RESTARTED` for boot `software_restart`, otherwise the cause). The Sys docs list the causes `button`, `usb`, `periodic`, `status_update`, `alarm`, `alarm_test`, `undefined` (`SHELLY2_WAKEUPOCAUSE_*`); all are filtered, only `RESTARTED` is an alarm. The `alarm` cause is filtered because Flood/Smoke raise their own component events.
- `force=true` for alarm events; `force=false` for informational events (WiFi state changes).

**A channel published from `onNotifyEvent()` must also be written into `sensorData`/`relayStatus`:** the notify path and the poll path both feed the same channels but don't share a write. An event handler that only calls `updateChannel()` shows the right value for a few seconds, then gets overwritten by the next partial `NotifyStatus` republish, which re-reads the (stale) cache. Assign the cache field first, publish second. Test it as a sequence (event → `getSensorStatus()`) — a test asserting only the `updateChannel()` call passes against the broken code too.

**Match the full `<component>:<id>` key in notify events, never just a prefix:** Gen2+ events identify their source as `<component>:<id>` (`switch:0`, `presencezone:203`). Devices exposing several instances of one component send one event per instance, so a `startsWith("presencezone:")`-style match lets every instance overwrite the channels of the one the user configured. Compare against the specific key the device names in its own config, re-read it whenever config is re-read, and add the negative test (an event from a non-selected instance changes nothing).

## Gen2-Only Interface Methods

When adding a new method to `ShellyApiInterface` that only has a Gen2 implementation, add a stub to `Shelly1HttpApi` (worked example below is `setFloodConfig` — see `devices/flood.md` for the full Flood-specific config/channel picture):

```java
@Override
public void setFloodConfig(int id, @Nullable String alarmMode, int reportHoldoff) throws ShellyApiException {
    throw new ShellyApiException("Request not supported");
}
```

**Alternative for a no-op-safe optional capability:** when the Gen2-only capability has a sensible no-op default (rather than needing to signal "unsupported" via exception), add it to `ShellyApiInterface` as a `default` method with a no-op body instead of a per-implementation throwing stub — the other implementers (Gen1 HTTP, BLU) then need zero code changes.

## Virtual Components

**Availability:** Gen3 and Gen2 Pro devices only. Preview since firmware 1.1.0-beta3. API subject to change. IDs in range `[200..299]`, shared with LNM/PresenceZone/BTHome dynamic components — distinguish by key prefix (`boolean:`, `number:`, `text:`, `enum:`, `group:`, `button:`).

**Not currently integrated** (concept-only as of 2026-09, branch `shelly_vcomponents`, tracked by #19007). Full type/RPC spec, channel-mapping design, and API doc links: `devices/vcomponents.md`.

---

## LNM (Local Network Messaging)

**Availability:** Gen2, Gen3, Gen4. Preview — wire protocol may change. IDs in `[200..299]`.

LNM is a dynamic component that broadcasts component status updates and events over **UDP multicast** on the local network. Each instance has its own multicast group, TX components list, and receive socket. Multiple instances can coexist.

**Methods:** `LNM.Create(config, id?)` → `{id}` | `LNM.Delete(id)` | `LNM.GetConfig(id)` | `LNM.SetConfig(id, config)` | `LNM.GetStatus(id)` → `stats{tx_msgs,rx_msgs,since}` | `LNM.Call(id, method, params?)` (fire-and-forget RPC to the group, needs `rpc_enable`) — `config.addr` is required for `Create` (MCP-verified 2026-12-29)

**Config fields:**
- `addr` — multicast `ip:port` (e.g. `"239.1.1.1:3333"`); valid range 224.0.0.0/4; restart required to change
- `tx.enable` — broadcast component status updates
- `tx.components` — list of component keys to broadcast (e.g. `["switch:0","em1:0"]`); supported types: `switch`, `cover`, `input`, `light`, `pm1`, `em1`, `em`
- `rx.enable` — listen to multicast messages (webhook events `lnm.rx_status`/`lnm.rx_event`, script event `rx`)
- `rpc_enable` — execute RPC notifications received via `LNM.Call`

**Wire protocol:** 12-byte binary header (`magic="SL"`, version=0, payload_type=1, payload_len, meta_len=0, reserved) + JSON payload.

**JSON payload format:**
```json
{
  "device": "shellypro4pm-xxxxxxxxxxxx",
  "ts": 1774350200.41,
  "status": {
    "switch:0": {"id":0,"output":true,"apower":120.3},
    "em1:0": {"id":0,"voltage":237.1,"current":1.136,"act_power":269.5}
  },
  "events": [
    {"component":"input:0","id":0,"event":"single_push","ts":1774350200.41}
  ]
}
```

**RX events in scripts:**
```javascript
Shelly.addEventHandler(function(ev) {
  if (ev.name !== "lnm" || ev.info.event !== "rx") return;
  // ev.info.device, ev.info.status, ev.info.events
});
```

**Binding relevance:** Not currently integrated. For integration: treat LNM RX as an alternative to WebSocket for devices on isolated VLANs. LNM TX allows a hub device to push state to other Shelly devices without a broker.

---

## Do-Not-Repeat

- **`isCB` order**: always set `profile.isCB` before `fillRelaySettings` / `fillBreakerSettings`.
- **`isGen2` guards**: never add `&& profile.isGen2` inside `Shelly2ApiClient` or `Shelly2ApiRpc` — always true there.
- **`numMeters` duplication**: the relay-count fallback lives only in `initProfile()`. Don't add another copy.
- **Gen3 prefixes**: thing type IDs use `shellyplus*`; mDNS names use device-specific strings (`shellyduobulbg3`). Both entries required in `THING_TYPE_BY_SERVICE_NAME`.
- **`setXxxConfig()` empty string params**: `getString(null)` returns `""`. Treat empty string as `null` before building RPC params to avoid sending `"field":""` to the device (invalid for enum fields like `alarm_mode`).
- **`MAP_INPUT_EVENT_ID` must include `SHELLY2_EVENT_HOLDING`**: this entry (`SHELLY2_EVENT_HOLDING → SHELLY_EVENT_HOLDING`) was accidentally dropped during a conflict resolution. Omitting it silently breaks "hold" button events for all Gen2 devices.
- **`new ShellyInputState(is.id)` not no-arg**: when creating a placeholder input state in `updateInputStatus()`, use `new ShellyInputState(is.id)` (initializes `event=""`, `eventCount=0`). The no-arg constructor leaves both null.
- **`status.emeters.get(id)` bounds check**: always guard with `id < status.emeters.size()` before calling `.get()`. The list is pre-sized to `numMeters` during `initProfile()`, but firmware may send unexpected IDs.
- **Service name key case**: all service name keys in `THING_TYPE_BY_SERVICE_NAME` must be fully lowercase. A capital letter (e.g. `"Shellypro0110pm"`) causes discovery to never match.
- **`message.roller.calibrating` key**: the i18n key used by `ShellyBaseHandler.java` is `"roller.calibrating"` (maps to `message.roller.calibrating` in `shelly.properties`). Do not rename or collapse it to `message.calibrating`.
- **`initProfile()` must call `profile.initFromThingType(thingTypeUID)` at the top** — otherwise `isRGBW2`, `isDimmer`, `isLight`, and all other type flags are `false` in the discovery/test path. Added 2026-06-20.
- **`fromDeviceConfig` for `em1:x` devices:** `dc.em10 != null` alone must give `fromDeviceConfig=1` (single clamp, e.g. EM Mini). Only return 2 when `dc.em11 != null` as well. Wrong value creates phantom `meter2` channel group.
- **`createEMeterChannels` is pure data-driven** — never add `gen2 ||` blanket guards. Channel creation runs during the first HTTP poll; WS NotifyStatus pushes arrive after `channelsCreated=true` and never trigger this path.
- **`CHANNEL_EMETER_REACTPOWER`** (constant, was `CHANNEL_EMETER_REACTWATTS`), string ID `"reactivePower"`. Do not use the old constant name.
- **`CHANNEL_DEVST_ACCUTOTAL` removed** — both Gen1 and Gen2 paths now use `CHANNEL_DEVST_TOTALKWH` (`"totalKWH"`). Do not re-add `ACCUTOTAL`.
- **PresenceZone real-time updates use NotifyEvent ONLY** — not NotifyStatus. `presencezone:N` sends `event:"presence"` (value bool) and `event:"counter"` (num_objects int) in NotifyEvent frames. No extra polling code needed.
- **PresenceZone dynamic keys use TypeAdapterFactory, NOT `@SerializedName`:** `presencezone:200`, `presencezone:201`, ... are dynamic JSON keys. Use `@JsonAdapter(PresenceZoneConfigFactory.class)` on `Shelly2GetConfigResult` and `@JsonAdapter(PresenceZoneStatusFactory.class)` on `Shelly2DeviceStatusResult`. Do NOT add `@SuppressWarnings("unchecked")` on the `read()` method — triggers a JDT warning.
- **DTOs are pure data containers** — never add logic methods (predicates, computations) to DTO classes. Logic belongs in `ShellyComponents` or the relevant handler.
- **Add fields to existing DTO classes** — never create a new DTO class for a single field.
- **`Shelly2RGBStatus`, `Shelly2RGBCCTStatus`, `Shelly2RGBWStatus`** must be `static` inner classes of `Shelly2DeviceStatusResult`, not of `Shelly2DeviceStatus`.
- **GetConfig `"presence"` key has NO `:0` suffix** — the actual device sends `"presence": {...}` (not `"presence:0"`). Use `@SerializedName("presence")` on the field.
- **ArrayList field `@SerializedName` collision prevention** — when a `TypeAdapterFactory` populates an `ArrayList` field AND the field's Java name matches a JSON key holding an object (not array), Gson throws `Expected BEGIN_ARRAY but was BEGIN_OBJECT`. Fix: annotate the ArrayList with a synthetic key that doesn't exist in JSON, e.g. `@SerializedName("_presenceZoneList")`.
- **New writable control channels require a `ShellyRelayHandler` command case** — after adding a `CHANNEL_CTRL_*` constant, always add the matching `case CHANNEL_CTRL_*:` to the switch in `ShellyRelayHandler.handleDeviceCommand()`. Missing this makes the channel silently unresponsive.
- **L-series service-name prefix:** L-series devices (1L, 2L) use `shellyplus` prefix for ALL generations: `shellyplus1l`, `shellyplus1lg4`, `shellyplus2l`, `shellyplus2lg4`. Standard Gen3/4 switches use bare `shelly` prefix.
- **2PM relay/roller at discovery:** the service-name map always maps `shellyXpmgN` to the relay thing type. Roller mode is resolved after connection via `ROLLER_THING_TYPE_BY_DEVICE_TYPE`. No separate `-roller` service-name entry is needed.
- **New Gen2+ API material goes into a topic JsonDTO, not into `Shelly2ApiJsonDTO`:** when a feature brings its own API surface (a device family, component type, or RPC method group), put its constants/DTOs into a topic-scoped class in `internal.api2.dto` instead of growing `Shelly2ApiJsonDTO`. That file stays the home for the shared envelope and structures several topics use. Reference topic constants by static import so the dependency stays one-way; a generic structure may still hold a field filled from a topic type, but the type itself lives in the topic file.
- **Rebase conflicts in `Shelly2ApiJsonDTO.java` against a moving `main` — check for structural promotion and null-safety drift, not just content collisions:** a conflicted DTO file often has two non-feature causes: (1) the branch already refactored a nested class to a shared top-level static while `main` independently added its own nested copy in the old location — keep the shared top-level version, drop the stale nested duplicate (an existing `import ...OuterClass.PromotedClass` is the tell); (2) `main` picked up an unrelated null-safety pass (bare fields → `public @Nullable Type field;`) between branch creation and rebase — keep `main`'s newer style and re-add only the branch's own new fields in that style, and grep for any field `main` dropped before reflexively restoring it (if nothing references it, `main` deleted it on purpose).
- **A dedicated Gen2+ WebSocket endpoint reuses the single shared `WebSocketClient`, never creates its own:** a feature needing a genuinely separate WS endpoint (distinct URL path from the shared `/rpc` socket) should still be constructed with the one centrally-created, injected `WebSocketClient`, not a second client instance.

- **Device-level (Sys) DTOs go into `Shelly2DeviceJsonDTO` (2026-10-10):** put Gen2+ device-level config/service structures (Sys config, debug log, ...) into the shared `api2/dto/Shelly2DeviceJsonDTO`, not into one new DTO class per config category — the user wants a single device-specific DTO home rather than class sprawl.
- **Digest header for a non-`/rpc` endpoint (2026-10-10):** use `ShellyHttpClient.buildAuthHeader(method, uri, challenge)` (wraps the existing `buildAuthResponse`/`formatAuthResponse` core and the per-nonce nc counter) instead of hand-rolling HA1/HA2 — keeps one digest implementation.

### Do-Not-Repeat: NotifyEvent names vs. webhook names (2026-12-19)

The API docs list webhook event names qualified with the component (`smoke.alarm_test`, `flood.alarm`).
A NotifyEvent carries the bare name plus `component` (`{"component":"smoke:0","event":"alarm_test"}`, confirmed by a field log from matmai, PR #22487).
Never match NotifyEvent `event` against the webhook name alone; `Shelly2ApiRpc.getComponentEvent()` qualifies bare smoke/flood names.
Dynamic components (CameraZone, Virtual, BTHome) are missing from `Shelly.GetConfig`; read them with `Shelly.GetComponents` (`dynamic_only`, paged).
