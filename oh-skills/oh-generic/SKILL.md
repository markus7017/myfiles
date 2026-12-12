---
name: oh-generic
description: "Generic openHAB binding conventions reusable across any binding. Covers: DCO/commit rules, @NonNullByDefault null safety, updateChannel pattern, i18n/Crowdin rules, PR label workflow, breaking change PR format, test conventions, Spotless/Maven build patterns, thread safety, OSGi lifecycle patterns, Thing status/detail model, bridge handler lifecycle, logging levels, DateTimeType/value-type formatting. Also contains: standardized tiered code-review system (binding-small/standard/large/premerge) and skill structure optimizer. Use this skill alongside any oh-xxx binding-specific skill."
---

# openHAB Generic Binding — Developer Skill

This skill contains rules and patterns generic to any openHAB binding.
Binding-specific rules (Shelly, etc.) live in their own skill and reference this one.

---

## Section A — Quick Answers (No File Load)

| Question | Answer |
|---|---|
| Can I call `updateState()` directly? | No — always via the binding's `updateChannel()` cache layer |
| Can I edit `*_de.properties`? | No — Crowdin only; EN file only locally |
| Do XML `<label>` / `<description>` use `@text/...`? | No — inline text only (openHAB convention) |
| Does `git commit -s` add a sign-off automatically? | Yes — `prepare-commit-msg` hook appends it from git config |
| Can I add `Co-Authored-By: Claude` to commits? | No — never |
| Does `PR pending` label go on the PR? | No — on the **issue** only |
| Must breaking changes be documented in README? | No — PR body + dedicated issue only |
| Can I add `@author` Javadoc to test classes? | No — reviewers reject it |
| Are underscores allowed in test method names? | No — camelCase only (checkstyle violation) |
| Can I use `throw new RuntimeException` in tests? | No — use `AssertionError` or `throws Exception` |
| Do I need `assertNotNull` after `gson.fromJson()`? | Yes — always before field access (JDT null-safety) |
| Does `@NonNullByDefault` apply per-class? | No — package-wide via `package-info.java` |
| Can I use ternary for `@Nullable` dereference? | No — extract to local first |
| Can Spotless be skipped before a PR commit? | No — run `spotless:apply` before every push |
| Can I add custom non-vocabulary tags to channels? | Accepted but silently ignored by semantic engine |
| Is `PR pending` label removed when PR merges? | Yes — remove from issues when PR merges |
| Must every new channel have i18n entries? | Yes — label + description in EN `.properties` |
| Can I hand-edit `.properties` after changing an XML label/description? | No — run `mvn i18n:generate-default-translations` |
| Should generated code include explanatory comments by default? | No — self-explanatory code first; comments only for non-obvious "why", one line |
| Can a handler set `ThingStatus.ONLINE` directly from `UNINITIALIZED`? | No — must pass through `INITIALIZING` |
| Which `ThingStatusDetail` for a bad IP/hostname/credential? | `CONFIGURATION_ERROR`, not `COMMUNICATION_ERROR` |
| Does a bridge's child handler init before or after the bridge? | After — bridge `initialize()` always runs first |
| Can connection drops be logged at `warn`/`error`? | No — update Thing status (`OFFLINE`/`COMMUNICATION_ERROR`) instead |
| Is DCO sign-off required for a one-line doc typo fix? | No — openHAB exception for spelling/grammar/single-line doc changes |

---

## Section B — Keyword Routing

| Keywords | File |
|---|---|
| DCO, `git commit -s`, `Signed-off-by`, `prepare-commit-msg`, commit hook, `Co-Authored-By` | `conventions.md §Commits` |
| `@NonNullByDefault`, `@Nullable`, null safety, boxed types, `Boolean`, `Double`, `Integer` DTO | `conventions.md §Null Safety` |
| `updateChannel`, `updateState`, channel cache, dedup, channel update, null field write | `conventions.md §Channel Updates` |
| i18n, Crowdin, `*.properties`, non-EN language files, translations, `@text/...` | `conventions.md §i18n` |
| `volatile`, `synchronized`, thread safety, WebSocket callback, scheduler thread, lock | `conventions.md §Thread Safety` |
| `@Activate`, `@Deactivate`, `@Modified`, OSGi lifecycle, `@Component` | `conventions.md §OSGi` |
| code comments, comment brevity, verbose comments, self-explanatory code, `AGENTS.md` comments, openHAB guidelines Javadoc | `conventions.md §Code Comments` |
| Javadoc in tests, `@author` test, no Javadoc test class, test class structure | `conventions.md §Test Conventions` |
| camelCase test methods, underscore test name, `MethodName` checkstyle | `conventions.md §Test Conventions` |
| `RuntimeException` in tests, `AssertionError`, `throws Exception` test helper | `conventions.md §Test Conventions` |
| `assertNotNull` after `gson.fromJson`, Gson nullable, JDT test warning | `conventions.md §Test Conventions` |
| `@SuppressWarnings({ "null" })`, Mockito null warnings, `mock()`, `eq()`, `any()` | `conventions.md §Test Conventions` |
| Spotless, `spotless:apply`, Google Java Format, markdownlint, MD012, MD056, Maven build | `conventions.md §Build` |
| compound-condition null guard, local extract, mutable field dereference, JDT | `conventions.md §Common Pitfalls` |
| qualified nested `@Nullable`, `Outer.@Nullable Inner`, annotation placement | `conventions.md §Common Pitfalls` |
| ternary null check, `@Nullable` ternary, ECJ re-reads field | `conventions.md §Common Pitfalls` |
| auto-unboxing `@Nullable Integer`, conditional Integer, ECJ | `conventions.md §Common Pitfalls` |
| `{@link}` import unused, Javadoc false positive, JDT Javadoc import | `conventions.md §Common Pitfalls` |
| channel semantic tags, Point tags, Property tags, vocabulary, `Wind`, `Angle` | `conventions.md §Semantic Tags` |
| `ThingStatus`, `ThingStatusDetail`, status transitions, `COMMUNICATION_ERROR`, `CONFIGURATION_ERROR`, `BRIDGE_OFFLINE`, `GONE`, `DUTY_CYCLE` | `conventions.md §Thing Status` |
| `BridgeHandler`, bridge lifecycle, `childHandlerInitialized`, `childHandlerDisposed`, `getBridge().getHandler()`, `BaseBridgeHandler` | `conventions.md §Bridge Handlers` |
| logging levels, log level guidance, `logger.warn`, `logger.error`, connection drop logging | `conventions.md §Logging Levels` |
| `DateTimeType`, epoch millis/seconds, timezone literal, `PercentType`, `QuantityType`, `HSBType`, `PointType` formatting | `conventions.md §DateTimeType & Value-Type Formatting` |
| `ConfigStatusProvider`, `ConfigStatusThingHandler`, `getConfigStatus`, config status message | `conventions.md §Config Status` |
| branch naming, issue number prefix, commit message format, imperative summary line | `git-workflow.md §Commit Rules` |
| duplicate issue, "+1" comment, file issue before work | `git-workflow.md` (note before §Feature Issue Template) |
| official openHAB docs, source URLs, developer guidelines page, contributing.html, thing-xml | `references/openhab-official-docs.md` |
| PR template, issue template, Feature Issue, Bug Report, Pull Request body | `git-workflow.md` |
| "how to verify on hardware", testing section guidance, `gh api` multiline body | `git-workflow.md §PR Body Rules` / `§Tooling Notes` |
| PR labels, `enhancement`, `bug`, `documentation`, label workflow | `git-workflow.md §Label Workflow` |
| `PR pending` label, `work in progress`, `additional testing preferred`, label event | `git-workflow.md §Label Workflow` |
| breaking change PR, re-discovery note, `(potentially) not backward compatible` | `git-workflow.md §Breaking Changes` |
| `## Closing` section, `- #NNN`, closing issues, issue link format | `git-workflow.md §Closing Section Format` |
| scope discipline, post-rebase, `git checkout upstream/main`, out-of-scope file | `git-workflow.md §Scope Discipline` |
| backport assessment, cherry-pick, patch branch, backport criteria | `git-workflow.md §Pull Request Template` |
| code review, review PR, review branch, BLOCKER, MAJOR, MINOR, NIT, severity | `review/README.md` |
| PR size detection, small PR, standard PR, large PR, review profile | `review/README.md` |
| OSGi review, lifecycle review, `@Activate` review, `@Deactivate` review | `review/openhab-base.md §1` |
| channel model review, `updateChannel` review, breaking channel | `review/openhab-base.md §2` |
| null safety review, `@Nullable` review, NPE review, dereference | `review/openhab-base.md §3` |
| thread safety review, `volatile` review, race condition | `review/openhab-base.md §4` |
| network resilience review, timeout, retry, unbounded loop | `review/openhab-base.md §5` |
| breaking change detector, XML diff, channel rename detect | `review/openhab-base.md §6` |
| i18n review, `@text/...` XML, EN properties completeness | `review/openhab-base.md §7` |
| push path review, partial payload, NotifyStatus NPE, one-field payload test | `review/openhab-base.md §14` |
| sibling parity, relay vs light guard, status blanking on refresh | `review/openhab-base.md §15` |
| command mode matrix, silently ignored command, mode switch, stale value UNDEF | `review/openhab-base.md §16` |
| override completeness, channel type override, label from wrong definition | `review/openhab-base.md §17` |
| unit trace, item type vs State type, Dimmer with Kelvin range, scale factor | `review/openhab-base.md §18` |
| request validity, required parameters, at least one of, forced on=true | `review/openhab-base.md §19` |
| shared flag regression, behaviour change gate, isX && isGen2, breaking vs compatible decision | `review/openhab-base.md §20` |
| automated finding verification, ultra review false positive, CONFIRMED vs PLAUSIBLE, reviewer history cross-check, SHA anchor, gh api pulls comments | `review/openhab-base.md §21` |
| event path vs poll path, cache not written, value reverts on next poll | `review/openhab-base.md §22` |
| component-addressed event, `switch:0` prefix match, wrong instance updated, main zone | `review/openhab-base.md §23` |
| variant registration matrix, new profile missing dispatch, sibling flag census, channel group reuse, add/remove UID symmetry | `review/openhab-base.md §24` |
| list index vs component id, forward/reverse group mapping, fixed-arity DTO, per-component range | `review/openhab-base.md §25` |
| dynamic channel never removed, capability disappeared, stale add-on property, config toggle | `review/openhab-base.md §26` |
| vendor API doc vs captured sample, nested event payload, rolling window vs accumulated, model matrix | `review/openhab-base.md §27` |
| TypeAdapter null element, JsonNull component, `new String(bytes, UTF_8)` lossy, `@SuppressWarnings("null")` | `review/openhab-base.md §28` |
| derived state race, volatile is not atomic, derive-and-publish transition, interleaving test | `review/openhab-base.md §29` |
| handled no-op command, optimistic update wrong group, trigger deduplicated, transient event | `review/openhab-base.md §30` |
| nullable conversion, `@Nullable` DTO fields, `getInteger` fallback, invented default, `x != null ? x : 0`, NPE replaced by default, assumed flag from parent object | `review/openhab-base.md §32`, `review/mechanical-checks.md §13` |
| mechanical checks, run the command, i18n key integrity, stale index in XML, suppression scan, flag census | `review/mechanical-checks.md` |
| resolved thread not actually fixed, fix closes the class, rebase noise in shared files | `review/self-review.md §7-§9` |
| fold into originating commit, rebase --onto multi-target, fold checkpoint, empty-diff proof against stash | `git-workflow.md §Fold-Into-Originating-Commit` |
| test fixture audit, duplicate test bodies, blanket never(), redundant setup | `review/binding-standard.md §Angle G` |
| ultra review, area rounds, CONFIRMED file:line, cross-round duplicate, squash fixups before review | `review/binding-large.md §Phase 2` |
| decisions requested, fix all mode, intentionally unchanged, failing new test | `review/review_results.md`, `review/binding-interactive-merge.md §Rules` |
| Spotless review, formatting check, compiler warnings, MD012 review, MD056 review | `review/binding-ci-checks.md` |
| test quality review, `@author` grep, underscore grep, `RuntimeException` grep | `review/binding-ci-checks.md` |
| scope hygiene review, out-of-scope grep, Javadoc-only diff | `review/binding-ci-checks.md` |
| small PR review, <200 lines, 1-4 files, fast correctness pass | `review/binding-small.md` |
| standard PR review, 200-800 lines, 5-20 files, full review | `review/binding-standard.md` |
| large PR review, >800 lines, phased review, architecture first | `review/binding-large.md` |
| pre-merge gate, merge checklist, CI green, BLOCKER clear | `review/binding-premerge.md` |
| interactive fix, iterative review, confirm fix, re-evaluate finding | `review/binding-interactive-merge.md` |
| review_results.md, findings template, FIXED, DEFERRED, ACCEPTED-AS-IS | `review/review_results.md` |
| optimize skill, skill optimization, keyword dispatch, canonical sources, redundancy | `references/skill-optimizer.md` |
| KEYWORDS header, `<!-- KEYWORDS: -->`, skill structure, routing table, load bundles | `references/skill-optimizer.md` |
| new binding, create_openhab_binding_skeleton.sh, discovery mechanism decision, definition of done | `references/binding-lifecycle.md §1-2` |
| maintenance mode, incremental refactor, big-bang refactor, file size limit, touched-code cleanup | `references/binding-lifecycle.md §4` |
| buildable commit series, rewrite history, reset --soft/--hard, pending review results, invalidate review | `references/binding-lifecycle.md §5` |
| myfiles jar deployment, build label, local test jar naming | `references/binding-lifecycle.md §6` |
| PR summary maintenance, keep PR description current, linked issue back-reference, Addressed in PR | `references/binding-lifecycle.md §7` |
| Crowdin, translations, `.properties`, `_de.properties`, untranslated strings | `references/translations.md` |
| `Units.WATT`, `Units.KILOWATT_HOUR`, `MetricPrefix`, `QuantityType`, openHAB core method signatures | `references/method-signatures.md` |
| developer identity, GitHub handle, fork repo, `gh api user`, personal identifiers | `references/personal.md` |

---

## Section C — Canonical Sources

| Information | Canonical File | Do NOT duplicate in |
|---|---|---|
| DCO commit rules, `git commit -s`, no Co-Authored-By | `conventions.md §Commits` | binding-specific skill.md |
| `@NonNullByDefault` / `@Nullable` patterns | `conventions.md §Null Safety` | binding-specific developer.md |
| `updateChannel` vs `updateState` | `conventions.md §Channel Updates` | binding-specific skill.md |
| i18n: no non-EN edits, no `@text/...` | `conventions.md §i18n` | binding-specific translations.md |
| PR template, label workflow, breaking change format | `git-workflow.md` | binding-specific pr-templates.md |
| Review severity model, profile selection | `review/README.md` | binding-specific review files |
| Interactive fix workflow | `review/binding-interactive-merge.md` | review profile files |
| Skill optimization procedure | `skill-optimizer.md` | (no duplicates) |
| Binding creation/review/maintenance lifecycle, incremental refactor policy, jar deployment, PR summary upkeep | `references/binding-lifecycle.md` | binding-specific DEVELOPER.md (link, don't restate) |
| Thing status/detail model, bridge lifecycle, logging levels, DateTimeType/value-type formatting | `conventions.md` (new sections) | binding-specific architecture.md (link, don't restate) |

---

## Responsibility Table

| File | Canonical For | Links To |
|---|---|---|
| `conventions.md` | Null safety, thread safety, OSGi, channel updates, i18n, code comments, test conventions, build, JDT pitfalls, Thing status/detail, bridge handler lifecycle, logging levels, DateTimeType/value-type formatting, config status SPI | `git-workflow.md` |
| `git-workflow.md` | Commit rules, PR templates, label workflow, breaking change docs, scope discipline | `conventions.md §Commits` |
| `review/README.md` | Profile selection, severity model | all `review/*.md` |
| `review/openhab-base.md` | OH-specific correctness rules (lifecycle, channel model, null, threading, network, i18n) | `conventions.md` |
| `review/binding-ci-checks.md` | CI/build quality verification procedure | `conventions.md §Build` |
| `review/binding-small.md` | Small PR review procedure | `openhab-base.md`, `binding-ci-checks.md` |
| `review/binding-standard.md` | Standard PR review procedure | `openhab-base.md`, `binding-ci-checks.md` |
| `review/binding-large.md` | Large PR review procedure (phased) | `binding-standard.md` |
| `review/binding-premerge.md` | Pre-merge gate checklist | `binding-interactive-merge.md` |
| `review/binding-interactive-merge.md` | Fix workflow, confirm loop, re-evaluation | `review_results.md` |
| `review/review_results.md` | Output template | — |
| `skill-optimizer.md` | Skill structure optimization procedure | — |
| `references/binding-lifecycle.md` | Creation/review/maintenance policy, incremental refactor, commit series rewrite, jar deployment, PR summary upkeep | `conventions.md`, `git-workflow.md`, `review/README.md` |
| `references/translations.md` | Crowdin translation workflow (ground rule, review workflow, DE style) | binding-specific `translations.md` (project parameters only) |
| `references/method-signatures.md` | openHAB core `Units`/`QuantityType`/`MetricPrefix` signatures | binding-specific `method-signatures.md` (internal classes only) |
| `references/personal.md` | Developer identity (name, GitHub handle, emails, fork repo) | binding-specific `personal.md` (working directory only) |
| `references/openhab-official-docs.md` | Source-URL map for openHAB's own documentation pages, what's already extracted vs. still a research TODO | — |

---

## Load-Bundles

| Context | Load These Files |
|---|---|
| **code-review (any)** | `review/README.md` → auto-selects profile + `openhab-base.md` + `binding-ci-checks.md` |
| **commit / PR work** | `git-workflow.md` + `conventions.md §Commits` |
| **new binding setup** | `conventions.md` + `git-workflow.md` + `references/binding-lifecycle.md §1` |
| **maintenance / bug fix / feature on existing binding** | `references/binding-lifecycle.md §2, §4` |
| **restructuring local history before a PR** | `references/binding-lifecycle.md §5` |
| **test writing** | `conventions.md §Test Conventions` + `conventions.md §Common Pitfalls` |
| **skill optimization** | `skill-optimizer.md` |

---

## Review System

**Trigger:** user says "review PR", "review branch", "code review", or invokes `/code-review`.

**Entry point:** read `review/README.md` first — it detects PR size and dispatches to the appropriate profile.

---

## Cross-Cutting Rules (inline — no file load needed)

**Commits:** `git commit -s` (DCO). Never `Co-Authored-By: Claude`. Hook appends `Signed-off-by:` automatically.

**Null safety:** `@NonNullByDefault` package-wide. `@Nullable` on all nullable fields. Extract boxed types to locals before use.

**Channel updates:** only via binding's `updateChannel()` abstraction — never `updateState()`. Never write defaults when field is null.

**i18n:** never edit non-EN files. Inline text in XML only. After changing an XML `<label>`/`<description>`, run `mvn i18n:generate-default-translations -pl :org.openhab.binding.<binding>` to regenerate the EN `.properties` — never hand-edit it for an XML-originated change.

**Code comments:** default to none — self-explanatory naming/structure first. Javadoc always required (class/interface/enum + default/protected/public members). Inline comments only for genuine non-obvious "why", kept to one line. Never in test classes.

**Tests:** no Javadoc in test classes. camelCase method names only. No `RuntimeException`. `assertNotNull` after `gson.fromJson()`.

**PR pending label:** on every **issue** in `## Closing` — NOT on the PR.

**Thing status:** never jump `UNINITIALIZED`→`ONLINE` directly — always through `INITIALIZING`. Use `CONFIGURATION_ERROR` for bad config/credentials, `COMMUNICATION_ERROR` only for transient comms failures, `BRIDGE_OFFLINE` when cascading from a down parent bridge. Never log a connection drop at `warn`/`error` — reflect it in Thing status instead.

**Bridge handlers:** framework runs bridge `initialize()` before any child, and child `dispose()` before bridge `dispose()` — don't add your own ordering logic for this. Children delegate to `getBridge().getHandler()` rather than duplicating comms logic.

**Ask when unclear:** when a requirement is ambiguous (thing model changes, channel semantics/format, identifier choice, breaking changes), ask the user before implementing — never assume. Use AskUserQuestion with concrete options rather than open-ended prose questions.

**Naming consistency:** official brand spelling (e.g. `X-Sense`, `Shelly`) in all UI-facing text — XML labels/descriptions, i18n, README, discovery labels, vendor property. Lowercase binding id (e.g. `xsense`) at code level — packages, thing type UIDs, file names, config PIDs; class prefixes in CamelCase (`XSense*`). Never mix levels (no brand hyphens in ids, no lowercase ids in labels).

**Dynamic channel labels:** set channel labels at runtime to `<Name>: <Function>` (e.g. "Kitchen: Smoke Alarm") via `editThing().withChannels(ChannelBuilder.create(channel).withLabel(...))` so "Add Equipment to Model" proposes unique item names (`Kitchen_Smoke_Alarm`) without user editing. Cache the XML base label per ChannelUID before the first relabel — never derive from the current label or prefixes stack after renames. Multi-instance logical units get numbered groups + labels ("Input 1" → `Input_1`). XML labels stay generic (they are the i18n/Crowdin base).

**Binding-level configuration:** `<config-description>` in `addon.xml` + factory `configurationPid = "binding.<id>"`; parse the framework `Map<String,Object>` in `@Activate`/`@Modified` into a typed config held `volatile`, hand a `Supplier<>` to handlers so later changes reach them. Thing config overrides the binding default (unset numeric = 0 = inherit). This map→typed parse is the only place a config mapping layer is justified — everywhere else use `getConfigAs()` directly.

**Manager servlet pattern:** `@Component(service = Servlet.class)` + `@HttpWhiteboardServletName/Pattern` (javax.servlet in OH 5.x, serves HTTP + HTTPS automatically). Separate a pure HTML renderer class (testable without framework) from the servlet (registry access + actions). POST actions answer 303 See Other to prevent browser-refresh replays; escape all untrusted content; mask credentials (never render passwords, mask emails).

**Buildable commit series (history rewrite):** back up the final tree in a branch, `reset --hard` to the base, then stage each logical commit with `git checkout <ref> -- <paths>` from historical commits/backup; run `mvn clean install` (check rc, not grep) per stage; finish with `git diff <backup> HEAD` empty. Each commit carries its own tests.
