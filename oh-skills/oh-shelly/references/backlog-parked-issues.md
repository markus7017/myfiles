# Parked Issues (closed 2027-01-01, text kept)
<!-- KEYWORDS: parked issues, closed issues, recreate issue, backlog text, 23162, 23176, 23178, 23179, 23180, 23163, 23158, 23149, 23129, 23127, 20155, 21852, 21204 -->
These issues had no reaction and were closed on the user's decision to keep the tracker short. The issue text is kept verbatim below. Reopen the issue (or create it again from this text) when a PR for it is planned; labels are noted per entry. Index rows: `backlog-summary.md`.

---

## #23162 [shelly] Add missing model IDs for regional variants

Labels: enhancement. Created 2026-12-31.

## Summary

Some Shelly models are known to the Shelly Knowledge Base (KB), the Shelly API documentation or the Home Assistant library [aioshelly](https://github.com/home-assistant-libs/aioshelly), but the binding doesn't recognize their model ID. Such a device isn't discovered or ends up as an unsupported device.

The list was created by comparing all model IDs of the binding (166) with the KB device pages, the API documentation and aioshelly (2026-12-31).

The mDNS service names are derived from the Wi-Fi SSID of the device (lowercase, without the MAC suffix) and are **not confirmed** yet. Please post the output of `http://<device-ip>/rpc/Shelly.GetDeviceInfo` (without MAC, device ID and location) if you own one of these devices: the field `id` contains the real service name.

## 1. Model ID and mapping to an existing Thing type

| Device | Model ID | mDNS service name | Thing type | Source |
|---|---|---|---|---|
| Shelly Plug CN Gen3 | `S3PL-00110CN` | `shellyplugcng3` (SSID `ShellyPlugCNG3-…`) | `shellyplusplug` | KB [shelly-plug-cn-gen3](https://kb.shelly.cloud/knowledge-base/shelly-plug-cn-gen3), API documentation |
| Shelly Power Strip 4 US Gen4 | `S4PL-00415US` | `shellypstripg4` (same family as the EU strip) | `shellyplusstrip` | aioshelly |
| Shelly Pro 2 UL | `SPSW-202XE12UL` | `shellypro2` (same family as Pro 2) | `shellypro2` | aioshelly |

The Plug CN is a Chinese Type I plug with one switch and power metering, like the Plus Plug S. The power strip and the Pro 2 use the same components as their supported variants.

## 2. Needs a decision or more work

The Shelly Pro Dual Cover/Shutter PM (`SPSH-002PE16EU`) is tracked in #15403.

| Device | Model ID | mDNS service name | Open point | Source |
|---|---|---|---|---|
| Shelly 2 Gen4 (without power metering) | `S4SW-002X16EU` | `shelly2g4` (unconfirmed) | No Thing type for a 2-channel device without metering. Mapping to the 2PM Thing type would show empty metering channels. Not in the KB. | aioshelly |
| Shelly Wall Display (original, 4") | KB prints `SAWD1` | not on page | The binding knows `SAWD-0A1XX10EU1` for this device. Check which ID a real device reports. | KB [shelly-wall-display](https://kb.shelly.cloud/knowledge-base/shelly-wall-display) |

## 3. New functions (own concept needed)

The Shelly Nolu LED lights are tracked in #23163.

| Device | Model ID | mDNS service name | Source |
|---|---|---|---|
| Shelly Fil Pilote Gen4 | `S4CC-0A1XX16EU0` | `shellyfpg4` | KB [shelly-fil-pilote-gen4](https://kb.shelly.cloud/knowledge-base/shelly-fil-pilote-gen4) |
| Shelly IR Controller Gen4 | `S4CC-0D1XX1WW1` | `shellyirctrlg4` | KB [shelly-ir-controller-gen4](https://kb.shelly.cloud/knowledge-base/shelly-ir-controller-gen4) |
| Shelly Cury | `S4PB-00CU000002` | unknown | aioshelly |

These devices have no counterpart in the binding yet.

## 4. Not planned

Shelly X MOD1 (`S3MX-0A`) and X-C (`S3XT-0S`): third-party hardware.

## 5. Model ID missing, registration needs a real device

These devices have a page in the Shelly API documentation (components known), but neither the KB index nor aioshelly lists a model ID. The Thing type is a candidate with the same component set, the mDNS name is derived from the API model name and **not confirmed**.

| Device | API model | Thing type candidate | mDNS service name (derived) | Note |
|---|---|---|---|---|
| Plug M US Gen3 | `ShellyPlugMUSG3` | `shellyplusplugus` | `shellyplugmusg3` | Probably not sold yet |
| Plug C Gen4 | `ShellyPlugCG4` | `shellyplusplug` (switch only, no metering) | `shellyplugcg4` | |
| Plus Plug IT Gen2 | `ShellyPlusPlugIT` | `shellyplusplug` | `shellyplusplugit` | Switch only |
| Plus Plug UK Gen2 | `ShellyPlusPlugUK` | `shellyplusplug` | `shellypluspluguk` | Switch only |
| Alarm Bridge Gen2 | `ShellyAlarmBridge` | smoke Thing type | unknown | Smoke component, check that the API equals the Plus Smoke |
| AZ H&T Gen3 | `ShellyAZHT` | `shellyplusht` | `shellyazht` | Amazon variant of the H&T Gen3 |
| 3EM Gen4 | `Shelly3EM` | `shellyplus3em63` or a new type | `shelly3emg4` | Depends on the EM component layout |
| EM Gen4 | `ShellyEMG4` | `shellyplusem` (EM Gen3, mDNS `shellyemg3`) | `shellyemg4` | Single phase with relay |
| EM63 Gen4 | `ShellyEM63G4` | `shellyplus3em63` | `shellyem63g4` | |
| i4 Gen4 | `ShellyI4G4` | `shellyplusi4` | `shellyi4g4` | Same components as the i4 Gen3 |
| Pro 1 Gen4 | `ShellyPro1G4` | `shellypro1` | `shellypro1g4` | |
| Pro 1PM Gen4 | `ShellyPro1PMG4` | `shellypro1pm` | `shellypro1pmg4` | |
| Pro 1PM 40A Gen4 | `ShellyPro1PM40AG4` | `shellypro1pm` | `shellypro1pm40ag4` | No Matter |
| Pro 2 Gen4 | `ShellyPro2G4` | `shellypro2` | `shellypro2g4` | No metering: the number of meters must be 0 |
| Pro 2PM Gen4 | `ShellyPro2PMG4` | `shellypro2pm-relay` / `shellypro2pm-roller` | `shellypro2pmg4` | No Matter |

Also without model ID: Plug S Gen4, Outdoor Plug Gen4, Shutter Gen4, i4DC Gen3, H&T Gen4.

The Plug C PM Gen4 (`S4PL-00116EU`) is already registered as `shellyplusplugcpm`, but this name was never confirmed with a real device. If the firmware reports another name (for example `shellyplugcpmg4`), discovery silently fails.

A `Shelly.GetDeviceInfo` response from a real device (`id`, `app`, `model`, `gen`, without MAC) is needed first for each entry.

## Acceptance criteria

- [ ] Model IDs of section 1 added and mapped
- [ ] mDNS service names confirmed with a real device (at least one model)
- [ ] Decision for section 2
- [ ] Model IDs and mDNS names of section 5 confirmed with real devices, then registered



---

## #23176 [shelly] Report undervoltage and the EM limit conditions of Gen2+ devices

Labels: none. Created 2027-01-01.

## Summary

Gen2+ devices report limit violations of their meters in the component status. The binding only evaluates part of them.

| Component | Status field | Values |
|---|---|---|
| Switch, Cover, Light | `errors` | `overtemp`, `overpower`, `overvoltage`, `undervoltage` |
| EM1 | `flags` | `undervoltage`, `overvoltage`, `undercurrent`, `overcurrent`, `underpower`, `overpower` |

The limits are configurable on the device (`power_limit`, `voltage_limit`, `undervoltage_limit`, `current_limit` in the Switch/Light configuration).
Sources: [Switch](https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Switch), [EM1](https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/EM1) and [Light](https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Light) API documentation.

## Current Behavior

- Switch `errors`: `overpower`, `overvoltage` (reported as overload) and `overtemp` reach the alarm channel. `undervoltage` is ignored.
- EM1 `flags` are not read, so overcurrent, undervoltage and the other conditions of the energy meters are not visible in openHAB.
- The loop over `errors` in `Shelly2ApiClient` sets the three flags once per entry, so with several errors at the same time only the last entry counts (tracked separately as a fix for the robustness changes).

## Proposal

- Map `undervoltage` and the EM1 `flags` to the existing `device#alarm` trigger channel with the same mechanism as `OVERPOWER`/`OVERTEMP`: one trigger when a condition appears, none while it persists.
- Keep the limits on the device. Whether they should become thing configuration is a separate question.
- Tests with status payloads that contain one and several conditions.

## Your Environment

openHAB 5.4 snapshot, Shelly binding on `main`.


---

## #23178 [shelly] Switch lifecycle counters: on time, switch-on cycles, on time above threshold

Labels: none. Created 2027-01-01.

## Summary

`Switch.GetStatus` contains lifecycle statistics in the `counts` object ([Switch API documentation](https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Switch)), shown if applicable:

| Field | Description |
|---|---|
| `on_time` | Accumulated ON time in minutes |
| `switch_on` | Accumulated OFF to ON cycles |
| `on_above_thr` | Accumulated ON time above the power threshold in minutes |
| `*_rst_ts` | Unix timestamp of the last reset of the counter |

`Switch.ResetCounters` resets them, optionally selected by the `type` array (`on_time`, `switch_on`, `on_above_thr`).

## Current Behavior

The binding reads the energy counters only. The reset of the energy counters is available, the lifecycle counters are not mapped.

## Proposal

Read-only channels for the three counters (for example `onTime` and `onTimeAboveThreshold` as `Number:Time`, `switchCount` as `Number`), created only when `counts` is present. A reset for the counters can reuse the existing `Switch.ResetCounters` handling. Channel names and group are open for discussion.

## Your Environment

openHAB 5.4 snapshot, Shelly binding on `main`.


---

## #23179 [shelly] Gen1 basic auth activation fails the request that triggered it

Labels: bug. Created 2027-01-01.

## Expected Behavior

When a Gen1 device requires a password and the binding switches to basic authentication after the first `401`, the request which triggered the switch succeeds with the retry.

## Current Behavior

`ShellyHttpClient.httpRequest()` catches the `401`, sets `basicAuth = true` and repeats the request with `innerRequest()`. When the repeat succeeds, the following condition still holds (the result is neither a server error nor "not found"), so the original `401` exception is thrown:

```java
if (e.isConnectionError()
        || (!e.isTimeout() && !apiResult.isHttpServerError()) && !apiResult.isNotFound()
        || profile.hasBattery || (retries == 0)) {
    throw e;
}
```

The first request after a restart or a password change therefore fails. The next poll works, because `basicAuth` stays set.

## Possible Solution

Return `apiResult.response` directly after the successful retry and leave the exception handling to the failure case. A unit test with a `401` followed by a `200` covers it.

## Steps to Reproduce

1. Gen1 device with authentication enabled, Thing configured with user and password.
2. Restart openHAB (or change the password on the device).
3. The first status request fails with an access error, the following poll succeeds.

## Your Environment

openHAB 5.4 snapshot, Shelly binding on `main`.


---

## #23180 [shelly] Failed commands: restore the Item and keep the Thing online when a command is rejected

Labels: none. Created 2027-01-01.

## Summary

Handling of failed commands in `ShellyBaseHandler.handleCommand()` has several gaps. They are related, so they are collected here.

## Current Behavior and Proposal

| # | Situation | Today | Proposal |
|---|---|---|---|
| 1 | The API call fails | The previous value is published through the channel cache, which drops it as unchanged. The Item keeps showing the command. | Publish the previous value with force. Also for HTTP 4xx/5xx, `401` and invalid JSON, and for the dimmer brightness (cached as `brightness$Value`). Implemented and tested. |
| 2 | The API call times out | The previous value is restored, although the device may have executed the command. The old value overwrites a newer state until the next poll. | On a timeout don't restore, request a status refresh. |
| 3 | `IllegalArgumentException` (invalid command value) | Only a debug message, the Item keeps the command. | Restore the previous value as in 1. |
| 4 | `REFRESH` of the dimmer `brightness` | Nothing is published, because the value is cached as `brightness$Value`/`brightness$Switch`. | Fall back to `brightness$Value`. |
| 5 | The device rejects a single command (HTTP 4xx/5xx) | `handleApiException()` is shared with the status poll and sets the whole Thing OFFLINE. | Keep the Thing ONLINE, log a warning and restore the Item. Offline only for `401`, invalid JSON or connection errors. The status poll is unchanged. |

Point 5 changes the behavior for all devices, so feedback on the rule is welcome before it is implemented.

## Your Environment

openHAB 5.4 snapshot, Shelly binding on `main`.


---

## #23163 [shelly] Support Shelly Nolus series of devices

Labels: enhancement. Created 2026-12-31.

## Summary

The binding doesn't support the Shelly Nolu series (Gen4 smart LED lights). They use the `LedStrip` component, which the binding doesn't know yet: colors, brightness, effects, palettes and audio-reactive effects.

This issue collects the device data and a proposal. Nothing is implemented yet, and there is no device for testing available. Test results and `Shelly.GetDeviceInfo` / `Shelly.GetStatus` captures are welcome.

## Devices

| Device | Model ID | SSID / mDNS service name (derived, unconfirmed) | Power | Buttons | LEDs | Remote |
|---|---|---|---|---|---|---|
| Nolu Bars | `S4NL-0A11EUB` | `ShellyNoluBars-…` / `shellynolubars` | 5 V DC 2 A (USB-A), < 10 W | 3 | 9 bars × 3 elements | IR |
| Nolu Trigon | `S4NL-0A11EUT` | `ShellyNoluTrigon-…` / `shellynolutrigon` | 24 V DC 1 A, < 24 W | 3 | 6 triangles | IR |
| Nolu Mosaic | `S4NL-0A11EUM` | `ShellyNoluMosaic-…` / `shellynolumosaic` | 5 V DC 2 A (USB-A), < 10 W | 1 | 10 modules | IR |
| Nolu Hexo | `S4NL-0A11EUH` | `ShellyNoluHexo-…` / `shellynoluhexo` | 24 V DC 1 A, < 24 W | 3 | 9 hexagons | IR |
| Nolu Floor | `S4NL-0A12EUF` | `ShellyNoluFloor-…` / `shellynolufloor` | 12 V DC 1.5 A, < 18 W | 1 | 31 LEDs | RF |
| Nolu Neonix | `S4IC-0A1PWWMIC` | `ShellyNeonixG4-…` / `shellyneonixg4` | 24 V DC barrel, < 24 W | 1 | 5 m neon strip | not on page |
| Nolu Ropix | `S4IC-0A1PWW` | `ShellyRopixG4-…` / `shellyropixg4` | 24 V DC barrel, < 36 W | 1 | 5 m RGB strip, IP67 | not on page |

- Sources: Shelly Knowledge Base (`https://kb.shelly.cloud/knowledge-base/shelly-nolu-<name>-gen4`), [Shelly API documentation](https://shelly-api-docs.shelly.cloud/gen2/Devices/Gen4/ShellyNoluBarsG4/), aioshelly (`S4NL-*`).
- The mDNS names are derived from the SSID. The panels have no `g4` in the SSID, Neonix and Ropix do. Please confirm with `Shelly.GetDeviceInfo` (field `id`).
- All devices: Wi-Fi 6, Bluetooth, Matter over Wi-Fi (default) or Zigbee 3.0 (firmware switch: press the first button 5 times within 60 seconds after power-on), scripts, schedules, MQTT, Virtual Components.
- In Zigbee mode the device can't be reached over Wi-Fi, and the Floor RF remote doesn't work.
- Audio-reactive effects: the Script API documentation names Bars, Trigon, Mosaic, Hexo and Floor, the KB lists a microphone for Neonix only. The binding should detect the audio analyzer at runtime.

## Components

`input:0` (Bars, Hexo and Trigon: `input:0` to `input:2`), **`ledstrip:0`**, Virtual Components, Scripts. Inputs and Virtual Components are supported already, only `ledstrip` is new. The IR/RF remote has no component, a remote press shows up as a state change of `ledstrip:0`.

### LedStrip ([documentation](https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/LedStrip))

- `LedStrip.Set`: `on`, `brightness` (0-100), `rgb`, background color `bg_rgb`, `effect`, `speed` and `intensity` (0-100), `palette`, `reverse`, `transition_duration`, `audio_gain`, `audio_norm`
- `LedStrip.Toggle`, `LedStrip.NextEffect`, `LedStrip.ResetEffect`
- `LedStrip.ListAllEffects` and `LedStrip.ListAllPalettes` (paginated), `AddEffect` / `RemoveEffect` for the effect rotation list
- Status: `on`, `brightness`, `rgb`, `bg_rgb`, `effect`, `speed`, `intensity`, `palette`, `reverse`, optionally `apower` and `temperature`
- Error `kOverTemperature`: the LED power is cut until the device cools down
- Webhook events: `ledstrip.on`, `ledstrip.off`
- The effect and palette lists depend on the device and firmware. Built-in effects include solid, rainbow, fire-like and meteor patterns, the audio-reactive effects (beat, level bar, spectrum, ...) are available with an audio analyzer only. Palettes: rainbow, pastel, fire, forest, ocean, monochrome, harmony, contrast, complementary.

## Proposal

- One Thing type per model, a shared handler path for the `ledstrip` component.
- Channels: power (Switch), brightness (Dimmer), color (Color), effect and palette (String, options read from the device), speed and intensity (Dimmer), reverse (Switch), background color (Color), audio gain and audio normalization (only with audio analyzer), a command channel for the next effect; power consumption and temperature if the device reports them; over-temperature as alarm.
- Buttons as for other Gen2+ devices: trigger channel plus `lastEvent` and `eventCount`.
- Read the effect and palette lists when the Thing initializes and after a firmware update, don't hard-code them.

## Open points

- `Shelly.GetDeviceInfo`, `Shelly.GetStatus`, `Shelly.GetConfig`, `LedStrip.ListAllEffects` and `LedStrip.ListAllPalettes` from a real device.
- Real mDNS service names and which devices have the audio analyzer.
- Thing type IDs and channel layout (to be agreed before implementation).

## Acceptance criteria

- [ ] Thing types and discovery for the Nolu models
- [ ] LedStrip channels: power, brightness, color, effect, palette, speed, intensity
- [ ] Buttons, power and temperature, over-temperature alarm
- [ ] Verified with a real device


---

## #23158 [shelly] Wall Display: trigger channel for motion events

Labels: none. Created 2026-12-31.

Requested by @ThaDaVos in #19007.

The Wall Display XL provides motion as the state channel `sensors#motion` (Switch). The device also sends the events `motion_started` and `motion_ended`, which Shelly uses for its own actions.

Proposal: a trigger channel for these events, so a rule can react to them without linking an Item, like the trigger channels of inputs and Virtual Buttons.


---

## #23149 [shelly] Button events for Flood Gen4 and Virtual Components: trigger and lastEvent/eventCount channels

Labels: none. Created 2026-12-31.

Two kinds of button events aren't available as state or trigger channels.

- **Flood Gen4:** reported by @matmai in #22487. The device button sends `sys_btn_push`, `sys_btn_down` and `sys_btn_up`. The binding logs "Event ... was not handled" for them, so a rule can't react to the button.
- **Virtual Button components:** requested by @ThaDaVos in #19007. Virtual Buttons are only available as trigger channels.

Relay inputs also provide `lastEvent` and `eventCount` as state channels, which can be linked to items directly.

Proposal: a trigger channel for the Flood Gen4 button like the input buttons of other Shelly devices, and the same `lastEvent`/`eventCount` state channels for both.


---

## #23129 [shelly] Gen1 roller position stays wrong after a quick reversal between two polls

Labels: none. Created 2026-12-30.

On Gen1 rollers without CoIoT, the `roller#rollerpos` Item can keep the commanded position after a quick reversal, although the roller is back at its old position.

## Expected Behavior

The Item shows the real position once the roller has stopped.

## Current Behavior

The binding polls the device every 3 seconds after a command. If the roller starts, reverses and stops between two polls, both polls report `stop` at the old position. The binding sees no movement and no position change, so it doesn't update the Item. The Item keeps the commanded position until the next reported movement or position change.

With CoIoT the device reports the movement itself, so this case isn't affected.

## Steps to Reproduce

1. Use a Gen1 device in roller mode with CoIoT disabled.
2. Send a new position.
3. Send the roller back to the old position right away, so that both movements finish between two polls.
4. The Item still shows the position from step 2.

## Possible Solution

Publish the reported position once after the follow-up polls, even if it hasn't changed. It must not be published too early: right after a command, `stop` at the old position can also mean that the roller hasn't started yet.

## Your Environment

- openHAB: 5.4.0-SNAPSHOT, the behavior is older than #23007
- Device: Shelly Gen1 in roller mode, HTTP polling

Found in the review of #23007.

---

## #23127 [shelly] BLU scanner log level can't be set: KVS keys with a dot are not supported

Labels: none. Created 2026-12-30.

The log level of `oh-blu-scanner.js` can be set at runtime with the KVS key `oh-blu-scanner.log_level`. This doesn't work, because the device firmware doesn't support KVS keys that contain a dot.

## Expected Behavior

The log level set in the KVS is stored on the device, survives a reboot and is used by the script.

## Current Behavior

The [KVS documentation](https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/KVS) describes this firmware change:

- Up to and including 2.0.0: keys with a dot are accepted, but silently dropped on reboot.
- Since 2.0.1: keys with a dot are rejected, so the log level can't be set at all.

The script then stays on its default log level. Forwarding BLU events isn't affected.

## Steps to Reproduce

1. Enable "BLU Gateway Support" for a Gen2+ device with firmware 2.0.1 or newer.
2. Set the log level through the KVS as described in `doc/AdvancedUsers.md`.
3. The device rejects the key.

## Possible Solution

- Use a key without a dot in the script, e.g. `oh-blu-scanner_log_level`.
- Update `doc/AdvancedUsers.md` and mention the firmware change.

Workaround: install a custom `oh-blu-scanner.js` with a different default for `LOG_LEVEL`, see `doc/AdvancedUsers.md`.

## Your Environment

- openHAB: 5.4.0-SNAPSHOT, all versions with the KVS log level are affected
- Device: Shelly Gen2+ as BLU gateway, firmware 2.0.1 or newer

Found while analyzing #23116.

---

## #20155 [shelly] Process EM Data records

Labels: none. Created 2026-01-27.

The EM devices periodically report aggregated data, which could be used to build some type of time series. This is currently not processed by the binding. Only the totals of `EMData`/`EM1Data` are read, and their counters can be reset.

```
NotifyEvent  received: {"src":"shellyemminig4-7c2c677740a8","dst":"ohshelly-7c2c677740a8-5643","method":"NotifyEvent","params":{"ts":1769535780.99,"events":[{"component":"em1data:0","id":0,"event":"data","ts":1769535720.00,"data":{"ts": 1769535720,"period": 60,"values":[[0.0000,0.0000,0.0000,0.0000,0.0,0.0,0.0,0.0,231.750,231.493,231.623,0.000,0.000,0.000 ]]}}]}}
```

See https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/EMData/#emdatagetdata-example

## Available API

- `EMData.GetRecords` and `EM1Data.GetRecords`: timestamped energy records.
- `EMData.GetData`: CSV export. `EMData.GetNetEnergies`: net import/export summary.
- Storage interval: 1 minute (Pro 3EM), 5 minutes (3EM Gen3/Gen4). The retention depends on the flash capacity of the device.
- The live rolling buffer of the switch devices (`aenergy.by_minute`) is already available as `energyHistMin1` to `energyHistMin3`.

## Proposal

Two options, feedback welcome: channels for the last minute/hour (hourly and daily values need client-side summing), or pushing the records into openHAB persistence. This is a larger feature and not planned for the current PRs.


---

## #21852 [shelly] Tutorial: using Virtual Components with openHAB

Labels: documentation. Created 2026-10-03.

# Visual Components

## Introduction

Shelly devices provide a feature called Virtual Components.
They let you define your own controls and values that are not connected to a physical part of the device.
For example, you can add a button to the Shelly Wall Display screen that does nothing on the device itself, but starts a scene in openHAB.

The Shelly binding now makes these Virtual Components available in openHAB.
A button pressed on the Wall Display triggers an event in openHAB, and a number changed in the Shelly App updates an item, so both can be used in rules.
It also works the other way around: openHAB can calculate a value and send it to a Virtual Component, which then shows up in the device's own UI.

Virtual Components can also be changed by a script running on the Shelly device itself.
A script could, for example, count how often a relay switched today and store the result in a Number, or set a Text to "Window open" when an input changes.
openHAB receives these updates just like changes made in the Shelly App.
This works in the other direction too: a script can read a set point that openHAB sends to a Virtual Number and use it to control the device locally, even when openHAB is not reachable.

## What Virtual Components are good for

The tutorial starts with a few everyday examples, so readers can picture what they could build.
A "Holiday mode" switch that only rules use, a set point you change in the Shelly App and use in openHAB, a status text shown on the device, a selection list for the heating mode, or a button that starts a scene.

Six kinds of components are available.
A Boolean is a simple on/off switch, a Number holds a value within a range, a Text holds a short message, and an Enum offers a fixed list of choices.
A Button reports presses, and a Group bundles other components.

## Setting them up on the device

Open Shelly App or the device Web UI to add, update or remove virtual components (Settings > Virtual Components).
Use the + button to add a new component.

Each component should get a meaningful name, because openHAB uses it as the channel name.
For a Number you choose the lowest and highest value and the step size, for a Text the maximum length, and for an Enum the list of options together with the titles shown for them.

Related components can be put into a Group, e.g. everything that belongs to one room.
The Group's name is then shown in front of each member's name in openHAB, e.g. "Living Room: Set point".

Adding a component or moving it into another Group shows up as soon as the device reports a value for it.
Renaming or deleting one is picked up after a few minutes at the latest.

# What you get in openHAB

Once the components exist on the device, they show up automatically on the Shelly thing in openHAB, no extra configuration is needed.

<open: describe where to find them and which item fits each kind: a Switch for a Boolean, a Number for a Number, and a String for a Text or an Enum.>

Each time a virtual component is changed the device sends an update to the binding, which updates the channel on the OH side and vice versa.
If you change a channel on the OH side it updates the component on the device, which could then show up in the UI or triggers a script event processed locally on the device.

## Making the items nicer to use in Main UI

The device already tells openHAB the range and step of a Number, and the options of an Enum.
With a few clicks this turns into a slider, a stepper or a selection list in Main UI.
The tutorial should walk through one complete example, a room set point controlled with a slider.

### Example: a room set point as a slider

**Step 1: Create the Number on the device**

Open the device's web page or the Shelly App, go to Settings > Virtual Components and add a Number.
Name it "Set point", set the minimum to 15, the maximum to 30 and the step to 0.5.
Optionally put it into a Group named "Living Room".

**Step 2: Link it to an item**

In Main UI open Settings > Things and select the Shelly device.
On the Channels tab you will find a new channel "Living Room: Set point".
Click it, choose "Add Link to Item", select "Create a new Item", keep the type Number, give it a label such as "Living Room Set Point" and click "Link".

The item now follows the value on the device, and changing the item changes the value on the device.

**Step 3: Show it as a slider everywhere**

Open the new item (Settings > Items) and click "Add Metadata", then "Default List Item Widget".
Choose "Slider List Item" and enter the same minimum (15), maximum (30) and step (0.5) as on the device.
Turn on "Send command only on release", so the device only receives the final value and not every position while you drag.
Save, and the item shows up as a slider wherever Main UI lists it, e.g. on the Locations tab of the overview page.

If you prefer a card on its own, do the same with "Default Card Widget" and choose "Slider Card".

**Step 4: Put it on your own page**

Open Settings > Pages, create a new layout page or open an existing one, and click "Add Block", "Add Row" and "Add Column".
From the list of widgets choose "Slider Card", select the "Living Room Set Point" item, and enter the minimum, maximum and step again.
"Show label" displays the current value on the slider, "Show scale" adds tick marks.
Save the page and try it: moving the slider changes the value on the device, and changing it in the Shelly App moves the slider.

**Step 5: A stepper as an alternative**

For values you rather nudge than slide, choose the "Stepper Card" instead of the "Slider Card".
It shows the value with a "−" and a "+" button, each click changes it by the step size you entered.

## The other kinds

The tutorial should then briefly show the matching widgets for the other kinds.
An Enum appears as a selection list with the titles from the Shelly App, e.g. in a list item or a cell.
A Text fits a label card for display, or an input on a page for entering text.
A Boolean works with a toggle card or a toggle in a list.
A final example page combining all of them would round this off.

## How the Button works

A Button is different from the other kinds, because it has no value, it only reports presses: a short, double, triple or long press.
That's why it can't be linked to an item, it is used as a trigger in rules instead ("when channel ... was triggered").

The tutorial should show an example rule, e.g. a long press on a Virtual Button switches off all lights.
It should also mention that presses can come from the Shelly App, the device's web page, the Wall Display or a script running on the device.

## Units and display types (upcoming)

Today every Number is a plain number in openHAB, regardless of the unit set on the device.
It is planned that a unit like °C, W or kWh gives the matching item type automatically.
The display type chosen on the device (Field, Slider, Progress bar, Label, Hidden) will be respected as well, e.g. a Label becomes read-only, see #21851.

# Restrictions

Virtual Components work with Gen2 and newer devices that are always powered and run firmware 1.6.1 or later.
Gen1 and battery-powered devices are not supported.

A Group has no channel of its own, it only adds its name to its members.
Values outside the configured range and texts that are too long are not sent to the device, the log shows why.

Value changes usually show up right away.
If the device can't send them on its own, they show up after up to ten update intervals (about ten minutes with the default setting).
The same applies when you rename or delete a component.


---

## #21204 [shelly] Support Local Network Messaging (LNM) as an additional status-update path

Labels: discussion. Created 2026-07-20.

## What is this about?

Shelly's newer Gen2+ devices (firmware 2.0+, released stable on 2026-07-13) support a feature called **Local Network Messaging (LNM)**: instead of the binding having to keep a WebSocket connection open to every device, or poll each device on a timer, LNM lets devices broadcast their status over the local network (UDP multicast) so the binding can pick it up without a per-device connection. LNM is only supported by Gen 2-4 devices. It would work alongside the ways the binding already gets status updates (WebSocket push, HTTP polling), not replace any of them. 

## Why would this help?

- Devices whose WebSocket connection drops, or that are temporarily unauthenticated/rate-limited,   could still deliver status updates via LNM in the meantime.
- Less per-device connection overhead for setups with many Shelly devices, since one multicast   listener can receive updates from every LNM-enabled device on the subnet.
- It's purely additive — the existing polling fallback stays in place regardless, so nothing gets less reliable.

## Planned approach (opt-in, off by default)

- A binding-wide setting to enable LNM (default: off).
- A per-device setting to turn LNM on/off for that specific device, in case someone only wants it   for a few high-traffic devices rather than everything.
- Devices that don't support LNM (older firmware) simply aren't affected — the setting is a no-op   for them.

## Not planned for the first version

- Automatically configuring LNM *on* the device itself (multicast address, which components to   broadcast) — for now that stays a manual one-time setup step via the Shelly app or device RPC   calls, similar to other advanced settings today.

## Why this isn't being built yet

Shelly's own documentation currently states that the LNM **wire protocol itself is not yet stable and may change** in future firmware updates — this is separate from firmware 2.0 being stable (which it now is). Building against a format that could change under us risks shipping something that breaks on the next firmware update, so implementation is on hold until Shelly's docs no longer carry that caveat. This issue is here to track the idea and gather feedback on the approach in the meantime, so the design is ready once that's no longer a concern.

## Feedback welcome

If you have Shelly devices with LNM available and opinions on:

- whether a per-device toggle (vs. only a binding-wide one) is actually useful to you,
- what would make you prefer LNM over WebSocket/polling for specific devices,
- or anything else about the approach above,

please share — it'll help shape the design before implementation starts.

