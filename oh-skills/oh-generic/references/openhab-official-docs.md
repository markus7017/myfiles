# openHAB Official Documentation — Source Map

<!-- KEYWORDS: official docs, developer guidelines, contributing.html, concepts, thing-xml, describing things, repo map, openhab-core, openhab-addons, openhab-distro, openhab-webui, branch naming, commit message format, maintainer, create issues, background discovery, developer.html -->

---

Extracted rules from these pages already live in canonical skill files — see the pointer table
below. This file exists so a future session can go back to the source for more detail without
re-deriving which page covers what. Researched 2026-07-30.

## Pointer Table — where each page's extracted content ended up

| Page | Anchor content | Landed in |
|---|---|---|
| Add-ons wiki `Review-Checklist` (https://github.com/openhab/openhab-addons/wiki/Review-Checklist) | 45 review points, compared 2026-12-31 | `topics/*`, `review/openhab-base.md`, `new-binding.md` |
| `wborn/github-review-policy` (`policy/generic.md`, `policy/openhab.md`) | Review process for other people's PRs, compared 2026-12-31. Not adopted: AI notice in every review, ban on first person, no severity labels | `review/foreign.md` |
| `concepts/things.html#status-transitions` | `ThingStatus` enum + valid transitions | `topics/lifecycle.md §Thing Status` |
| `concepts/things.html#status-details` | `ThingStatusDetail` catalog per status | `topics/lifecycle.md §Thing Status` |
| `developer/bindings/#bridge-handler-implementation` | Bridge/child lifecycle ordering, `childHandlerInitialized`/`childHandlerDisposed` | `topics/lifecycle.md §Bridge Handlers` |
| `concepts/items.html#datetimetype` | `DateTimeType` parse precedence, timezone literal semantics | `topics/channels.md §DateTimeType & Value-Type Formatting` |
| `concepts/items.html#state-and-command-type-formatting` | `PercentType`/`QuantityType`/`HSBType`/`PointType` internal formatting (NOT channel state-description `%s`/`%unit%` syntax — that's a different page, not yet found) | `topics/channels.md §DateTimeType & Value-Type Formatting` |
| `developer/bindings/#config-status-provider` / `#providing-the-configuration-status` | `ConfigStatusProvider` SPI — flagged as possibly legacy/2.x-era, not confirmed still standard | `topics/channels.md §Config Status` |
| `v32.openhab.org/docs/developer/guidelines.html` | Logging level guidance, connection-drop-not-warn rule, Spotless indent specifics, package/directory layout | `topics/lifecycle.md §Logging Levels`; layout/indent details not yet transcribed, re-fetch if needed |
| `developer/#develop-a-new-binding` | Skeleton script invocation, Java 21 JDK requirement (conflicts with v32 page's "Java 11" — version drift, current site wins) | not yet transcribed — see `new-binding.md §3. Build` for binding creation, cross-check JDK version there next time it's touched |
| `contributing.html#the-repositories` | Repo map: openhab-core/openhab-addons/openhab-distro/openhab-webui + separate repos for Zigbee/Z-Wave/Cloud/Alexa/Google/mobile | not yet transcribed to a canonical file — low priority, mostly orientation info |
| `contributing.html#contribution-guidelines` / `#conventions` (near-duplicate anchors, same content) | Branch naming `XXX-something` (issue number), commit message format (imperative ≤50-char summary), `Closes #XXX` auto-close, DCO exception for spelling/single-line doc fixes | `git-workflow.md §Commit Rules` |
| `contributing.html#create-issues` | File significant work as an issue first; check duplicates; "+1" instead of a duplicate issue | `git-workflow.md` (note before §Feature Issue Template) |
| `contributing.html#how-can-i-become-a-maintainer` | Informal 3-step path (expertise → sustained contribution → volunteer/nominated) | low priority, informational only, not integrated anywhere |
| `developer/bindings/#describing-things` | **Dead end** — only a pointer paragraph; actual XML thing-type conventions (categories, representation-property, channel-type defs) live at `developer/bindings/thing-xml` (not yet fetched) | none — re-fetch `thing-xml` directly next time XML thing-type conventions are needed |
| `concepts/discovery.html#background-discovery` | **Wrong altitude** — this anchor is user/admin-facing (`discovery.<serviceid>:background=false` runtime toggle), not the `DiscoveryService` implementation API | none — binding-side discovery implementation patterns already covered by `oh-xsense`'s `getServices()`/`ThingHandlerService` gotcha (see `architecture.md` bug-070 in that skill); this page only useful for README "how to disable" wording |
| `concepts/#things-channels-bindings-items-and-links` | Foundational glossary only | none — no new actionable rule, skip |

## Known follow-up gaps (not yet done, revisit when touching the relevant area)

- `thing-xml` page (actual XML thing-type description conventions) not yet fetched — needed if
  auditing/writing `*.xml` thing-type definitions beyond what `oh-shelly`/`oh-xsense` already know
  from direct device work.
- Repo map (`contributing.html#the-repositories`) is orientation-only; add to `new-binding.md`
  only if a session actually needs to explain repo boundaries to a new contributor.
- JDK version requirement conflict (v32 page says 11, current `developer/#develop-a-new-binding`
  says 21) — current site is authoritative; note this if any file states a specific JDK version.
