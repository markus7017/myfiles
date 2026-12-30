# Open PRs Overview — Build Plan

Reusable recipe for regenerating `pr_overview_open.md` (delivered via SendUserFile, saved to `~/Dev/myfiles/shelly/` — not committed to openhab-addons). Trigger: "create/update an overview of open PRs" or similar.

## Data collection

```bash
gh pr list --repo openhab/openhab-addons --author markus7017 --state open --json number,title,body,url -L 100
```

For each PR, also fetch (only if a dependency/conflict isn't already obvious from the title):

```bash
gh pr view <N> --repo openhab/openhab-addons --json body,baseRefName,headRefName --jq '{base: .baseRefName, head: .headRefName, body: .body}'
```

Scan each body for explicit dependency language: "Depends on #", "Blocks #", "building on top of #", "Still depends on #", "both PRs ... touch the same" — these are real cross-PR relationships, not guesses. Do not infer a dependency from topic similarity alone (e.g. two RGBW PRs aren't automatically related — confirm from the PR body text).

For each PR's `## Closing` section, fetch linked issue titles:

```bash
gh issue view <N> --repo openhab/openhab-addons --json title --jq '.title'
```

## Header links

Right below the `# Open PRs Overview` title, include a line linking to the live GitHub search views (not just the static table):

```
[All open PRs](https://github.com/openhab/openhab-addons/pulls?q=is%3Apr+is%3Aopen+author%3Amarkus7017) · [All open issues](https://github.com/openhab/openhab-addons/issues?q=is%3Aissue+is%3Aopen+author%3Amarkus7017)
```

## Table format

Columns: `| Topic | PR # | Description | Participants |`

- Header/body separator: standard GFM `---` (never `+++` — not valid Markdown table syntax, renders as broken plain text).
- **PR #**: hyperlinked — `[#NNNNN](https://github.com/openhab/openhab-addons/pull/NNNNN)`.
- **Description** (single cell, `<br>`-separated lines):
  1. One-line PR summary.
  2. Any dependency/conflict note, one per line, phrased as `Depends on [#N](pull-url)`, `Blocks [#N](pull-url) — merge first`, or `Conflicts with [#N](pull-url) — <reason>`.
  3. Each issue from `## Closing`, **one per line, not bulleted** (no `- ` prefix) — `[#N](https://github.com/openhab/openhab-addons/issues/N): <title, truncated to ≤37 chars>`.
- **Participants**: PR author excluded (it's always markus7017); list other commenters/reviewers/assignees. Use `—` if none.
- **Topic cell merging**: when consecutive rows share the same `Topic`, print the label only on the first row of that group and leave the cell blank on the following rows (GFM has no real rowspan — this blank-repeat is the visual-merge convention used here).

## Grouping and sort order

Group rows so PRs with a real dependency/conflict (per the body-text scan above) sit adjacent, using the same `Topic` label for that pair — do not merge unrelated same-family PRs just because they touch the same device type (e.g. Bulb G3 #20909 and Dimmer Models #19226 share a *conflict* note but are NOT grouped under one Topic — Dimmer Models is purely a Dimmer-topic PR).

Sort the whole table by this category order (top to bottom):

1. **Fix-only** — bug fixes not specific to one device family below (e.g. discovery-service fixes spanning multiple device types)
2. **BLU**
3. **Relay/Roller**
4. **Dimmer**
5. **RGBW**
6. **Bulb**
7. **Addons** (sensor addon, LoRa addon, etc.)
8. **New Devices** (net-new device/thing-type support not covered by a category above)
9. **Utility** (internal/non-user-facing: thread-safety, refactors, infra)

Within a dependency-grouped pair, keep the blocking/base PR row first, dependent PR second.

## Delivery

1. Write to `~/Dev/myfiles/shelly/pr_overview_open.md`.
2. Send via `SendUserFile`, not just displayed inline — this format has previously broken in the user's chat viewer when rendered as inline text (confirmed via screenshot, `+++` separator issue).
