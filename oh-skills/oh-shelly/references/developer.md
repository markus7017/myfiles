# Java / openHAB Conventions & Build

<!-- KEYWORDS: updateChannel, ShellyChannelCache, ShellyChannelDefinitions, ShellyUtils, @NonNullByDefault, @Nullable, getBool, getDouble, getString, getInteger, ShellyApiException, handleApiException, refreshStatus, volatile, synchronized, ShellyThingConfiguration, thingName, build, CI, SAT, Spotless, Maven, tests, Javadoc, @author, i18n shelly.properties, createChannel, chIndexed, grseq, chseq, label digit suffix, system:battery-level, system:low-battery, second power source, batteryLevel2, lowBattery2, label collision, Dimmer command completeness, IncreaseDecreaseType, OnOffType volume, Math.round percent RPC scale, buildBluApi mock construction pattern, Shelly2ApiRpc instance method test, switch block scope, Gson fromJson leniency, never write 0 for null -->

> **Generic conventions** (@NonNullByDefault, @Nullable, volatile/synchronized, OSGi lifecycle, updateChannel, i18n, test naming, Spotless, JDT pitfalls) are canonical in [`oh-generic/references/conventions.md`](../../../oh-generic/references/conventions.md). Sections below cover Shelly-specific patterns and ShellyUtils accessors.

## Null Safety

→ generic rule in `oh-generic/references/conventions.md` §Null Safety. Shelly-specific accessors:
`ShellyUtils.getBool()`, `getDouble()`, `getString()`, `getInteger()`.

## Immutability

- **Runtime configs** (`ShellyApiConfiguration`, `ShellyBindingRuntimeConfig`): all fields `private`, all access synchronized. `ShellyBindingRuntimeConfig` is mutated in-place via `update()` / `setHttpPort()` after `@Modified` callbacks. `ShellyApiConfiguration` exposes only getters externally; `realm` and `enableCoIOT` are updated via setters.
- **POJO configs** (`ShellyBindingConfiguration`, `ShellyThingConfiguration`): mutable, populated by the OH framework. Never stored as long-lived shared state.

## Thread Safety

→ generic rule in `oh-generic/references/conventions.md` §Thread Safety. Shelly-specific: `ShellyThingTable` guards all map access with `synchronized (this)`; both runtime configs are `synchronized` on `this` and held `volatile` in `ShellyHandlerFactory`/`ShellyBaseHandler`.

## New DTO Classes

New Gen2 status/RPC DTO classes go in `org.openhab.binding.shelly.internal.api2.dto`, one file per category (e.g. `ShellyMediaJsonDTO`, `ShellyThermostatJsonDTO`) — not the flat `internal.api2` package. "Category related" means one file per unrelated domain, not one shared mega-file: media and thermostat DTOs are separate files since they share no types. Established 2026-08 on `shelly_walldisplay_media` (moved both existing DTOs into the new subpackage retroactively via a commit-history reorg, then fixed up every importer: `ShellyComponents.java`, `Shelly1ApiJsonDTO.java`, `Shelly2ApiJsonDTO.java`).

## Exception Handling

- All API errors wrap to `ShellyApiException`.
- Handlers catch at the `refreshStatus()` / `handleCommand()` boundary and call `handleApiException()`.
- Never swallow exceptions silently inside the API layer.

## Channel Updates

→ generic rule in `oh-generic/references/conventions.md` §Channel Updates. Shelly-specific: use
`handler.updateChannel(group, channel, state)`, which routes through `ShellyChannelCache`. Never
write `0` when a source field is `null` — that publishes a false reading instead of leaving the
channel unset (see `devices/addon.md` §Do-Not-Repeat for the battery `value` null-guard precedent).

## Logging

- Use `thingName` as the log prefix in all messages inside handlers.
- API layer uses `ShellyApiConfiguration.getRealm()` as the prefix.
- Prefer `logger.isDebugEnabled()` guard for expensive string construction.

## i18n

→ generic rule in `oh-generic/references/conventions.md` §i18n (never edit non-EN `.properties`,
inline XML text not `@text/...`). Shelly-specific: only `shelly.properties` (English) is edited
directly; the inline-text XML rule applies to `config2.xml`, `device.xml`, `channels.xml`,
`shellyBlu.xml`, and thing-type XMLs (confirmed by jlaur, PR #19893).

## Adding a New Device

1. Add constants in `ShellyBindingConstants.java`
2. Add entry in `ShellyDevices.java` (thing-type group, capabilities)
   - If the device has a power meter but no `switch:x` or `pm1:x` component (e.g. Pro Dimmer PM, where PM is embedded in `light:x`), add an explicit entry to `THING_TYPE_CAP_NUM_METERS`. Without it `numMeters=0` and all meter channels are silently skipped.
3. Add `ThingTypeUID` mapping in `ShellyThingCreator.java`
4. Create `thing/shellyXxx.xml` (copy nearest equivalent)
5. Add i18n strings in `shelly.properties`
6. Add two test cases in `ShellyThingCreatorTest` (exact model string + alias)

## Adding a New Channel

1. Constant in `ShellyBindingConstants.java`
2. Channel definition in `ShellyChannelDefinitions.java`
3. Channel entry in `device.xml` (if static) or dynamic in `ShellyChannelDefinitions`
4. i18n entry in `shelly.properties`
5. State logic in `ShellyComponents.java`

## Adding a Binding-Wide Config Option

1. Add field + constant to `ShellyBindingConfiguration.java`
2. Handle it in `fromProperties(Map)` switch statement and add getter
3. Add field + getter to `ShellyBindingRuntimeConfig` constructor (copy from config)
4. Add entry in `binding.xml` `<config-description>`
5. Test in `ShellyBindingConfigurationTest`

## Java File Strategy

- For class structure exploration: `javap -p target/classes/org/openhab/binding/shelly/...`
- For single method: `grep -n "methodName" -A 30 src/.../MyClass.java`
- Full source read only when: implementing changes, debugging logic errors, verifying a specific block
- For dependency method signatures, read `method-signatures.md` — never read from `~/.m2/`
- If a method is missing from `method-signatures.md`, ask the user to add it before proceeding

## Largest Classes — Refactor Candidates (measured 2026-09-08)

`find src/main/java -name "*.java" -exec wc -l {} + | sort -rn` on a clean checkout. Listed for token-budget
awareness (a full read of the top 3 costs ~15-20K tokens combined) and as breakup candidates *if* a future
session touches one of these heavily — per `binding-lifecycle.md §4`, this is not a standing to-do, only
incremental/touched-code cleanup, never a big-bang rewrite.

| # | Class | LOC | Role | Breakup idea |
|---|---|---|---|---|
| 1 | `handler/ShellyBaseHandler.java` | 1869 | Abstract handler: lifecycle (init/dispose/bridge), thing status/watchdog, generic command dispatch, event/button triggering, channel-cache glue | Extract watchdog/connection-resilience (`restartWatchdog`, reconnect backoff) into a `ShellyDeviceWatchdog` helper; extract button/event triggering (`triggerButton`, `triggerChannel` callers) into a small dispatcher. Leave lifecycle+command dispatch as the base class's core job |
| 2 | `api2/Shelly2ApiClient.java` | 1797 | Gen2 HTTP/RPC transport base: auth, `initProfile`/`getDeviceProfile`, one `fillXSettings()` method per component type | Split `ShellyDeviceProfile` population (`fillRelaySettings`, `fillBreakerSettings`, ...) into a `Shelly2DeviceProfileBuilder`, keep this class as pure transport/auth |
| 3 | `api2/Shelly2ApiRpc.java` | 1759 | WebSocket RPC event handling: `onNotifyStatus`/`onNotifyEvent` dispatch across every component family, connect/reconnect | Same "topic JsonDTO" principle already applied to data (see below) applies to dispatch: one small per-family dispatcher (relay/meter/input/light/cover/vcomponents) instead of one growing `switch` |
| 4 | `api2/Shelly2ApiJsonDTO.java` | 1427 | Gen2 nested config/status DTO tree (BLE/Eth/Sys/Location/Sntp/Sleep/Debug/UI/...) | Already partway split via the "topic JsonDTO" convention (`ShellyCoverJsonDTO`, `ShellyVirtualComponentsJsonDTO` extracted). Continue extracting the remaining large nested trees (`Shelly2DeviceConfig` and its ~10 nested classes) the same way |
| 5 | `api1/Shelly1ApiJsonDTO.java` | 1411 | Gen1 equivalent DTO tree (relay/dimmer/roller/rgbw/meter/settings) | Same pattern as #4: per-component topic DTOs (`ShellySettingsRelay`+friends, `ShellySettingsRgbwLight`+friends) |
| 6 | `handler/ShellyComponents.java` | 1225 | Shared status-update/command-handling logic across component families (meter, light, vcomponents, ...) | Already loosely grouped by method; a physical split per family (`ShellyMeterComponents`, `ShellyLightComponents`, ...) would let a session touching one family read only that file |
| 7 | `provider/ShellyChannelDefinitions.java` | 1217 | Channel-type registry (data) + `createChannel()`/`getDefinition()`/dynamic-channel-set reconciliation (behavior) | Separate the static registration table (data, ~400 lines) from the creation/lookup/reconciliation logic (behavior) — a session doing pure "add a channel type" work would then only need the data half |
| 8 | `ShellyDevices.java` | 768 | `SHELLYDT_*`/`THING_TYPE_*` device-model constant tables | Mostly flat declarative data, not complexity — lower refactor ROI than the others; if ever split, by device family (Gen1/Plus/Pro/BLU) |
| 9 | `api1/Shelly1HttpApi.java` | 725 | Gen1 HTTP API: one method per settings/command endpoint | Split status/settings-fetch methods from command-send methods |
| 10 | `api1/Shelly1CoapHandler.java` | 683 | Gen1 CoIoT/CoAP: packet parsing/framing + sensor-id-to-channel mapping | Separate raw CoAP packet parsing from the sensor-id/channel mapping table |

## `createChannel()` Label Digit Suffix

`ShellyChannelDefinitions.createChannel()` appends a trailing digit to a channel's i18n label for two
distinct indexing patterns:

- **`grseq`** — last char of the *group* name (`meter1`, `meter2`, ...): repeated meter/relay groups.
- **`chseq`** — last char of the *channel name itself*, but only when `channelName` starts with one of
  `CHANNEL_INPUT`, `CHANNEL_BUTTON_TRIGGER`, `CHANNEL_STATUS_EVENTTYPE`, `CHANNEL_STATUS_EVENTCOUNT`,
  `CHANNEL_VCOMP_BOOLEAN`/`NUMBER`/`TEXT`/`ENUM` (the same allowlist `getDefinition()` uses to normalize
  indexed channel names, e.g. `input1`/`input2`, `button1Trigger`/`button2Trigger`, `boolean200`/`enum203`).
  `grseq` is the fallback sequence when `chseq` doesn't apply. `CHANNEL_VCOMP_BUTTON` is deliberately
  **not** listed separately in either allowlist — it's the same literal string `"button"` as
  `CHANNEL_BUTTON_TRIGGER`, so that entry already covers it; adding a redundant `CHANNEL_VCOMP_BUTTON`
  check is unreachable dead code (2026-09-08).

Without that allowlist gate, any channel name that happens to end in a digit as part of its fixed
identity — `energyHistMin1/2/3`, `lastPower1` — gets a bogus suffix appended (e.g. "Energy - Previous
Minute 1"). See `devices/meter.md` §Do-Not-Repeat for the 2026-07 bug and fix (commit `c689248ee1`).

**The whole digit-suffix branch is gated on `!channelDef.label.isEmpty()`** (line ~860). `label` comes
from an i18n lookup (`channel.<typeId>.label`) that resolves to `""` when the key is absent — which is
the normal case for a *core* ESH channel type like `system:button` (no binding-owned translation key).
Result: even a channel using `CHANNEL_BUTTON_TRIGGER`'s indexed name (`relay#button1`/`relay#button2`,
Plus Dimmer) never gets its digit suffix, because the gate never opens — not because `chseq`/`grseq`
picked the wrong sequence. Fix is a binding-owned label override in `shelly.properties` for that channel
type id, which both supplies the base text and unblocks the gate. Fixed 2026-07-28, commit `501efbb2cc`.

## Reusing a `system:*` Channel Type for a Second Instance — Label Collision

`createChannel()` only calls `builder.withLabel(...)` when `!channelDef.label.isEmpty()` (line ~860).
For a channel whose typeId is a core `system:*` type (e.g. `system:battery-level`,
`system:low-battery`), `channelDef.label` is **always empty** — no `channel-type.shelly.system.*` key
can ever exist for a core-owned type — so `withLabel()` is never called and the channel falls back
entirely to the core type's default label, with **no way to differentiate a second instance** through
this code path. The `chIndexed` digit-suffix logic (see above) can't help either: it's gated behind
the same `!channelDef.label.isEmpty()` check.

Pre-existing precedent for this exact collision: `CHANNEL_ESENSOR_TEMP1`-`TEMP5` all reuse
`system:outdoor-temperature` with no label differentiation. Don't treat that precedent as license to
repeat it in new code — when adding a genuinely new "second instance of a system-typed channel"
(found 2026-08-01: `batteryLevel2`/`lowBattery2` for a device's second `devicepower:N` component),
define a small binding-owned custom channel-type instead (copy the core type's `item-type`/`category`,
give it its own `<label>`/`<description>` + matching `shelly.properties` keys). This costs ~15 lines
in `device.xml` + 4 in `shelly.properties` and gets full label control for free, vs. leaving two
identically-labeled channels in the UI/"Add Equipment to Model" flow.

## Dimmer-Backed Channel Command Completeness

Every existing `Dimmer`-item channel handler in this binding (relay/light brightness, roller position)
branches on all three command types a `Dimmer` item can receive: `PercentType`, `OnOffType`, and
`IncreaseDecreaseType` (see `handleBrightness()` in `ShellyRelayHandler.java` for the reference
pattern — `OnOffType` maps to a full-scale set, `IncreaseDecreaseType` reads back the current value via
`getChannelValue(group, channel)` and steps by `DIM_STEPSIZE`). A new `Dimmer` channel that only
checks `instanceof PercentType` silently drops `OnOffType`/`IncreaseDecreaseType` commands with no
state change and no log line — found 2026-08-01 on the new `media#volume` channel (PR review finding,
not caught until an explicit review pass). Always implement all three for a new Dimmer channel, or
explicitly log+document a percent-only restriction if that's intentional.

**Percent → coarse RPC scale conversion:** when a channel's percent value (0-100) maps down to a
coarse device-side integer scale (e.g. Wall Display media volume, RPC range 0-10), use
`Math.round(percent / 10.0)`, not `percent / 10` integer division — integer division truncates toward
zero, so 1-9% always collapses to RPC `0` (mute) and 95% collapses to RPC `9` instead of rounding to
`10`. The read-back path (multiplying the RPC value back up, e.g. `volume * 10`) is exact since it only
ever produces multiples of 10, so a truncating write makes the UI visibly "snap down" after every
set-volume command.

## Device Simulation Tests for Channel Creation

`ShellyChannelDefinitions` is an OSGi `@Component`. Its static `CHANNEL_DEFINITIONS` map is populated
by the `@Activate` constructor (injected `ShellyTranslationProvider`). Unit tests must bootstrap it:

```java
@BeforeAll
static void initChannelDefs() {
    ShellyTranslationProvider tp = mock(ShellyTranslationProvider.class);
    when(tp.get(anyString())).thenReturn("");
    new ShellyChannelDefinitions(tp); // populates static CHANNEL_DEFINITIONS
}
```

Then call `createEMeterChannels(thing, profile, emeter, group)` directly. `Thing` is a Mockito mock
returning `new ThingUID(BINDING_ID, "shellyplugs1pm", "test")` from `getUID()` and `null` from
`getHandler()`. The returned `Map<String, Channel>` keys can be asserted with `hasKey()` / `not(hasKey())`.

**Test matrix for Plus/Pro devices (see `ha-inspiration.md` §1 for motivation):**

| Device class | `apparentPower` set? | `frequency` set? | `reactive` set? |
|---|---|---|---|
| Plus 1PM / Pro 1PM / Pro 2PM / Pro 4PM (pm1/switch path) | ✗ | Gen4 only | ✗ |
| Pro 3EM per phase (em:0 path) | ✓ | ✓ | ✓ |
| Pro EM-50 / EM Mini per clamp (em1:0 path) | ✓ | ✓ | ✗ |
| Gen1 ShellyEM | ✗ | ✗ | ✗ |
| Gen1 3EM | ✗ | ✗ | ✓ |

Planned class: `ShellyEMeterChannelCreationTest` in the `handler` test package.

**Testing a `Shelly2ApiRpc`/`Shelly2ApiClient` instance method (not just a static helper) — reuse the
`ShellyBluApiTest.buildBluApi()` mock-construction pattern:** mock `Thing` (stub `getUID()`/`getThingTypeUID()`
as needed), a real `ShellyDeviceProfile` (mutate public fields directly rather than driving them through
`initFromThingType()`), mock `ShellyThingInterface` wired via `when(thing.getProfile())`/`getHttpClient()`/`getThing()`,
a real `ShellyApiConfiguration`/`ShellyBindingRuntimeConfig` (via `ShellyBindingConfiguration.fromProperties(...)` +
a no-op `NetworkAddressService`), then construct the real API object through its public constructor and use
`setField()` reflection for any private field the constructor doesn't expose (e.g. inject a mocked socket
rather than calling `initialize()`, which would need a real `WebSocketClient`).

## Java Gotchas

- **`switch` block-scope — sibling `case` labels share one variable scope:** all `case` labels within a
  single `switch` share one block scope, so a local declared with its type keyword in one `case` cannot
  be redeclared with the same name and a type keyword in a later sibling `case` — compile error
  "variable already defined in this scope". Either reuse the name bare (no type keyword) or pick a
  distinct name for the new case's local.
- **Gson `fromJson(JsonElement, Class)` is more lenient than `fromJson(String, Class)`:** the tree-based
  reader silently truncates a fractional double merged onto an `Integer` DTO field (no exception),
  unlike the strict streaming reader — but a `JsonArray` merged onto a scalar field still throws
  `JsonSyntaxException` via either reader. Verify exception-throwing claims empirically per case; don't
  assume streaming-reader behavior carries over to the tree-based path. `BTHomeDecoder.addValue()`
  restricts array accumulation to an explicit `ARRAY_CAPABLE_NAMES` allow-list for this reason — any
  other repeated BTHome object id overwrites (last reading wins) instead of ever producing a mismatched
  array.
`ChannelBuilder.create()` from openhab-core is plain Java — no OSGi needed.

## Build Commands

→ generic commands in `oh-generic/references/conventions.md` §Build. Shelly-specific extras:

```bash
# Run a single test class
mvn test -pl :org.openhab.binding.shelly -Dtest=ShellyThingTableTest

# Run multiple test classes
mvn test -pl :org.openhab.binding.shelly -Dtest="ShellyBindingConfigurationTest,ShellyApiConfigurationTest"

# From repo root (cross-module dependency check)
mvn clean install -pl :org.openhab.binding.shelly -am
```

Always run from the repo root (`/Users/mmichels/Dev/openhab-5.2/git/openhab-addons`), not the bundle directory.

## Formatting

→ generic rules in `oh-generic/references/conventions.md` §Formatting Rules.

## Test Patterns

| Test class | What it tests |
|---|---|
| `ShellyBindingConfigurationTest` | `ShellyBindingConfiguration` POJO + `ShellyBindingRuntimeConfig` |
| `ShellyApiConfigurationTest` | `ShellyApiConfiguration` URL construction, credential merge, event flags |
| `ShellyThingConfigurationTest` | `ShellyThingConfiguration` POJO getters |
| `ShellyDevicesTest` | Thing type ↔ device capability mapping |
| `ShellyDeviceProfileTest` | `resolveNumMeters()` priority chain, Gen3 bulb profile flags |
| `ShellyThingCreatorTest` | Model string → `ThingTypeUID` (181 parameterised cases; requires dual alias entries) |
| `ShellyMDNSDiscoveryParticipantTest` | Service name validation |
| `ShellyUtilsTest` | Utility method coverage |
| `ShellyComponentsTest` | Meter update paths (null/bounds guards, routing, neutral current) |
| `Shelly2GetDeviceProfileTest` | `initProfile()` / `getDeviceProfile()` via `StubApiClient` |
| `Shelly2DuoBulbDtoTest` (renamed 2026-08-29 from `Shelly2DuoBulbProfileTest`) | CCT/RGBCCT DTO deserialization, null-ct, mode detection |
| `Shelly2ApiRpcDuoBulbDispatchTest` | Gen3 bulb RPC dispatch via `StubApiRpc` (CCT.*/RGBCCT.* method + payload guards: CCT.Set needs on/brightness/ct, RGBCCT.Set repeats current `ison`) |
| `Shelly2ApiClientDuoBulbStatusTest` | `applyBulbLightSettings()`/`applyLightStatus()` mapping for cct:0/rgbcct:0 |
| `ShellyChannelDefinitionsLightTest` | `createLightChannels()` routing: white group vs indexed group, `whiteTempDuo` (Number:Temperature) override for Gen3 bulbs, no `control#power` for Gen3 bulbs |
| `ShellyBluApiTest` | `getStatus()` / `getSensorStatus()` connection guards |
| `ShellyBluWS90Test` | WS90 DTO deserialization, `Speed[]` → wind/gust mapping, `Moisture` → rain boolean, null/empty array guards |
| `Shelly2ApiClientTest` | `EM1Data` clamp/returned-energy mapping — phase-A-vs-clamp-field precedence, single-clamp device-level total (regression coverage for #18166/#20959) |
| `Shelly2ApiRpcOnConnectTest` | `onConnect()` reconnect handling — re-arms the periodic status push + triggers an immediate poll only when `profile.initialized && alwaysOn` (genuine reconnect, not first connect, not battery devices) |

### Test Method Naming

→ generic camelCase rule in `oh-generic/references/conventions.md` §Test Conventions. Follow the
pattern of the existing `ShellyDeviceProfileTest`: `subjectExpectedBehavior()` (e.g. `floodDeviceProfile`, `updateFromStatusHasRelays`).

**`StubApiClient`:** Subclass of `Shelly2ApiClient` that overrides `apiRequest()` to return fixed DTOs — no HTTP, no WebSocket needed. (Generic stub/unchecked-cast warning rule → `oh-generic/references/conventions.md` §Test Conventions.)

**Config tests:** Construct via `ShellyBindingConfiguration.fromProperties(Map.of(...))` + `new ShellyBindingRuntimeConfig(raw, nullNas())`. No I/O.

**BLU tests:** Mock `Thing`, `ShellyThingInterface`, `HttpClient`, `WebSocketClient`; set private `connected` via reflection.

**Mockito:** Inherited from root pom (currently 5.23.0). Do NOT add `mockito-core` to the binding's `pom.xml`.

## Adding a New BLU Device

Steps beyond the standard "Adding a New Device" checklist:

1. Add constants in `ShellyBindingConstants.java`: `THING_TYPE_SHELLYBLU*`, `SHELLYDT_BLUCLASS_*`, `SHELLYDT_BLU*`
2. Add `isXxx = THING_TYPE_SHELLYBLU*.equals(thingTypeUID)` flag in `ShellyDeviceProfile`; include in `isSensor` and/or `isBlu` as appropriate
3. Add DTO fields to `Shelly2NotifyBluEventData` (boxed types, `@SerializedName` for BTHome field names)
4. Add `ALLTERCO_DEVICE_NAME_PREFIX` entry for the device class prefix in `oh-blu-scanner.js`
5. Add BTH object-ID entries in the script's `BTH` map; add to `FORCE_ARRAY_VALUES` any field that occurs multiple times per packet
6. Map event data → `ShellyStatusSensor` in `ShellyBluApi.onNotifyEvent()`
7. Add channel updates in `ShellyComponents.updateBluSensor()` under `if (profile.isXxx)`
8. Add channel-type definitions to `channels.xml`; add entries to `ShellyChannelDefinitions` channel registry
9. Add i18n keys in `shelly.properties`
10. Add tests: DTO deserialization, array mapping, null cases

## Channel Semantic Tags

→ generic tag vocabulary in `oh-generic/references/conventions.md` §Channel Semantic Tags.
Shelly-specific: wind direction uses `<tag>Wind</tag>` (property) + `<category>wind</category>` —
do NOT use `Angle`, it is not in the vocabulary.

## `postEvent()` / `device#alarm` Trigger Semantics

`ShellyBaseHandler.postEvent(String event, boolean force)` routes to the `device#alarm` trigger channel via `triggerChannel()`. Important dispatch rules:

- `ALARM_TYPE_NONE` (`"NONE"`) is **silently discarded** — no channel trigger, no log entry. Use it when the alarm-cleared transition should produce no event (e.g. `flood.alarm_off`).
- All other `ALARM_TYPE_*` constants (`FLOOD`, `SENSOR_ERROR`, `SMOKE`, `VIBRATION`, etc.) trigger the channel and update the channel cache.
- Non-alarm device events (e.g. WiFi connect/disconnect) pass raw `SHELLY2_EVENT_*` strings — these are logged but also trigger the alarm channel as a side-effect. Use `force=false` for those to suppress the forced update.
- Always use named constants in `postEvent()` calls — never pass `e.event` (the raw string from the JSON), to stay defensive against unexpected strings from firmware.

## Common Pitfalls

→ generic JDT/compiler pitfalls (compound-condition field guard, qualified nested-type `@Nullable`,
ternary null-flow, `@Nullable Integer` auto-unboxing, Javadoc `{@link}` import false-positive,
unused-field-vs-unused-assignment, stale `.class` files, `markdownlint` MD012) are canonical in
`oh-generic/references/conventions.md` §Common Pitfalls. Shelly-specific below.

- **When to add Javadoc:** Add a Javadoc comment on any public method where the *why* or the *non-obvious invariants* are not clear from the signature alone. Good candidates: channel-creation methods (document the data-driven gating pattern and which generation applies), profile-init methods (document the ordering invariants), static maps with invariants (`THING_TYPE_CAP_NUM_METERS` — document the relay-count fallback consequence). One-liner getters and setters do not need Javadoc.
- **Sensor config channel guards:** When a device has both an optional String config field and a numeric config field, use separate guards for each — never gate both on `!stringField.isEmpty()`. Example: `alarmMode` is empty when cable is unplugged; `reportHoldoff` is always valid (see `devices/flood.md` for the full Flood-specific channel/config picture this pattern is drawn from). Correct pattern:
  ```java
  if (profile.isFlood && profile.isGen2) {
      if (!profile.floodAlarmMode.isEmpty()) {
          updateChannel(GROUP_CONTROL, CHANNEL_FLOOD_ALARM_MODE, ...);
      }
      updateChannel(GROUP_CONTROL, CHANNEL_FLOOD_REPORT_HOLDOFF, ...); // unconditional
  }
  ```
- **Duplicate ITEMT constants:** Never add a new `ITEMT_*` constant with the same string value as an existing one. `ITEMT_DISTANCE = "Number:Length"` covers both metric distances and precipitation (mm). Adding `ITEMT_LENGTH = "Number:Length"` was a mistake; unit conversion handles mm vs m.

## Test Patterns — Do-Not-Repeat

→ generic test pitfalls (`assertNotNull` after `gson.fromJson()`, no Javadoc in test classes,
`RuntimeException` SAT violation, Mockito null warnings, `gh api` multiline body) are canonical in
`oh-generic/references/conventions.md` §Test Conventions and `git-workflow.md` §Tooling Notes.
Shelly-specific below.

- **`ShellyThingCreatorTest` has TWO separate providers** — never mix them: (1) `provideTestCasesForGetThingUIDReturnsThingUidAccordingToRuleset` → service-name tests, args `(serviceName, mode, expectedType)`, calls `getThingUID(serviceName, "", mode)`. (2) `provideTestCasesForGetThingUIDReturnsThingUidByDeviceType` → model-ID tests, args `(deviceType, mode, expectedType)`, calls `getThingUID("x-" + DEVICE_ID, deviceType, mode)`. New devices need one entry in each.

## Markdown Formatting Rules

→ generic markdownlint rules (MD012, MD056, `-Dmarkdownlint.skip=true` gate) are canonical in
`oh-generic/references/conventions.md` §Formatting Rules. Shelly-specific below.

**Exclusions file:** `bundles/org.openhab.binding.shelly/.markdownlint-cli2.yaml`

**Run lint standalone:**
```bash
cd /Users/mmichels/Dev/openhab-5.2/git/openhab-addons/bundles/org.openhab.binding.shelly
npx markdownlint-cli2 "**/*.md" "!**/target/**" --config ../../.github/markdownlint.yaml
```

**README meter channel tables and `doc/PowerMeter.md` are no longer a pair (changed 2026-07-10).** `doc/PowerMeter.md` is meter-**facts**-only now (units/conversion, power-factor range, returned-energy behavior, device support matrix) — it has no channel IDs or migration notes. Channel-rename/migration/deprecated-channel handling lives in exactly one place: the README's `### Channel Migration and Deprecated Channels` section under `## Channels`. Do not scatter migration notes per-device-table or back into `PowerMeter.md`; add new rename rows to the single consolidated table instead.

**MD029 ordered-list style is `1/1/1`, not incrementing.** `.github/markdownlint.yaml` requires every ordered-list item to be literally prefixed `1.` (not `1. 2. 3.`). This applies to every `.md` file the full build lints, including scratch/draft files.

**The full `mvn clean install` build lints every `.md` file inside the bundle directory** (via `frontend-maven-plugin`/markdownlint-cli2), even untracked scratch files not meant for the PR (e.g. a `pr_draft_*.md` note). A stray draft file with a markdownlint violation fails the whole build — fix it (or keep it markdownlint-clean from the start) rather than assuming untracked files are invisible to CI-equivalent checks.

## Device Registration (Pure Registration PRs)

When a new Gen4 device maps to an **existing** thing type, only these files are touched:
- `ShellyDevices.java` — new `SHELLYDT_*` constant, entry in `THING_TYPE_BY_DEVICE_TYPE`, entry in `THING_TYPE_BY_SERVICE_NAME`
- `ShellyThingCreatorTest.java` — service-name test case, device-type test case, combined test case for relay/roller devices
- `README.md` — add model string to existing device-table row

No new XML, handlers, channel types, i18n entries, or `THING_TYPE_CAP_*` entries.

**L-series service-name prefix:** L-series devices (1L, 2L) use `shellyplus` prefix for ALL generations: `shellyplus1l`, `shellyplus1lg4`, `shellyplus2l`, `shellyplus2lg4`.

**2PM relay/roller at discovery:** service-name map always maps `shellyXpmgN` to the relay thing type. Roller mode resolved after connection. No separate `-roller` service-name entry needed.

## PR Scope Review & Hardening Checklist

Run this checklist whenever asked to "review PR scope and harden changes":

1. **`git diff <merge-base>..HEAD --stat -- bundles/org.openhab.binding.shelly/`** — confirm only expected files changed; no accidental extras.
2. **Full test suite:** `mvn test -pl :org.openhab.binding.shelly` (includes markdownlint — do NOT skip).
3. **README.md lint:** if README was modified, explicitly verify 0 errors. Look for MD056 (table row column count mismatch).
4. **Null-safety sweep + compile warnings:** run `mvn clean install` and fix ALL `[WARNING]` lines in Shelly source files. Patterns: `@Nullable` field unboxing → extract to local; Mockito `@SuppressWarnings({ "null" })` at class level.
5. **`SUPPORTED_THING_TYPES` redundancy:** if a new thing type is in `THING_TYPE_BY_DEVICE_TYPE`, do NOT also add it explicitly to the `Set.of(THING_TYPE_SHELLYUNKNOWN, ...)` call.
6. **Channel command routing:** verify `RefreshType` is filtered before `handleCommand` switch (it is — line 438 of `ShellyBaseHandler`); no need to guard individual cases.
7. **Service name keys:** must be all-lowercase in `THING_TYPE_BY_SERVICE_NAME`.
8. **i18n completeness:** every new `<thing-type>`, `<channel-group-type>`, `<channel-type>` in XML needs matching label + description keys in `shelly.properties`.

## Git Commits — Do-Not-Repeat

- **`git commit -s -m "$(cat <<'EOF' ... EOF)"` can fail with a bash heredoc syntax error** (`unexpected EOF while looking for matching ''`) depending on the exact body content. Fix: write the message to a plain text file (scratchpad dir) and use `git commit -s -F <file>` instead — reliable for any multi-line commit message.
- **No decorative section-header comments** — never write `// ── Section Title ──────────────` style lines in any Java source file (including tests). Plain comments or no comment; method/test names communicate structure.
- **Branch history pollution fix** — when a branch accumulates unrelated upstream commits (e.g., after a bad `git pull --rebase`): `git reset --hard upstream/main`, then `git cherry-pick <sha1> <sha2> ...` for topic commits only, then `git push --force fork <branch>`. The `fork` remote is `markus7017/openhab-addons`; `origin` fetch is `openhab/openhab-addons`.
