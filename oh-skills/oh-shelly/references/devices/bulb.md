# Gen3 Bulb Devices — Duo Bulb G3 + Multicolor Bulb G3

<!-- KEYWORDS: shellyplusduobulb, shellypluscolorbulb, Duo Bulb G3, Multicolor Bulb G3, rgbcct:0, cct:0, isRGBCCT, shellyduobulbg3, shellycolorblbg3, RGBCCT, shelly_duog3 -->

Both devices use the Gen2 RPC API.

## Device Table

| Device | Thing type ID | Firmware mDNS name | Profile flags | API component |
|---|---|---|---|---|
| Shelly Duo Bulb E27 G3 | `shellyplusduobulb` | `shellyduobulbg3` | `isDuo=true, isRGBCCT=false, isGen2=true` | `cct:0` only |
| Shelly Multicolor Bulb E27 G3 | `shellypluscolorbulb` | `shellycolorblbg3` | `isDuo=true, isRGBCCT=true, isGen2=true` | `rgbcct:0` only |

Verified against the official per-device Shelly API docs:
- `https://shelly-api-docs.shelly.cloud/gen2/Devices/Gen3/ShellyDuoBulbG3/` — Duo Bulb G3 exposes `cct:0` ONLY. No RGB/RGBCCT capability exists on this hardware, ever.
- `https://shelly-api-docs.shelly.cloud/gen2/Devices/Gen3/ShellyRGBCCTBulbG3/` — Multicolor Bulb G3 exposes `rgbcct:0` ONLY. No separate `rgb:0`/`cct:0`/`light:0` components.

**Both thing types are `isDuo`.** They are distinguished purely by `isRGBCCT`, which is fixed per thing type (not runtime-detected): `shellyplusduobulb` is always `isRGBCCT=false`, `shellypluscolorbulb` is always `isRGBCCT=true`. There is no `isRGBBulb` flag. `GROUP_DUO_THING_TYPES` includes both `THING_TYPE_SHELLYPLUSDUOBULB` and `THING_TYPE_SHELLYPLUSCOLORBULB`; there is no separate `GROUP_RGB_BULB_THING_TYPES`.

`fillDuoBulbSettings()` auto-detects from the config response (`dc.rgbcct0 != null` → `isRGBCCT=true`, else → `isRGBCCT=false`) — this works because each real device only ever populates one of the two fields; no separate flag/method is needed for "the other" bulb.

## `rgb:0` / `RGB.*` remain legitimate — but only for RGBW-PM, not bulbs

`RGB.GetStatus`/`RGB.Set`/`RGB.SetConfig` and the `rgb:0` DTO field are still real and still used — by the hybrid Pro/Plus RGBW(W) PM family (`isRGBW2`) when a channel is configured RGB-only without a white LED wired. This is unrelated to bulbs. Do not reintroduce a bulb-specific `rgb:0` code path; `isRGBW2`'s existing generic per-channel-tag dispatch already covers it.

## DTOs

```java
// In Shelly2DeviceStatusResult:
@SerializedName("cct:0")    public @Nullable Shelly2CCTStatus     cct0;
@SerializedName("rgbcct:0") public @Nullable Shelly2RGBCCTStatus  rgbcct0;
@SerializedName("rgb:0")    public @Nullable Shelly2RGBWStatus    rgb0;   // RGBW-PM only, not bulbs

// In Shelly2GetConfigResult:
@SerializedName("cct:0")    public @Nullable Shelly2GetConfigLight cct0;
@SerializedName("rgbcct:0") public @Nullable Shelly2GetConfigLight rgbcct0;
@SerializedName("rgb:0")    public @Nullable Shelly2GetConfigLight rgb0;   // RGBW-PM only, not bulbs
```

**DTO nesting rule:** `Shelly2RGBWStatus` must be a `static` inner class of `Shelly2DeviceStatusResult`, not of `Shelly2DeviceStatus`.

## Temperature Channel

- Duo Bulb G3 and Multicolor Bulb G3 use `whiteTempDuo` = **`Number:Temperature` in Kelvin** (state min 2700, max 6500, step 10, `%.0f %unit%`). The handler/`ShellyComponents.updateLightMode()` push `toQuantityType(light.temp, Units.KELVIN)` for these; commands arrive as `QuantityType` and are sent as plain Kelvin `ct`. Gen1 Bulb/Duo/Vintage/Duo RGBW keep the Dimmer based `whiteTemp` (percent between `minTemp`/`maxTemp`) — no behaviour change for Gen1.
- **Gate every Gen3-bulb-specific behaviour on `profile.isDuo && profile.isGen2`** (`gen3Bulb` local / `hasPowerChannel()` / `pickerControlsBrightness()` helpers in `ShellyLightHandler`). `isDuo` alone also matches the Gen1 Duo/Vintage/Duo RGBW and would silently change their channel semantics.
- `minTemp`/`maxTemp` are set by `isBulb ? MIN_COLOR_TEMP_BULB : MIN_COLOR_TEMP_DUO` (in `ShellyDeviceProfile.initFromThingType()`).
- `ShellyChannelDefinitions.addChannel()` has an overload accepting `@Nullable String typeIdOverride`; the override is resolved through the separate `CHANNEL_TYPE_OVERRIDES` map (registered in the constructor with `CHANNEL_TYPE_WHITE_TEMP_DUO`), which holds a complete `ShellyChannel` so label/description/itemType come from the effective type, not from the default `whiteTemp` definition.
- Gate channel creation on `status.temp != null || (profile.isDuo && !profile.isVintage) || profile.isBulb` (see `createLightChannels()`). Device reports `ct=null` when off — gating on `status.temp != null` alone causes the channel to be absent permanently after first poll while device is off. Because both bulbs are `isDuo`, this gate covers Multicolor Bulb G3 automatically — no separate flag needed.
- `whiteTempDuo`'s XML `<item-type>` needs `unitHint="K"` (not just `pattern="%.0f K"`), otherwise a linked item without an explicit unit defaults to Celsius and the binding converts 5000K → 5273K round-trip.

## Brightness=0 → Off

Gen3 bulbs have no `control#power` channel (`hasPowerChannel(profile)` is false for `isDuo && isGen2`), so brightness 0 is the only way to turn them off — `sendColors()` therefore sends `turn=off` for brightness 0 whenever there is no power channel, in both modes. Gen1 color devices keep their power channel and the old white-mode-only rule. In `sendColors()`, the brightness=0 pre-check must be gated on `autoOn`:
```java
if (newCol.brightness == 0 && !hasPowerChannel(profile)) {
    parms.put(SHELLY_LIGHT_TURN, SHELLY_API_OFF);
} else if (autoOn && (newCol.brightness >= 0)) {
    parms.put(SHELLY_LIGHT_TURN, profile.hasColorTag(lightId) || newCol.brightness > 0 ? SHELLY_API_ON : SHELLY_API_OFF);
}
```
Without the `autoOn` guard on the second branch, setting brightness=0 would send OFF even when the user has `brightnessAutoOn=false` — a regression for all white-mode devices.

## `buildSingleLightStatus()` — Must Set `channel.ison`

```java
private ShellyStatusLight buildSingleLightStatus(ShellyStatusLightChannel channel, @Nullable Boolean ison) {
    ShellyStatusLight status = new ShellyStatusLight();
    status.lights = new ArrayList<>();
    channel.ison = ison;  // REQUIRED: handler reads light.ison from channel, not status.ison
    status.lights.add(channel);
    status.ison = ison;
    return status;
}
```
`ShellyLightHandler.updateLightStatus()` iterates `status.lights` and reads `light.ison` from the `ShellyStatusLightChannel`. If `channel.ison` is not set, the handler always reads `null` → `getOnOff(null)` = OFF → device always reported as powered off.

## `applyLightStatus()` — Null-Guard `ison`

All DTO fields must be null-guarded to preserve persisted channel state:
```java
if (ison != null) { ds.ison = ison; }       // null = no update (partial response)
if (brightness != null) { ds.brightness = brightness.intValue(); }
if (rgb != null && ...) { ... }
if (white != null) { ds.white = white; }
if (ct != null) { ds.temp = ct; }
```
Unconditional `ds.ison = ison` was a bug: a partial response with `output=null` would erase the persisted on/off state.

## White-Channel Update Gate (`updatesWhiteChannels()`)

```java
private static boolean updatesWhiteChannels(ShellyDeviceProfile profile, int lightId) {
    return profile.isBulb || profile.isDuo
            || (!profile.hasColorTag(lightId) && (!profile.isGen2 || profile.isRGBW2));
}
```
The `isDuo` term is required: without it, Gen3 Duo/Multicolor Bulb (both `isGen2=true`, `isRGBW2=false`) fall to the last clause, which is only true for the non-color slot of a Gen1 device or an RGBW2 hybrid — for a Gen3 bulb it evaluates false while the bulb is in white/CCT mode (its slot is tagged CCT, so `hasColorTag()` is false, but `!isGen2` is also false), so the white brightness/temperature channels never populate during polling. Gen1 Duo/Vintage already worked via the `!isGen2` clause; Gen3 needs the explicit `isDuo` term.

## `setBrightness()` for RGBCCT — Include `mode` Param

```java
if (profile.isDuo && profile.isRGBCCT) {
    params.mode = profile.inColor ? "rgb" : "cct";
}
```
`RGBCCT.Set` without a `mode` field may reset the device to CCT mode, switching from RGB to white unexpectedly.

## Stale CCT Temp on Mode Switch

When RGBCCT Duo/Multicolor enters color mode, `applyLightStatus()` receives `ct=null` and the null-guard preserves the old `ds.temp`. Clear it explicitly:
```java
if (inColor && status.lights != null && !status.lights.isEmpty()) {
    status.lights.get(0).temp = null;
}
```
Without this, `CHANNEL_COLOR_TEMP` shows stale Kelvin values while the device is in RGB mode. Both the poll path (`ShellyLightHandler.updateDeviceStatus()`) and the push path (`ShellyComponents.updateLightMode()`) additionally publish `UnDefType.UNDEF` on `white#temperature` for a Gen3 bulb in color mode, so the channel doesn't keep the last Kelvin value forever.

## Mode Switch on Color Commands

`color#hsb`, `color#red/green/blue` and non-white `color#full` call `selectRgbcctMode(col, SHELLY_MODE_COLOR)` (Multicolor Bulb only, `isDuo && isRGBCCT`); `white#temperature` and `color#full=white` select `SHELLY_MODE_WHITE`. The mode is carried in `ShellyColorUtils.mode` (copy constructor must copy it) and folded into the single `RGBCCT.Set` by `Shelly2ApiRpc.setRgbcctParms()`.

In `sendColors()`, the color-temp guard must fire on a mode switch even when `oldCol.temp == newCol.temp`: `if (!inColor && (switchRgbcctMode || oldCol.temp != newCol.temp))`. Without `switchRgbcctMode` in the condition, switching the Multicolor Bulb G3 back to white mode with an unchanged requested temperature sends no `ct` at all, so the bulb keeps showing the RGB-mode LED state until the temperature is changed a second time.

## RPC Payload Guards

- `CCT.Set` needs at least one of `on`/`brightness`/`ct` — `setLightParms()` returns without a request when all are null (e.g. a stray rgb-only parm map).
- `RGBCCT.Set` needs `on` or `brightness` — `setRgbcctParms()` repeats the current `profile.status.lights[0].ison` (defaults to `true` when unknown) instead of always forcing `on=true`, so a color change doesn't switch a bulb on.
- `Shelly2ApiClient.applyBulbLightSettings()` must not replace `profile.status.lights` on every profile refresh (same guard as the relay path) — it blanked the persisted light status used by the `ison` fallback above.
- `ShellyComponents.updateRGBW()` returns early when a partial `NotifyStatus` carries no `rgb` — previously NPE via `getInteger(light.red)`.

## Dual Name Map Entries (required for test roundtrip)

```java
Map.entry("shellyduobulbg3",      THING_TYPE_SHELLYPLUSDUOBULB),
Map.entry("shellyplusduobulb",    THING_TYPE_SHELLYPLUSDUOBULB),   // alias
Map.entry("shellycolorblbg3",     THING_TYPE_SHELLYPLUSCOLORBULB),
Map.entry("shellypluscolorbulb",  THING_TYPE_SHELLYPLUSCOLORBULB), // alias
```

`ShellyThingCreatorTest` constructs `thingTypeId-DEVICE_ID` as service name and expects a roundtrip — the alias is required for the test to pass.

## `setLightParms()` Structure

Must use `if / else if / else` — a fall-through to `throw` after a successful RGBW/RGBCCT API call was a pre-existing bug. After a successful API call the method must return, not fall through.

## `getProfile()` Throws

Any private/protected method calling `getProfile()` must declare `throws ShellyApiException`.

## Meter Data — Both Bulbs Have Metering Hardware

Both Gen3 bulbs have power-metering hardware and report `apower`/`aenergy` in their status. `Shelly2DeviceStatusLight` (`cct:0`) and `Shelly2RGBCCTStatus` (`rgbcct:0`) both carry the fields; `updateDuoBulbStatus()` in `Shelly2ApiClient` calls `updateComponentMeter(status, 0, ..., channelUpdate)` for both the plain-CCT branch (Duo Bulb G3) and the RGBCCT branch (Multicolor Bulb G3), and `THING_TYPE_CAP_NUM_METERS` carries an explicit `1` entry for each thing type.

A prior version of this note claimed the opposite (metering "unverified"/hardware-absent for one or both bulbs) and the `meter` channel-group was removed from both thing types on that basis — that was wrong; the user confirmed hardware metering directly. See **Do-Not-Repeat** below.

Neither bulb's `resetTotals` control works, though: the CCT/RGBCCT components they meter on have no `ResetCounters` RPC in the firmware (Shelly's API only exposes it on Switch/PM1/EM1/Cover/Light components), so the control 404s if offered. `createEMeterChannels()` gates the channel on `!profile.is3EM && !profile.isDuo && hasMeterData` and `ShellyChannelMigration.supportsPerMeterReset()` mirrors the same `!profile.isDuo` exclusion, so the channel is never created for either bulb on fresh discovery or on schema migration; the command handler (`CHANNEL_EMETER_RESETTOTAL` case) fails soft (logs and no-ops) for a pre-existing Thing that still carries the channel from before this fix. Fixed 2026-09-27 (PR #21808); ported onto `shelly-core-light-model`'s differently-organized handler at the same call sites.

## Channel Groups (`shellyGen2_lights.xml`)

Both bulbs use the bulb-style `duoControl` group (no channels; matches Gen1 `shellybulbduo`/`shellycolorbulb`), not `bulbControl`/`rgbwpmColorControl` (which imply a color-mode switch channel or "LED Strip" framing that doesn't fit a screw-in bulb):

| Thing type | control | color | white | meter |
|---|---|---|---|---|
| `shellyplusduobulb` (cct:0 only) | `duoControl` | *(none — no RGB ever)* | `whiteSettings` | `meter` |
| `shellypluscolorbulb` (rgbcct:0) | `duoControl` | `colorSettingsRGB` (no white sub-channel — CCT lives in the `white` group instead) | `whiteSettings` | `meter` |

Do not give `shellyplusduobulb` a `color` group — it is CCT-only per the device model above; a `color` group there is a regression back to a disproven optional-RGB model.

## "Light Temperature" → "Color Temperature"

`whiteTemp`/`whiteTempDuo` channel-type labels/descriptions in `shelly.properties` and `shellyGen1_lights.xml` use "Color Temperature", not "Light Temperature". Applies binding-wide, not just to the Gen3 bulbs — the channel types are shared with Gen1 Bulb/Duo/RGBW2/Pro RGBWW PM.

## WS-Push Channel Update

`ShellyComponents.updateRGBW()` gate is `profile.isRGBW2 || (profile.isDuo && profile.inColor)` and `updateLightMode()` handles the white side for both Gen3 bulbs, so `NotifyStatus` pushes refresh channels instantly. Partial pushes (only `brightness`/`output`) are skipped by the null-`rgb` guard in `updateRGBW()` and the null-`ison`/`brightness` guard in `updateLightMode()`.

## Do-Not-Repeat

- **RPC dispatch coverage:** when adding a new device profile flag that changes which RPC component/method a device uses, it is not enough to fix the primary status/config-fetch method. Every dispatch method in `Shelly2ApiRpc` that branches on device type must be checked: `getLightStatus`, `lightSetMethod`, `autoTimerTarget`, `setLightParms`, `setLightMode`. A device can partially work (status readable) while controls silently fail if only the status method is updated. When reviewing a PR that adds/removes a device flag, grep every method in the dispatching class for the flags it branches on and confirm the change is applied everywhere its sibling flags (`isDuo`, `isRGBW2`, etc.) appear.
- **Trust maintainer review over prior session notes:** this file itself once modeled the Multicolor Bulb G3 with a separate `isRGBBulb` flag using `rgb:0`/`RGB.*` — backwards from the actual hardware — for several sessions before a maintainer flagged it in review and it was confirmed wrong against the official per-device Shelly docs. A stale skill/reference file can be just as wrong as stale code — when a maintainer's review comment contradicts this file, re-verify against the official Shelly API docs (per-device page, not just the generic component page) before assuming the file is right and the reviewer is missing context.
- **A removed flag needs a grep across all of `src/`, not just `src/main/java`:** after removing an internal profile flag, a source-only grep can come back clean while test files still reference it directly (`ProfileTest` classes assert internal fields, not just the public API) — this fails the build with a compile error in test sources that a "does this break the public API" scan won't catch. Beyond the compile error, check whether any test's *name or Javadoc* still encodes the old (wrong) model as a passing assertion — a test can stay green while its stated purpose (or a dispatch assertion pinned to the old, now-impossible RPC method) teaches the next reader the wrong architecture.
- **Cover RPC dispatch at the transport level, not just DTO/Gson mapping:** a test that only verifies Gson field mapping never invokes the dispatch layer, so it won't catch a wrong-method dispatch bug even with 100% DTO coverage. Stub the single choke point all dispatch methods funnel through (e.g. override the class's internal `apiRequest(...)` call) to record and assert the exact RPC method/component invoked for status, turn, brightness, timer, parameter, and mode-switch commands on every profile a device family supports.
- **A clean code review (including spec-conformance checks) does not substitute for one live-hardware test pass per profile branch touched by a PR:** a real defect (a color-mode-only handler branch leaving a temperature field at its zero-value default, later rejected by the device on a mode switch that resends it) was missed by static review because the review checked parameter *ranges* in the abstract, not whether a specific call site actually populates the parameter for one specific profile combination. When a handler branches per profile/flag combination, exercise every combination on real hardware at least once.
- **A "toggle doesn't restore state" report is not automatically a binding bug** — check `openhab.log`/`events.log` first to see whether the UI widget actually posted a command at all. A Main UI Color-item toggle that posts nothing at all on ON (while OFF posts a real event) is a UI-widget gap, not a handler bug; the workaround is linking a Switch item to the brightness/white channel instead of relying on the color-item's own toggle.
- **Don't assume "no metering hardware" from inconclusive docs (2026-09):** the official per-device Shelly API docs list no dedicated metering component for either Gen3 bulb, and the `CCT`/`RGBCCT` component spec documents `apower`/`voltage`/`current` as "shown if applicable" — that phrasing is not evidence of absence. A prior session used this inconclusive doc read to remove the `meter` channel-group from both `shellyplusduobulb` and `shellypluscolorbulb` and to assert in the Multicolor Bulb G3 PR body that the Duo Bulb G3 "has no metering hardware". The user corrected this directly ("the Shelly Duo G3 has also a power meter") — both bulbs do report power. When hardware capability can't be settled from docs alone, treat the user's direct statement as authoritative and don't ask for hardware re-confirmation once they've stated it as fact.

## Adding a New Gen3 Device — Checklist

1. Add `SHELLYDT_*` + `THING_TYPE_SHELLYPLUS*` in `ShellyDevices.java` (use `shellyplus` prefix).
2. Add to the appropriate `GROUP_*_THING_TYPES` set.
3. Add two entries in `THING_TYPE_BY_SERVICE_NAME` (firmware mDNS name + thing-type-id alias).
4. Add XML thing type in `shellyGen2_lights.xml`.
5. Add i18n label + description in `shelly.properties`.
6. Add profile flag to `ShellyDeviceProfile.initFromThingType()` if needed.
7. Add `fill*Settings()` + `update*Status()` in `Shelly2ApiClient`.
8. Add all RPC method paths in `Shelly2ApiRpc` — check the new flag against **every** dispatch method (`getLightStatus`, `lightSetMethod`, `autoTimerTarget`, `setLightParms`, `setLightMode`), not just the status-fetch one. See **Do-Not-Repeat — RPC dispatch coverage** above.
9. Update `ShellyLightHandler` channel conditions if needed.
10. Add two test cases in `ShellyThingCreatorTest` (mDNS name + thing-type-id alias).
