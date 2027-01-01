# openHAB Binding — Git & PR Workflow

<!-- KEYWORDS: PR template, issue template, Feature Issue, Bug Report, Pull Request, PR labels, git commit -s, DCO, Signed-off-by, PR pending, work in progress, breaking change, re-discovery note, Closing section, closing issues, Closes keyword, Development section, closingIssuesReferences, issue linking, bare issue reference, backport, scope discipline, post-rebase, label workflow, additional testing preferred, enhancement, bug, documentation, branch naming, commit message format, DCO exception, duplicate issue, +1 comment , issue hygiene, edit latest post only, close after merge, bundled PR rules -->


History work (multi-PR split, fold-into-originating-commit, branch clean-up): `git-history.md`.
`gh`/review-thread mechanics, PR pre-flight, issue editing, tool quirks: `gh-tooling.md`.

---

## Commit Rules

- **DCO required:** always `git commit -s`. The `prepare-commit-msg` hook appends `Signed-off-by:` automatically from `git config user.name` / `user.email`. The hook also appends a blank line after `Signed-off-by:` — this trailing blank is required.
  - **Exception (openHAB contributing guide):** sign-off is NOT required for spelling/grammar fixes or single-line documentation changes. Still fine to add `-s` anyway for consistency — this exception just means its absence isn't a defect on those specific commit types.
- **Never add `Co-Authored-By: Claude ...`** or any AI co-author trailer (user decision; review it when the openHAB AI guideline, openhab-distro discussion 1920, takes effect).
- **Never add AI attribution anywhere public:** no "🤖 Generated with [Claude Code](https://claude.com/claude-code)" footer or similar in commits, PR bodies, issues, comments or community posts; strip it from any template or tool default before posting.
- Sign-off is tied to the committer identity — do NOT change `user.name` or `user.email` for a commit. It needs the real name and a reachable address, no GitHub noreply address.
- **Branch naming (openHAB convention):** `XXX-short-description`, where `XXX` is the GitHub issue number, for both bugfix and feature branches. Feature branches should have an issue filed first (see Feature Issue Template below) before the branch is named against it.
- **Commit message format:** no `[<binding>]` prefix on commit summaries, e.g. `Move ShellyBluJsonDTO to the dto package`, not `[shelly] Move …` (2026-11-21, user request; the prefix belongs on PR and issue titles only, and the squash merge uses the PR title anyway). Capitalized, imperative-mood summary line, ≤50 characters, blank line, then optional body. Use `Closes #XXX`/`Fixes #XXX` in the body when the commit alone resolves an issue (in addition to, not instead of, the PR-level `## Closing` section below).
- **Amending during `git rebase -i ... edit`: never use a bare `git commit --amend`** with no `-m` — on a non-interactive/no-op editor this silently leaves the message (and any malformed trailer) unchanged, with no error. Always pass the full message explicitly: `git commit --amend -m "subject" -m "body" -m "Signed-off-by: Name <email>"`. Passing the trailer as its own separate `-m` argument makes git insert the required blank line before it automatically — a `Signed-off-by:` glued directly to the body text (no blank line separator) is not a valid Git trailer, even though it looks correct on screen. A malformed trailer like this is a plausible root cause for a reviewer's "not signed off" complaint even when `-s` was used at authoring time. 2026-07 PR #20975: 6 of 9 commits had this defect after an earlier rebase; found via byte-level (`od -c`) inspection, not visual review. **After any rebase/amend sequence that touches sign-off, verify every commit** (script-check all of them — a blank line before `Signed-off-by:` in the raw `git log --format=%B`) rather than spot-checking one or two.

---

**Before filing:** check for an existing duplicate issue first (openHAB contributing guide); if
one exists, add a "+1"/"me too" comment instead of filing a new one.

## Feature Issue Template

**Title:** `[binding-id] Support <Device Name>` or `[binding-id] <Short description>`

```markdown
**Scope**
[One sentence per line.
What is being added or changed.
Whether new XML, channels, or handlers are required.]

**Knowledge base**
[Model ID and source — confirmed in API docs or inferred.
Link to API page where available.]

**Device-specific aspects**
- [Sensor / relay / roller / dimmer / light / gateway]
- [Power metering: none / 1-meter / 2-meter / 3-phase]
- [Battery / mains powered]
- [Any notable API behaviour]
```

**Label:** `enhancement`

---

## Bug Issue Template

**Title:** `[binding-id] <Short description of the problem>`

```markdown
## Expected Behavior
[One sentence per line describing what should happen.]

## Current Behavior
[One sentence per line describing what happens instead.
Include relevant log output (debug level preferred) as a fenced code block.]

## Steps to Reproduce
1.
2.

## Possible Solution
[Optional: suggested fix or root cause hypothesis.]

## Your Environment
- openHAB version:
- Binding version:
- Device model and firmware:
- Operating System:
```

**Label:** `bug`

---

## Pull Request Template

**Title:** `[binding-id] <Imperative sentence, max 70 chars — appears in release notes>`

```markdown
[One sentence per line.
Motivation and goal of the PR — what the user gains or what behaviour changes.
Note any noteworthy usage changes for the end user.]

Features:
* One bullet per feature.

Fixes:
* One bullet per fix.

Changes:
* One bullet per non-fix/non-feature change.

[Only include the Features:/Fixes:/Changes: sections that actually apply — a pure bugfix PR has
only a Fixes: section. Each is a plain-text header (no `##`), followed by `*`-bulleted lines.]

[New channels — list as table where applicable:]

| Group | Channel | Type | Description |
|---|---|---|---|
| groupId | channelId | Switch / Number / String / DateTime | … |

[## Dependencies — only when this PR incorporates fixes cherry-picked from other, separately-filed
PRs: one bullet per dependency PR with a short description of what it contributes, plus a note that
this PR should merge after them.]

# Testing

[Concrete manual/hardware verification steps only — never unit test names, assertions, or counts.
Mandatory on every fix PR, not optional detail. Only list what's non-obvious and specific to this
PR — skip obvious setup steps like "flash the firmware/JAR" or "power on the device".]

[Test build: link to the JAR, if one was published for community verification.]

## Acceptance criteria

- [ ] Implementation done
- [ ] Verified by community
- [ ] Ready for review

## Backport assessment

[One or two sentences: bug fix / feature / mixed, and whether it (or which commits) can be cherry-picked to the patch branch.]

## Closing

- Closes #NNNN
```

Notes on the template above:

- No `# Description` heading and no bracketed classification tag (`[New Device Support]` etc.) —
  start directly with the descriptive paragraph.
- `## Acceptance criteria` is always exactly these 3 items in this order, *except* when the PR also
  changes documentation (README, new thing-type docs) — then insert `- [ ] Documentation updated`
  as item **#2**, making it a 4-item list.
- Omit `## Closing` entirely when the PR closes zero issues — never leave an empty or "N/A" section.
- `## Backport assessment` is required on every PR body, placed after `## Acceptance criteria`
  (user correction 2026-11-18: a body without it doesn't match the template). Use the full template
  on every body update, not just the sections being changed.
- No `## Development` section unless the user explicitly asks for one in that specific PR.

---

## PR Body Rules

**Hard rule (2026-07, refined 2026-09) — scope: PR bodies, PR comments, issue comments, AND
community posts.** All user-facing text in these four places must be:

- User-centric and brief.
- Changes grouped under plain-text `Features:`/`Fixes:`/`Changes:` headers (only the ones that
  apply), each followed by a `*`-bulleted list — NOT a flat list with inline `Feature:`/`Fix:`/
  `Change:` prefixes per bullet, and NOT the older `**New devices/features**`/`**Bug fixes**`
  bold-subheading convention. See the template above for the exact layout.
- A note on breaking changes, if relevant.
- Zero references to unit tests — not test names, not what a test asserts, not counts.
- Zero references to code internals — no class/method/constant/field names, no implementation
  specifics, unless the name itself is the user-facing functional point (e.g. a renamed public API
  the user must update their setup for).
- Clear, concrete instructions for how to manually verify the implementation works — hardware/UI
  steps, not a rundown of the automated test suite. This `# Testing` section is mandatory on every
  fix PR, never omitted.
- The `## Acceptance criteria` checklist exactly as templated above (3 items, or 4 with
  "Documentation updated" as #2 when docs changed) — not the older 4-item
  Implementation/Documentation/Verified-by-Community/Ready-for-Review ordering.

Other formatting rules:

- One sentence per line — makes diffs cleaner.
- No `# Description` heading, no bracketed classification tag at the top.
- No `## Changes` section — the diff already provides that.
- No `## Development` section (rebase notes, "expanded test coverage", commit-history housekeeping)
  unless the user explicitly asks for one in that specific PR/comment.
- New channels must be listed as a markdown table (required for MD056).
- Technical details (model IDs, mDNS names) belong in the issue, not the PR body.
- **"How to verify on hardware" (Testing section):** only list what is non-obvious and specific
  to this PR — expected channels, absence of spurious channels, mode-switching behaviour. Do NOT
  include obvious setup steps ("flash the firmware/JAR", "power on the device", "check the Inbox").
- **Test build link:** when a JAR was published for community verification, add one line with the
  link in the Testing section (not buried in Acceptance criteria or Backport assessment).
- **Verify a drafted body against this rule list line-by-line before finalizing** — knowing the
  template exists is not the same as applying it. Re-read this section and check the draft against
  it before calling a PR body done, especially after editing an already-live PR body. This file
  itself has fallen out of sync with the user's actual corrections more than once (2026-07 PR
  #20975, 2026-09 PR #21605/#20909) — when a memory/feedback note and this file disagree on the
  current template, the more recent correction wins, and update this file to match rather than
  silently deferring to the memory every time.
- **Never reference another issue/PR with a bare `#NNNN` inside the narrative Description or
  Testing text** — it reads as noise and breaks flow when skimming the summary. Reword instead
  (e.g. "the previous implementation was removed because it called the wrong RPC method" rather
  than "removed in #20805"; "addresses community feedback" rather than "requested in #16271").
  `#NNNN` references are only allowed in the structured `## Closing` list (see below), where they
  are required for GitHub's issue linking.

## Tone — Developer Community Audience (2026-08)

**Hard rule, same scope as above (PR bodies, PR comments, issue comments, community posts) plus
inline review-thread replies.** This is a developer community — reviewers and maintainers, not end
users:

- Never explain basic openHAB concepts (what a channel/Thing/binding is, how discovery works) —
  the audience already knows.
- Never mention CI build success, that tests pass, or test counts ("803 tests passing", "build is
  green") — this is noise to a reviewer; if the build didn't pass you wouldn't be pushing.
- Focus only on what's relevant to the specific comment/thread — skip preamble and context the
  reader already has from the diff/thread itself.
- Stay brief and friendly. No AI-style bloated phrasing ("I've thoroughly reviewed...", "Great
  catch!", "I want to make sure...", summary-then-repeat structures). Say the thing once, plainly.

---

## Issue and Post Hygiene (user rules 2027-01-01)

Reason: the maintainers are the bottleneck and criticised long threads, verbose posts and too many parallel PRs (#20528).

- **Short posts.** Issues and comments say the point once; tables only where they replace prose.
- **Edit instead of append, only for the newest post.** Edit an existing comment or issue body only when it is the latest post of the thread and the new text belongs to the same context; nobody scrolls two posts up. Never edit older posts (see `Closing Section Format` below) and never rewrite someone else's comment. Otherwise write a new, short comment.
- **Close issues after the fix is merged, not before.** A proposed or tested fix doesn't close an issue. A periodic (background) check lists open issues whose fix is already merged on `main`, with the merge evidence; the user decides.
- **Bundled PRs:** group by theme, one commit per fix with its own test, a short description, name breaking changes explicitly (PR body and issue), and don't widen the scope while bundling. Apply this as far as it is practical.
- **Stale issues (user rule 2027-01-01):** an issue with a comment is stale 3 months after its last update, an issue without any comment 6 months after its creation. Exclude issues with a fix branch, an open PR, the labels `PR pending`/`work in progress`, recent activity, and issues of the maintainers. First comment to the reporter (the issue is old, ask for feedback or a retest with the current build) and set the label `awaiting feedback`. Then follow the project policy of the maintainers (lsiepel, 2027-01-01): the `stale` label and the automatic close after about 6 months. Never set `about to close`, never close an issue by hand because of age, and don't park or close issues to shorten the list. Reduce the count by fixing, consolidating duplicates, or answering. Review again on 2027-07-01.
- **Very specific requests** (one device or one setup, nobody reacted, a workaround exists) are declined with a short comment ("Very specific and nobody reacted, closing for now. It can be reopened at any time."), after the user agreed.
- **Issues stay welcome.** A reported bug or planned feature gets an issue; the index entry names the PR bundle it will go into.

## Label Workflow

**Primary label — exactly one, applied at PR creation only:**

| Label | When |
|---|---|
| `enhancement` | New device support, new feature, improvement |
| `bug` | Primary purpose is a bug fix |
| `documentation` | Pure `.md` updates, no code changes |

**Additional labels (cumulative):**

| Label | When |
|---|---|
| `(potentially) not backward compatible` | Any channel rename, type change, or removal |
| `additional testing preferred` | PR updated + "Verified by Community" unchecked |
| `work in progress` | Always at PR creation; remove when ready |
| `PR pending` | On every **issue** in `## Closing` (NOT on the PR) |

**Workflow summary:**

| Event | Action |
|---|---|
| PR created | Set primary label; **always** add `work in progress` (no exceptions — even if the implementation feels done, it starts WIP and comes off explicitly once ready); add `PR pending` to all Closing issues; post `"Just addressed in PR #NNN"` comment on each issue |
| PR updated (new commit pushed), "Verified by Community" unchecked | Add `additional testing preferred` to the PR |
| PR merged | Remove `PR pending` from issues; issues auto-closed |

- Comment wording is exactly `"Just addressed in PR #NNN"` — not `"Addressed by PR #NNN"` or other
  phrasing; keep it consistent across issues so triage can grep for it.
- Do not retroactively edit older issue comments that used the previous `"Addressed by PR #NNN"`
  wording — this is a go-forward convention, not a backfill task.

---

## Closing Section Format

```markdown
## Closing

- Closes #NNNN
- Closes #MMMM
```

- `## Closing` header, then one `- Closes #NNN` per line (use `Closes`/`Fixes`/`Resolves` — any
  GitHub closing keyword works, but stay consistent and prefer `Closes`).
- This is required, not optional: the closing keyword is what makes GitHub auto-populate the PR's
  **Development** sidebar section with the linked issue, and auto-close the issue on merge. A bare
  `- #NNNN` line does neither. Verify linkage after posting/editing the body via
  `gh api graphql -f query='{ repository(owner:"...",name:"...") { pullRequest(number:N) {
  closingIssuesReferences(first:10){ nodes { number title } } } } }'` — the issue must appear in
  the result, not just render as a link in the body text.
- NOT comma-separated (`Closes #NNN, #MMM` only closes the first issue reliably) — one line each.

---

## Breaking Changes

When a PR renames channel IDs, changes channel types, or removes channels:

1. Add `## Breaking changes` section to the PR body:
   ```markdown
   ## Breaking changes

   | Old channel ID | New channel ID | Notes |
   | -------------- | -------------- | ----- |
   | `groupN#oldName` | `groupN#newName` | Reason |

   **You need to delete and re-discover Things and adapt your rules.**
   Channel type definitions are baked into the binding JAR.
   ```
2. Create a dedicated issue with label `(potentially) not backward compatible`; link in `## Closing`.
3. Set `(potentially) not backward compatible` on both the PR and the issue.
4. Do NOT put breaking changes in README.md — PR description and dedicated issue only.

---

## Scope Discipline (Post-Rebase)

After every `git rebase upstream/main`:

1. `git diff upstream/main HEAD --name-only` — audit every file in the diff.
2. Any file NOT related to the PR topic: `git checkout upstream/main -- <relative-path>`.
3. Commit reverts in a dedicated commit; never mix scope corrections into topic commits.
4. Javadoc-only changes (`{@link}` import additions/removals, no API impact) are always out of scope — revert them.

**A stale local `main`/`upstream` ref pollutes this diff.** The local branch only updates on an
explicit fetch/checkout and silently goes stale across sessions, so a diff against it inflates the
audit with chunks that are already merged upstream and not actually part of the PR. Diff against
the remote-tracking ref (`origin/main`/`upstream/main`) directly; if you must use the local branch
name, first confirm `git rev-parse main origin/main` match and `git log origin/main..main` is
empty, then fast-forward it.

**Run this proactively, immediately after the rebase, as part of that step — not reactively while
triaging reviewer comments later.** 2026-07 PR #20975: two out-of-scope Javadoc commits sat on the
branch for a while and were only caught because a reviewer explicitly complained about merge-conflict
risk from scope creep; the audit above would have caught it right after the rebase, before anyone
had to point it out.

## Keeping a PR Current

Once a PR is open, its description is a living document, not a one-time submission:

- Keep the summary in sync with the current diff: scope, what changed, what it fixes — written for
  a reviewer arriving cold, not a running log of commits added since.
- If the PR addresses a tracked issue, add a comment on the issue linking back
  ("Just addressed in PR #NNN") so the two stay discoverable from either direction.
- See §Label Workflow above for the `PR pending` label rule (issue only, never the PR).
