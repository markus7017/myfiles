# PR and Issue Templates — Shelly Binding

<!-- KEYWORDS: community forum, forum post, KB link, shelly-api-docs.shelly.cloud, mDNS prefix rule, how to verify on hardware, unreplied PR review comments, inline review thread, in_reply_to, gh pr view --comments, resuming a branch with an open PR -->

> **Generic PR/issue workflow** (templates, commit DCO rules, PR body rules, label workflow, breaking change format, scope discipline, `## Closing` format, "how to verify on hardware" guidance, `gh api` multiline tip) is canonical in [`oh-generic/references/git-workflow.md`](../../oh-generic/references/git-workflow.md). This file contains **only** the Shelly-specific additions below.

---

## Community Forum

Main Shelly binding thread: https://community.openhab.org/t/shelly-binding/56862 (topic 169418 is not public, never link or post there)

Use for community testing announcements, breaking-change heads-up, and device request tracking.
Link this in the PR/issue body when relevant (Shelly-specific — not part of the generic template).

## Feature Issue — Shelly-Specific Fields

In addition to the generic Feature Issue template's `**Knowledge base**` and `**Device-specific aspects**`
sections, include for Shelly:

- Model ID (e.g. `S4SN-0U61X`) and source — confirmed in API docs/KB, or inferred from Gen3 pattern.
  Note if it needs verifying against `Shelly.GetDeviceInfo` → `app` field on real hardware before release.
- Link to KB/API page where available, e.g. `https://kb.shelly.cloud/…`, `https://shelly-api-docs.shelly.cloud/…`.
- mDNS service name(s) and prefix rule (`shellyplus` vs bare `shelly` vs `shellyXg4`).

## Issue Type / Priority / Effort

`openhab/openhab-addons` uses the native GitHub **Type** field, not labels, for new issues — never
pass `--label enhancement`/`--label bug` to `gh issue create` (both labels still exist but are
legacy, kept only on pre-existing issues).

- **New issues** get `Feature`, `Bug`, or `Task` via the field. `gh issue create` has **no `--type`
  flag** — set it via REST directly: `gh api repos/openhab/openhab-addons/issues -f title=... -f
  body=... -f type=Feature` on creation, or `-X PATCH .../issues/<n> -f type=Feature` after the
  fact. A Shelly "Planning Issue" or any new feature request is `Feature`; a defect report is `Bug`;
  anything else (docs, process, non-code work) is `Task`.
- **Priority** (`Urgent`/`High`/`Medium`/`Low`) and **Effort** (`High`/`Medium`/`Low`) are GitHub
  Projects v2 custom fields, not native issue fields — they live on whichever project board the
  issue is added to. Setting them needs the `project` OAuth scope, which this environment's `gh`
  token may not have (`gh project list` fails with `missing required scopes`). If asked to set
  them: ask the user to `gh auth refresh -s project` (interactive, can't be scripted) or set them
  via the GitHub web UI — don't guess a project board name/number.
- **Existing issues from before the Type-field migration** keep their legacy labels — don't
  retroactively relabel/retype without being asked. Check per-issue: `gh api
  repos/openhab/openhab-addons/issues/<n> --jq '.type.name'` — `null`/absent means legacy.
- The `discussion` label on some planning issues was applied **manually by the user**, not
  automation — leave it alone on other issues unless asked.
- **Before creating any new issue, search for an existing one first**:
  `gh issue list --repo openhab/openhab-addons --search "<keywords>" --state all`. This binding
  already has a long history of per-device/per-feature issues (see `devices/registry.md` and
  `backlog.md`) — duplicating one wastes a maintainer's triage time.

## Planning Issue — Build-Plan-First Features

For larger features planned before any code is written (established 2026-07 with BACK-013 BLU TRV
and BACK-045 LNM): create or update a GitHub issue with title prefix `[shelly]` (same rule as any
other Shelly issue/PR) and Type `Feature` (see above — not the old `enhancement` label). The issue
body is **user-facing only** — no code internals, no class/method names, no architecture diagrams —
written so a non-developer community member can understand what will change and comment on
priorities. Explicitly invite review/feedback before implementation starts (tag participants if
updating an existing issue).

The **detailed, technical** plan (architecture, DTOs, phased implementation, research findings) goes
in the project-local, gitignored `bundles/<binding>/.claude/plans/<topic>-build-plan.md` — this file,
not the issue text, is the canonical source used for actual implementation. Reference it from the
corresponding `backlog.md` entry. Delete the plan file once implementation has fully landed.

If the feature has independent sub-phases that will ship as separate PRs, create one issue per
independently-releasable phase (or group tightly-coupled phases into one issue) and cross-link them,
rather than one issue trying to cover everything.

## GitHub Discussions — Not Usable For Test-Build Announcements

`openhab/openhab-addons` has Discussions enabled but only **one** category exists,
`"Add-on Maintainers Discussions"` (`gh api graphql` query on `discussionCategories`), and it's
gated: `createDiscussion` via GraphQL failed with `FORBIDDEN — markus7017 does not have the correct
permissions` (2026-08, confirmed — this is an external-contributor account, not an org maintainer).
Don't attempt Discussions for test-build announcements or scope write-ups; use an issue comment on
the relevant tracking issue(s) instead (see `community-message.md` for the post format), or a new
issue if there's no existing one to comment on.

## Identifying Reviewers To Exclude From Invite/Mention Lists

When asked to tag/invite "everyone except reviewers" on an issue or discussion, reviewers ≠
participants. Check actual PR review history, not just issue comments: `gh pr view <N> --json
reviews -q '.reviews[].author.login'` across several recent Shelly PRs. As of 2026-08, `lsiepel` is
the near-universal Shelly reviewer (present on essentially every recent PR), `jlaur` reviews
occasionally, `copilot-pull-request-reviewer` is an automated bot — exclude all three from any
"invite affected users" list; everyone else who commented/reacted on the relevant issue(s) is a
genuine participant to invite.

## Backlog Check Before Every PR

Before opening a PR, scan `backlog-summary.md` (the index: one row per topic with its issue, area and bundle) and the private `SEC-xx` list for items that match the PR, and check the open `[shelly]` issues for the same area (`gh issue list -R openhab/openhab-addons --search "[shelly] in:title" --state open`).

- Same type only: bug fixes into a bug PR, features into a feature PR. Never mix.
- Small items only (C1, or a few lines in code the PR already touches), each as its own commit with a test. Don't widen the scope; what doesn't fit stays in the index.
- Re-check each candidate on `origin/main` and in its issue thread first (it may be fixed, obsolete or already answered).
- Name the added items and their issues in the PR summary (`Fixes #nnn`); for `SEC-xx` describe only the user-visible change.
- Tell the user which items were added and which were left out, and remove merged items from the index.
- Keep at most 5 Shelly PRs open at the same time (user decision 2027-01-01), group by theme (`branches.md §PR bundles`); the maintainers are the bottleneck.
- Bundle rules (one commit per fix, short description, breaking changes named, no scope creep) and the posting rules: `oh-generic` `git-workflow.md §Issue and Post Hygiene`.

## Pull Request — Shelly-Specific References

The generic PR template's `[References — include where relevant]` block, for Shelly, typically means:

- KB: `https://kb.shelly.cloud/…`
- API: `https://shelly-api-docs.shelly.cloud/…`
- See also: the files in `doc/` — keep in sync with `README.md` meter
  channel descriptions when either changes (see `developer.md` §Markdown Formatting Rules).
