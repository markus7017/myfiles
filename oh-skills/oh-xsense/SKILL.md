---
name: oh-xsense
description: Complete knowledge for the openHAB X-Sense binding (org.openhab.binding.xsense) development. Use this skill whenever the conversation involves X-Sense devices (SBS50 base station, smoke/CO/heat/water/thermo-hygrometer sensors), the X-Sense cloud API (Cognito SRP, bizCodes, AWS IoT MQTT shadows), XSenseAccountHandler, XSenseApiClient, cloud/local discovery, or any PR work on this binding. Triggers on 'x-sense', 'xsense', 'SBS50', 'XS01-M', 'XSenseBinding', 'bizCode', 'X-Sense cloud'.
---

# openHAB X-Sense Binding — Developer Skill

<!-- KEYWORDS: x-sense, xsense, SBS50, XSenseBinding, bizCode, Cognito SRP, AWS IoT, XSenseAccountHandler, XSenseApiClient, mute, muteAll, safeMode, discovery, PR plan, DEVELOPER.md -->

Binding: `org.openhab.binding.xsense` (binding ID `xsense` — **no hyphen**: `x-sense` is not a
valid Java package; renamed 2026-07-04). Target: openHAB 5.3.0-SNAPSHOT (rebased onto
`openhab-addons` `main` 2026-07-12, was 5.2.0-SNAPSHOT before). Owner: @markus7017.
Branch: `xsense_beta` (renamed from `x-sense_initial` 2026-07-05; pushed to the
`markus7017/openhab-addons` fork, tracks `origin/xsense_beta`, no upstream PR yet). Recovery tag
`backup/xsense_beta-pre-rebase-5.3` marks the tip before the 2026-07-12 rebase. History was
reorganized into 10 reviewer-friendly commits on 2026-07-13 (squash-consolidated from an
intermediate 31-commit fine-grained reorg, via a 7-commit intermediate step that was further split
per user feedback — see row 49 below); tag `reorg-final-snapshot` marks the fully-hardened content
used as the fidelity check throughout. Tracked in upstream tracking issue
[openhab/openhab-addons#21166](https://github.com/openhab/openhab-addons/issues/21166)
(`[x-sense]`, `enhancement` + `work in progress`), not yet a PR.

**Naming convention:** `X-Sense` (with hyphen) in all UI-facing text — XML labels/descriptions,
i18n, README, discovery labels, vendor property, log messages. `xsense`/`XSense*` at code level —
binding id, package, class prefixes, file names. Lowercase `x-sense` only in the real domains
(`api.x-sense-iot.com`, `x-sense.com`).

**Generic openHAB rules live in the `oh-generic` skill** — load it alongside this one.
Code reviews use the tiered review system in `oh-generic/review/` (binding-small/standard/large/premerge).

---

## Section A — Quick Answers

| Question | Answer |
|---|---|
| Is there a local API for the SBS50? | No — nothing public/reverse-engineered; cloud only (see `protocol.md §Local`) |
| How does auth work? | AWS Cognito user-pool SRP; client ID/pool via unauthenticated bizCode 101001 |
| REST endpoint? | POST `https://api.x-sense-iot.com/app`, one endpoint, command = `bizCode` |
| What is the `mac` request field? | MD5 integrity hash over param values + secret key (NOT a network MAC) |
| Live states push? | AWS IoT MQTT over WSS, SigV4-presigned URL, device shadows |
| Does WSS live push connect locally to the station/devices? | No — it's a cloud connection to AWS IoT Core (`wss://{mqttServer}/mqtt`, per-house `mqttServer` from bizCode 102007), the same broker the SBS50 itself and the mobile app connect to over their own WiFi/internet uplink; there is no LAN/local protocol (see `Is there a local API for the SBS50?` above). Subscribing to shadow topics is push-based instead of poll-based, but the trust boundary (internet + X-Sense cloud) is identical to today's REST polling |
| Can openHAB core MQTT transport connect to AWS IoT? | No — `webSocketWithDefaultConfig()` has no query-string support; embed own client (precedent: worxlandroid `aws-iot-device-sdk`, salus `aws-v4-signer-java`) |
| Which sensors need the base station? | `*-M`/`*-MR` models (+ STH51, SWS51 and the security line SAL51/SAL100, SDA51, SMA51/SMA11, SDS0A/SES01, SMS0A, SSL51, SKP0A); `*-WX` models are WiFi-direct |
| How does arm/disarm work? | Station channel `security#safeMode` (Disarmed/Home/Away) → SigV4-signed shadow REST POST to `2nd_appmode` on thing `SBS50{sn}`; unverified live, persistent 403 ⇒ defer to MQTT phase (`architecture.md §safeMode`) |
| Pure-Java SigV4? | `XSenseAwsSigV4`, verified against official AWS test-suite vectors in `XSenseAwsSigV4Test` (get-vanilla, post-vanilla, query-order); no AWS SDK dependency |
| i18n file name? | `xsense.properties` (EN only; translations via Crowdin) |
| Where does the mute channel go? | `control#mute` (per-device, `control` group on smoke/co/smokeco/heat/water/listener/driveway/mailbox) + `control#muteAll` (cascades to every mute-capable device below a `home`) — both wired to real AWS IoT shadow REST requests via `XSenseShadowRequests` per-model mute definitions (14 models), same mechanism as `safeMode`; momentary Switch, bounces back to OFF since there's no cloud readback state |
| Data hierarchy? | account → home (house) → station (SBS50) → device — all four are things (3 bridges + sensor) |
| Polling interval reference? | HA integration: 300 s REST + MQTT push; min 5 s (binding default 300 s, min 30 s) |
| Where is the hierarchy visible at runtime? | Advanced channel `info#path` (JSON with id+name per level) on home/station/sensors; `uniqueId` thing property `account/houseId/stationSn/deviceSn` |
| How does discovery work? | Progressive: homes when account online → stations after home added → sensors after station added; re-published every poll |
| Channel label format? | Runtime labels `<Name>: <Function>` (e.g. "Kitchen: Smoke Alarm") via `XSenseChannelLabeler`; XML labels stay generic |
| Discovery/account label i18n? | Account label (`XSenseAccountHandler.applyLabel()`) and discovery labels (home/station/device in `XSenseCloudDiscoveryService`) are defined in `xsense.properties` under `# dynamic labels` (`account.label`, `discovery.home.label`, `discovery.station.label`, `discovery.device.label`) with `{0}`/`{1}`/`{2}` placeholders — account label resolved via injected `TranslationProvider`/`LocaleProvider` (factory → handler constructor), discovery labels via core's built-in `@text/key [ "arg1", "arg2" ]` `DiscoveryResultBuilder` mechanism (no injection needed there) |
| Where is the polling default configured? | Binding config (`addon.xml` config-description, `refreshInterval` 300 s); account thing overrides; `XSenseBindingConfiguration.fromConfig(Map)` |
| XSense Manager URL? | `/xsense/manager` (HTTP 8080 + HTTPS 8443) — tree overview + rescan/reconnect per account; renderer `XSenseManagerPage` is pure/testable; logo via `https://www.x-sense.com/favicon.ico` |
| Commit series on `xsense_beta`? | 12 commits (final, post-2026-07-13 reorg, 6565 loc / 46 files total): (1) skeleton + Cognito SRP auth (727 loc), (2) cloud API DTOs + REST client (817 loc), (3) account bridge handler + binding/thing config (694 loc), (4) hierarchy path + channel label + channel-state utilities (537 loc), (5) home/station/sensor thing types (998 loc), (6) discovery service (403 loc), (7) security-accessory thing types (421 loc), (8) SigV4 signer + shadow-request infra (601 loc), (9) arm/disarm wiring (398 loc), (10) mute/muteAll + handler-factory cleanup, squashed (367 loc), (11) X-Sense Manager web view (399 loc, deliberately placed right before DEVELOPER.md), (12) DEVELOPER.md (256 loc, last — expanded to cover architecture, cloud connection design, AWS Cognito SRP + SigV4 + device-shadow specifics, and the planned MQTT/WSS phase incl. why openHAB core's MQTT transport can't reach AWS IoT) — each builds + tests green independently. Shape has moved three times on explicit user feedback: 31 fine-grained commits → 7 (with a 1337-loc combined arm/disarm+mute commit) → 10 → this 12-commit split (skeleton/SRP/REST/account split further, thing-types/utilities split in two, mute+handler-factory squashed, Manager repositioned) — see the memory note on reorg granularity for why |
| What does `updateFromInventory` mean vs. the old `updateFromCloud`? | Renamed 2026-07-05: source-agnostic single state-application entry point per handler level, reused (not replaced) by the future MQTT/WSS live-update phase |
| How to null-guard DTO fields? | `XSenseDtoUtil.orDefault/orEmpty/orZero` for descriptive fallbacks (names/labels); keep explicit null checks for control-flow-critical ids |
| Is there a contributor guide? | `DEVELOPER.md` — architecture-in-a-minute, how to add a model/channel/discovery level, pre-push checklist, commit/PR guidance |
| Can things be created without discovery? | Yes — handlers only use `getConfigAs()`; `.things` file example with full account/home/station/sensor tree is in the README |
| Why is there no Scan button in the UI? | Check `XSenseAccountHandler.getServices()` returns `List.of(XSenseCloudDiscoveryService.class)` — a prototype-scoped `ThingHandlerService` is never instantiated without it (bug-070, fixed 2026-07-12, `architecture.md §Discovery`) |
| Where does the built JAR get copied for testing? | `~/Dev/myfiles/xsense/org.openhab.binding.xsense-5.3.0-SNAPSHOT-<buildLabel>.jar`, then run `~/Dev/myfiles/push.sh`; `buildLabel` = branch name minus the `xsense_` prefix (`xsense_beta` → `beta`), same convention as Shelly (see `oh-generic/references/binding-lifecycle.md §6`) |
| How to run/debug the binding in Eclipse? | The binding must be a runtime dependency of the demo launcher in the separate `openhab-distro` repo: `launch/app/pom.xml` (Maven dependency) and `launch/app/app.bndrun` (`-runrequires` + `-runbundles`) — both were missing for xsense until 2026-07-12 and had to be added manually, unlike bundles/BOM registration which is within openhab-addons itself |
| Is `xsense_beta` landing as one PR? | No — split into 4 sequential PRs (basic → security-accessory things → cloud control → Manager+docs) against `openhab/openhab-addons:main`, one open at a time, `xsense_beta` kept as the all-in integration branch and rebased after each merge. Full plan, current status per PR, and exact commit boundaries: `pr-plan.md`. General pattern: `oh-generic/references/git-workflow.md §Large Contributions — Sequential Multi-PR Split` |

## Section B — Keyword Routing

| Keywords | File |
|---|---|
| Cognito, SRP, login, access token, refresh token, 101001, pool ID | `protocol.md §Authentication` |
| bizCode, api.x-sense-iot.com, MAC-hash, appVersion, clientType, request format | `protocol.md §REST API` |
| MQTT, WSS, shadow, presigned, SigV4, topics, presence, 2nd_apptempdata, 101003 | `protocol.md §MQTT` |
| local API, rtl_433, RF protocol, 915 MHz, 868 MHz, GFSK, local discovery | `protocol.md §Local` |
| device model, XS01, XC01, SC07, XP0A, XH02, SWS, STH, SAL, SDA, SMA, capabilities | `devices.md` |
| shadow properties, batInfo, wifiRSSI, rfLevel, alarmStatus, coPpm, muteStatus, STH compressed keys | `devices.md §Properties` |
| thing types, channels, bridge model, handler design, discovery design, roadmap, phases | `architecture.md` |
| Scan button, getServices, ThingHandlerService, discovery not registered | `architecture.md §Discovery` |
| Eclipse debug, demo app, launch/app, app.bndrun, openhab-distro | `architecture.md §Local Eclipse debug wiring` |
| PR split, phased contribution, xsense-pr1, xsense-pr2, xsense-pr3, xsense-pr4, tracking issue, PR status | `pr-plan.md` |
| review, commit, PR, null safety, i18n rules, test conventions | oh-generic skill |

## Section C — Reference Implementations (external)

| Project | What to look at |
|---|---|
| `theosnel/python-xsense` | `docs/protocol.rst` (protocol), `docs/code-list.txt` (all bizCodes) |
| `Jarnsen/ha-xsense-component_test` | Actively maintained HA integration (self-contained client): `custom_components/xsense/api/async_xsense.py` (full client), `api/mapping.py` (property typing), `api/mqtt_helper.py` (topics/WSS), `api/aws_signer.py` (SigV4) |
| `Elwinmage/ha-xsense-component` | Older HA fork (secondary reference) |
| openHAB `worxlandroid`, `salus` bindings | Precedent for AWS IoT MQTT/WSS + SigV4 deps in openhab-addons |
