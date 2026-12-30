# Merged PRs Overview — Build Plan

Reusable recipe for generating `pr_overview_merged.md`, a "Merged PRs since `<date>`" report —
same table shape as `open-prs-overview-buildplan.md`, but sourced from merged PRs and saved to
`~/Dev/myfiles/shelly/` (see that file for whether/when to also send via SendUserFile). Trigger:
"create/update an overview of merged PRs" or "PRs merged since `<build/date>`".

## Boundary date

The report window is "merged PRs in the last N days" — ask the user for N (or an explicit
cutoff date/build name) if not already given; don't hardcode a fixed cutoff across runs.
Resolve N days to an absolute cutoff date once, from the current session date.

## Data collection

Include every merged PR that touched the bundle in the window, whatever the author (2026-11-21): the user wants community and cross-binding PRs (e.g. repo-wide Spotless or Thing-status changes) in the report too. Take the PR list from `git log origin/main --since=<cutoff> -- bundles/org.openhab.binding.shelly` (after `git fetch`), since a title or author search misses cross-binding PRs. Leave out PRs not authored by markus7017 that have more than 6 participants (author included), because those are repo-wide changes, not Shelly work (2026-11-21, user request). The user's own PRs stay whatever their participant count. "Since last time" means since the previous report's commit date in `~/Dev/myfiles` (`git log -1 -- shelly/pr_overview_merged.md`). The command below gives only the user's own PRs:

```bash
gh pr list --repo openhab/openhab-addons --author markus7017 --state merged \
  --search "merged:>=<cutoff-date>" --json number,title,body,url,mergedAt -L 100
```

For each PR, fetch reviewers/commenters/assignees and full body:

```bash
gh pr view <N> --repo openhab/openhab-addons --json body,reviews,comments,assignees \
  --jq '{body: .body, participants: ([.reviews[].author.login, .comments[].author.login, .assignees[].login] | unique)}'
```

For each PR's `## Closing` section, fetch linked issue titles:

```bash
gh issue view <N> --repo openhab/openhab-addons --json title --jq '.title'
```

Scan bodies for the same explicit dependency language as report 1 ("Depends on #", "cherry-picks
#", "should merge after"). For already-merged PRs this is context/history, not a scheduling
constraint — note it in the Description but don't let it drive row grouping (a merged PR has no
"merge first" ordering left to express).

## Intro

Start the file with the line `I updated the DEV build` and a blank line, before the
`# Merged PRs Overview` title, since the report doubles as the DEV build announcement (2026-11-21).

## Header links

Below the `# Merged PRs Overview` title, link the live GitHub search view for the window and the
regular open-PRs view:

```
[Merged PRs since <date>](https://github.com/openhab/openhab-addons/pulls?q=is%3Apr+is%3Amerged+author%3Amarkus7017+merged%3A%3E%3D<date>) · [All open PRs](https://github.com/openhab/openhab-addons/pulls?q=is%3Apr+is%3Aopen+author%3Amarkus7017)
```

## Table format

Same columns as report 1: `| Topic | PR # | Description | Participants |`.

- Header/body separator: standard GFM `---`.
- **PR #**: the bare number `NNNNN`, without `#` and without a link (2026-11-21, user request). Links to dependency PRs and issues inside the Description stay.
- **Description** (single cell, `<br>`-separated lines):
  1. One-line PR summary.
  2. Any dependency/history note worth keeping, phrased as `Cherry-picked into [#N](pull-url)` /
     `Depended on [#N](pull-url)` (past tense — the PRs are already merged).
  3. Each issue from `## Closing`, one per line, not bulleted —
     `[#N](https://github.com/openhab/openhab-addons/issues/N): <title, truncated to ≤37 chars>`.
- **Participants**: PR author first, then the other reviewers/commenters/assignees without
  repeating the author (2026-11-21: the author goes here instead of a separate Author column, so
  community PRs are credited). Exclude bot accounts (`openhab-bot`,
  `copilot-pull-request-reviewer`, similar).
- **Topic cell merging**: when consecutive rows share the same `Topic`, print the label only on
  the first row of that group and leave the cell blank on the following rows (GFM has no real
  rowspan — this blank-repeat is the visual-merge convention used here). Apply the blanking
  after filtering, so a group whose first PR was dropped still gets its label. When
  post-processing an existing table, never detect the separator row by "cell contains only `-`":
  an empty Topic cell passes that test too, and a 2026-11-21 rewrite overwrote 11 rows that way.
  Regenerate the table from the row data instead.

**Key delta from report 1: no per-row jar/README links.** Per-PR test-build artifacts in
`~/Dev/myfiles/shelly/` get deleted once a PR merges, so there is nothing stable to link per row.

## Grouping and sort order

Same category order as report 1:

1. **Fix-only**
2. **BLU**
3. **Relay/Roller**
4. **Dimmer**
5. **RGBW**
6. **Bulb**
7. **Addons**
8. **New Devices**
9. **Utility**

No dependency-based row grouping is needed the way report 1 does it — merged PRs don't need
"blocking PR sits first" ordering, so sort purely by category, then by merge date within a
category (oldest first).

## Footer

End the report with a single link to the current "regular" (non-topic-suffixed) DEV build
artifacts, since those replace all the deleted per-PR links (`<ver>` = current main line, e.g. `5.4.0`; add the legacy lines from `dev-builds.md` if they were built):

```
---
Regular DEV build: [org.openhab.binding.shelly-<ver>-SNAPSHOT.jar](org.openhab.binding.shelly-<ver>-SNAPSHOT.jar) · [README.md](README.md)

A big thank you to everyone who contributed or helped testing, good job ;-)

Please report status when updating.
```

Close with the thank-you and the status request exactly as above, each preceded by a blank line (2026-11-21).

Use relative links — the file lives in the same `~/Dev/myfiles/shelly/` directory as the jar/README.

## Delivery

Write to `~/Dev/myfiles/shelly/pr_overview_merged.md` (not the gitignored bundle path — this
report lives alongside the jar/README artifacts in myfiles). Publishing it (e.g. via `push.sh`)
is a separate, outward-facing step — confirm with the user before running it, same as any other
push.

Send the written file with `SendUserFile` (like report 1), and in chat give only a one-line pointer to it.
Don't re-summarize it as a condensed table of your own; the user expects the skill format, and a hand-made summary table looks like a different format (2026-10-10).
