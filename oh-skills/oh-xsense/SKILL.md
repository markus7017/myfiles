---
name: oh-xsense
description: Complete knowledge for the openHAB X-Sense binding (org.openhab.binding.xsense) development. Use this skill whenever the conversation involves X-Sense devices (SBS50 base station, smoke/CO/heat/water/thermo-hygrometer sensors), the X-Sense cloud API (Cognito SRP, bizCodes, AWS IoT MQTT shadows), XSenseAccountHandler, XSenseApiClient, cloud/local discovery, or any PR work on this binding. Triggers on 'x-sense', 'xsense', 'SBS50', 'XS01-M', 'XSenseBinding', 'bizCode', 'X-Sense cloud'.
---

# openHAB X-Sense Binding — Developer Skill

<!-- KEYWORDS: x-sense, xsense, SBS50, XSenseBinding, bizCode, Cognito SRP, AWS IoT, XSenseAccountHandler, XSenseApiClient, mute, muteAll, safeMode, discovery, PR plan, DEVELOPER.md -->

Binding `org.openhab.binding.xsense` (id `xsense`, no hyphen). Target: openHAB 5.4.0-SNAPSHOT. Owner: @markus7017.
Tracking issue [#21166](https://github.com/openhab/openhab-addons/issues/21166); PR1 = [#23104](https://github.com/openhab/openhab-addons/pull/23104).
Naming: `X-Sense` in all UI-facing text (labels, i18n, README, logs), `xsense`/`XSense*` in code; lowercase `x-sense` only in real domains.
Generic rules (servlets, review tiers, commits, tests, session protocol, sandbox) are canonical in `oh-generic` — load it alongside.
Paths below are relative to `references/`.
Open items while it exists: `~/Dev/myfiles/oh-skills/HANDOVER-openhab-5.4.md`.

## Branches (2026-12-30)

| Branch | Content | State |
|---|---|---|
| `xsense-pr1` | PR1: SRP auth, REST client, account/home/station bridges, smoke + water things, discovery, README; only channel `info#path` | PR [#23104](https://github.com/openhab/openhab-addons/pull/23104), pushed |
| `xsense_beta` | Everything: + CO/smokeco/heat/thermohygro, security accessories, live sensor states, SigV4 + shadow requests, arm/disarm, mute/muteAll, X-Sense Manager, DEVELOPER.md | Rebased onto 5.4 `main`, pushed |

Thing XML is split into `account.xml`, `home.xml`, `station.xml`, `sensors.xml` + `channels.xml`.
Live states (alarm, CO level, battery, signal, contact, motion) are on `xsense_beta` only: SirDocBrown's fork PR #26 reads the shadow `2nd_mainpage` with every inventory poll. PR1 has no state channels.
SirDocBrown (#21166) contributes by PR against `xsense-pr1` (review findings) or `xsense_beta` (everything else); #25 and #26 are merged. Fixes that affect both branches are cherry-picked.
PR split and mechanics: `pr-plan.md`.

## Quick Answers

| Question | Answer |
|---|---|
| Local access to the SBS50? | Yes, optional MQTT output to a LAN broker (no inventory, no water sensors); PR2 planning (`local-mqtt.md`) |
| Auth? | AWS Cognito SRP; client ID/pool via unauthenticated bizCode 101001 |
| REST endpoint? | POST `https://api.x-sense-iot.com/app`, command = `bizCode` |
| `mac` request field? | MD5 integrity hash over param values + secret (not a network MAC) |
| Live states? | beta: shadow `2nd_mainpage` read with every poll, plus live updates (account `liveUpdates`, default on): `live/XSenseLiveConnection` = HiveMQ client, MQTT over WSS, SigV4-presigned query (service `iotdata`, token added unsigned, as HA `presign_url`), restart from the scheduler after a disconnect; `live/XSenseLiveTopics`; partial updates via `XSenseDeviceState.update`; home events → trigger `events#event`. Unverified live |
| Core MQTT transport for AWS IoT? | No (no query string on WS path); embed own client (worxlandroid/salus precedent) |
| Which sensors need the station? | `*-M`/`*-MR` models, STH51, SWS51 and the security line; `*-WX` are WiFi-direct |
| Arm/disarm? | beta: station `security#safeMode` (Disarmed/Home/Away) → SigV4 shadow POST `2nd_appmode` on `SBS50{sn}`; unverified live (`architecture.md` safeMode command path) |
| Mute? | beta: `control#mute` per device, `control#muteAll` on home; shadow REST via `XSenseShadowRequests`; momentary, bounces to OFF |
| Self test? | beta: `control#selfTest` (groups `control`, `control-test`; driveway/mailbox `control-mute`), shadow `2nd_selftest_<deviceSn>`, per-model shadow name from HA `entity_map.py`, `time` = epoch ms |
| Temperature/humidity? | beta: `sensor#temperature`/`sensor#humidity` on `thermohygro`; compressed keys `b`/`c`; every poll requests reports via shadow `2nd_apptempdata` |
| i18n regeneration in the sandbox? | The cached i18n plugin (5.2.1) can't read `channels.xml`; add EN keys by hand, sorted like the file |
| SigV4? | Pure Java `XSenseAwsSigV4`, tested against AWS test-suite vectors; no AWS SDK |
| Hierarchy? | account → home → station → device, all things; `info#path` JSON + `uniqueId` property `account/houseId/stationSn/deviceSn` |
| Discovery? | Progressive: homes → stations (after home added) → sensors (after station added); needs `getServices()` on the account handler (`architecture.md §Discovery`) |
| Polling default? | Binding config `refreshInterval` 300 s (min 30 s), account thing overrides |
| Channel labels? | Runtime `<Name>: <Function>` via `XSenseChannelLabeler`; dynamic labels in `xsense.properties` `# dynamic labels` |
| DTO null guards? | `XSenseDtoUtil.orDefault/orEmpty/orZero` for descriptive fields; explicit checks for ids |
| X-Sense Manager? | beta: `/xsense/manager`, jakarta servlet whiteboard, same-origin check on POST, renderer `XSenseManagerPage` |
| Things without discovery? | Yes; `.things` example in README |
| Jar for testing? | `~/Dev/myfiles/xsense/org.openhab.binding.xsense-<ver>-SNAPSHOT-<label>.jar` (`xsense_beta` → `beta`), then `~/Dev/myfiles/push.sh`; only a plain 5.4.0-SNAPSHOT build, no Gson relaxation, no legacy lines (user 2026-12-31) |
| Eclipse debug? | Add the binding to `openhab-distro` `launch/app/pom.xml` + `app.bndrun` (`architecture.md §Local Eclipse debug wiring`) |
| Contributor guide? | `DEVELOPER.md` in the bundle (beta) |

## Keyword Routing

| Keywords | File |
|---|---|
| Cognito, SRP, login, tokens, 101001 | `protocol.md §Authentication` |
| bizCode, MAC-hash, request format | `protocol.md §REST API` |
| MQTT, WSS, shadow, presigned, SigV4, topics, 101003 | `protocol.md §MQTT` |
| local API, rtl_433, RF | `protocol.md §Local` |
| local MQTT, Home Assistant discovery, broker, Homey, Homebridge, ioBroker | `local-mqtt.md` |
| device models, capabilities, shadow properties, mute fields | `devices.md` |
| thing types, channels, handler/discovery design, roadmap, Eclipse debug | `architecture.md` |
| PR split, `xsense-pr*`, PR status | `pr-plan.md` |
| ESACA sandbox, egress rules, `x-sense-iot.com`, `cognito-idp`, `mqttServer` host | `esaca-setup.md` |
| review, commit, PR, null safety, i18n, tests | `oh-generic` |

## Reference Implementations

| Project | What to look at |
|---|---|
| `theosnel/python-xsense` | `docs/protocol.rst`, `docs/code-list.txt` (bizCodes) |
| `Jarnsen/ha-xsense-component_test` | Maintained HA client: `api/async_xsense.py`, `api/mapping.py`, `api/mqtt_helper.py`, `api/aws_signer.py` |
| openHAB `worxlandroid`, `salus` | AWS IoT MQTT/WSS + SigV4 precedent |

Other platforms and history endpoints: `references/related-projects.md`.
