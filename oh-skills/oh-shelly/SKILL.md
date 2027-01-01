---
name: oh-shelly
description: "Complete knowledge for the openHAB Shelly binding (org.openhab.binding.shelly) development. Use this skill whenever the conversation involves: adding device support, handler changes, config classes, CoIoT/CoAP, Gen1/Gen2 API, discovery, channel definitions, ShellyBindingConfiguration, ShellyBindingRuntimeConfig, ShellyApiConfiguration, ShellyThingConfiguration, ShellyHandlerFactory, ShellyBaseHandler, ShellyDeviceProfile, ShellyComponents, Maven build, Spotless formatting, test coverage, or any PR work on this binding. Triggers on: 'shelly binding', 'shelly handler', 'ShellyBase', 'ShellyBinding', 'ShellyApi', 'CoIoT', 'Gen1', 'Gen2', 'ShellyManager'."
---

# openHAB Shelly Binding — Developer Skill

Shelly-specific rules only; generic openHAB rules (DCO, null safety, `updateChannel`, i18n, PR workflow, tests, review system, skill optimizer) are canonical in `oh-generic` — load it alongside.
Working directory: `personal.md`. Paths below are relative to `references/`.

## Session Protocol

- Generic protocol (start, compaction, resuming a PR, skill growth and push) → `oh-generic` SKILL.md §Session Protocol.
- **Open items:** current PRs, branches and issues needing action are in `branches.md`; pending comment drafts (#22487 matmai, #21865 dk8pn) are in `~/Dev/myfiles/oh-skills/HANDOVER-openhab-5.4.md §6` while that file exists.
- **Shelly API docs MCP** (`shelly-api-docs`): use it for endpoints, component schemas, field semantics; load via `ToolSearch` query `shelly-api-docs`. If absent, use the URLs inline in the device/API files and verify against the repo's code/tests.
- **Model IDs / mDNS names / SSID prefixes: Shelly KB only** (`https://kb.shelly.cloud/knowledge-base/<device-slug>`, fetch with WebFetch). Not the MCP, not aioshelly/ioBroker/node-red/Shelly GitHub. If the KB page is missing, ask the user for the link.
- **Every new PR:** check `backlog-summary.md` and the private `SEC-xx` list for small items of the same type (`pr-templates.md §Backlog Check Before Every PR`).
- **Branch switch:** suggest overlapping `BACK-*` items from `backlog-summary.md`; never start one without the user's go.

## Build

```bash
mvn spotless:apply -pl :org.openhab.binding.shelly          # always first
mvn clean install -pl :org.openhab.binding.shelly -DskipTests -DskipChecks -Dmarkdownlint.skip=true
mvn clean install -pl :org.openhab.binding.shelly           # full CI, required before push
```

Run from the repo root (`~/Dev/openhab-5.4/git/openhab-addons`, 5.4.0-SNAPSHOT); verify with `git rev-parse --show-toplevel` if a path looks wrong.

## Keyword Index

| Keywords | File |
|---|---|
| meter channels (`currentPower`, `totalEnergy`, `returnedEnergy`, `energyHistMin1/2/3`, `accumulated*`), `computePF`, `updateEMeters`, `updateAggregatedMeter`, `resolveNumMeters`, `ShellyChannelMigration`, `createEMeterChannels`, phantom meter channel | `devices/meter.md` |
| `createChannel`, `chIndexed`, label digit suffix, `grseq`/`chseq`, core channel type label override | `developer.md` (mechanics), `devices/meter.md` (history) |
| `Shelly2ApiRpc`, `Shelly2ApiClient`, `Shelly2RpcSocket`, `Shelly2DeviceStatusResult`, `initProfile`, `fillRelaySettings`, `isCB`, common components (Sys, WiFi, Eth, Cloud, KVS, Script, Schedule, Ws, DevicePower), `deviceDebug` / `/debug/log` | `api-gen2.md` |
| thing type prefixes, `THING_TYPE_BY_SERVICE_NAME`, mDNS suffix `g3`/`g4` | `api-gen2.md §isGeneration2() Naming Rule` |
| `Shelly1HttpApi`, CoIoT/CoAP, Gen1 API | `api-gen1.md` |
| raw JSON captures (`/status`, `/settings`, `Shelly.GetConfig/GetStatus/GetComponents`), schema drift | `apijson/{gen1,gen2,gen3,gen4,blu}.md` |
| handler hierarchy, `ShellyHandlerFactory`, `ShellyBaseHandler`, update flow, `updateAllChannels`, `onDeviceWakeup`, sleeping-device watchdog, discovery `ShellyThingCreator`, relay/roller mode mismatch | `architecture.md` |
| `ShellyBluApi`, `ShellyBluHandler`, BLU event flow, gateway, MAC routing | `api-blu.md` |
| WS90 | `devices/ws90.md` |
| `ShellyRelayHandler`, relay/roller/CB/shutter, `rIdx` | `devices/relay.md` |
| dimmer, `GROUP_DIMMER_THING_TYPES` | `devices/dimmer.md` |
| `ShellyLightHandler`, RGBW2, RGBW PM, duo, CCT, `rgbcct`, `RGB.Set`, `CCT.Set` | `devices/light.md` |
| Gen3 bulbs (Duo/Multicolor G3), `isRGBCCT` | `devices/bulb.md` |
| Plus/Pro sensor add-on, `extTemperature` | `devices/addon.md` |
| LoRa add-on | `devices/lora.md` |
| Presence Gen4, mmWave zones | `devices/presence.md` |
| Flood / Flood Gen4, `Flood.SetConfig`, alarm mode | `devices/flood.md` |
| Virtual Components (`Virtual.Add`, `boolean:200`, `Button.Trigger`) | `devices/vcomponents.md` |
| Camera / Window Camera, WebRTC/WHEP, RTSP, `CameraZone`, `Storage.List` | `devices/camera.md` |
| The Pill, `Pill.SetConfig` | `devices/pill.md` |
| Thing Actions, `@RuleAction`, `ShellyActions`, `getActions("shelly")`, Wall Display `Media.List` / `Media.Radio.ListFavourites` | `thing-actions.md` |
| Nolu LED lights (Bars, Floor, Hexo, Mosaic, Trigon, Neonix, Ropix), `LedStrip` component, `ledstrip:0`, effects/palettes — not implemented | `devices/nolu.md` |
| DALI, Zigbee, XMOD, Serial add-on — not implemented | `devices/unimplemented.md` |
| model IDs, `SHELLYDT_*`, `THING_TYPE_SHELLY*`, mDNS names (quick lookup) | `devices/registry.md` |
| `ShellyBindingConfiguration`, `ShellyThingConfiguration`, `ShellyApiConfiguration`, `localIP`, `autoCoIoT` | `config-classes.md` |
| `ShellyUtils`, `ShellyChannelDefinitions`, ITEMT constants, Shelly test patterns | `developer.md`, `method-signatures.md` |
| firmware 2.x, `BLE.SetConfig`, HTTP→HTTPS, TLS | `knowledge-fw2.md` |
| firmware update, OTA | `firmware-update.md` |
| LNM, UDP multicast, `ShellyLnmReceiver` | `lnm.md` |
| network audit, Digest retry, WS reconnect backoff, `Shelly2EventServlet`, WSS, stale session, `enhanced_security` | `~/Dev/openhab-5.4/git/openhab-addons/bundles/org.openhab.binding.shelly/.claude/network-audit.md` (private, not in this repo) |
| JSON-RPC envelope, `src`/`dst`, Digest nonce, root/UART/esptool | `gen2-protocol-deepdive.md` |
| channel audit (XML/Java sync, phantom/orphan channels, poll vs event) | `channel-audit.md` |
| BLU/BTHome audit, `BTHomeDecoder`, `oh-blu-scanner.js` | `blu-audit.md` |
| light/color audit | `light-audit-checklist.md` |
| thread safety, `channelLock`, lock order | `thread-safety-audit.md` |
| security, hardening, disclosure, `SEC-xx` (private notes, not in this repo) | `~/Dev/openhab-5.4/git/openhab-addons/bundles/org.openhab.binding.shelly/.claude/security-review.md` |
| PR/issue template specifics, review comment mechanics | `pr-templates.md` |
| open PRs, branches, issues needing action | `branches.md` |
| open/merged PR overview reports | `open-prs-overview-buildplan.md`, `merged-prs-overview-buildplan.md` |
| backlog (quick / detail / channel-audit findings / archive) | `backlog-summary.md` / `backlog.md` / `backlog-channel-audit.md` / `backlog-archive.md` |
| HA Shelly integration ideas | `ha-inspiration.md` |
| Crowdin / `shelly.properties` | `translations.md` |
| community post (`create community message`) | `community-message.md` |
| DEV/legacy jar builds, `patch_status.py`, `oldtags.sh` | `dev-builds.md` |
| ESACA sandbox, `shelly-api-docs` MCP setup, MCP `authenticate` loop, LAN device access, forum posting | `esaca-setup.md` |
| detail/why behind a Cross-Cutting Rule below | `cross-cutting-rules.md` |

## Load Bundles

| Context | Load |
|---|---|
| meter work | `devices/meter.md`, `api-gen2.md`, `developer.md` |
| new Gen2+ device | `devices/registry.md`, `api-gen2.md`, `developer.md` (+ device file) |
| relay/roller | `devices/relay.md`, `architecture.md` |
| BLU device | `api-blu.md`, `devices/registry.md`, `developer.md` |
| PR/commit | `pr-templates.md`, `branches.md`, `oh-generic` → `git-workflow.md` |
| light audit | `light-audit-checklist.md`, `channel-audit.md`, `devices/light.md`, `devices/bulb.md` |

## Cross-Cutting Rules

Detail and incident history: `cross-cutting-rules.md`.

- **Commits:** `git commit -s`; never an AI co-author trailer or AI footer (canonical in `oh-generic`).
- **Change-gate:** ask before changing model IDs (`SHELLYDT_*` values), mDNS service names or ThingTypeUID strings; renaming the Java constant is not gated.
- **Change-gate:** before pushing a shared-dispatch refactor while a sibling PR is open, diff structurally against the other branch.
- **Build:** `spotless:apply` + full `clean install` before every push; grep compile output for `Unsafe|Null pointer|never read`; `rm -rf target` before the first post-resume compile; on a spurious `testCompile` "cannot be resolved" retry `mvn -o install`.
- **Self-review before push:** `oh-generic` → `review/self-review.md` and the 9-item checklist `review/openhab-base.md §13`.
- **Default jar set: 5.4.0 only** (regular DEV build from `main`, user 2027-01-01). Build 5.3.1, 5.2.x, 5.1 or 4.x jars only on explicit request. Recipe, naming, myfiles `push.sh` flow: `dev-builds.md`, `oh-generic` → `dev-builds.md §Publish Test Jars`.
- **`initializeThingSerialized()` reruns** after restarts/recovery: reset per-session stats in `initialize()`, not there.
- **`NotifyStatus` is a delta:** gate `sys` utilization on one `ramSize != null` check; handle standalone delta fields separately.
- **Watchdog** restarts only on a successful poll or device message, never on mDNS; out-of-band `refreshStatus()` must also `startUpdateJob()`; never auto-retry CONFIGURATION_ERROR on device activity.
- **Offline thing never recovers:** don't add `catch (RuntimeException)`; check job state, `retry=false`, thread dump first.
- **New Gen2+ component** → `ShellyComponent<Name>` class, commands via `Shelly2ApiRpc.apiRequest(...)`.
- **API values** only via named constants, never string literals.
- **Standing PR-review aspects:** `channel-audit.md` (channel defs/XML/`addChannel`), `thread-safety-audit.md` (every full review), `blu-audit.md` (BLU/BTHome changes).
- **Security findings:** never in public issues; treat mDNS as untrusted (private notes, see index).
- **Stacked camera branches:** one `git rebase --update-refs` run; never move a stacked branch during it.
- **Branch clean-up:** decide by PR state, not `git cherry`; confirm groups with the user before deleting.
- **ESACA sandbox:** `esaca-setup.md` (generic part: `oh-generic` → `esaca-setup.md`).
- **Skill optimization:** `oh-generic` → `skill-optimizer.md`.
