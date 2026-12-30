# LoRa Add-On Reference

<!-- KEYWORDS: LoRa Addon, loraAddon, Pro LoRa, shellyloraaddon, EU868, AES-CCM, loraAddon channel group, lora -->

## Products

### Shelly Pro LoRa Add-On
- Form factor: DIN-rail clip-on for Pro series
- Band: EU868, AES-CCM encryption, firmware ≥ 2.0
- Supported Pro devices: Pro 1, Pro 1PM, Pro 2, Pro 2PM, Pro 3EM, EM-50, Pro Dimmer 1PM, Pro Dimmer 2PM, Pro Dimmer 0/1-10V PM, Pro RGBWW PM
- KB: https://kb.shelly.cloud/knowledge-base/shelly-pro-lora-add-on

### Shelly LoRa Add-On (Plus/Gen3/Gen4)
- Form factor: standard plug-in add-on
- Supported devices: Gen3 and Gen4 ONLY — not Gen2 Plus
- Supported: 1 Gen3/Gen4, 1PM Gen3/Gen4, 2PM Gen3/Gen4, Dimmer 0/1-10V PM Gen3/Gen4, EM Gen3/Gen4, Shutter Gen3/Gen4
- KB: https://kb.shelly.cloud/knowledge-base/shelly-lora-add-on

## XML Thing-Type Configuration

Each supported device needs `<channel-group id="lora" typeId="loraAddon"/>`, placed before `<channel-group id="device" .../>`.

- `shellyGen2_relay.xml`: `shellypro1`, `shellypro1pm`, `shellypro2`, `shellypro2pm-relay/-roller`, `shellypro3em`, `shellyproem50`, `shellyprodm2pm`, `shellyplus1`, `shellyplus1pm`, `shellyplus2pm-relay/-roller`, `shellyplusem`, `shellyplus10v`, `shellyplusshutter`
- `shellyGen2_lights.xml`: `shellyprorgbwwpm` (added 2026-08-29 — the light handler was missing the group although the KB lists the device)
- NOT `shellyplusdimmer` (wall dimmer Gen3): the KB explicitly excludes it; wall dimmer does not support any add-ons

When adding a device to the LoRa list, check **both** XML files — a device whose handler is `ShellyLightHandler` lives in `shellyGen2_lights.xml`.

## Detection (auto — since 2026-07-06)

`lora100` is only present in `Shelly.GetConfig` when the add-on is installed; re-evaluated on every config refresh so removal is detected too.

`Shelly2ApiClient.initProfile()` (current, 2026-08-29):
```java
if (dc.lora100 != null) {
    profile.settings.loraDetected = true;
    profile.settings.loraRxEnabled = !Boolean.FALSE.equals(dc.lora100.rxEnabled); // rx_enable optional, default on
    profile.settings.loraComponentIds = new Integer[] { dc.lora100.id != null ? dc.lora100.id : 100 };
} else {
    profile.settings.loraDetected = false;
    profile.settings.loraRxEnabled = false;
    profile.settings.loraComponentIds = null;
}
```

`ShellyDeviceSettings` fields (`Shelly1ApiJsonDTO.java`) are primitives: `boolean loraDetected`, `boolean loraRxEnabled`, `Integer[] loraComponentIds` (null until detected).

**`rx_enable` defaults to enabled** per API docs — `getBool(null)`/`Boolean.TRUE.equals(null)` silently disabled RX on devices that omit the field (bug fixed 2026-08-29).

## Channel Definitions

Channel group: `CHANNEL_GROUP_LORA = "lora"` / `CHGR_LORA`

| Channel constant | Type | Description | Created when |
|---|---|---|---|
| `CHANNEL_LORA_RXDATA` | String | Decoded UTF-8 text | `loraRxEnabled` |
| `CHANNEL_LORA_RXDATARAW` | String | Raw Base64 (advanced) | `loraRxEnabled` |
| `CHANNEL_LORA_RXBYTES` | Number:DataAmount | Total bytes received | `loraRxEnabled` |
| `CHANNEL_LORA_TXDATA` | String | Text to encode+send | `loraDetected` |
| `CHANNEL_LORA_TXDATARAW` | String | Raw Base64 to send (advanced) | `loraDetected` |
| `CHANNEL_LORA_TXBYTES` | Number:DataAmount | Total bytes sent | `loraDetected` |
| `CHANNEL_LORA_TXERRORS` | Number | Send failures | `loraDetected` |
| `CHANNEL_LORA_RSSI` | Number:Power (`unitHint="dBm"`) | RSSI of last packet | `loraRxEnabled` |
| `CHANNEL_LORA_SNR` | Number:Dimensionless (`ITEMT_DIMENSIONLESS`, `unitHint="dB"`) | SNR of last packet | `loraRxEnabled` |
| `CHANNEL_LORA_AIRTIME` | Number:Time | Air time during the **last 60 minutes** (`air_time_hr_ms`), not cumulative | `loraDetected` |

`ShellyChannelDefinitions.createLoraChannels(Thing, ShellyDeviceProfile)` — 2 args since 2026-08-29 (the status param was unused).
`ShellyChannelDefinitions.getObsoleteLoraChannelIds(profile)` — `lora#*` ids that must go (all when not detected, RX-only when RX disabled).

### Lifecycle (ShellyComponents.updateDeviceStatus, Gen2 only)
```java
if (profile.isGen2) {
    thingHandler.updateThingChannels(Map.of(), ShellyChannelDefinitions.createLoraChannels(thingHandler.getThing(), profile));
    reconcileLoraChannels(thingHandler, profile);   // removeChannels(obsolete) + drop addonFirmware property
}
```
`updateThingChannels()` is **not** gated by `channelsCreated` (`addMissingChannelDefinitions` skips existing channels), so an add-on plugged in after initialization gets its channels on the next cycle. Passing the map only to `updateChannelDefinitions()` is a dead path once `channelsCreated` is true (bug fixed 2026-08-29). `ShellyBaseHandler.removeChannels()` returns early without `editThing()` when nothing is actually present.

## RX Event Handling (Shelly2ApiRpc.onNotifyEvent)

Events: `"lora"` (`SHELLY2_EVENT_LORADATA`, raw `LoRa.SendBytes` datagram) **and** `"user_rx"` (`SHELLY2_EVENT_LORA_USERRX`, SheLR datagram from `LoRa.Send`, info additionally has `sender`). Component is `lora:100`, `id` 100. Payload sits in `e.info` (`Shelly2NotifyEventLoraInfo`: `data`, `sender`, `Double rssi`, `Double snr`, `Long tsu`) — no JSON patching anymore.

```java
case SHELLY2_EVENT_LORADATA:
case SHELLY2_EVENT_LORA_USERRX:
    Shelly2NotifyEventLoraInfo loraInfo = e.info;
    String loraRaw = loraInfo != null ? loraInfo.data : null;
    if (loraRaw != null) {
        updateChannel(CHANNEL_GROUP_LORA, CHANNEL_LORA_RXDATARAW, getStringType(loraRaw));   // always
        byte[] rxBytes = Base64.getDecoder().decode(fixBase64Padding(loraRaw));            // IllegalArgumentException → debug
        String rxData = decodeUtf8Strict(rxBytes);                                          // null on invalid UTF-8 → text channel untouched
        ...
    }
    if (loraInfo != null && loraInfo.rssi != null) { updateChannel(..RSSI.., toQuantityType(loraInfo.rssi, Units.DECIBEL_MILLIWATTS)); }
    if (loraInfo != null && loraInfo.snr != null)  { updateChannel(..SNR..,  toQuantityType(loraInfo.snr, Units.DECIBEL)); }
    getThing().postEvent(ALARM_TYPE_LORA_RECEIVED, true);   // forced: value never changes between packets
```
rssi/snr are only written when present (an event without them must not reset the channels to UNDEF) and are `Double` — firmware may report fractional SNR.

## TX Channel Handling (ShellyComponents.handleLoraCommand)

Shared for all handler types, invoked from `ShellyBaseHandler.handleCommand()` for `lora#*` channels (light handlers included — never put add-on logic into `ShellyRelayHandler` only).

- `CHANNEL_LORA_TXDATA`: text → `Base64.getEncoder()` → `api.loraSendData(0, rawData)` → mirror into `dataTxRaw`. Empty command ignored.
- `CHANNEL_LORA_TXDATARAW`: `fixBase64Padding` → decode (validates) → send the **padded** string → mirror decoded text into `dataTx` only if `decodeUtf8Strict` succeeds. Invalid Base64 → WARN, nothing sent.

Gen1 `Shelly1HttpApi.loraSendData` throws `ShellyApiException("Request not supported")` (was a silent no-op).

## Status Channel Updates (ShellyComponents.updateLoraStatus)

Called from `Shelly2ApiClient.fillDeviceStatus()` → private `updateLoraStatus(result.lora100)` (`throws ShellyApiException` because `getThing()` does) for both the WS `NotifyStatus` and the HTTP poll path. Every field is null-guarded — NotifyStatus is a delta, omitted fields must not be overwritten:

- `rxBytes`/`txBytes` → `toQuantityType(x, Units.BYTE)`; `txErrors` → `getDecimal`; `airtime` → `toQuantityType(x, MetricPrefix.MILLI(Units.SECOND))`
- `fw` → thing property `addonFirmware` (`PROPERTY_ADDON_FIRMWARE`), written only when it changes (`profile.addOnFw`); removed by `reconcileLoraChannels` when the add-on disappears

**Never** cast via `(double) getLong(...)` — masks null as 0.

## loraSendData (Shelly2ApiRpc.java)

`LoRa.SendBytes {id, data}` with `id = profile.settings.loraComponentIds[index]` (fallback 100); throws `ShellyApiException` on missing component ids / bad index. Array is `Integer[]` (boxed) — extract to a local to avoid the JDT unboxing warning.

## DTO Classes (Shelly2ApiJsonDTO.java)

- `Shelly2DeviceConfigLora` (field `lora100` of `Shelly2DeviceConfig`): `id`, `freq`, `bw`, `dr`, `cr`, `plen`, `txp`, `@SerializedName("rx_enable") Boolean rxEnabled`, `@SerializedName("band_plan") String bandPlan` — all `@Nullable`
- `Shelly2DeviceStatusLora`: `id`, `bytes_recd`→`rxBytes`, `bytes_sent`→`txBytes`, `send_fails`→`txErrors`, `air_time_hr_ms`→`airtime`, `fw_version`→`fw`, `available_updates`, `flags`, `errors` — all `@Nullable`
- `Shelly2NotifyEventLoraInfo` (field `info` of `Shelly2NotifyEvent`): `String data`, `String sender` (user_rx only), `Double rssi`, `Double snr`, `Long tsu`

## Base64 Padding Rules

Java `Base64.getDecoder()` is strict — throws `IllegalArgumentException` on unpadded input.
Shelly firmware often omits `=` padding.

Padding fix (use `%4` on length):
- `len % 4 == 2` → append `"=="`
- `len % 4 == 3` → append `"="`
- `len % 4 == 0` → no padding needed
- `len % 4 == 1` → invalid Base64 (no valid padding)

Always wrap decode in try-catch for `IllegalArgumentException` to handle invalid-char payloads.

## Band Plans

Confirmed via API docs (`https://shelly-api-docs.shelly.cloud/gen2/Addons/ShellyLoRaAddon`):
- `LoRa.GetConfig` returns `band_plan` string field — values: `"EU868"`, `"US915"`, `"BR915-928"`, `"AU915-928"` (AU915 support added in fw 2.2.0, 2026-11-11; exact `band_plan` string not re-verified)
- Field name is `band_plan` (NOT `rf_plan` — do not confuse)
- Added `@SerializedName("band_plan") public @Nullable String bandPlan` to `Shelly2DeviceConfigLora` (2026-06-21)
- Pro LoRa supports EU868 only; Plus LoRa supports EU868, US915, BR915-928

## LoRa.Send vs LoRa.SendBytes

Two send methods exist:
- `LoRa.SendBytes` — simple raw datagram, `id` + `data` (Base64) params. Used by `loraSendData()` in binding.
- `LoRa.Send` — SheLR protocol (encrypted P2P), adds `lr_addr`, `tx_key`, `tx_key_id` params. NOT implemented in current binding. Since fw 2.2.0 SheLR is also a dynamic component (`SheLr.Create/Delete/GetConfig/SetConfig/GetStatus/Send/Call/Notify/ResetRxCounter`, see MCP `docs/DynamicComponents/SheLr/SheLr.md`); 2.2.0 also exposes the payload length limit for the current LoRa config (MCP changelog, 2026-12-29).

`SHELLYRPC_METHOD_LORA_SENDDATA = "LoRa.SendBytes"` is correct.

## DTO Additions (2026-06-21)

`Shelly2DeviceStatusLora` (GetStatus response) also has:
- `flags` → `ArrayList<String>`: e.g. `"duty_cycle_limit"`, `"send_blocked"`, `"lp_mode"`
- `errors` → `ArrayList<String>`: error descriptions

Both added as `@Nullable ArrayList<String>` (2026-06-21).

## Do-Not-Repeat

- `loraSendData()` must throw `ShellyApiException` (not `IllegalArgumentException`) — the interface declares `throws ShellyApiException`. Fixed 2026-06-21.
- `loraSignal` channel description was wrong ("0-4 signal strength") — actual RSSI is in dBm (negative values like -80). Fixed 2026-06-21.
- `loraSNR` category was `Flow` which is wrong. Should be `QualityOfService`. Fixed 2026-06-21.
- Base64 padding fix (`ShellyUtils.fixBase64Padding`) is the authoritative helper. DO NOT duplicate inline.
- `loraRxBytes` / `loraTxBytes` must use `Number:DataAmount` / `Units.BYTE` (not plain `Number`). 2026-06-21.
- `loraAirtime` must use `Number:Time` / `MetricPrefix.MILLI(Units.SECOND)` — API returns milliseconds. 2026-06-21.
- For `@Nullable Long` fields: use `toQuantityType(@Nullable Number, Unit)` directly. `Long extends Number`. DO NOT cast through `(double) getLong(x)` — that masks null as 0. 2026-06-21.
- `ShellyThingConfiguration.toString()` LoRa entry: `", LoRa support=" + enableLoRa` (note the `=`). Missing `=` was flagged twice by reviewer. 2026-06-21.
- XML `<label>` and `<description>` in `config2.xml` and `device.xml` must use **inline text**, not `@text/...` i18n references. openHAB convention confirmed by jlaur (see PR #19893). i18n keys in `shelly.properties` can still exist for locale overrides but the XML must not depend on them.
- `deviceAddonFirmware` add-on firmware was exposed as a channel — reviewer (lsiepel) rejected this: firmware version should be a property, not a channel. Channel removed. 2026-06-21.
- Data/DataRaw channels for LoRa: reviewers initially challenged exposing raw data in channels ("protocol messages should be mapped to openHAB model"). Counter-argument accepted: LoRa is a transparent transport layer — there is no application-layer model to map to. The payload is fully opaque. Raw channels use `advanced="true"`. 2026-06-21.
- `CHANNEL_LORA_RSSI`/`CHANNEL_LORA_SNR` were created unconditionally (`addChannel(..., true, ...)`) even though their only update path is the RX event handler, which only fires when `loraRxEnabled == true` — phantom-channel bug (permanently `UNDEF` on RX-disabled devices). Found via `channel-audit.md`'s creation-vs-update-gating check. Fixed 2026-07-27: gated on `profile.settings.loraRxEnabled`, same as the other RX-only channels.
- `device.xml`'s shared `alarmTrigger` channel-type `<options>` enum was missing `LORA_RECEIVED`, even though the README documents it as a valid rule-trigger value and `ShellyBaseHandler.postEvent()` does post it. The enum is a UI/rule-editor discoverability hint, not runtime-enforced, but every distinct event string posted to a shared trigger channel should have a matching `<option>` entry per `channel-audit.md`. Fixed 2026-07-27.
- No LoRa-specific thing config parameters currently exist (config2.xml has zero LoRa entries — `enableLoRa` was fully removed, see "Changes 2026-07-06" below) and no `ConfigDescriptionProvider`/dynamic-config-description mechanism exists anywhere in this binding. If a future ask sounds like "make a LoRa config option appear/disappear based on detection," check first whether there's actually a config option in scope — there wasn't, as of 2026-07-27.
- `reconcileLoraChannels()`'s `removeProperty(PROPERTY_ADDON_FIRMWARE)` must NOT be guarded by `!profile.addOnFw.isEmpty()` — `getProfile(true)` replaces the whole profile object, so a freshly reloaded profile's `addOnFw` starts empty even while the Thing still carries the stale property from before the reload, and the guard then silently skips cleanup. `removeProperty()` is idempotent, so just call it unconditionally whenever `!profile.settings.loraDetected`. Fixed 2026-09-04 (lsiepel review comment).

## Test Coverage

- `handler/ShellyLoraBase64Test` — padding/encode/decode/roundtrip parametrized cases (camelCase names, no inline comments)
- `handler/ShellyLoraChannelsTest` — `createLoraChannels` gating (2-arg), `updateLoraStatus` counters incl. `txErrors`, delta semantics, addonFirmware property, `getObsoleteLoraChannelIds`, `updateDeviceStatus` add/remove/keep incl. live add after `channelsCreated`, `handleLoraCommand` TX paths. Pattern: `new ShellyChannelDefinitions(mock(ShellyTranslationProvider))` in `@BeforeAll`.
- `api2/Shelly2LoraNotifyEventTest` — `lora` + `user_rx` events (fixtures use `lora:100`/id 100), non-UTF-8 payload, missing rssi/snr leaves channels untouched, fractional snr, forced trigger on consecutive packets
- `api2/Shelly2GetDeviceProfileTest` — detection, `rx_enable` true/false/**absent→enabled**, `band_plan`

## Changes 2026-07-06 (rework session)

- **enableLoRa config option removed** — detection is automatic from `dc.lora100` presence; matches the sensor-addon auto-detect pattern. Resolved lsiepel's open toString-format thread as a side effect (the offending line was deleted).
- **Add-on firmware = thing property** `addonFirmware`, not a channel. `CHANNEL_DEVST_ADDONFW`, the `deviceAddonFirmware` channel-type (device.xml) and its i18n keys are gone.
- **TX raw path sends the PADDED Base64** (`fixBase64Padding`) to the device — `LoRa.SendBytes` requires valid Base64. Empty commands are ignored on both TX channels. Invalid Base64 on `dataTxRaw` logs WARN (user-actionable), not debug.
- **Socket JSON patch condition tightened** to `receivedMessage.contains("\"component\":\"lora:")` (was `contains("lora:")`).
- **`ShellyNotifyLoraEvent` DTO removed** — was dead code (never referenced).
- **Semantic tags added** to all lora channel types (Measurement/Status/Control/Duration). `DataAmount` is NOT a valid property tag (repo grep), plain `Measurement` for byte counters.
- **New test file** `handler/ShellyLoraChannelsTest.java`: flag-driven createLoraChannels (incl. empty-status case), loraRxEnabled gating, counter updates, addonFirmware property (once-only write). Pattern: `new ShellyChannelDefinitions(mock(ShellyTranslationProvider))` in @BeforeAll populates the static ChannelMap (HashMap put — idempotent, safe with other test classes).
- **API docs discrepancy (known, intentionally not "fixed")**: docs show event `"lora"` with payload nested in `"info":{...}`; the tested real firmware sends `"event":"lora_received"` with flat `"data"` string at event level (that's what caused the original Gson exception against the BLU `data` object field). Code follows real firmware, not docs.
- WS + HTTP poll are in sync by design: both `onNotifyStatus` (channelUpdate=true) and the `getStatus` poll (channelUpdate=false) run `fillDeviceStatus` → `updateLoraStatus` → `ShellyComponents.updateLoraStatus` (lora data lives only in the Gen2 DTO, so it updates channels directly in both paths).

## Changes 2026-08-29 (ultra review of PR #19006)

Fixes landed as **new commits** (approved PR history not rewritten): `rx_enable` default, `user_rx` handling, guarded `Double` rssi/snr, live channel creation via `updateThingChannels()`, Pro RGBWW PM `lora` group in `shellyGen2_lights.xml`, `removeChannels()` early return, Gen1 `loraSendData` throws, labels/README wording, pure-churn edits reverted. Review tactic that found them: 5 parallel area rounds (RPC/DTO, handler/channels, XML/i18n/README, tests, git hygiene) each reporting CONFIRMED `file:line`; cross-round duplicates = high confidence. See `oh-generic` review docs.
