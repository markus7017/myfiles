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

### Mute (write), aligned with the HA client on 2026-12-31

Per-device `control#mute` and home-level `control#muteAll` (mutes every muteable device of the home from the inventory, also without a thing), shadow REST on the parent station's AWS IoT thing via `XSenseShadowRequests.mute()`.
Payload as HA `async_xsense.py` `set_state`: `deviceSN, shadow, stationSN, userId, time` (`yyyyMMddHHmmss` UTC; XC0M-MR none), then the model fields in HA order.

| Models | topic | shadow | fields |
|---|---|---|---|
| XS01-M, XS0D-MR, XP02S-MR, SD11-MR | `2nd_appmute` | `appMute` | `muteType=0` |
| XS0B-MR, XS0F-PMA, XS0X-MN, SD19-MN, SK0Z-3S, XP0H-MR, XP0P-MR, SC01-MN/MR, CB0Z-3S | `2nd_appmute` | `app2ndMute` | `userParam=source=1`, `muteType=0` |
| XP0A-MR, CB0T-3B | `2nd_appmute` | `appXp0amrMute` (smoke edition >= 9: `app2ndMute`) | `userParam`, `muteType=0` |
| SC07-MR / XH02-M | `2nd_appmute` | `appSc07mrMute` / `appXh02mMute` | `userParam`, `muteType=0` |
| XC01-M / XC0C-MR / XC0M-MR | `2nd_appmute` | `appCoMute` / `app2ndMute` / `app2ndMute` (no time) | `muteType=0` |
| SWS51, SWS54 | `2nd_appwater` | `appWater` | `silenceTime=""`, `setType=0` |
| SAL51, SAL100 | `2nd_appmute` | `appListener` | `muteType=0` |
| SDA51 | `2nd_driveway` | `appDriveway` | `mute=1` |
| SMA51, SMA11, SMA0A | `2nd_appmailmute` | `appMailMute` | `muteType=1` |

`muteType` is 1 in the app only for a CO alarm above 210 ppm by the "0" standard; the binding does not know the standard and always sends 0.
Not muteable remotely: SWS0A, XS0AD-MN (app checks proximity). Unverified live.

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

## Further models listed by the HA client (2026-12-30, function not verified)

`CB0T-3B CB0T-4B CB0Z-3S SBS0A SBS10 SC01-MN SC01-MR SC06-WX SD11-MR SD19-MN SK0Z-3S SKF01 SKP01 SMA0A SMS01 SPL51 SSC0B SSD01 STH0C SWL51 SWS0A SWS0B XC0C-MR XC0M-MR XP02S-MR XP0H-MR XP0P-MR XS0AD-MN XS0F-PMA XS0X-MN`
The PR1 thing types cover `SWS51`; check `SWS0A`, `SWS0B` and the further smoke models against the binding model mapping.

## Model classification (HA client `entity_map.py` and shadow rules, 2026-12-30)

| Type | Models |
|---|---|
| Base station | SBS50, SBS0A (as SBS50), SBS10 (older security hub) |
| Smoke | XS01-M, XS0B-MR, XS0D-MR, XS0F-PMA, XS0X-MN, XS0AD-MN, XP02S-MR, SD11-MR, SD19-MN, SK0Z-3S, LP/N-SA-0B; Wi-Fi: XS01-WX, XS03-WX, XS0B-iR, XS0E-iR, XS0R-iA, XS0AA/AB/AE-iA |
| CO | XC0C-MR, XC0M-MR; Wi-Fi: XC04-WX, XC0C-iA/iR, XC0M-iR |
| Smoke/CO combined | XP0A-MR, XP0H-MR, XP0P-MR, SC01-MN/MR, CB0T-3B/4B, CB0Z-3S, LP/N-SCA-0A; Wi-Fi: SC07-iA, XP0*-iA/iR, W/R-SCA(VL)-0G |
| Other alarms | XH02-M heat; Wi-Fi: XCG0A-iA combustible gas/CO, XR0A-iR radon |
| Water | SWS51 and SWS0A (station), SWS0B (Wi-Fi, CR123A, frost warning below 4 °C) |
| Temperature | STH51, STH0A, STH0B (station), STH0C (Wi-Fi) |
| Security, SBS50 | SES01, SDS0A door; SMS0A, SMA51, SMA0A motion/mailbox; SAL51, SAL100 listener; SDA51 alarm; SKP0A, SKP01 keypad; SSL51, SWL51, SPL51 light; SSD01 smart drop |
| SBS10 only | SKF01 remote, SES01, SMS01 |
| Camera | SSC0A, SSC0B |

`-WX`, `-iA` and `-iR` models are WiFi-direct: their state is at house level, not in a station shadow.
SD19-MN needs the SBS50 to reach the app (retail listing); SWS0A needs it too (manual).
Product function of SPL51, SWL51 and SSD01 is not confirmed by a manufacturer source.
