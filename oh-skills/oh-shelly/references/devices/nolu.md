# Shelly Nolu (Gen4 LED lights) — Device Reference

<!-- KEYWORDS: Shelly Nolu, Nolu Bars, Nolu Floor, Nolu Hexo, Nolu Mosaic, Nolu Trigon, Nolu Neonix, Nolu Ropix, ShellyNoluBarsG4, S4NL, S4IC, LedStrip component, ledstrip:0, LedStrip.Set, LedStrip.Toggle, LedStrip.ListAllEffects, LedStrip.ListAllPalettes, LedStrip.NextEffect, effect, palette, speed, intensity, bg_rgb, audio_gain, audio_norm, audio analyzer, sound-reactive, kOverTemperature, ddp_port, ledstrip.on, ledstrip.off, LedStrip cluster 0xFC06 -->

Status: **not implemented** — research only (2026-12-31). No device available for captures, no issue yet.
The binding has no `ledstrip` support at all (no DTO, no handler code, no thing type).

## Sources

| Source | Content |
|---|---|
| KB `https://kb.shelly.cloud/knowledge-base/shelly-nolu-<bars\|floor\|hexo\|mosaic\|trigon\|neonix\|ropix>-gen4` | Model ID, SSID, Bluetooth ID, power, buttons (slugs need the `-gen4` suffix) |
| API device pages `https://shelly-api-docs.shelly.cloud/gen2/Devices/Gen4/ShellyNolu<Name>G4/` | Component list per device |
| LedStrip component `https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/LedStrip` | RPC methods, config, status, errors, webhook events |
| LedStrip script API `https://shelly-api-docs.shelly.cloud/gen2/Scripts/APIs/LedStrip` | Script effects, internal events, audio analyzer, gain mapping |
| Zigbee LedStrip cluster `https://shelly-api-docs.shelly.cloud/gen2/Integrations/Zigbee/CustomClusters/LedStripCluster` | Numeric effect IDs and palette list (useful as the effect catalog) |

MCP `shelly-api-docs` has device pages for Bars, Floor, Hexo, Mosaic, Trigon only; Neonix and Ropix are KB-only (2026-12-31).
The KB Floor page links to the Bars API page (KB copy error); the MCP has a separate Floor page.

## Identity (KB)

| Device | Model ID | SSID | BT ID | Power | Buttons | LEDs | Remote (API doc) |
|---|---|---|---|---|---|---|---|
| Nolu Bars | `S4NL-0A11EUB` | `ShellyNoluBars-XXXXXXXXXXXX` | `0x4100` | 5 V DC 2 A (USB-A), < 10 W | 3 (`input:0..2`) | 9 bars × 3 elements | IR |
| Nolu Trigon | `S4NL-0A11EUT` | `ShellyNoluTrigon-XXXXXXXXXXXX` | `0x4101` | 24 V DC 1 A PSU, < 24 W | 3 | 6 triangles | IR |
| Nolu Mosaic | `S4NL-0A11EUM` | `ShellyNoluMosaic-XXXXXXXXXXXX` | `0x4102` | 5 V DC 2 A (USB-A), < 10 W | 1 (`input:0`) | 10 hexagon modules × 1 | IR |
| Nolu Hexo | `S4NL-0A11EUH` | `ShellyNoluHexo-XXXXXXXXXXXX` | `0x4103` | 24 V DC 1 A PSU, < 24 W | 3 | 9 hexagons × 1 | IR |
| Nolu Floor | `S4NL-0A12EUF` | `ShellyNoluFloor-XXXXXXXXXXXX` | `0x4104` | 12 V DC 1.5 A PSU, < 18 W | 1 | 31 addressable LEDs | RF (not in Zigbee mode) |
| Nolu Neonix | `S4IC-0A1PWWMIC` | `ShellyNeonixG4-XXXXXXXXXXXX` | `0x104C` | 24 V DC barrel, < 24 W | 1 | 5 m neon strip, count not on page | type not on page |
| Nolu Ropix | `S4IC-0A1PWW` | `ShellyRopixG4-XXXXXXXXXXXX` | `0x104B` | 24 V DC barrel, < 36 W | 1 | 5 m RGB strip, IP67, count not on page | type not on page |

- All: Gen4, ESP-Shelly-C68F (Bars page: "ESP-Shelly-c"), 8 MB flash, Wi-Fi 6, BLE, Zigbee 3.0, Matter over Wi-Fi (default), scripts, schedules, MQTT, 20 webhooks.
- Always powered (mains PSU or USB): not a sleeping device.
- Model ID prefixes are new: `S4NL-` (Nolu panels/floor) and `S4IC-` (Neonix/Ropix kits). Add both to `registry.md` naming conventions on integration.
- mDNS service names are **unconfirmed**. Derived from the SSID by the usual rule they would be `shellynolubars`, `shellynolutrigon`, `shellynolumosaic`, `shellynoluhexo`, `shellynolufloor`, `shellyneonixg4`, `shellyropixg4` — note the panels have no `g4` suffix in the SSID, Neonix/Ropix do. Verify with a real `Shelly.GetDeviceInfo` (`id`, `app`) before adding any identifier (registry change gate).
- Audio analyzer (sound-reactive effects): the script API names Bars, Trigon, Mosaic, Hexo and Floor; the KB lists a microphone only for Neonix (`S4IC-…MIC`). Ropix: no microphone on page. Detect at runtime, don't hard-code.
- Zigbee mode (5× button 1 within 60 s after power-on) replaces Matter firmware and disables BLE receiver/BTHome and the Floor RF remote; the binding can't reach a device in Zigbee mode over Wi-Fi RPC.

## Components (API device pages)

Sys, WiFi, BLE, BLE receiver, BTHome, Cloud, MQTT, Ws, `input:0` (+ `input:1`, `input:2` on Bars/Hexo/Trigon), **`ledstrip:0`**, IR receiver, Virtual components, up to 10 Scripts, Matter, Zigbee.
Only `ledstrip` is new for the binding; inputs, Virtual components and BTHome reuse existing code.
The IR/RF remote has no RPC component; remote presses only show up as LedStrip state changes.

## LedStrip Component

Namespace `LedStrip`, key `ledstrip:<id>`.

| Method | Purpose |
|---|---|
| `GetStatus` / `GetConfig` / `SetConfig` | status, config |
| `Set` | `on`, `brightness`, `rgb`/`r`/`g`/`b`, `bg_rgb`/`bg_*`, `effect`, `speed`, `intensity`, `palette`, `reverse`, `transition_duration` (s), `audio_gain`, `audio_norm`, `tag`; at least one value required |
| `Toggle` | on/off |
| `ResetEffect` | effect parameters back to defaults |
| `ListAllEffects` (`offset`) | `effects[]`: `key`, `name`, `description`, `controls` — paginated |
| `ListAllPalettes` (`offset`, `rgb`) | `palettes[]`: `key`, `name`, `colors`, `is_auto` — paginated |
| `AddEffect` / `RemoveEffect` (`effect_key`) | edit the device's effect rotation list (built-in or `script:N`) |
| `NextEffect` | next effect of that list |
| `ListAllProtocols`, `TestColors` | only where protocol/color order is configurable — not expected on Nolu (fixed hardware) |

**Status:** `id`, `on`, `brightness` (0–100), `rgb` + `r`/`g`/`b`, `bg_rgb` + `bg_*`, `effect` (key), `speed`, `intensity` (0–100), `palette` (key), `reverse`, optional `apower` (W) and `temperature` (°C).
Docs don't list `audio_gain`/`audio_norm` in status — check a real capture.

**Config:** `name`, `enable`, `num_leds`, `num_modules` (fixed on Nolu; total = product), `protocol`, `color_order`, `initial_state` (0 off, 1 on, 2 restore — default, 3 toggle), `effects` (comma-separated rotation list), `effect_interval_ms` (default 33), `ddp_port` (0 = off; UDP pixel stream).

**Error:** `kOverTemperature` — LED power cut until it cools down (devices with temperature sensor).

**Events:** webhook events `ledstrip.on` / `ledstrip.off`; internal script events `change` (on/off) and `value_change` (brightness, color, effect, parameters). Over the RPC WebSocket expect `NotifyStatus` deltas for `ledstrip:0`.

**Effect catalog** (Zigbee cluster IDs = built-in effect keys; the list per device comes from `ListAllEffects`):
- 0–31: solid, blink, fade, rainbow, colorwipe, aurora, twinkle, glitterwaves, meteors, snow, lightning, split, gradient, palettestatic, glow, marquee, flow, sweep, pendulum, orbit, bounce, flames, candlelight, starlight, scatter, bursts, pulse, prism, drift, warm, neutral, cold
- 1000–1021, audio analyzer only: blurz, freqwave, pixeldance, levelbar, centerlevel, centerspectrum, dancingdots, splashes, beatsplash, soundcolor, ripple, tonesparks, lava, audiosolid, audiomono, audiosplit, beatflash, beatcolor, beatburst, beatsparkle, beatshift, audiosplitgrow
- 2000: ddp (external pixel stream); script effects: `script:<id>`
- Palettes: rainbow, pastel, fire, forest, ocean, monochrome, harmony, contrast, complementary (generative ones follow the current `rgb`)

**Audio gain:** logarithmic, 0 = muted, 50 = unity, 100 ≈ 6.67×; error `-104` when the device has no audio analyzer.

## Binding Design Notes (proposal, nothing decided)

- One thing type per model is the binding's usual pattern; all share one LedStrip channel group, so a common handler path keyed on the `ledstrip` component is enough. Thing type IDs: ask the user (registry change gate).
- Candidate channels for group `ledstrip` (or reuse `color`/`control` groups of `devices/light.md`):
  - `power` Switch, `brightness` Dimmer, `color` Color (HSB ↔ `rgb` + `brightness`, see the light handler's RGB mapping)
  - `effect` String with state options filled at runtime from `ListAllEffects` (paginate); `palette` String from `ListAllPalettes`
  - `speed`, `intensity` Dimmer; `reverse` Switch; `backgroundColor` Color (`bg_rgb`)
  - `audioGain` Dimmer, `audioNorm` Switch — only when the device has an audio analyzer
  - `nextEffect` (command-only, `NextEffect`), optional `transition` config parameter for `transition_duration`
  - device group: `power` (`apower`) and `temperature` when present; `kOverTemperature` → alarm channel
- Buttons: `input:n` as usual (trigger + `lastEvent`/`eventCount`).
- Effect/palette lists vary by firmware: refresh state options after a firmware update or on initialize, never hard-code the catalog above.
- Before implementing: capture `Shelly.GetDeviceInfo`, `Shelly.GetStatus`, `Shelly.GetConfig`, `LedStrip.ListAllEffects`, `LedStrip.ListAllPalettes` from a real device (tester) and store them in `apijson`.
