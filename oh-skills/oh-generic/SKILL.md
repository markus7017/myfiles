---
name: oh-generic
description: "Generic openHAB binding rules reusable across any binding, with one entry point per activity: create a new binding, fix or extend an existing one, review own or other people's PRs, publish test jars, commit/PR/issue work. Topics: lifecycle, threads, Thing status, bridge handlers, OSGi, channels, commands, i18n/Crowdin, null safety, external data and caches, tests, Maven/Spotless build, servlets, DCO, PR templates and labels. Also contains the tiered code-review system and the skill structure optimizer. Use this skill alongside any oh-xxx binding-specific skill."
---

# openHAB Generic Binding — Developer Skill

Canonical home of all binding-agnostic rules; binding skills (`oh-shelly`, `oh-xsense`) link here instead of repeating them.
Environment: openHAB 5.4.0-SNAPSHOT (`main`), Java 21, Jetty 12 / `jakarta.servlet`.
All paths below are relative to `references/`.

## Start Here: What Are You Doing?

| Activity | Load first | Then as needed |
|---|---|---|
| new binding, large feature | `new-binding.md` | `topics/lifecycle.md`, `topics/channels.md`, `topics/null-safety.md`, `topics/external-data.md` |
| bug fix, extension, refactoring | `change-binding.md` | the topic the change touches |
| review own branch before push | `review/README.md` + `review/self-review.md` | profile by size |
| review or re-review someone else's PR | `review/README.md` + `review/foreign.md` | profile by size |
| answer review comments | `gh-tooling.md` | `review/self-review.md §7`, `§8` |
| commit, issue, PR text, labels, issue and post hygiene (short posts, edit only the newest post, close after merge, bundled PRs) | `git-workflow.md` | |
| split or rewrite history before a PR | `git-history.md` | |
| test jars | `dev-builds.md` | |

## Session Protocol (all binding skills)

- **Start:** read only the binding skill's `SKILL.md` and this file, check `git log --oneline -5`, then load only what the activity needs.
- **After compaction:** also `git diff origin/main...HEAD --name-only`, and re-verify inherited "it builds" claims with a clean compile (`topics/build.md §Build`).
- **Resuming a branch with an open PR:** audit open review threads alongside the rebase (`gh-tooling.md §PR Comment Triage`).
- **Skill growth:** after each session update the touched reference files and add Do-Not-Repeat entries for mistakes; edit only the master in `myfiles/oh-skills`, then commit and push it (`skill-optimizer.md §Persisting Changes`).

## Quick Answers

| Question | Answer |
|---|---|
| `updateState()` directly? | No — via the binding's `updateChannel()` cache layer; never write defaults for null fields |
| Edit `*_de.properties`? | No — Crowdin only; EN file only |
| `@text/...` in XML labels? | No — inline text, then `mvn i18n:generate-default-translations -pl :org.openhab.binding.<id>` |
| `@text/...` in `updateStatus()`? | Yes, for every description |
| AI co-author trailer or "Generated with" footer? | Never — not in commits, PRs, issues, comments or posts |
| Commit? | `git commit -s`; summary ≤50 chars, imperative, no `[binding]` prefix |
| `PR pending` label goes on? | The **issue** (removed when the PR merges), not the PR |
| Breaking change documented where? | PR body + dedicated issue, not README |
| `@author` in test classes? | Yes, class-level Javadoc as in production code; no other comments; camelCase test names |
| `@NonNullByDefault` scope? | On every non-DTO class, tests included |
| Ternary on a `@Nullable` field? | No — extract to a local first |
| Label length? | At most 2–3 words, under 25 characters, no unit |
| Comments by default? | None; Javadoc on types and non-private members; inline only for a non-obvious "why" |
| Bad host/credential? Connection drop? | `CONFIGURATION_ERROR`; `COMMUNICATION_ERROR` without `warn`/`error` log |
| `catch (RuntimeException)`? | Avoid; only at the outermost point of a recurring job |

## Topic Routing

| Keywords | File |
|---|---|
| threads, locks, deadlock, `dispose()`, stale callback, idempotent init, interrupt, `@Activate`/`@Modified`, dynamic services, `getServices()`, Thing status, bridge handlers, logging, binding config | `topics/lifecycle.md` |
| `updateChannel`, commands, `Dimmer`, value types, i18n, dynamic labels, semantic tags, config parameters, representation property, brand spelling | `topics/channels.md` |
| Crowdin review workflow | `translations.md` |
| `@Nullable`, boxed DTO fields, DTO = data only, JDT warnings, Gson, `switch` scope | `topics/null-safety.md` |
| vendor API, malformed data, charset, streams, caches, secrets, untrusted input | `topics/external-data.md` |
| servlet, whiteboard, manager page, CSRF, 303, `HttpClientFactory` | `topics/http.md` |
| unit tests, Mockito null warnings, async tests, itests | `topics/tests.md` |
| code comments, Javadoc, `@author`, visibility, reflection, new abstractions | `topics/code-style.md` |
| Maven, Spotless, markdownlint, static analysis, dependencies, bundle registration | `topics/build.md` |
| severity, review profiles, § index | `review/README.md` |
| `gh api` quirks, unreplied threads, issue body editing, parallel PRs | `gh-tooling.md` |
| DEV jars for several openHAB lines, Gson import range, jar naming | `dev-builds.md` |
| core `Units`/`QuantityType` signatures | `method-signatures.md` |
| official openHAB doc URLs | `openhab-official-docs.md` |
| developer identity, fork | `personal.md` |
| ESACA sandbox, CodeRabbit CLI login | `esaca-setup.md` |
| optimize skill, layout, routing tables | `skill-optimizer.md` |

## Cross-Cutting Rules

- **Ask when unclear:** thing model, channel semantics, identifiers, breaking changes → ask with concrete options and a recommendation, never assume.
- **Spotless + full build** before every push; check the build's return code, not grep output.
- **No banner comments, no PR/issue numbers in code.**
- **No hard-coded strings in production code (user rule 2027-01-02):** use declared constants (reuse existing ones first, add new `static final` constants only where none fits). Excluded: log and exception messages, Javadoc, README, test data. Check this in every new change, before the self-review.
- **Constant names (user, 2027-01-02):** in the Shelly binding constant names always start with `SHELLY_<class/context>` (e.g. `SHELLY_CAM_STREAM_MAIN`, not `STREAM_MAIN`); no generic names on binding level. Established binding-wide families (`CHANNEL_*`, `PROPERTY_*`, `CONFIG_*`, `ITEMT_*`, `THING_TYPE_*`) and the Gen2 DTO families `SHELLY2_*` and `SHELLYRPC_*` keep their names (user, 2027-01-02). Channel-type tables with literal IDs (`ShellyChannelDefinitions`) stay as they are. Other bindings use their own prefix analogously (ask if unclear).
- **Branch edits (user, 2027-01-02):** branches that are not an open PR reported as ready for review (test branches, stacked branches without a PR) may be amended, rebased and pushed with an explicit lease. Branches of an open PR that is ready for review are only changed with new commits after a review request.
- **Agents (user, 2027-01-02):** implementations run in background agents with Opus (`model: opus`), CodeRabbit reviews of every changed branch run afterwards in background agents with Sonnet (`model: sonnet`); parallel agents share the repo's `FETCH_HEAD`, so always fetch into explicit refs (`refs/forkx/<branch>`) and verify shas.
- **Force-push (user, 2027-01-02):** avoid it where possible, but do it (always with an explicit lease) when it is really sensible; don't build workarounds that make no sense just to avoid one (e.g. clumsy fixup chains, reverts that only exist to dodge a rewrite).
- **Do only what was asked:** don't reopen, close, label or change the status of issues and PRs, and don't start implementations, without the user's explicit go (user, 2027-01-02).
- **Binding skills** hold only binding-specific content and never depend on each other (`skill-optimizer.md §Standard Layout`).
