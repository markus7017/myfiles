# Relay, Roller, Circuit Breaker

<!-- KEYWORDS: ShellyRelayHandler, updateRelays, updateRollerStatus, rIdx, getRollerIdx, updateBreakerStatus, fillBreakerSettings, isRoller, isCB, numRelays, numRollers, relay, roller, circuit breaker, shutter, Pro CB, status.relays, status.rollers -->

API docs:
- Switch component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Switch
- Cover component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Cover
- Input component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Input
- CB (Circuit Breaker) component: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/CB

## Handler

`ShellyRelayHandler extends ShellyBaseHandler` — handles relay/switch, roller/shutter, circuit breaker (Pro CB), **and all dimmers** (dimmers never route to `ShellyLightHandler`).

## Profile Flags

| Flag | Meaning |
|---|---|
| `isRoller` | Device is in roller/cover mode (vs. relay mode) |
| `isCB` | Circuit breaker (Pro CB); uses breaker commands, not relay toggle |
| `numRelays` | Count of relay outputs |
| `numRollers` | Count of roller channels (usually 1) |
| `isDimmer` | Dimmer device — see `devices/dimmer.md` |

## Relay vs. Roller vs. Breaker

`ShellyDeviceProfile.mode` determines the active mode for switchable devices:
- `"relay"` → use `fillRelaySettings()` + `updateRelayStatus()`
- `"roller"` → use roller config/status methods
- CB detected by `dc.cb0 != null` → use `fillBreakerSettings()` + `updateBreakerStatus()`

**`isCB` order is critical:** set `profile.isCB` before the `fillRelaySettings` / `fillBreakerSettings` branch (see `api-gen2.md`).

---

## `updateRelays()` — Null Guards

`ShellyRelayHandler.updateRelays()` guards both the relay and roller lists before iteration. `status.relays` and `status.rollers` are `@Nullable` in `ShellySettingsStatus`:

```java
if (!profile.isRoller) {
    if (status.relays == null) {
        return updated;
    }
    for (int i = 0; i < status.relays.size(); i++) { ... }
} else {
    if (status.rollers == null) {
        return updated;
    }
    for (int i = 0; i < profile.numRollers; i++) { ... }
}
```

**Do not iterate `status.relays` or `status.rollers` without null-checking first** — they are absent on dimmer and non-relay device responses.

---

## `handleDeviceCommand()` — Brightness on Dimmers

`CHANNEL_BRIGHTNESS` commands are handled by `ShellyRelayHandler.handleBrightness(command, rIndex)` → `updateBrightnessChannel(lightId, power, brightness)`.

**Critical:** `updateBrightnessChannel()` must use `profile.getControlGroup(lightId)` for the channel group — **not** `CHANNEL_COLOR_WHITE` (= `"white"`) and not a hardcoded string. Using `"white"` silently drops all brightness commands because no relay/dimmer thing type has a `"white"` group.

```java
private void updateBrightnessChannel(int lightId, OnOffType power, int brightness) throws ShellyApiException {
    String group = profile.getControlGroup(lightId);  // "relay", "relay1", "relay2", etc.
    updateChannel(group, CHANNEL_BRIGHTNESS + "$Switch", power);
    if (brightness > 0) {
        api.setBrightness(lightId, brightness, config.getBrightnessAutoOn());
    } else {
        api.setLightTurn(lightId, power == OnOffType.ON ? SHELLY_API_ON : SHELLY_API_OFF);
        if (brightness >= 0) { // ignore -1 (OnOffType case)
            updateChannel(group, CHANNEL_BRIGHTNESS + "$Value",
                    toQuantityType((double)(power == OnOffType.ON ? brightness : 0), DIGITS_NONE, Units.PERCENT));
        }
    }
}
```

---

## Channel Group Routing — `getControlGroup(int i)`

Full dispatch (priority order in `ShellyDeviceProfile.java:273`):

| Profile flag | Returns |
|---|---|
| `isDimmer`, single channel | `"relay"` (`CHANNEL_GROUP_DIMMER_CONTROL`) |
| `isDimmer`, multi-channel | `"relay1"`, `"relay2"`, … |
| `isRoller`, single | `"roller"` |
| `isRoller`, multi | `"roller1"`, `"roller2"`, … |
| `hasRelays`, single | `"relay"` |
| `hasRelays`, multi | `"relay1"`, `"relay2"`, … |
| `isRGBW2`, single | `"control"` |
| `isRGBW2`, multi | `"channel1"`, `"channel2"`, … |
| `isLight` | `"control"` |
| `isButton` | `"status"` |
| `isMultiButton` | `"status1"`, `"status2"`, … |
| `isSensor` | `"sensors"` |
| fallback (ix3-like) | `"status"` or `"status1"`, … |

`CHANNEL_GROUP_DIMMER_CONTROL == CHANNEL_GROUP_RELAY_CONTROL == "relay"` — they are the same constant.

---

## Input Group & Suffix Routing

### `getInputGroup(int i)` — which channel group an input event goes to

| Profile flag | Returns |
|---|---|
| `isRGBW2` | always `"control"` |
| `isIX` or `isMultiButton` | `"status1"`, `"status2"`, … |
| `isButton` | `"status"` |
| `isRoller` (≤2 relays) | `"roller"` |
| `isRoller` (>2 relays) | `"roller1"`, … |
| `isDimmer`, single | `"relay"` |
| `isDimmer`, dual | `"relay1"` or `"relay2"` (computed from `i / (numInputs/numDimmer)`) |
| `isDimmer`, divide-by-zero guard | if `numInputs < numDimmer`, falls back to `"relay"` |
| relay, single | `"relay"` |
| relay, multi | `"relay1"`, `"relay2"`, … |

### `getInputSuffix(int i)` — numeric suffix on channel name (e.g. `"input1"` vs `"input"`)

| Profile flag | Returns |
|---|---|
| `isRGBW2`, `isIX`, `isMultiButton` | `""` (no suffix) |
| `isRoller` | `"1"`, `"2"` |
| `isDimmer`, single | `"1"`, `"2"` (1-based) |
| `isDimmer`, dual | `"1"` per channel (mod by numDimmer) |
| relay, single with 2 inputs | `"1"`, `"2"` (1L case) |
| relay, single with 1 input | `""` |
| relay, multi | `""` per relay |

The relay single-with-2-inputs case (`numRelays == 1 && numInputs >= 2`) produces numbered suffixes — this is the Shelly 1L which has two button inputs on a single output relay.

---

## `inButtonMode(int idx)` — input type detection

| Profile flag | Source |
|---|---|
| `isButton`, `isMultiButton` | always `true` |
| `isIX`, `isBlu` | `settings.inputs.get(idx).btnType` |
| `isDimmer` | `settings.dimmers.get(Math.min(idx, dimmers.size()-1)).btnType` |
| `numRelays == 1` (std) | `settings.relays.get(0).btnType` |
| `numRelays == 1` (1L, `btnType == null`) | `idx == 0 ? relay.btnType1 : relay.btnType2` |
| multi-relay | `settings.relays.get(idx).btnType` |
| RGBW2 | `settings.lights.get(idx).btnType` |

**For dimmers:** uses `Math.min(idx, dimmers.size()-1)` so idx=1 on a single-channel dimmer safely reads `dimmers.get(0)` rather than throwing AIOOB.

Button mode is `true` for `momentary`, `momentary_on_release`, `one_button`, `dual_button`, `detached`, `cycle`, `dim`, `dual_dim`; `activate` only when `settings.inputs[idx].btnType == momentary`. Uses `ShellyUtils.getString()` — null `btnType` returns `""` which is not button mode.

**Gen2+ `in_mode` → `btnType` mapping (`Shelly2ApiClient.MAP_INMODE_BTNTYPE`):**

| Component | API `in_mode` values | Mapped `btnType` |
|---|---|---|
| Switch | `momentary`, `follow`, `flip`, `detached`, `cycle`, `activate` | `momentary`, `edge`, `toggle`, `detached`, `cycle`, `activate` |
| Light | `follow`, `flip`, `activate`, `detached`, `dim`, `dual_dim` (no `cycle`) | `edge`, `toggle`, `activate`, `detached`, `dim`, `dual_dim` |
| Cover | `single`, `dual`, `detached` (`MAP_INPUT_MODE`) | `one_button`, `dual_button`, `detached` (`SHELLY_INP_MODE_DETACHED` — Gen2+ only, no Gen1 equivalent, `settings.inputMode` is otherwise write-only/never read) |

`mapValue()` warns on unknown keys — when Shelly adds a new `in_mode` add it to the map, the `btnType` channel options in `shellyGen1_sensor.xml`, `shelly.properties`, `inButtonMode()` and the README paragraph in "### Button events".

**Deferred / known gaps:** Cover `last_direction` (`open`/`close`, confirmed in the Gen2 API docs) is not read into a DTO field and has no channel; the Gen1 `rollerDirection` channel type is an orphan (XML/i18n only, no channel-group reference, no producer) — wiring it up is a channel-audit/feature item, not a fix; pick it up as its own PR/branch. `Shelly2ApiClient.java:1268` "Unsafe null type conversion" on `profile.settings.lights = lights` (RGBW/Light-related, not relay/cover) is a separate pre-existing item, out of scope for relay/roller work.

---

## Roller Specifics

- `profile.isRoller = true` when device reports `"mode": "roller"` or equivalent.
- Gen1 rollers use `updateAggregatedMeter()` (combines relay meter channels).
- Gen2 rollers set `isEMeter=true` unconditionally; PM data comes from `Shelly2CoverStatus` via `updateRollerStatus()` — writes power/total/voltage/current/pf but **no frequency field** (frequency is always null for Gen2 rollers).
- `lastMinuteW`: `Shelly2CoverStatus.aenergy.byMinute[0]` must be read in `updateRollerStatus()` to populate the `lastPower1` channel.

## `fillRollerFavorites()` Gotcha

Accesses `dc.sys.uiData.cover` without null-checking `uiData`. Test JSON for roller devices must include `"ui_data":{}` inside `sys`. Cover config must include `"in_mode"` (used by `mapValue()` which requires non-null key).

---

## Gen2 Relay/Breaker Meter Index

`updateRelayStatus()` and `updateBreakerStatus()` access `status.emeters.get(rIdx)`:
- Always guard with `rIdx >= 0 && rIdx < status.emeters.size()` to prevent AIOOB.
- `status.emeters` is pre-sized to `numMeters` in `initProfile()` — accessing beyond that is always an error.

---

## Inputs

`profile.numInputs` determines how many `ShellyInputState` objects are pre-allocated. Each list (`profile.status.inputs`, `relayStatus.inputs`) gets its own `new ShellyInputState(i)` — never share the same object between lists.

---

## XML / Thing Types

- Gen1 relay things: `shellyGen1_relay.xml`
- Gen2 relay things: `shellyGen2_relay.xml`
- Thing type capability map: `ShellyDevices.THING_TYPE_CAP_NUM_METERS`

---

## Do-Not-Repeat

- **`status.relays` and `status.rollers` are `@Nullable`** — null-check before any `.size()` or `.get()` call. The fields are absent on dimmer, light, and sensor responses.
- **`updateBrightnessChannel()` group must be `profile.getControlGroup(lightId)`** — never use `CHANNEL_COLOR_WHITE` or any hardcoded string. `"white"` doesn't exist on any relay/dimmer thing type.
- **Dimmer commands route through `ShellyRelayHandler.handleBrightness()`**, not `ShellyLightHandler`. `brightness = -1` is the sentinel used when an `OnOffType` command arrives (no value to set) — the `-1` branch skips the `$Value` update.
- **Roller index — always use `rIdx`, never `cs.id`, for list `.set()` calls in `updateRollerStatus()`:** `getRollerIdx(profile, cs.id)` maps the component id to a profile slot index `rIdx`. Reads use `rIdx`; writes must too — `cs.id` is wrong whenever `cs.id ≠ rIdx` (multi-roller devices).
- **Multi-cover Gen2 devices (Pro Dual Cover PM, `cover:0` + `cover:1`):** derive everything from the roller index, never hardcode the `roller` group. `getControlGroup(i)` yields `roller` for one roller and `roller<i+1>` for several, so channel creation, favorites options and meters must pass the index through. Inputs are split evenly across covers (`numInputs / numRollers`) in `getInputGroup`/`getInputSuffix`; the S1/S2 → cover 1, S3/S4 → cover 2 pairing is unverified until a user posts a real `Shelly.GetConfig`. A new `cover:N` needs its DTO field in both config and status, plus `addRollerSettings` and `updateRollerStatus` calls.
