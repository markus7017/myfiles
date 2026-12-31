<!-- KEYWORDS: cross-cutting rules, self-review before push, change-gate model IDs, shared-dispatch refactor conflict, pre-push self-review checklist, JAR README publish, channel audit, BLU BTHome audit, shellyplug Gen3 service names, handler lifecycle, initializeThingSerialized, NotifyStatus delta, watchdog, ShellyComponent classes, named API constants, branch clean-up, stacked camera branches -->

# Cross-Cutting Rules — Full Detail

Rules that apply regardless of topic; device/API-scoped rules live in that file's Do-Not-Repeat section.
`SKILL.md` carries a one-line digest; this file adds the *why* and the worked detail.
Generic rules (build, DCO, Javadoc, DTOs, stale `main`, comments, Markdown, hardening, compile claims) live only in `oh-generic`, which is always loaded alongside.

**Self-review before push:** load `oh-generic/references/review/self-review.md` — reviewing your own branch has a different failure profile than reviewing someone else's diff (unread compiler warnings, a stray first-commit placement). Grep compile output for `Unsafe|Null pointer|never read`; the eclipse compiler prints null-analysis findings without failing the build, so bare `BUILD SUCCESS` isn't proof.

**Change-gate — model IDs / mDNS service names / Thing Type UID strings:** before adding or changing any `SHELLYDT_*` constant **value**, any key in `THING_TYPE_BY_SERVICE_NAME`, or any `ThingTypeUID` **string value** — ask the user first. These identifiers are baked into persisted item configs; changing them forces re-discovery for all users, and there's often a reason to keep the old value or add an alias instead. **Not gated:** renaming the Java constant/identifier itself — only the string literal it holds is persisted/matched at runtime. See `devices/registry.md §Java identifier vs persisted string` for the worked precedent and full mapping table.

**Shared dispatch methods** (`Shelly2ApiClient`, `Shelly2ApiRpc`, `ShellyLightHandler`): before pushing a refactor, check other open Shelly PRs for the same method (`oh-generic/references/gh-tooling.md §Parallel PRs Touching the Same Method`); worked example in `branches.md`.

**Pre-push self-review — foreseeable AI-reviewer findings:** before pushing a commit that adds a new channel, dispatch branch, or device-capability flag, run the 9-item checklist in `oh-generic` → `review/openhab-base.md §13`. Shelly-specific pointers: capability-flag overlap → check every real `THING_TYPE_*` in `devices/registry.md`; "standalone"/"no relay" claims → check the README device table; field lifecycle (Gen1/2/3/4, PM vs non-PM) → `devices/meter.md`; device-group constants (`GROUP_*_THING_TYPES`) → cross-check `devices/registry.md`.

**JAR/README publish workflow (binding-agnostic; canonical version lives in `oh-generic` → `references/dev-builds.md §Publish Test Jars`):** when asked to "push the jar" (or update the test build): (1) `cp README.md ~/Dev/myfiles/shelly/README-<buildname>.md` (hyphen, co-located with the jar; `<buildname>` is derived from the BRANCH name, never the commit hash); (2) check the actual jar version under `target/*.jar` rather than assuming — the SNAPSHOT version tracks the repo checkout and goes stale across checkouts; the expected name is `org.openhab.binding.shelly-<version>-SNAPSHOT-<buildname>.jar`, never publish a link before confirming it; (3) `cd ~/Dev/myfiles && ./push.sh` (always in the same command — `push.sh` doesn't `cd` anywhere itself, so a bare path invoked from elsewhere commits and pushes the wrong repo's stray files). `push.sh` stages via a shell glob, which does NOT match deleted files — `git rm --cached <file>` any deletion explicitly first, or it silently stays uncommitted. Check `git status --short` in `~/Dev/myfiles` before running it.

**PR review — channel definition & wiring audit (standing aspect):** whenever a PR touches `ShellyChannelDefinitions.java`, any `OH-INF/thing/*.xml`, or an `addChannel()`/`updateChannel()` call site, run the checklist in `channel-audit.md` in addition to `oh-generic`'s `review/openhab-base.md`. It covers XML↔Java typeId/itemType sync, orphaned channel-types, trigger-channel wiring, and poll-vs-event coverage — none of which the generic profile checks.

**PR review — BLU/BTHome audit (standing aspect):** whenever a PR touches `oh-blu-scanner.js`, `BTHomeDecoder.java`, `ShellyBluJsonDTO.java`, `ShellyBluApi.java`, or adds/changes a BLU device class, run the checklist in `blu-audit.md` alongside `channel-audit.md`. It covers BTHome object-ID-table accuracy, decode↔DTO field-name matching, and multi-packet/partial-payload accumulation (BLU events are one-packet-per-advertisement, not one-per-device-snapshot) — none of which `channel-audit.md` covers. Full BTHome object decoding lives in `BTHomeDecoder.BTH` (moved off the on-device JS script, which now only pre-filters and forwards raw hex — the on-device script running out of memory on some devices was the reason for the move).

**New `shellyplug*` Gen3 service names (2026-09-26):** `ShellyThingCreator` routes every service name starting with `shellyplug` to the legacy Gen1 Plug branch unless it is in that branch's exclusion list. Add the new name there and to `THING_TYPE_BY_SERVICE_NAME`, and add a `ShellyThingCreatorTest` row.


## Shelly2RpcSocket stale-session callbacks (2026-10-03)

Jetty delivers `@OnWebSocketClose`/`@OnWebSocketError` of a previous session asynchronously, possibly after a reconnect installed a new session.
Use the `(Session, ...)` callback signatures and ignore callbacks whose session differs from the current one (`isStaleSession`), otherwise the fresh session is torn down.
SAT (PMD) flags `!=` on object references as an error — use `!a.equals(b)` even when identity is meant.
When converting "assign then fill" list code to "fill local then publish", check the method for existing locals of the same name first (two compile failures in one session from `inputs`/`rollers`).
Use `ArrayList<@Nullable T>` for the local when the DTO field is unannotated, otherwise the null analysis reports an unsafe conversion.

## Offline thing never recovers: find the cause before catching exceptions (2026-10-30)

This replaces an earlier note that blamed an escaped `RuntimeException`. That explanation did not hold: two test runs had zero "Scheduled runnable ended" log lines, so no exception cancelled the job. The user also rejected `catch (RuntimeException e)` in `refreshStatus()` because reviewers dislike it and it fixes no cause. Commit 959efedfa5 on `shelly_dyniprestart` is that rejected catch; replace it once the cause is settled. Bug-838 and BACK-077 remain real cases of the exception class, so check the log rather than assuming either way.

Check these in order, because each one looks the same from the UI:

1. **The job is still running.** The status job polls about every 60 s (`skipCount` 20 at a 3 s delay) and retries `initializeThing()` for offline things. Failed attempts leave log lines, so a silent log means the job stopped or is blocked, not that every attempt fails.
2. **The init job gave up.** Since 2026-10-30 `handleApiException` returns `retry=false` only for 401, because the init job then never calls `startUpdateJob()` and recovery stops. Before that, JSON errors and HTTP >= 400 stopped it too, so check which build the log comes from.
3. **A thread is blocked.** `initializeThing()` takes `initLock` (lock order `initLock` → API monitor → socket monitor, from #20386). A hang there is unproven. Ask for a thread dump (`threads --locks` in Karaf or `jstack`), since logs cannot show it.

Don't move a thing with a partial configuration map: `handleConfigurationUpdate(Map.of(CONFIG_DEVICEIP, ip))` validates all required parameters when the value changes, so it fails on the missing ones, while the override still logs "Thing config was updated" and reinitializes. That made about half of the mDNS IP moves fail in testing. Pass the full configuration, and skip the move when the announced IP equals the configured one, which caused 73 of 146 needless restarts.

Mutation runs without `clean` regularly hit the `testCompile` race ("cannot be resolved"). Retry on `COMPILATION ERROR` before reading the result, and run a final clean build afterwards, because `target` still holds mutated classes.


## Handler lifecycle rules

**`initializeThingSerialized()` is not a one-time init (2026-11-02):** it also runs after every device restart, offline recovery and socket-triggered `reinitializeThing()`.
Don't reset anything there that should outlive those events: a restart recorded by `refreshStatus()` was wiped on the next poll, so the `restarts` channel always returned to 0.
Reset per-session statistics in `initialize()`, which core also calls on `handleConfigurationUpdate()`/`thingUpdated()`, so a host change is still covered.

**NotifyStatus vs. NotifyFullStatus (2026-11-02):** `NotifyStatus` is a delta and omits unchanged fields; `NotifyFullStatus` carries the whole `sys` object.
Guard utilization values with one `sys.ramSize != null` check rather than per field (user wants them all-or-nothing; only poll and full status provide them), and apply the same single gate to channel creation.
Handle fields a delta can carry on its own (e.g. `sys.restart_required`) outside that block, each behind its own null check, otherwise the channel stays stale until the next poll (2026-11-16, PR #21883).

**Watchdog means real API activity (2026-11-01):** restart it only from a successful poll or a device message, never from an mDNS announcement (an announcement doesn't prove status reporting works).
`requestUpdates()` doesn't restart it; a successful poll does through `setThingOnline()`.

**Out-of-band `refreshStatus()` needs the status job (2026-11-17, PR #21960):** the status job is only started in `initialize()` when the first init returns retry, so code that runs `refreshStatus()` outside the job (e.g. mDNS wake-up) must call `startUpdateJob()` too.
Don't auto-retry OFFLINE/CONFIGURATION_ERROR on device activity: the user decided a wrong password retried on every wake-up could lock the device, so that state waits for the user.

**Tests that mock `api.getDeviceProfile` must match real instance semantics (2026-10-03):** returning the same profile object is only valid because Gen1/Gen2 APIs reuse `this.profile`; check the real implementation before trusting such a test.

## Code structure rules

**New component code goes into `ShellyComponent<Name>` classes (2026-10-08):** put a new Gen2+ component (e.g. Media, Thermostat, attached-sensor Battery) in `internal.handler.component.ShellyComponent<Name>` instead of extending `ShellyComponents`, `Shelly2ApiClient`, `ShellyChannelDefinitions` or `ShellyUtils`.
Keep its status mapping (`fillStatus`), channel create/remove, channel updates, command handling and helpers there, and reduce the shared classes to a one-line call (keeps components independent, avoids merge conflicts in the big shared files).
Send commands with `Shelly2ApiRpc.apiRequest(new Shelly2RpcRequest().withMethod(...)...)` (API via `thingHandler.getApi() instanceof Shelly2ApiRpc api`) rather than adding one-call methods to `ShellyApiInterface` plus a Gen1 "not supported" stub.
Guidance, not a template: when the structure doesn't fit, prefer the cleaner design. Reference: `ShellyComponentMedia`/`ShellyComponentThermostat`/`ShellyComponentBattery` (PR #21653).

**API values only via named constants (2026-10-09):** never compare against string literals like `case "USB":`; reference or add a constant in the matching DTO/constants class (e.g. `SHELLY2_WAKEUPOCAUSE_ALARM`), tests included.
If casing differs, normalize a set of constants instead of falling back to literals.

## Git and branch rules

**Branch/myfiles clean-up (2026-10-09):** map branches to PRs with `gh pr list -R openhab/openhab-addons --author markus7017 --state all --limit 300 --json number,state,headRefName`.
Candidates are merged/closed PRs, `*_bak`/`*_pre_*` snapshots and branches with no commits beyond main, plus their myfiles jar/README pairs.
Squash merges leave `git cherry` unmerged, so use the PR state, not ancestry (see `branches.md §Clean-up rule`).
Present the groups and confirm before deleting; fork branches are deleted with `gh api -X DELETE repos/markus7017/openhab-addons/git/refs/heads/<b>`.

**Stacked camera branches (2026-12-29):** rebase `shelly_camera_pr1..pr3` in one `git rebase --update-refs` run (after a pr1 change: `--onto shelly_camera_pr1 <old pr1 tip> shelly_camera_pr3`).
Never `git branch -f` or check out one of the stacked branches while that rebase runs: `--update-refs` rewrites them at the end and a manual move is lost or points the stack at the wrong base.
Run SAT cleanups on pr1 first, then rebase pr2/pr3 onto it and build all three.
