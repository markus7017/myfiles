<!-- KEYWORDS: cross-cutting rules, full build before push, self-review before push, sandboxed mvn race, DTO no logic, javadoc header, change-gate model IDs, shared-dispatch refactor conflict, stale local main, pre-push self-review checklist, JAR README publish, test-build JAR naming, myfiles workflow, banner comments, markdown formatting, hardening requests, channel audit, BLU BTHome audit, PR reply placeholder text, path leak, session ID leak, gh api body=@file, verify posted comment, compiles cleanly false positive -->

# Cross-Cutting Rules — Full Detail

These apply every session regardless of topic. Rules scoped to a single device/API live in that
file's own Do-Not-Repeat section instead (see the Keyword Index in `skill.md` to find it) — this
file and `skill.md`'s digest only carry rules that apply no matter what you're working on. `skill.md`
carries a one-line digest of every entry here — this file adds the *why*, not more rules; if a digest
line in `skill.md` is already enough, don't load this file.

**Full build before every push:** `mvn spotless:apply` then the full `mvn clean install` for the bundle, even for "fix CI" pushes on a fork branch — a plausible-looking fix that wasn't run through the full build has bitten this before.

**Self-review before push:** load `oh-generic/references/review/self-review.md` — reviewing your own branch has a different failure profile than reviewing someone else's diff (unread compiler warnings, a stray first-commit placement). Grep compile output for `Unsafe|Null pointer|never read`; the eclipse compiler prints null-analysis findings without failing the build, so bare `BUILD SUCCESS` isn't proof.

**Sandboxed `mvn clean install` occasionally races itself:** a single-invocation `mvn -o clean install` can spuriously fail `testCompile` with "X cannot be resolved" for a main class that `compile` just produced, even though the `.class` file is on disk. Not a real regression — retry `mvn -o install` (no `clean`) against the same `target/classes`; it succeeds immediately. Sandbox filesystem-visibility race, not a code problem.

**DTOs hold data only, never logic:** binding-agnostic rule, canonical in `oh-generic` → `references/conventions.md §Null Safety`. Shelly examples: domain logic lives in `ShellyApiLightUtil`/`ShellyUtils`, not the DTOs. Gen2-specific elaboration (DTO nesting rules, single-field DTOs) lives in `api-gen2.md` §Do-Not-Repeat.

**Commits:** `git commit -s` (DCO required). Never add `Co-Authored-By: Claude` or any AI co-author trailer — the `prepare-commit-msg` hook appends `Signed-off-by:` automatically. See `pr-templates.md`.

**Javadoc header on every new class:** generic openHAB requirement, canonical in `oh-generic` → `references/conventions.md` (Javadoc section) — mandatory regardless of brevity, `@author Markus Michels - Initial contribution`. Exception: unit test classes get no class-level Javadoc/`@author` (same canonical section).

**Change-gate — model IDs / mDNS service names / Thing Type UID strings:** before adding or changing any `SHELLYDT_*` constant **value**, any key in `THING_TYPE_BY_SERVICE_NAME`, or any `ThingTypeUID` **string value** — ask the user first. These identifiers are baked into persisted item configs; changing them forces re-discovery for all users, and there's often a reason to keep the old value or add an alias instead. **Not gated:** renaming the Java constant/identifier itself — only the string literal it holds is persisted/matched at runtime. See `devices/registry.md §Java identifier vs persisted string` for the worked precedent and full mapping table.

**Change-gate — pushing shared-dispatch refactors while a sibling PR is open:** before pushing a commit that restructures a method also touched by another currently-open Shelly PR, check whether that method is independently modified on the other branch (`git diff origin/main...<other-branch> -- <file>` + `git show <other-branch>:<file> | grep <method>`). Two parallel PRs restructuring the same shared method differently will conflict on merge regardless of whether either diff literally contains the other's feature content — a plain string-search for the other PR's device/feature names is NOT sufficient to rule out overlap. Ask the user before push whenever this pattern recurs; don't decide unilaterally which PR's approach wins. Worked example in `branches.md`.

**Stale local `main` pollutes post-rebase audit diffs:** generic git-workflow rule, canonical in `oh-generic` → `references/git-workflow.md §Scope Discipline (Post-Rebase)`. Shelly-specific mechanics: `git fetch . origin/main:main` to fast-forward before re-diffing.

**Pre-push self-review — foreseeable AI-reviewer findings:** before pushing a commit that adds a new channel, dispatch branch, or device-capability flag, run the 9-item checklist in `oh-generic` → `review/openhab-base.md §13`. Shelly-specific pointers: capability-flag overlap → check every real `THING_TYPE_*` in `devices/registry.md`; "standalone"/"no relay" claims → check the README device table; field lifecycle (Gen1/2/3/4, PM vs non-PM) → `devices/meter.md`; device-group constants (`GROUP_*_THING_TYPES`) → cross-check `devices/registry.md`.

**JAR/README publish workflow (binding-agnostic; canonical version lives in `oh-generic` → `references/binding-lifecycle.md §6`):** when asked to "push the jar" (or update the test build): (1) `cp README.md ~/Dev/myfiles/shelly/README-<buildname>.md` (hyphen, co-located with the jar; `<buildname>` is derived from the BRANCH name, never the commit hash); (2) check the actual jar version under `target/*.jar` rather than assuming — the SNAPSHOT version tracks the repo checkout and goes stale across checkouts; the expected name is `org.openhab.binding.shelly-<version>-SNAPSHOT-<buildname>.jar`, never publish a link before confirming it; (3) `cd ~/Dev/myfiles && ./push.sh` (always in the same command — `push.sh` doesn't `cd` anywhere itself, so a bare path invoked from elsewhere commits and pushes the wrong repo's stray files). `push.sh` stages via a shell glob, which does NOT match deleted files — `git rm --cached <file>` any deletion explicitly first, or it silently stays uncommitted. Check `git status --short` in `~/Dev/myfiles` before running it.

**No banner/separator comments (STRICT):** never write decorative section comments; reviewers reject them. Test method names camelCase, no underscores. Never reference a PR/issue number or test-build history in a code comment — that belongs in the commit message. Comments must earn their line: only for a genuinely non-obvious WHY, never restating what the code shows. lsiepel has flagged this directly as a hard constraint, not a style preference. Canonical rule: `oh-generic` skill → `review/openhab-base.md §12`.

**Markdown formatting (MUST):** one sentence per line; table rows same width, columns aligned. markdownlint catches neither — verify manually on every `.md` touch, including lines only adjacent to the direct edit (a bullet/paragraph merge during an unrelated edit is the most common silent violation). Canonical rule: `oh-generic` skill → `review/openhab-base.md §10`.

**Widening a README table column re-pads the WHOLE table, not just the new rows (2026-09-27):** adding a channel name/type longer than a table's current column content-width (e.g. `energyAvgLast3Min`, `DateTime`) means the header, separator, and every existing data row must be re-padded to the new width too — an editor that only pads the new rows leaves the old rows short, breaking alignment. Generate the corrected block precisely (e.g. Python `str.ljust()` against the measured max content width per column) rather than hand-editing spaces, and verify by diffing the applied file content against the generated reference before considering the edit final — don't trust visual inspection alone, a one-space width error is easy to miss by eye.

**Hardening requests (STRICT):** work in small steps; scan the full build output for new compile/SAT/JDT warnings and fix them before committing. Canonical rule: `oh-generic` skill → `review/openhab-base.md §11`.

**PR review — channel definition & wiring audit (standing aspect):** whenever a PR touches `ShellyChannelDefinitions.java`, any `OH-INF/thing/*.xml`, or an `addChannel()`/`updateChannel()` call site, run the checklist in `channel-audit.md` in addition to `oh-generic`'s `review/openhab-base.md`. It covers XML↔Java typeId/itemType sync, orphaned channel-types, trigger-channel wiring, and poll-vs-event coverage — none of which the generic profile checks.

**PR review — BLU/BTHome audit (standing aspect):** whenever a PR touches `oh-blu-scanner.js`, `BTHomeDecoder.java`, `ShellyBluJsonDTO.java`, `ShellyBluApi.java`, or adds/changes a BLU device class, run the checklist in `blu-audit.md` alongside `channel-audit.md`. It covers BTHome object-ID-table accuracy, decode↔DTO field-name matching, and multi-packet/partial-payload accumulation (BLU events are one-packet-per-advertisement, not one-per-device-snapshot) — none of which `channel-audit.md` covers. Full BTHome object decoding lives in `BTHomeDecoder.BTH` (moved off the on-device JS script, which now only pre-filters and forwards raw hex — the on-device script running out of memory on some devices was the reason for the move).

**"Fix this" about an already caught-and-logged exception:** generic debugging heuristic, canonical in `oh-generic` → `references/conventions.md` (Network Resilience section) — check whether it represents a fixable root cause before assuming the user just wants quieter logs.

**Never let a local path/session-ID reach a public-facing post — and never trust the create call's own echo:** anything posted to a public GitHub thread must be verified by re-fetching it, not trusted from the create call's own response. Two distinct incidents hit this: an unresolved templated file path posted literally as a PR review-comment body, and `-f body=@<local-path>` passed to `gh api` posting the literal path string (leaking home dir/session UUID/project path) instead of the file's contents — the second one sat live on a public PR for over an hour before being caught. Fix, unconditionally, for every `gh api`/`gh pr comment`/`gh issue comment` call whose result is public: never let `@<path>` reach the argument itself — substitute the real content via shell command substitution (`-f body="$(cat "$file")"`) so the argument value can never be a bare path; reserve this for genuinely long multiline bodies, type short one-paragraph replies inline. Either way, GET the comment right after posting and check the actual `body` text came through — do not consider "answer"/"post"/"reply" done until that GET confirms it.

**Never trust a prior session's "compiles cleanly" claim:** generic build-discipline rule, canonical in `oh-generic` → `references/conventions.md` (Build section). An incremental `test-compile` can report EXIT:0 while Maven's incremental compiler has stopped recompiling a changed file, masking a real error — `rm -rf target/classes target/test-classes` (or `mvn clean`) before the first post-resume `test-compile`/`test`.

**`mvn clean` fails with "Failed to delete .../target" (2026-09-26):** the sandbox leaves `target/` half-deleted, and the next `install` then dies in bnd with "Classes found in the wrong directory". Run `rm -rf target` in the bundle dir, then `mvn install` (no `clean`).

**`git diff` output is rewritten by the RTK hook (2026-09-26):** it prints a compact "Changes:" summary with no `+`/`-` lines, so `git diff | grep '^[+-]'` returns nothing and looks like an empty diff. Use `rtk proxy git diff ...` when the raw hunks are needed.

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

## 5.2.1 jars after #21904 (2026-11-02)

Branches containing "Improve Thing state handling consistency" (#21904) don't compile against core 5.2.1, because `ShellyBaseHandler` overrides `updateStatus(ThingStatus, String)` and `updateStatus(ThingStatusDetail, String)`, which exist only in 5.3 core. In the Lighting-reverted scratch worktree, also drop those two `@Override`s and call `super.updateStatus(status, ThingStatusDetail.NONE, description)` and `super.updateStatus(ThingStatus.OFFLINE, statusDetail, description)`. That matches how 5.2.1 builds behaved before the change. The Lighting revert may also hit a delete conflict on `Shelly2RpcSocketDisposeTest`; remove the file.
