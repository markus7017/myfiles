---
name: oh-generic
description: "Generic openHAB binding conventions reusable across any binding. Covers: DCO/commit rules, @NonNullByDefault null safety, updateChannel pattern, i18n/Crowdin rules, PR label workflow, breaking change PR format, test conventions, Spotless/Maven build patterns, thread safety, OSGi lifecycle patterns, Thing status/detail model, bridge handler lifecycle, logging levels, DateTimeType/value-type formatting. Also contains: standardized tiered code-review system (binding-small/standard/large/premerge) and skill structure optimizer. Use this skill alongside any oh-xxx binding-specific skill."
---

# openHAB Generic Binding — Developer Skill

Canonical home of all binding-agnostic rules; binding skills (`oh-shelly`, `oh-xsense`) link here instead of repeating them.
Environment: openHAB 5.4.0-SNAPSHOT (`main`), Java 21, Jetty 12 / `jakarta.servlet`.
All paths below are relative to `references/`.

## Session Protocol (all binding skills)

- **Start:** read only the binding skill's `SKILL.md` and this file, check `git log --oneline -5`, then load only the reference files the topic needs.
- **After compaction:** also `git diff origin/main...HEAD --name-only`, and re-verify inherited "it builds" claims with a clean compile (`conventions.md §Build`).
- **Resuming a branch with an open PR:** audit open review threads alongside the rebase (`gh-tooling.md §PR Comment Triage`).
- **Skill growth:** after each session update the touched reference files and add Do-Not-Repeat entries for mistakes, following `skill-optimizer.md §Standard Layout`.
- **Persist every skill change:** edit only the master in `myfiles/oh-skills`, then commit and push it (`skill-optimizer.md §Persisting Changes`).

## Quick Answers

| Question | Answer |
|---|---|
| `updateState()` directly? | No — via the binding's `updateChannel()` cache layer |
| Edit `*_de.properties`? | No — Crowdin only; EN file only |
| `@text/...` in XML `<label>`/`<description>`? | No — inline text; regenerate EN `.properties` with `mvn i18n:generate-default-translations` |
| `Co-Authored-By: Claude` / AI trailer / "Generated with Claude Code" footer? | Never — not in commits, PRs, issues, comments or posts |
| Sign-off? | `git commit -s` (hook appends it); not required for one-line doc/typo fixes |
| `PR pending` label goes on? | The **issue** (removed when the PR merges), not the PR |
| Breaking change documented where? | PR body + dedicated issue, not README |
| `@author`/Javadoc in test classes? | No; camelCase test names; no `RuntimeException` in tests |
| `assertNotNull` after `gson.fromJson()`? | Yes, before field access |
| `@NonNullByDefault` scope? | Package-wide via `package-info.java` |
| Ternary on a `@Nullable` field? | No — extract to a local first |
| Comments by default? | None; Javadoc required on types and non-private members; inline only for non-obvious "why", one line |
| `UNINITIALIZED` → `ONLINE` directly? | No — via `INITIALIZING` |
| Bad IP/host/credential detail? | `CONFIGURATION_ERROR` (not `COMMUNICATION_ERROR`) |
| Connection drop at `warn`/`error`? | No — reflect it in Thing status |
| Bridge vs child init order? | Bridge `initialize()` first, child `dispose()` first — framework guarantees it |
| Custom channel tags? | Accepted but ignored by the semantic model |

## Keyword Routing

| Keywords | File |
|---|---|
| DCO, sign-off hook, Co-Authored-By | `conventions.md §Commits` |
| `@NonNullByDefault`, `@Nullable`, boxed DTO fields, DTO = data only | `conventions.md §Null Safety` |
| `updateChannel`, cache/dedup, null field write | `conventions.md §Channel Updates` |
| i18n, Crowdin, `.properties` regeneration | `conventions.md §i18n`; Crowdin review workflow: `translations.md` |
| `volatile`, `synchronized`, callback threads | `conventions.md §Thread Safety` |
| `@Activate`/`@Deactivate`/`@Modified` | `conventions.md §OSGi Lifecycle` |
| `getServices()`, `ThingHandlerService` component, raw `@text/` Inbox labels | `conventions.md §ThingHandlerService Registration` |
| `ThingStatus`, `ThingStatusDetail`, `updateStatus(ThingStatusDetail, msg)` | `conventions.md §Thing Status` |
| `BaseBridgeHandler`, `childHandlerInitialized`, `getBridge().getHandler()` | `conventions.md §Bridge Handlers` |
| logging levels | `conventions.md §Logging Levels` |
| `DateTimeType`, `QuantityType`, `HSBType`, `PointType` formatting | `conventions.md §DateTimeType & Value-Type Formatting` |
| `ConfigStatusProvider` | `conventions.md §Config Status` |
| code comments, Javadoc | `conventions.md §Code Comments` |
| test conventions, Mockito null warnings | `conventions.md §Test Conventions` |
| Spotless, markdownlint, Maven commands | `conventions.md §Build` |
| JDT pitfalls: compound null guard, `Outer.@Nullable Inner`, ternary, unboxing, `{@link}` import; `switch` scope, Gson tree reader | `conventions.md §Common Pitfalls` |
| `Dimmer` command types, `IncreaseDecreaseType`, percent to coarse scale | `conventions.md §Command Handling` |
| servlet, whiteboard, manager page, jakarta, CSRF/same-origin, 303 | `conventions.md §HTTP Servlets / Manager Pages` |
| runtime channel labels `<Name>: <Function>`, `withLabel` | `conventions.md §Dynamic Channel Labels` |
| binding config, `addon.xml` config-description, `configurationPid` | `conventions.md §Binding-Level Configuration` |
| brand spelling vs binding id | `conventions.md §Naming Consistency` |
| semantic tags, config-description XSD `min`/`max` | `conventions.md §Channel Semantic Tags` |
| commit message format, branch naming, issue/PR templates, PR body, tone, labels, `## Closing`, breaking changes, scope discipline, backport | `git-workflow.md` |
| sequential multi-PR split, fold into originating commit, branch clean-up, reorg without `git reset --hard` | `git-history.md` |
| review-thread triage, unreplied threads, in-thread reply, PR pre-flight, parallel PRs on the same method, issue body editing, `gh api` multiline body, heredoc commit message, classifier/RTK/git quirks | `gh-tooling.md` |
| code review, severity, PR size → profile, review § index | `review/README.md` |
| self-review before push / before "changes applied" | `review/self-review.md` |
| new binding, definition of done, incremental refactor, buildable commit series, local jar deployment, keeping PR description current | `binding-lifecycle.md` §1–§7 |
| DEV jars for several openHAB lines, `-Dohc.version`, legacy 5.2.x/4.3 builds, Gson import range, jar manifest verify | `dev-builds.md` |
| core `Units`/`QuantityType`/`MetricPrefix` signatures | `method-signatures.md` |
| official openHAB doc URLs | `openhab-official-docs.md` |
| developer identity, fork, emails | `personal.md` |
| optimize skill, KEYWORDS header, routing tables, skill layout, skill master/push | `skill-optimizer.md` |
| ESACA sandbox, egress rules, credentials, `gh` setup, redaction, Maven local repo, MCP `authenticate` loop, CodeRabbit CLI login | `esaca-setup.md` |

## Load Bundles

| Context | Load |
|---|---|
| code review | `review/README.md` (dispatches profile + base files) |
| commit / PR | `git-workflow.md` |
| history rewrite before a PR | `git-history.md` + `binding-lifecycle.md §5` |
| new binding | `binding-lifecycle.md §1-2` + `conventions.md` |
| tests | `conventions.md §Test Conventions` + `§Common Pitfalls` |

## Cross-Cutting Rules

- **Commits/PRs/posts:** `git commit -s`; never an AI co-author trailer or "Generated with Claude Code" footer; summary ≤50 chars, imperative, no `[binding]` prefix.
- **Null safety:** package-wide `@NonNullByDefault`; extract nullable/boxed fields to locals before use.
- **Channel updates:** only via `updateChannel()`; never write defaults for null fields.
- **i18n:** never edit non-EN files; after XML label changes run `mvn i18n:generate-default-translations -pl :org.openhab.binding.<id>`.
- **Comments:** self-explanatory code first; no banner comments, no PR/issue numbers in code.
- **Thing status:** `CONFIGURATION_ERROR` for config/credentials, `COMMUNICATION_ERROR` for transient failures, `BRIDGE_OFFLINE` when cascading.
- **Ask when unclear:** thing model, channel semantics, identifiers, breaking changes → ask with concrete options (AskUserQuestion), never assume.
- **Spotless + full build** before every push; check the build's return code, not grep output.
- **Review trigger:** "review PR/branch", `/code-review` → start at `review/README.md`.
- **Skill optimization trigger:** "optimize skill" → `skill-optimizer.md`.
- **Skill layout (all `oh-*` skills):** only `SKILL.md` at the top, files under `references/` (+ optional `scripts/`); binding skills hold only binding-specific content and never depend on each other → `skill-optimizer.md §Standard Layout`.
