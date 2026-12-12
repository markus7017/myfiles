# RGBW2, Bulb, Duo — Light Channels

<!-- KEYWORDS: ShellyLightHandler, GROUP_LIGHT_THING_TYPES, isRGBW2, isDuo, RGBW2, RGBW PM, Plus RGBW PM, Pro RGBWW PM, shellybulbduo, shellybulb, shellyrgbw2, shellyrgbwpm -->

For dimmers (Gen1 / Plus / Pro), see `devices/dimmer.md`.
For Gen3 Bulb (Duo G3, Multicolor Bulb G3), see `devices/bulb.md`.

---

## Handler Routing

**`ShellyLightHandler`** handles everything in `GROUP_LIGHT_THING_TYPES`:

```
GROUP_LIGHT_THING_TYPES = GROUP_DUO_THING_TYPES ∪ GROUP_RGBW2_THING_TYPES ∪ {THING_TYPE_SHELLYBULB}
```

| Category | Thing Types |
|---|---|
| RGBW2 / Plus RGBW PM / Pro RGBWW PM | `shellyrgbw2`, `shellyplusrgbwpm`, `shellyprorgbwwpm` (all in `GROUP_RGBW2_THING_TYPES`) |
| Duo Bulb (Gen1 + Gen3), incl. Gen3 Multicolor Bulb | `shellybulbduo`, `shellyplusduobulb`, `shellypluscolorbulb` (all in `GROUP_DUO_THING_TYPES`) |
| Gen1 Bulb | `shellybulb` |

`ShellyRelayHandler` handles dimmers. **No dimmer type is in `GROUP_LIGHT_THING_TYPES`.**

---

## Profile Flags

| Flag | Set by | Meaning |
|---|---|---|
| `isBulb` | literal comparison | Gen1 Bulb (`shellybulb`) |
| `isDuo` | `GROUP_DUO_THING_TYPES` | Duo Bulb — Gen1 Duo/Vintage, Gen3 Duo Bulb, Gen3 Multicolor Bulb; `whiteTempDuo` channel (2700–6500K) |
| `isRGBW2` | `GROUP_RGBW2_THING_TYPES` | RGBW2, Plus RGBW PM, Pro RGBWW PM — multi-channel color + white |
| `isRGBCCT` | `dc.rgbcct0 != null` | Gen3 Multicolor Bulb (`rgbcct:0` component); detected in `fillDuoBulbSettings()`. Fixed per thing type: always true for `shellypluscolorbulb`, always false for `shellyplusduobulb` (see `devices/bulb.md`). |
| `inColor` | runtime state | Tracks current operating mode: `true` = RGB, `false` = white/CCT |
| `isLight` | computed | `isBulb \|\| isDuo \|\| isRGBW2` — gates light-specific code paths |

---

## `sendColors()` Dispatch

`ShellyLightHandler.sendColors()` dispatches on `profile.inColor`:
- `inColor=true` → RGB/RGBW mode: send `red`, `green`, `blue`, `white`
- `inColor=false` → White/CCT mode: send `brightness`, `colorTemp`

**Must use `if / else if / else` structure** — fall-through after a successful API call to a `throw` is a bug. After any successful API call, the method must return.

**Brightness=0 → off guard:** `if (autoOn && brightness==0 && !inColor)` sends `on=false` first. Gate on `autoOn` — without it the guard incorrectly fires when `autoOn=false`, breaking Gen1 devices.

---

## Color Channel Creation Gates

`ShellyChannelDefinitions.createLightChannels()`:

| Channel | Condition |
|---|---|
| `brightness` | `status.brightness != null \|\| profile.isDuo \|\| profile.isBulb` |
| `colorTemp` (`whiteTempDuo`) | `status.temp != null \|\| (profile.isDuo && !profile.isVintage) \|\| profile.isBulb` |

R/G/B/W color channels themselves are static XML (`colorSettingsRGB`/`colorSettingsRGBWpm` channel-group-types), not dynamically created — whether they get populated with values during a status update is instead gated by `profile.hasColorTag(idx)` (see `ShellyDeviceProfile.hasColorTag()`).

Gate on `status.*` field presence (`!= null`) allows channel creation even when the device reports `null` while off on the first poll.

---

## Channel Group Routing for Lights

`getControlGroup(int i)` dispatch for light things (evaluated after dimmer/roller/relay branches):

| Condition | Returns |
|---|---|
| `isRGBW2`, `settings.lights.size() <= 1` | `"control"` (`CHANNEL_GROUP_LIGHT_CONTROL`) |
| `isRGBW2`, multiple lights | `"channel1"`, `"channel2"`, … (`CHANNEL_GROUP_LIGHT_CHANNEL + idx`) |
| `isLight` (Bulb, Duo incl. Multicolor Bulb G3, RGBW2) | `"control"` |

`getInputGroup(int i)` for RGBW2: Gen1 RGBW2 always reports a single shared input regardless of mode (`numInputs` forced to 1) and always returns `"control"`. Gen2+ RGBW PM in `light` profile reports one independent input per channel (`numInputs == lights.size() > 1`) — only then does it route to `"channel1"`, `"channel2"`, … like the control group. Guard: `boolean perChannelInput = numInputs > 1 && lights != null && lights.size() > 1;`. Do not revert to an unconditional `"control"` return — that regresses genuinely multi-input Gen2+ light-profile devices back to a single shared input.

---

## RGBW2 Meter Path

Gen1 RGBW2 uses `updateAggregatedMeter()` inside `ShellyComponents.updateMeters()` — the roller/RGBW2 branch. The `&& !profile.isGen2` guard prevents Gen2 RGBW PM from routing through the same path (Gen2 uses the standard eMeter path).

---

## Gen1 Duo/Vintage Bulb Meter Path

`isDuo` (`shellybulbduo`/`SHBDUO-1`, `shellycolorbulb`/`SHCB-1`, `shellyvintage`/`SHVIN-1`) is **not** `isRGBW2`, so these route through the plain `updateSimpleMeters()`/`createMeterChannels()` branch in `ShellyComponents.updateMeters()`, same as a Gen1 relay-PM — not the RGBW2 aggregated path above. This is fully data-driven: a device only gets meter channels if its `/status` actually populates `meters[0].power`/`total`/`counters`. Confirmed live (2026-09-27) that both the Duo (`SHBDUO-1`, two separate physical units, two firmware versions) and the Vintage (`SHVIN-1`, fw `v1.7.0`) genuinely have this hardware and report it — see `apijson/gen1.md`. `SHCB-1` isn't specially excluded so it's expected to behave the same (not separately confirmed live, but the README's Duo Color/Duo RGBW Color Bulb sections — both `SHCB-1`, thing-type `shellycolorbulb` — were found 2026-09-27 to document only `currentPower`, a stale README gap rather than an intentional limitation, and were corrected to list the full channel set matching Duo/Vintage). **Do not assume "Gen1 Duo/Vintage have no metering hardware"** — an earlier version of this note speculated Vintage lacked it based on general product specs; that speculation was wrong and has been corrected. Only the plain Gen1 Bulb (`SHBLB-1`, `profile.isBulb`) is explicitly excluded, because its JSON has a `meters[0]` entry that never updates. As with every Gen1 simple-meter device, there is no `resetTotals` channel (no reset API on the `/meter` endpoint).

---

## `updateRGBW()` vs `updateDimmers()`

`ShellyComponents.updateRGBW()` is called for `profile.isRGBW2` — it reads `orgStatus.lights.get(0)` and updates R/G/B/W percent and HSB channels in `"control"` group. **Do not call `updateDimmers()` for RGBW2** — both methods check their respective profile flags but they serve different channel structures.

---

## Key Rules

- **`buildSingleLightStatus()` must set `channel.ison`**. `ShellyLightHandler.updateLightStatus()` reads `light.ison` from the `ShellyStatusLightChannel` object, not from `ShellyStatusLight.ison`. Forgetting this makes all Gen2 light devices permanently report power=OFF.
- **`applyLightStatus()` must null-guard `ison`** like all other DTO fields — conditional assignment only when non-null.
- **White-branch for Gen3 Duo** must check `&& !profile.inColor`. Without it, the white-channel brightness update fires in color mode.
- **`setBrightness()` for RGBCCT Duo** must set `params.mode = inColor ? "rgb" : "cct"` before calling `RGBCCT.Set`.
- **Gen3 Multicolor Bulb is `isDuo`**, not a separate flag — `minTemp` therefore already uses `MIN_COLOR_TEMP_DUO` (2700K) via the normal `isDuo` path. See `devices/bulb.md` for the corrected device model.
- **Dimmers are not lights** — no dimmer type is in `GROUP_LIGHT_THING_TYPES`. `ShellyLightHandler.updateDeviceStatus()` never runs for a dimmer. See `devices/dimmer.md`.
- **`Shelly2ApiRpc.setBrightness(int id, int brightness, boolean autoOn)` must honor `autoOn`, not force `on=true` unconditionally for `brightness>0`.** The Gen2 version once ignored the `autoOn` parameter entirely, always sending `on=true` alongside any positive brightness — this breaks the `brightnessAutoOn` config setting and diverges from Gen1's `Shelly1HttpApi.setBrightness()`, which only sends `turn=on` when `autoOn` is true. Correct shape: unconditionally force `on=false` at `brightness=0` (the Gen2 firmware-clamp workaround, unrelated to `autoOn`), but only force `on=true` at `brightness>0` when `autoOn` is true — otherwise leave `params.on` untouched (`null`).
- **RGBW2 status-merge helpers must null-check `value.brightness` before deriving `ds.brightness`, never `Objects.requireNonNullElse(value.brightness, ds.brightness).intValue()`.** That pattern NPEs when both the incoming value and the cached previous value are null (e.g. the very first status update for a Thing). Use the standard `if (value.brightness != null) { ds.brightness = value.brightness.intValue(); }` — preserves the previous cached value when the new one is absent, same as every other nullable-field merge in this file.
- **`red`/`green`/`blue`/`white` channel status pushes must send the raw 0-255 value (`getDecimal(col.red)` etc.), not `col.percentRed`/`percentGreen`/`percentBlue`/`percentWhite`.** Their channel-type state descriptors (`shellyGen1_lights.xml`) declare `min="0" max="255"` — deliberately matching the device's native raw scale, unlike `gain` which is natively 0-100 — so the linked Dimmer item relies on openHAB's state-description-aware percent conversion to render correctly. Pushing a `PercentType` (already 0-100) into a channel whose slider is scaled 0-255 makes the UI position the value at the wrong spot (e.g. white=97% renders at ~38% across a 0-255-labeled slider). Applies across all three call sites that write these channels: `ShellyLightHandler.updateLightStatus()` (Gen2 `inColor` branch), `ShellyComponents.updateRGBW()` (Gen1), and `Shelly1CoIoTProtocol` (Gen1 CoIoT push). Don't "fix" this by changing the state descriptor to 0-100 instead — that was tried first and reverted; the device's native 0-255 range is kept deliberately to avoid a breaking change to existing configs.
- **`ShellyLightModel.setColorTemp(kelvin)` must ignore `kelvin <= 0` (2026-09-26).** Gen1 Duo (`SHBDUO-1`, fw 1.11.8) reports `temp=0` as a non-physical sentinel in `/status` and as CoIoT `5103=0`. `LightModel.setMirek(reciprocal(0))` throws `IllegalArgumentException` "Mirek/Mired value out of range", which aborts the whole status update (channels never created) or the CoAP callback. The guard lives in the model, not at the call sites — there are four (`ShellyLightHandler`, `ShellyComponents` x2, `Shelly1CoIoTVersion1/2`).
- **A slider that jumps between the real value and a tiny number ("0.4 K", "1 K") means the user's item is linked to both `white#temperature` (K) and `white#temperature-pct` (%).** Each channel posts its own state to the shared item; it is not a binding bug. Tell the user to unlink one channel. Small transient wobble right after a command is real device behaviour (the bulb ramps and CoIoT reports intermediate temps).

---

## Plus RGBW PM / Pro RGBWW PM

### Devices

| Device | Thing type | mDNS name | Hardware ID | Profiles |
|---|---|---|---|---|
| Shelly Plus RGBW PM | `shellyplusrgbwpm` | `shellyrgbwpm` | `SNDC-0D4P10WW` | `rgbw`, `rgb`, `light` |
| Shelly Pro RGBWW PM | `shellyprorgbwwpm` | `shellyprorgbwwpm` | `SPDC-0D5PE16EU` | `light`, `rgbcct`, `cctx2`, `rgbx2light` |

Both in `GROUP_RGBW2_THING_TYPES`. Single thing type per device (no color/white split).

### Profile Mapping (`MAP_PROFILE`)

| Profile string | Mode | API method |
|---|---|---|
| `rgbw` | color | `RGBW.GetStatus` |
| `rgb` | color | `RGB.GetStatus` |
| `light` | white | `Light.GetStatus` |
| `rgbcct` | color (RGB part) | `RGB.GetStatus` |
| `cctx2` | white (CCT mode) | `CCT.GetStatus` |
| `rgbx2light` | color (RGB part) | `RGB.GetStatus` |

Never rename `MAP_PROFILE`.

### `getLightStatus()` Method Selection

- Color mode: `RGBW.GetStatus` for `rgbw` profile; `RGB.GetStatus` for all other color profiles.
- White mode: `CCT.GetStatus` for `cctx2` profile; `Light.GetStatus` for all others.
- **`cctx2` has NO `light:x` components** — calling `Light.GetStatus` returns a device error.

### CCT DTOs

- `SHELLYRPC_METHOD_CCT_STATUS = "CCT.GetStatus"`, `SHELLYRPC_METHOD_CCT_SET = "CCT.Set"`
- `Shelly2DeviceStatusLight` has `@Nullable Integer ct` (Kelvin)
- `Shelly2GetConfigResult` has `cct0`/`cct1` (`Shelly2GetConfigLight`)
- `Shelly2DeviceStatusResult` has `cct0`/`cct1` (`Shelly2DeviceStatusLight`)

### `fillRgbwSettings()` CCT Config

In the else-branch (white mode), `lightConfigs` array includes `dc.cct0` and `dc.cct1` in addition to `dc.light0..4`. CCT config is otherwise identical to light config.

### `profile.inColor` for Gen2 RGBW PM

Set in `fillRgbwSettings()`:
- `true` when `dc.rgbw0 != null` (rgbw profile) or `dc.rgb0 != null` (rgb/rgbcct/rgbx2light)
- `false` for light/cctx2 profiles

### Known Limitation

**`rgbcct` and `rgbx2light` profiles (Pro RGBWW PM) only expose the RGB portion as channels.**
Both hybrid profiles combine an RGB component with CCT/extra Light components in the same
device, but only the RGB side is mapped to openHAB channels (`RGB.GetStatus`/`RGB.Set`,
`profile.inColor = true`). The CCT/extra Light components exist on the device and are queryable
via the API but are not yet surfaced as channels. Documented as a known limitation in the
README, not a bug — do not attempt to "fix" this without discussing scope with the user first
([[feedback_rgbw_pr_scope]]).

### Do-Not-Repeat

- **ResetCounters exists only on `Light` (2026-10-01):** `RGB`, `RGBW`, `CCT` and `RGBCCT` have no `ResetCounters` RPC (the device returns 404).
Gate meter reset per meter slot via `ShellyDeviceProfile.supportsMeterReset(meterIdx)`, because hybrid profiles like `rgbx2light` mix Light and RGB components.
- **The `hsb` color picker's switch follows HSB brightness (2026-10-01):** push `toHSBState()`, never raw `toHSB()`, so an off light reports 0% brightness.
Fix both the poll path (`ShellyLightHandler`) and the push path (`ShellyComponents.updateRGBW`), because a fix in one is undone by the other on the next event.

- **`Shelly2ApiRpc.setLightParms()` dispatch must be a proper `if/else if/else`, never end with an unconditional `throw` after building params for only one branch.** A prior version built up RGBW params but then unconditionally threw `ShellyApiException("API call not implemented")` regardless of path — no caller could ever successfully set light params on a Gen2 RGBW PM device. Correct dispatch: `SHELLY2_PROFILE_RGBW` → `RGBW.Set`; `profile.inColor` (covers rgb/rgbcct/rgbx2light) → `RGB.Set`; `SHELLY2_PROFILE_CCTX2` → `CCT.Set`; else → `Light.Set`. If you see this method (or a similarly-shaped one) end with an unconditional `throw` after building params for only one branch, that is very likely the same bug pattern, not intentional.
- **Gen2 firmware rejects `brightness=0`** in `Light.Set`/`RGB.Set`/etc. — `on=false` is the correct way to turn off, not `brightness=0`. `setLightParms()` conditionally omits `params.brightness` when `<= 0` for this reason.
- **`Shelly2ApiClient.updateLightModeStatus()` must not defer channel pushes to the next poll cycle.** A prior version relied on the next 60s `getLightStatus()` poll to reflect a WS-pushed status change, because the WS-push path (`onNotifyStatus()`, always `channelUpdate=true`) mutated `status.lights` but never called into `ShellyComponents` to push the change to openHAB channels — in `rgbw2-white` mode this made the brightness sliders update one-directionally only (OH→device worked, device→OH via the Shelly app did not). Fix: `ShellyComponents.updateLightMode(thingHandler, status)` (mirrors `updateRGBW`/`updateDimmers`: guards on `areChannelsCreated()`, loops `status.lights`, pushes `CHANNEL_LIGHT_POWER` + `CHANNEL_BRIGHTNESS$Switch`/`$Value` per `profile.getControlGroup(i)`), called from `updateLightModeStatus()` whenever `channelUpdate` is true — symmetric with `updateRGBWStatus()`. **Watchdog-return-value trap:** don't copy the `updateRGBWStatus`/`updateDimmerStatus` sibling pattern of `return channelUpdate ? update() : false;` here — this method's return value gates `getThing().restartWatchdog()` via `fillDeviceStatus()`'s OR-accumulated `updated` and must always be `true` once a value is successfully processed, regardless of whether the resulting channel push actually changed a cached value. Correct shape: push the channel update as a side effect inside `if (channelUpdate) { ShellyComponents.updateLightMode(...); }`, then unconditionally `return true;` — never let the channel-push boolean flow into this method's return value.
- **`profile.isGen2 && profile.isRGBW2` is not the same as "this device is in color mode" — use `profile.inColor`.** A prior bug in `ShellyLightHandler.java` guarded status/command dispatch on `profile.inColor || (profile.isGen2 && profile.isRGBW2)`, which is unconditionally true for every Gen2 RGBW2 device regardless of actual firmware profile — so white/light-mode Plus RGBW PM / Pro RGBWW PM devices were always run through color-mode logic. The inverse-shaped bug also occurs: a condition like `(!profile.inColor && !profile.isGen2) || profile.isBulb` never populates white-mode brightness channels for *any* Gen2 device, since the `!profile.isGen2` term is always false for Gen2 — correct form is `(!profile.inColor && (!profile.isGen2 || profile.isRGBW2)) || profile.isBulb`. The matching bug can also hit `ShellyChannelDefinitions.createLightChannels()`'s white channel-group computation: `profile.isRGBW2 && !profile.isGen2 ? group : CHANNEL_GROUP_WHITE_CONTROL` puts Gen2 RGBW2 white-mode channels in the wrong shared group instead of per-channel `channel1..N`; correct form is `profile.isRGBW2 && !profile.inColor ? group : CHANNEL_GROUP_WHITE_CONTROL`. **Rule:** any conditional meant to distinguish "color mode" from "white/light mode" on an RGBW2 device must use `profile.inColor`, never a generation/type check alone.
- **`ShellyChannelMigration.migrateChannels(this)` must run *after* `updateAllChannels()`, not before.** If migration runs first, the Thing already has *some* static channels (e.g. the `device` group) but not the dynamic per-device ones a migration rule targets (e.g. RGBW2's `channel1..4`), so `findChannels()` matches nothing — yet `migrateChannels()`'s fallback branch (`!thing.getChannels().isEmpty()` with no rule match) stamps `PROPERTY_CHANNEL_SCHEMA_VERSION` as up-to-date anyway, permanently skipping the migration for that Thing (it never re-runs once stamped). Correct order in `ShellyBaseHandler.initializeThing()`: `updateAllChannels(profile.status)` first, then `ShellyChannelMigration.migrateChannels(this)`. **Rule:** any schema migration that renames/replaces dynamically-created channels must run after whatever creates those channels, or its "nothing matched, already up to date" fallback will falsely stamp the schema version before the channels it's supposed to migrate exist.
- **Deprecated-vs-new channel-group labels: never use the literal word "deprecated" in a `<label>`** (user preference) — mark deprecation only in the `<description>` of the channel-group-type (e.g. `rgbw2ChannelDeprecated`'s existing `[deprecated] Use light1..4 instead`). To disambiguate two groups that would otherwise show the same label (e.g. Gen1 RGBW2's old `channel1..4` vs new `light1..4`, both plausibly "Channel N"), give the new/primary group a distinct but non-judgmental label instead — precedent: `light1..4` groups use `LED Channel N`, matching the label Gen2's `rgbwpmChannel` group-type already used, while the deprecated `channel1..4` groups keep the plain `Channel N` label.
