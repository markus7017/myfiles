---
name: oh-shelly
description: "Complete knowledge for the openHAB Shelly binding (org.openhab.binding.shelly) development. Use this skill whenever the conversation involves: adding device support, handler changes, config classes, CoIoT/CoAP, Gen1/Gen2 API, discovery, channel definitions, ShellyBindingConfiguration, ShellyBindingRuntimeConfig, ShellyApiConfiguration, ShellyThingConfiguration, ShellyHandlerFactory, ShellyBaseHandler, ShellyDeviceProfile, ShellyComponents, Maven build, Spotless formatting, test coverage, or any PR work on this binding. Triggers on: 'shelly binding', 'shelly handler', 'ShellyBase', 'ShellyBinding', 'ShellyApi', 'CoIoT', 'Gen1', 'Gen2', 'ShellyManager'."
---

# openHAB Shelly Binding — Developer Skill

**Generic openHAB binding rules** (DCO, null safety, `updateChannel`, i18n, PR workflow, test conventions, review system, skill optimizer) live in the `oh-generic` skill. This skill contains only Shelly-specific rules.

Working directory and developer identity: see `personal.md`.

---

## Session Protocol

At session start: read only this file. Identify the active branch from `git log --oneline -5`. Read only reference files relevant to that topic (use the index below).

**Shelly API Docs MCP:** registered at user scope as `shelly-api-docs` (`https://shelly-api-docs.mcp.shelly.link/mcp`, added 2026-09-19). Activate it every time API details are needed (endpoints, component schemas, field semantics) — check for it via `ToolSearch` (query `shelly-api-docs` or similar) first, since a session started before it was registered won't see it until Claude Code reconnects/restarts. If still absent for some reason, fall back to the inline reference-file URLs below and to verifying claims directly against this repo's own code/tests rather than blocking on the tool.

**Model IDs / SSID prefixes / BLE IDs (2026-09-26):** the API docs MCP has none of these. Fetch the device's KB page (`https://kb.shelly.cloud/knowledge-base/<device-slug>`) with WebFetch before answering a model-ID question or falling back to backlog notes; Gen3 plug pages are listed in `devices/registry.md §Gen3 Plug Family`. Use the KB as the only source for model IDs and mDNS names (SSID prefix `ShellyXxx-…` → mDNS `shellyxxx`). Third-party repos (aioshelly, ioBroker, node-red) and Shelly GitHub repos are not accepted as evidence, because the user wants Shelly's published KB to be the reference; if the KB slug or info is missing, ask the user for the KB link (2026-10-04).

**Shelly API URLs:** when MCP unavailable, URLs are inline in each device/API reference file (`devices/presence.md`, `devices/lora.md`, `devices/ws90.md`, etc.).

**Context compaction:** after compaction, check `git log --oneline -5` and `git diff main..HEAD --name-only`, then read only files matching the in-scope topic.

**Branch switch / new branch:** check `backlog-summary.md` for open `BACK-*` items that overlap the branch's topic (match by device/channel/file area, e.g. a meter-touching branch should check meter-tagged backlog items). **Suggest** relevant matches to the user — never start working on a backlog item just because it's related; only pick it up if the user says so.

**Resuming a branch with an open PR:** proactively audit open review threads *before or alongside* the rebase step, not only when separately asked — mechanics (top-level vs. inline comments, replying into a thread) and the reviewer-complaint-as-leading-indicator rationale are in `pr-templates.md §PR Review Comment Mechanics`.

**Skill growth:** after every session — update changed reference files; add Do-Not-Repeat entries for mistakes. Low threshold: when in doubt, add it.

---

## Build

```bash
mvn spotless:apply -pl :org.openhab.binding.shelly          # ALWAYS before build
mvn clean install -pl :org.openhab.binding.shelly -DskipTests -DskipChecks -Dmarkdownlint.skip=true
mvn clean install -pl :org.openhab.binding.shelly           # full CI, required before PR
```

Run from repo root — the checkout directory is versioned and moves at each openHAB upgrade (e.g. `~/Dev/openhab-5.3/git/openhab-addons`); if a hardcoded path looks wrong, verify with `git rev-parse --show-toplevel` rather than trusting a remembered path.

---

## Community Message

See `community-message.md` for full workflow and post format (trigger: `create community message`).

---

## Keyword Index — Symbol / Concept → File

Match the **boldest keyword** in your question to a file. Multiple keywords in one row all map to the same file.

| Keywords | File |
|---|---|
| `computePF`, `a_pf`/`b_pf`/`c_pf`, `emeter.pf`, meter channel names (`currentPower`, `totalEnergy`, `returnedEnergy`, `apparentPower`, `reactivePower`, `lastPower1`, `energyHistMin1/2/3`, `energyAvgLast3Min`, `accumulatedPower`, `accumulatedReturnedEnergy`, `accumulatedApparent`) | `devices/meter.md` |
| `updateSimpleMeters`, `updateEMeters`, `updateAggregatedMeter`, `updateMeters`, `resolveNumMeters`, `updateEmPhase`, `areChannelsCreated`, `ShellyChannelMigration`, channel rename / migration | `devices/meter.md` |
| `createEMeterChannels`, `createMeterChannels`, `lastUpdate` channel conditional, phantom meter channel, non-PM Gen2 relay, `isEMeter` all Gen2, `!newChannels.isEmpty()` guard | `devices/meter.md` |
| `createChannel`, `chIndexed`, label digit suffix, `grseq`/`chseq`, empty-label gate, core channel type label override | `developer.md` (mechanics), `devices/meter.md` (bug history), `devices/dimmer.md` (button label case) |
| `Shelly2ApiRpc`, `Shelly2ApiClient`, `Shelly2RpcSocket`, `Shelly2DeviceStatusResult`, `Shelly2GetConfigResult`, `Shelly2ApiJsonDTO`, `initProfile`, `getDeviceProfile`, `fillRelaySettings`, `fillBreakerSettings`, `isCB`, `dc.cb0` | `api-gen2.md` |
| thing type ID prefix (`shellyplus*`, `shellypro*`, `shellyblu*`), `isGeneration2`, `THING_TYPE_BY_SERVICE_NAME`, mDNS service name suffix (`g3`/`g4`), `shelly1lg4` | `api-gen2.md §Naming` |
| `Shelly1HttpApi`, `Shelly1CoapHandler`, `Shelly1CoapServer`, CoIoT, CoAP, Gen1 API | `api-gen1.md` |
| raw JSON sample, real device capture, `/status`, `/settings`, `Shelly.GetConfig`, `Shelly.GetStatus`, `blk`/`sen`, `Shelly.GetComponents`, DTO field → channel mapping example, data quality / schema drift by device type | `apijson/gen1.md`, `apijson/gen2.md`, `apijson/gen3.md`, `apijson/gen4.md`, `apijson/blu.md` |
| handler hierarchy, `ShellyHandlerFactory`, `ShellyBaseHandler`, `ShellyApiInterface`, update flow, WebSocket | `architecture.md` |
| `onDeviceWakeup`, `findAnnouncedThing`, `handleAnnouncement`, mDNS wake-up, battery device wake-up, `statusRefreshRunning`, sleeping-device watchdog | `architecture.md §Wake-up on mDNS Announcement`, `§Sleeping-Device Watchdog` |
| `updateAllChannels`, full channel push on init, Thing disable/enable stale state, `initializeThing`, `refreshStatus` shared push | `architecture.md` |
| `ShellyThingCreator.getThingTypeUID`, `RELAY_THING_TYPE_BY_DEVICE_TYPE`, `ROLLER_THING_TYPE_BY_DEVICE_TYPE`, mode-unknown fallback, `changeThingType`, `offline.conf-error-wrong-mode`, relay/roller mismatch | `architecture.md §Discovery` |
| `ShellyThingTable`, `ShellyBluApi`, `ShellyBluHandler`, BLU event flow, hub gateway, `onNotifyEvent`, MAC routing | `api-blu.md` |
| WS90, `shellybluws90`, `SBWS-90CM`, `isWS90` | `devices/ws90.md` |
| `ShellyRelayHandler`, relay / roller / CB / shutter, `updateRelays`, `updateRollerStatus`, `rIdx`, `getRollerIdx`, `updateBreakerStatus` | `devices/relay.md` |
| dimmer, `isDimmer`, `GROUP_DIMMER_THING_TYPES` | `devices/dimmer.md` |
| `ShellyLightHandler`, `GROUP_LIGHT_THING_TYPES`, RGBW2, RGBW PM, bulb, duo, CCT, `isRGBW2`, `updateLightMode`, `setLightParms`, `getInputGroup`, `rgbcct`, `rgbx2light`, `cctx2`, `RGB.GetStatus`, `RGB.Set`, `CCT.GetStatus`, `CCT.Set` | `devices/light.md` |
| Gen3 bulb, Duo Bulb G3, Multicolor Bulb G3, `shellyplusduobulb`, `rgbcct:0`, `cct:0`, `isRGBCCT` | `devices/bulb.md` |
| sensor addon, Plus Addon, Pro Addon, `extTemperature`, `ShellyAddon` | `devices/addon.md` |
| LoRa Addon, `loraAddon`, Pro LoRa, `shellyloraaddon` | `devices/lora.md` |
| Presence Gen4, mmWave, `shellyplusspresence`, `S4SN-0U61X`, `presenceg4`, zone | `devices/presence.md` |
| Flood, Flood Gen4, `isFlood`, `shellyplusflood`, `S4SN-0071A`, `floodAlarmMode`, `Flood.SetConfig`, `ALARM_MUTED`, `ALARM_TYPE_MUTED`, `CHANNEL_CONTROL_ALARM_MODE`, `CHANNEL_CONTROL_REPORT_HOLDOFF` | `devices/flood.md` |
| Virtual Components, vcomponents, `Virtual.Add`, `Virtual.Delete`, `boolean:200`, `enum:200`, `group:200`, `button:200`, `Shelly.GetComponents dynamic_only`, `vcompBoolean`, `vcompText`, `vcompNumber`, `vcompEnum`, `vcompButton`, `Button.Trigger`, `handleVirtualButtonEvent` | `devices/vcomponents.md` |
| `ShellyBindingConfiguration`, `ShellyBindingRuntimeConfig`, `ShellyThingConfiguration`, `ShellyApiConfiguration`, `withHttpPort`, `fromProperties`, `localIP`, `autoCoIoT` | `config-classes.md` |
| device model IDs, `SHELLYDT_*`, `THING_TYPE_SHELLY*`, mDNS names (quick lookup) | `devices/registry.md` |
| PR template, issue template, labels, `git commit -s`, DCO, `Signed-off-by` | `pr-templates.md` → canonical in `oh-generic/git-workflow.md` |
| build, CI, SAT, Spotless, Maven, tests, Javadoc, `@NonNullByDefault`, `@Nullable`, `ShellyUtils`, `updateChannel`, `ShellyChannelCache`, `ShellyChannelDefinitions` | `developer.md` → generic rules in `oh-generic/conventions.md` |
| DCO, `@NonNullByDefault`, `@Nullable`, i18n, PR labels, breaking change, test camelCase, Spotless, OSGi, `updateChannel` (generic) | `oh-generic` skill |
| code review, review PR, BLOCKER, MAJOR, MINOR, NIT, binding-small, binding-large, pre-merge | `oh-generic` skill → `review/README.md` |
| optimize skill, keyword dispatch, canonical sources, `<!-- KEYWORDS: -->` header | `oh-generic` skill → `skill-optimizer.md` |
| `ShellyUtils`, `ShellyChannelDefinitions` internals, ITEMT constants, `ShellyComponents` signatures | `method-signatures.md` → generic `Units`/`QuantityType` in `oh-generic/references/method-signatures.md` |
| firmware 2.0, FW2, `BLE.SetConfig`, HTTP→HTTPS redirect, TLS | `knowledge-fw2.md` |
| Crowdin, translations, `shelly.properties`, `shelly_de.properties`, i18n | `translations.md` → generic workflow in `oh-generic/references/translations.md` |
| community message post | `community-message.md` |
| open PRs, branch status | `branches.md` |
| open PRs overview table, `open-prs-overview.md`, PR dependency grouping | `open-prs-overview-buildplan.md` |
| merged PRs overview table, `merged-prs-overview.md`, PRs since a date/build | `merged-prs-overview-buildplan.md` |
| backlog overview (quick) | `backlog-summary.md` |
| backlog detail, research notes | `backlog.md` |
| HA Shelly integration, binding improvement ideas | `ha-inspiration.md` |
| LNM, Local Network Messaging, UDP Multicast, `ShellyLnmReceiver`, `Shelly2LnmStatusPayload`, `lnmEnabled`, `findThingByDeviceName`, `onLnmStatus`, `0x53 0x4C`, wire protocol, BACK-045 | `lnm.md` |
| network connection audit, HTTP auth retry, Digest nonce, WebSocket reconnect backoff, `Shelly2EventServlet`, inbound WebSocket, battery device push, connection storm, `ShellyThingTable` IP resolution, WSS, TLS, `wss://`, stale-session race, `cleanup()` session leak, `enhanced_security`, issue #21269 | `network-audit-internal.md` |
| RPC protocol spec, JSON-RPC envelope, `src`/`dst` addressing, Digest auth nonce/nc/stale, `Ws` component, root access, SSH, telnet, UART download mode, esptool | `gen2-protocol-deepdive.md` |
| channel audit, XML/Java sync, orphaned channel-type, phantom channel, `addChannel` condition, poll vs event coverage, trigger channel, CoIoT fallthrough, itemType mismatch, category/tags drift | `channel-audit.md` |
| BLU audit, `oh-blu-scanner.js`, BTHome, BTHome object ID, `ShellyBluJsonDTO`, `ShellyBluApi`, BLU accumulation, multi-packet, partial payload, `sensorData` accumulator | `blu-audit.md` |
| light audit, color profile audit, RGB audit, UoM audit, light device audit, audit all light devices, intense audit, light README audit, light test coverage/LOC optimization | `light-audit-checklist.md` |
| Shelly Camera, `shellycamera`, `S1CM-0DXW00`, `camera:0`, `oh-video` webrtc, `webrtc-url`, SDP proxy servlet, Talk, CameraZone, Streamer, WHEP, WebRTC, RTSP `/stream/0`, snapshot, night vision, privacy mode, `Camera.PlaySound`, camera audio sink, `storage:0`, `Storage.List`, microSD media | `devices/camera.md` |
| Shelly Pill, The Pill, `shellypluspill`, `S3SN-0U53X`, `Pill.SetConfig`, peripheral mode, SSR/Analog 0-30V/5-Terminal Add-on | `devices/pill.md` |
| DALI Dimmer, Zigbee, ShellyX/XMOD, Serial Addon, Illuminance/Humidity/Smoke — none implemented yet | `devices/unimplemented.md` |
| Shelly (generic component), Temperature component, WiFi component, Sys component, Script component, Storage component, DevicePower component, Eth component, Schedule component, Cloud component, KVS component, Ws component, Outbound Websocket | `api-gen2.md §Common Component API References` |
| `deviceDebug` channel, `CHANNEL_DIAG_DEVDEBUG`, live debug log streaming, `setDebugLogEnabled`, `Shelly2DebugLogSocket`, `Shelly2DebugLogListener`, `Shelly2DeviceJsonDTO`, `/debug/log` WebSocket, `ACTION_ENDEBUGLOG`/`ACTION_DISDEBUGLOG`, 60-min auto-off timer | `architecture.md` (handler wiring), `api-gen2.md` (RPC/socket) |
| thread safety, race condition, `volatile`, `synchronized`, `ConcurrentHashMap`, `channelLock`, lock order, deadlock, `scheduledUpdates`, `refreshSettings` | `thread-safety-audit.md` |
| security review, vulnerability, CVE, `SH-01`..`SH-22`, Shelly Manager authentication, CSRF, XSS, SSRF, whiteboard servlet, `implicitUserRole`, disclosure | `security-review.md` |
| DEV build, regular build, 5.2.x / 4.3 jar, Jakarta revert, `patch_status.py`, `convert_v5_v4.sh`, PR test jar for older OH | `references/dev-builds.md` |
| full incident writeups behind a Cross-Cutting Rules digest line, worked examples for a one-line rule, file:line detail for a dated (2026-xx) entry | `references/cross-cutting-rules.md` |

---

## Load-Bundles — Pre-built Context Sets

Load **all files in the bundle** at session start for the given context. These are the most common multi-file combinations.

| Context | Load |
|---|---|
| **meter-work** | `devices/meter.md`, `api-gen2.md`, `developer.md` |
| **new-gen2-device** | `devices/registry.md`, `api-gen2.md`, `developer.md` |
| **new-gen2-device-channels** | `devices/registry.md`, `api-gen2.md`, `developer.md` + device-specific file |
| **relay-roller** | `devices/relay.md`, `architecture.md` |
| **blu-device** | `api-blu.md`, `devices/registry.md`, `developer.md` |
| **pr-commit** | `pr-templates.md`, `branches.md` |
| **config** | `config-classes.md`, `developer.md` |
| **gen1** | `api-gen1.md`, `architecture.md` |
| **light-audit** | `light-audit-checklist.md`, `channel-audit.md`, `devices/light.md`, `devices/bulb.md` |

---

## Active Branches

See `branches.md` for the current branch table. Update it when switching or creating a branch.

---

## Cross-Cutting Rules

These apply every session regardless of topic. Full detail (worked examples, file:line, incident writeups) lives in `references/cross-cutting-rules.md` — load it when a digest line below isn't enough. Rules scoped to a single device/API are in their own reference file instead.

- **Full build before every push (2026-08):** `spotless:apply` then full `clean install`, even for "fix CI" pushes on a fork branch.
- **`initializeThingSerialized()` is not a one-time init (2026-11-02):** it also runs after every device restart, offline recovery and socket-triggered `reinitializeThing()`. Don't reset anything there that should outlive those events: a restart recorded by `refreshStatus()` was wiped on the next poll, so the `restarts` channel always returned to 0. Reset per-session statistics in `initialize()`, which core also calls on `handleConfigurationUpdate()`/`thingUpdated()`, so a host change is still covered.
- **NotifyStatus vs. NotifyFullStatus (2026-11-02):** `NotifyStatus` is a delta and omits unchanged fields, while `NotifyFullStatus` carries the whole `sys` object. Guard utilization values with one `sys.ramSize != null` check rather than per field, because the user wants them treated as all-or-nothing and only poll and full status provide them. Apply the same single gate to channel creation, so creation and update can't disagree. Handle fields a delta can carry on its own (e.g. `sys.restart_required`) outside that block, each behind its own null check, otherwise the channel stays stale until the next poll (2026-11-16, PR #21883).
- **Self-review before push (2026-08):** load `oh-generic/references/review/self-review.md`; grep compile output for `Unsafe|Null pointer|never read`, don't trust bare `BUILD SUCCESS`.
- **Sandboxed `mvn clean install` races (2026-08-08):** spurious `testCompile` "cannot be resolved" → retry `mvn -o install` (no `clean`) before assuming a real regression.
- **DTOs hold data only, never logic:** generic rule, canonical in `oh-generic/references/conventions.md §Null Safety`. Gen2-specific elaboration (DTO nesting, single-field DTOs) in `api-gen2.md §Do-Not-Repeat`.
- **New component code goes into `ShellyComponent<Name>` classes (2026-10-08):** put a new Gen2+ component (e.g. Media, Thermostat, attached-sensor Battery) in `internal.handler.component.ShellyComponent<Name>` instead of extending `ShellyComponents`, `Shelly2ApiClient`, `ShellyChannelDefinitions` or `ShellyUtils`. Keep its status mapping (`fillStatus`), channel create/remove, channel updates, command handling and component-specific helpers there, and reduce the shared classes to a one-line call — that keeps components independent and avoids merge conflicts in the big shared files. Send commands with `Shelly2ApiRpc.apiRequest(new Shelly2RpcRequest().withMethod(...)...)` (get the API via `thingHandler.getApi() instanceof Shelly2ApiRpc api`) rather than adding one-call methods to `ShellyApiInterface` plus a Gen1 "not supported" stub — those add no value. Treat it as guidance, not a template: when the structure doesn't fit a component cleanly, prefer the cleaner design. Reference: `ShellyComponentMedia`/`ShellyComponentThermostat`/`ShellyComponentBattery` (PR #21653).
- **Watchdog means real API activity (2026-11-01):** restart it only from a successful poll or a device message, never from an mDNS announcement, because an announcement doesn't prove that status reporting still works and would keep a broken device showing online. `requestUpdates()` doesn't restart it; a successful poll does through `setThingOnline()`.
- **Out-of-band refreshStatus() needs the status job (2026-11-17, PR #21960):** the status job is only started in `initialize()` when the first init returns retry, so code that runs `refreshStatus()` outside the job (e.g. mDNS wake-up) must call `startUpdateJob()` too, otherwise a Thing can come ONLINE with nothing checking the watchdog. Don't auto-retry OFFLINE/CONFIGURATION_ERROR on device activity: the user decided a wrong password retried on every wake-up could lock the device, so that state waits for the user.
- **Commits:** `git commit -s` (DCO). Never `Co-Authored-By: Claude` or any AI co-author trailer — hook appends `Signed-off-by:` automatically.
- **Javadoc header on every new class:** generic openHAB requirement, canonical in `oh-generic/references/conventions.md` (Javadoc section) — `@author Markus Michels - Initial contribution`, except unit tests (no class Javadoc).
- **Change-gate — model IDs/mDNS names/ThingTypeUID string values:** ask the user first; renaming just the Java constant identifier is not gated.
- **Change-gate — shared-dispatch refactor while a sibling PR is open (2026-07-20):** diff structurally against the other branch (`git diff origin/main...<other> -- <file>`), not just by feature-name string search.
- **Stale local `main` pollutes post-rebase audits:** generic rule, canonical in `oh-generic/references/git-workflow.md §Scope Discipline (Post-Rebase)` — diff against `origin/main...HEAD`, fast-forward local `main` first if it's behind.
- **Pre-push self-review — 9-item checklist:** `oh-generic` → `review/openhab-base.md §13`, before any commit adding a channel/dispatch branch/capability flag.
- **JAR/README publish workflow:** hyphenated `README-<buildname>.md` co-located with the jar in `~/Dev/myfiles/shelly/`; verify jar version from `target/*.jar` (name: `org.openhab.binding.shelly-<version>-SNAPSHOT-<buildname>.jar`, `<buildname>` from the branch name, never the commit hash); always `cd ~/Dev/myfiles && ./push.sh` (never a bare path) and `git rm --cached` any deleted file first. Binding-agnostic — canonical in `oh-generic` → `references/binding-lifecycle.md §6`.
- **DEV builds for 5.3 / 5.2.x / 4.3 (2026-10-09, recipe rewritten 2026-11-26):** a regular DEV build is current `main` (fast-forwarded to `origin/main`), published without a suffix together with `README.md`; a PR/branch build uses the same recipe from the branch tip, published as `…-SNAPSHOT-<buildname>.jar` plus `README-<buildname>.md`. Produce 5.3.0, 5.2.5 and 4.3.12 jars, all with Gson `[2.13,3)`, building in a scratch worktree and never in the working checkout. The older lines revert the Jakarta migration 77daae3b6a and patch the 2-argument `updateStatus` (`scripts/patch_status.py`); 4.3 also reverts the Lighting Convention and goes through `convert_v5_v4.sh` with Java 17. The Karaf verify failure on 5.2.x is expected. Full step-by-step recipe, flags and manifest checks: `references/dev-builds.md`.
- **API values only via named constants (2026-10-09):** never compare against string literals like `case "USB":`; reference or add a constant in the matching DTO/constants class (e.g. `SHELLY2_WAKEUPOCAUSE_ALARM`), tests included. If casing differs, normalize a set of constants instead of falling back to literals.
- **Branch/myfiles clean-up (2026-10-09):** map branches to PRs with `gh pr list -R openhab/openhab-addons --author markus7017 --state all --limit 300 --json number,state,headRefName`; candidates are merged/closed PRs, `*_bak`/`*_pre_*` snapshots and branches with no commits beyond main, plus their myfiles jar/README pairs. Squash merges leave `git cherry` unmerged, so use the PR state, not ancestry. Present the groups and confirm before deleting; fork branches are deleted with `gh api -X DELETE repos/markus7017/openhab-addons/git/refs/heads/<b>`.
- **No banner/separator comments (STRICT):** camelCase test names, no PR/issue numbers in code comments, comments only for genuine non-obvious WHY — lsiepel hard constraint.
- **Markdown formatting (MUST):** one sentence per line, table columns aligned — markdownlint catches neither; verify manually on every `.md` touch.
- **Hardening requests (STRICT):** small steps, scan full build output for new warnings before each commit.
- **PR review — channel definition & wiring audit (standing aspect):** run `channel-audit.md` whenever a PR touches `ShellyChannelDefinitions.java`, thing XML, or `addChannel()`/`updateChannel()` call sites.
- **PR review — thread-safety audit (standing aspect, 2026-10-03):** run `thread-safety-audit.md` on every full PR review, scoped to the code the PR touches and the handler state it shares across command/poll/WebSocket threads.
- **PR review — BLU/BTHome audit (standing aspect):** run `blu-audit.md` for `oh-blu-scanner.js`/`BTHomeDecoder`/`ShellyBluApi`/BLU-device-class changes; decoding now lives in `BTHomeDecoder.BTH`, not the JS table.
- **"Fix this" about an already caught-and-logged exception:** generic heuristic, canonical in `oh-generic/references/review/openhab-base.md §5 Network Resilience` — check whether it represents a fixable root cause before assuming the user just wants quieter logs.
- **Never let a local path/session-ID reach a public-facing post; always verify what actually posted (2026-09):** never pass `-f body=@<path>` to `gh api`/`gh pr comment`/`gh issue comment` — it can silently post the literal path string instead of the file's contents; use `-f body="$(cat file)"` for long bodies, type short ones inline. GET the comment right after posting and check the real `body` — never trust the create call's own echoed response.
- **Commit reorg without `git reset --hard` (2026-10-03):** the auto-mode classifier denies hard resets; commit the WIP state, branch it as `<branch>_wip`, `git checkout --detach origin/main`, rebuild commits one by one (`git checkout <wip> -- <file>` per fix), verify `git diff <wip> -- src/main` is empty, then `git branch -f`. Fold later fixes into the right commit with `git commit --fixup=<sha>` + `GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash`, and build every commit in a scratch worktree (`mvn -o test`) to prove cherry-pickability.
- **Tests that mock `api.getDeviceProfile` must match the real instance semantics (2026-10-03):** returning the same profile object is only valid because Gen1/Gen2 APIs reuse `this.profile`; check the real implementation before trusting such a test.
- **Offline thing never recovers (2026-10-30):** don't add `catch (RuntimeException e)` as a fix; rule out a stopped init job (HTTP >= 400 gives `retry=false`) and a blocked thread (thread dump) first, see `references/cross-cutting-rules.md`.
- **Security findings (2026-10-30):** keep binding findings out of public issues and treat mDNS as untrusted, see `security-review.md`.
- **ESACA sandbox limits (2026-12-12):** no `mvn`/`gh` installed, `mvnw` needs `repo.maven.apache.org`, the core BOM needs `openhab.jfrog.io`, and GitHub writes (comments, push) answer "Requires authentication" unless a write credential is injected. Check `curl -s http://127.0.0.1:29082/rules` and `which mvn` before planning a build/push/comment chain; ask the user for the access rules up front instead of discovering it mid-task. When the rules allow Maven, `./mvnw` works; markdownlint needs `npm_config_registry=https://registry.npmjs.org/` because the global npm config points to an unreachable mirror. The workspace mount is case-insensitive, so a rebase across a case-only rename (e.g. smartthings `Smartthings*`→`SmartThings*`) fails there: rebase in a worktree under the scratchpad (case-sensitive overlay) instead (2026-12-12).
- **Never trust a prior session's "compiles cleanly" claim:** generic build-discipline rule, canonical in `oh-generic/references/conventions.md` (Build section) — `rm -rf target/classes target/test-classes` (or `mvn clean`) before the first post-resume `test-compile`.

---

## Skill Optimization Rule

**Trigger:** user says `optimize skill` (or equivalent). Canonical procedure: `oh-generic/references/skill-optimizer.md` (§Applying to oh-shelly has this skill's specifics) — load it on trigger, don't duplicate the steps here.
