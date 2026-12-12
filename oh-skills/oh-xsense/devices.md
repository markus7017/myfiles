# X-Sense Device Knowledge Base

<!-- KEYWORDS: device model, XS01, XC01, SC07, XP0A, XH02, SWS, STH, SAL, SDA, SMA, SKP0A, mute, muteAll, shadow properties, batInfo, wifiRSSI, rfLevel, coPpm -->

Verified 2026-07-04; security line moved into binding scope 2026-07-12. Sources: x-sense.com
product pages/manuals, HA integration (`api/mapping.py`, entity code), SBS50 FAQ.

## Base station

| Model | Notes |
|---|---|
| SBS50 | Hub for up to 50 sub-devices (max 10 × STH51). 2.4 GHz Wi-Fi only. RF to sensors (Link+). Volume/voice settings, night light (some fw). AWS IoT thing with shadow name. |

## Station-attached sensors (need SBS50) — initial binding scope

| Model | Kind | Data points |
|---|---|---|
| XS01-M | Smoke | alarmStatus, muteStatus, batInfo, rfLevel, test, isLifeEnd |
| XS0B-MR | Smoke (Link+ Pro, voice/location, replaceable battery) | as XS01-M + location index |
| XS0D-MR | Smoke (Link+ Pro, interconnected) | as XS01-M |
| XP0A-MR | Smoke+CO combo (Link+ Pro, voice) | smoke + CO points, coPpm, coPpmPeak |
| SC07-MR | Smoke+CO combo | as XP0A-MR |
| XC01-M | CO | alarmStatus, coPpm, coPpmPeak, muteStatus, batInfo, rfLevel, isLifeEnd |
| XH02-M | Heat | alarmStatus, muteStatus, batInfo, rfLevel |
| SWS51 | Water leak (also part of SWS54 kit) | waterAlarmStatus, waterMuteStatus, batInfo, rfLevel |
| STH51 / STH0A / STH0B | Thermo-hygrometer | temperature, humidity, tempUnit, tRange/hRange, alarmEnabled, batInfo, rfLevel |

## Station-attached security line (need SBS50) — in binding scope since 2026-07-12

Thing types: listener, driveway, mailbox, door, motion, strobe, keypad. Data points are the
HA property names; live values arrive with the MQTT phase (channels declared now).

| Model | Thing type | Kind | Data points (HA) |
|---|---|---|---|
| SAL51 / SAL100 | listener | Listener (listens for legacy alarm sound) | isAlarm, selfTest, batInfo, rfLevel |
| SDA51 | driveway | Driveway alarm | isAlarm/isMoved, batInfo, rfLevel |
| SMA51 / SMA11 | mailbox | Mailbox alarm | isAlarm, mailNotice, batInfo, rfLevel |
| SDS0A / SES01 | door | Door/window sensor | isOpen, batInfo, rfLevel |
| SMS0A | motion | Motion sensor | isMoved, batInfo, rfLevel |
| SSL51 | strobe | Strobe light (Link+) | light on/off (command not wired yet) |
| SKP0A | keypad | Security keypad | isArmed, batInfo, rfLevel; key-code CRUD = bizCodes 407001–407005 (backlog) |

Station arm/disarm: `Station.safeMode` ("Disarmed"/"Home"/"Away") read from 103007; write via
AWS IoT shadow REST `POST https://{mqttRegion}.x-sense-iot.com/things/SBS50{sn}/shadow?name=2nd_appmode`
(SigV4, `XSenseAwsSigV4`/`XSenseShadowRequests`), unverified live — 403 ⇒ defer to MQTT phase.

### Mute (write), added 2026-07-12

Per-device `control#mute` + home-level cascading `control#muteAll`, wired the same way as
safeMode (shadow REST on the parent station's AWS IoT thing — no per-device shadow thing exists),
using `XSenseShadowRequests.muteTopic()`/`muteDesiredState()`. Payload shape mirrors the X-Sense
app verbatim (`Jarnsen/ha-xsense-component_test` `entity_map.py`/`async_xsense.py`):

| Model(s) | topic (shadow name) | shadow field | extra fields |
|---|---|---|---|
| XS01-M, XS0B-MR, XS0D-MR | `2nd_appmute` | `appMute` | none |
| XC01-M | `2nd_appmute` | `appCoMute` | `muteType=1` |
| SC07-MR | `2nd_appmute` | `appSc07mrMute` | `muteType=1` |
| XP0A-MR | `2nd_appmute` | `appXp0amrMute` | `muteType=1`, `userParam=source=1` |
| XH02-M | `2nd_appmute` | `appXh02mMute` | `muteType=1`, `userParam=source=1` |
| SWS51, SWS54 | `2nd_appwater` | `appWater` | `silenceTime=""`, `setType=0` |
| SAL51, SAL100 | `2nd_appmute` | `appListener` | `muteType=1` |
| SDA51 | `2nd_driveway` | `appDriveway` | `mute=1` |
| SMA51, SMA11 | `2nd_appmailmute` | `appMailMute` | `muteType=1` |

Door/motion/keypad/strobe/thermo-hygro have no mute channel and no entry in
`XSenseShadowRequests`'s mute table — `muteIfSupported()` skips them by checking whether the
thing has a `control#mute` channel before calling `sendMute()`. Both mute channels are momentary
Switches (bounce back to OFF on command, no cloud readback state) and unverified live, same
experimental status as safeMode.

## Station-attached, later phases

| Model | Kind |
|---|---|
| Cameras (SSC0A...) | security line — WebRTC camera in HA |

## WiFi-direct models (no station; cloud via own WiFi) — later phase, same account bridge

XS01-WX, XS03-WX (smoke), XC04-WX (CO), SC07-WX (smoke+CO), SSC0A (camera).
Note `XP0A-iR` etc. — interlinked-only models without app connectivity are NOT integratable.

Naming pattern: `-M`/`-MR` = base-station RF (MR = Link+ Pro interconnect), `-WX` = WiFi,
`-iR`/plain = RF-interlink only (no app). Max 24 Link+ alarms interconnect directly.

## Shadow property typing (from HA `mapping.py`)

- Ints: `batInfo` (0-3 scale), `rfLevel` (0-3), `wifiRSSI` (dBm), `coPpm`, `coPpmPeak`,
  `alarmVol`, `voiceVol`, `deviceStatus`, `signalStrength`
- Bools (accepts 1/0, "1"/"0", true/false): `alarmStatus`, `muteStatus`, `mute`, `test`,
  `isLifeEnd`, `isAlarm`, `isFireDrill`, `waterAlarmStatus`, `waterMuteStatus`,
  `tempAlarmStatus`, `tempMuteStatus`, `alarmEnabled`, `continuedAlarm`, `baseRemove`
- Floats: `temperature`, `humidity`, `tAdjust`, `hAdjust`; float lists: `tRange`, `hRange`,
  `tComfort`, `hComfort`
- Global rename: `wifiRssi` → `wifiRSSI`
- **STH51/STH0A/STH0B use compressed shadow keys**: `a`=alarmStatus, `b`=temperature,
  `c`=humidity, `d`=tempUnit, `e`=tRange, `f`=hRange, `g`=alarmEnabled, `h`=continuedAlarm,
  `t`=time
- Battery/RF scale 0-3: map to 0/33/66/100 % or use `system.battery-level` semantics carefully
  (HA shows level; verify real payloads before fixing the scale).

## Signal levels

HA maps signal to `["no_signal", "weak", "moderate", "good"]` (index 0-3).
