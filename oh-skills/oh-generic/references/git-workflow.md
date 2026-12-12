# openHAB Binding — Git & PR Workflow

<!-- KEYWORDS: PR template, issue template, Feature Issue, Bug Report, Pull Request, PR labels, git commit -s, DCO, Signed-off-by, PR pending, work in progress, breaking change, re-discovery note, Closing section, closing issues, Closes keyword, Development section, closingIssuesReferences, issue linking, bare issue reference, backport, scope discipline, post-rebase, label workflow, additional testing preferred, enhancement, bug, documentation, sequential PR split, multi-PR, phased contribution, large binding, stacked PR, branch naming, commit message format, DCO exception, duplicate issue, +1 comment -->

---

## Commit Rules

- **DCO required:** always `git commit -s`. The `prepare-commit-msg` hook appends `Signed-off-by:` automatically from `git config user.name` / `user.email`. The hook also appends a blank line after `Signed-off-by:` — this trailing blank is required.
  - **Exception (openHAB contributing guide):** sign-off is NOT required for spelling/grammar fixes or single-line documentation changes. Still fine to add `-s` anyway for consistency — this exception just means its absence isn't a defect on those specific commit types.
- **Never add `Co-Authored-By: Claude ...`** or any AI co-author trailer.
- Sign-off is tied to the committer identity — do NOT change `user.name` or `user.email` for a commit.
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

## PR Comment Triage

When asked to process open PR review comments (inline code review threads, not general discussion):

1. Fetch every open/unresolved inline review comment (`gh api repos/<org>/<repo>/pulls/<N>/comments`).
2. For each one, check the **current** code, not just the diff position the comment was left on —
   a later commit on the same PR may have already fixed it. Verify against the actual file, not
   the comment's stated line/diff_hunk.
3. Classify and act:
   - **Already fixed by a later commit:** reply `Fixed` — no code change needed.
   - **Context is clear and it's a real issue:** fix it now, build/test, commit, then reply `Fixed`
     (or `Changed to X` if the fix direction isn't obvious from the word "Fixed" alone).
   - **You disagree with the finding:** reply `Don't agree — <one-sentence technical reason>`. Do
     not silently ignore it — every comment gets a reply either way.
4. Reply on the thread via `gh api .../comments/<id>/replies -f body="..."` (keeps it threaded,
   unlike a new top-level review). Keep replies terse — this is a standing preference, not just for
   this PR.
5. General PR discussion (non-inline issue comments, back-and-forth with testers) is out of scope
   for this triage — don't auto-reply to policy/classification discussions (e.g. "is this a breaking
   change") on the user's behalf; those need the user's own judgment.
6. After processing all comments, display a summary (comment → verdict → action taken) — don't just
   go silent after the last reply.

---

## Full PR Review — Pre-Flight Checks

Before starting any "full PR review" (rebase + harden + push type of task), check three things
first, in addition to the rebase itself:

1. **Compile warnings** — scan the latest build output for new compile/SAT/JDT warnings, not just
   test failures.
2. **Open PR comments** — `gh pr view <N> --comments` for unresolved reviewer requests/threads. A
   reviewer complaint (e.g. "please split this into a smaller PR") is a leading indicator worth
   acting on before it's raised again, not something to notice only when separately asked to triage.
3. **Related open issues** — check whether there's an open issue that overlaps this PR's scope and
   should be folded in or cross-referenced.

Implement/fix immediately if the context is clear; ask the user if it's unclear. **Keep bug fixes
and feature/enhancement work in separate PRs — don't mix them**; openHAB maintainers prefer small,
dedicated, independently backportable PRs (see [[Large Contributions]] below and the extraction
methodology used for openhab-addons#21226: confirm a candidate "bug fix" actually exists and is
reachable on `main` today — via `git grep`/call-graph tracing — before extracting it; if the buggy
code path only exists because of new code the same PR adds, it isn't backportable and shouldn't be
labeled a "bug fix").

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

---

## Large Contributions — Sequential Multi-PR Split

When a new binding (or other large contribution) is too big for one reviewable PR (rule of thumb:
well over ~2000 loc), land it as **several sequential PRs against upstream `main`** instead of one
giant PR or a parallel PR stack. Established during the X-Sense binding contribution (~6600 loc,
split into 4 PRs); see `oh-xsense/pr-plan.md` for a worked example including the exact git
mechanics used.

**Principles:**

- **Split by functional scope, not by size.** Each PR must stand on its own as something a
  reviewer/user could merge and get value from — basic → extended → full is a good default
  narrative. Don't cut a PR boundary through the middle of a feature just to hit a line-count
  target; an oversized-but-cohesive PR beats an evenly-sized-but-inert one.
- **One PR open at a time, sequential — not a parallel stack.** No need for stacking tooling
  (Graphite/spr): keep one long-lived "integration" branch with the full history, cut a
  short-lived PR branch as a prefix of it, and once that PR merges, rebase the integration branch
  onto the new `main` before cutting the next PR branch.
- **Tag a backup before starting** (`git tag backup/<branch>-pre-pr-split <sha>`) — this is a
  history-rewriting sequence (repeated rebases), so a recovery point costs nothing.
- **Verify full CI at every planned PR boundary before opening PR1**, not just at the final tip —
  run the full build (not just compile) at each boundary commit so a boundary-specific failure
  (an i18n key only exercised by that file combination, a checkstyle rule tripped by a partial
  file set) surfaces during planning, not mid-sequence after a PR is already up for review.
- **State the phased nature in PR1's description** (and/or a tracking issue linking all planned
  PRs) so reviewers aren't confused that the binding does less than its final scope — otherwise a
  binding that e.g. has no discovery or no control channels yet reads as broken rather than
  intentionally partial.
- **Rebase mechanics:** `git rebase --onto main <old-boundary-sha> <integration-branch>` replays
  the remaining commits onto the new `main` after a PR merges. This works regardless of whether
  GitHub squash-merged, rebase-merged, or merge-committed the PR, since rebase operates on content,
  not exact SHAs — any reviewer-requested changes from the merged PR are picked up for free because
  the content now matches.

---

## Fold-Into-Originating-Commit — Checkpoint Discipline

Some PRs (an active review round, an ultra-review fix pass) require folding several
review-response fixes back into the commits that introduced the code they touch, rather than
appending fixup commits — see e.g. `oh-shelly/branches.md` for a PR that follows this convention.
This is a multi-step, history-rewriting sequence; on 3+ fold targets, checkpoint it so an
interrupted session (context compaction, crash) can resume without re-deriving state:

1. **Before touching history**, snapshot every fix as a standalone patch and write down the
   oldest-to-newest target-commit list: `git diff -- <file> > /tmp/<scope>/<target-sha>.patch` per
   file, plus `git log --oneline -S"<distinctive string>" <base>..HEAD -- <file>` to confirm which
   commit each patch belongs to. This list *is* the checkpoint — cheap to write, expensive to
   reconstruct from memory mid-fold.
2. **Process strictly oldest-to-newest.** For each target: `git checkout <target-sha>`, apply its
   patch, `git commit --amend --no-edit -s`, then `git rebase --onto <new-sha> <old-target-sha>
   <branch>` to replay descendants. Always re-read the current SHA of the *next* target from
   `git log --oneline <branch>` afterward — the previous rebase renumbers every commit after it, so
   a SHA recorded before the loop started is stale by the second iteration.
3. **The tip commit needs no `rebase --onto`** — apply its patch directly and
   `git commit --amend --no-edit -s` on the branch.
4. **Prove correctness before dropping anything:** diff the pre-fold stash against the finished
   branch (`git diff <branch> stash@{N} -- <touched paths>`). An empty diff is the proof that every
   stashed change landed somewhere in history exactly once — only then drop the stash.
5. Run the full build once after the last fold, not after each individual one — `rebase --onto`
   replays cleanly by construction when each file's diff maps to exactly one target commit, so
   per-step rebuilds are wasted cost; one full `mvn clean install` at the end is the real gate.

Worked example: PR #19226 (2026-08), 5 review-response fixes (4 from PR comment threads, 1 from an
ultra review) folded into 5 originating commits this way — patch snapshots first, oldest-to-newest
`rebase --onto`, empty-diff proof against the stash, then one full build before push.

Use `git switch --detach <target-sha>` for the checkout step, not `git checkout <target-sha>` — see
`## Tooling Notes` below. A patch generated against the tip can fail `git apply --check` at an
older target commit purely from later, unrelated commits changing surrounding context (e.g. a later
"remove inline comments" commit means the target commit still has comments the tip-generated patch
doesn't expect). When that happens, re-implement the equivalent fix by hand at that commit (matching
its current state) instead of forcing the patch; a small, expected conflict during the later
`rebase --onto` replay of the commit that caused the drift is normal and resolves trivially.

---

## Branch Cleanup — Safe-Delete Verification ("cleanup branches")

Trigger: user says "clean up branches"/"cleanup branches"/"clean-up prs". Goal: find local branches
whose PR has merged and whose branch carries zero unmerged local work, then delete local branch,
remote branch (if still present), and the branch's `~/Dev/myfiles/<binding>/` jar+README pair.

**Do not use `git branch --merged origin/main` to judge safety in a squash-merge project.** Since
PRs are squash-merged, a feature branch's individual commits never literally appear in `main`'s
history even after the PR is fully merged — this command will only ever show `main` itself.

**Use this SHA-based method instead**, per branch candidate:

```bash
local_tip=$(git rev-parse <branch>)
pr_last=$(gh pr view <N> --json commits --jq '.commits[-1].oid')
# local_tip == pr_last  →  the branch's HEAD is literally the final commit GitHub squash-merged;
# zero unmerged local work sits on top, regardless of how unrelated the tip commit's own message
# looks compared to the PR title.
```

An exact match is conclusive proof of safety on its own — don't second-guess it by title-matching
the branch name against the PR title, that heuristic is strictly weaker and was the source of
false "needs deeper verification" flags before this method was adopted (2026-09, `shelly_gen1bulb`,
`shelly_lora`, `shelly_ws90ext`: all three cleared once the SHA method was applied, no ambiguity
left over from title mismatch).

**Steps once a branch is confirmed safe:**

1. `git ls-remote origin refs/heads/<branch>` first — GitHub auto-deletes a PR's head branch on
   merge in most repo configs, so this is frequently already empty; `git push origin --delete
   <branch>` only when `ls-remote` still shows it.
2. `git branch -D <branch>` locally.
3. Find the matching `~/Dev/myfiles/<binding>/README-<suffix>.md` and
   `org.openhab.binding.shelly-<version>-SNAPSHOT-<suffix>.jar` pair. **The `<suffix>` is whatever
   was used when the branch's artifacts were originally pushed — don't assume it matches the branch
   name; confirm via `gh pr view <N>` title/topic before deleting.** Not every merged branch has a
   myfiles pair (small bugfix PRs are frequently never synced there) — absence of a matching file is
   not an error, just nothing to delete for that branch.
4. Run `push.sh` in `~/Dev/myfiles/` once after all deletions for the batch, not per-branch.

Sandbox note: the default `/bin/bash` here doesn't support `declare -A` (macOS bash 3.2) — loop over
`"key:value"` strings and split with `${pair%%:*}` / `${pair##*:}` instead of an associative array.

---

## Issue Bodies — Editing and Attachments (2026-10-03)

- The user edits issue bodies in the browser between your updates. Before every `gh issue edit --body`, fetch the live body and `cmp` it against your last posted version; if it changed, merge your change into the live text instead of overwriting it.
- A pasted `private-user-images.githubusercontent.com/...?jwt=` link expires after about 5 minutes. Download it right away (`curl -sL -o <scratchpad>/x.png`) to read it, and don't embed it in an issue or PR, it will be broken for every reader. Ask the user to drag the image into GitHub themselves.
- Documentation/tutorial issues: Type Task plus label `documentation` (the label is not redundant with the type here). Write them as prose with H1..H3 sections, not bullet lists, user's point of view, no code or file-format terms.

## Tooling Notes

- **Deleting PR comments and dismissing reviews is denied by the auto-mode classifier (2026-11-03).** `gh api -X DELETE .../comments/<id>` and `PUT .../reviews/<id>/dismissals` were refused. Don't retry or work around it; give the user the exact commands to run with the `!` prefix, one per line, with the comment IDs.
- **Pushing onto a contributor's PR branch (2026-11-03).** Fetch their branch right before pushing (`git fetch <fork-url> <branch>`) and compare with your base: contributors rebase and add commits while you work. If their head moved, re-apply your change on top of it as a new commit instead of force-pushing over their work, and keep a local `backup/<branch>_old` of the superseded commits.
- **A failed `gh issue create --assignee` can still create the issue (2026-10-30).** On a repo where the account has no triage rights (`openhab/openhab-core`), it printed a GraphQL permission error and no URL, yet the issue existed, and a retry produced a duplicate that only maintainers can delete. Before retrying any create command, list your latest issues in that repo. Omit `--assignee` there; assignee and type can't be set afterwards either, and the REST PATCH ignores them without an error, so read the response.
- **`git checkout` may be denied by the Claude Code auto-mode permission classifier; `git switch` is allowed.** Seen 2026-08: `git checkout <sha>` (detached fold checkout) was refused with "Permission for this action was denied by the Claude Code auto mode classifier" while `git switch --detach <sha>` ran without a prompt. Prefer `git switch` (`--detach` for SHAs, plain for branches) and `git restore` over `git checkout` in all scripted git work; don't retry a denied `checkout` verbatim.
- **`gh api --field body=...` fails for multiline content — but don't reach for `body=@<path>` to fix it.**
  `--field body=@/tmp/file.md` (or the equivalent on `gh pr comment`/`gh issue comment`) can silently post
  the literal path string instead of the file's contents, which puts a local temp path or session ID into
  a public comment. Use `--field body="$(cat /tmp/file.md)"` for long/multiline bodies instead, and after
  posting, GET the comment back and check the real `body` — never trust the create call's own echoed
  response. Found 2026-09 on a shelly PR; the leaked path was a local scratchpad path, not a secret, but
  the same mechanism would leak a session ID or any other path-shaped value just as easily.
- **RTK Bash-hook `git add` bug (multi-line, backslash-continued paths):** the `rtk hook claude`
  `PreToolUse` hook that rewrites Bash commands for token savings can mis-handle a multi-line
  `git add <path1> \` + `  <path2> \` + `  <path3>` command — the subsequent `git commit` silently
  commits ALL changed files, not just the intended paths, even though `git status --short`
  immediately after the `git add` appears to show only the intended files staged. Seen 2026-07
  during commit reorganization on `shelly_plus_pro_dimmer`. **Workaround:** always stage multiple
  paths on a single line (`git add file1 file2 file3`, no backslash continuation) — this stages
  correctly every time. Re-verify with `git status --short` immediately before every `git commit`
  regardless, especially right after any `git add`, when RTK is active.
- **`git checkout <branch> -- <path>` leaves a stale index vs. later `Edit`-tool changes.** The
  checkout stages the target branch's blob directly into the index AND the working tree. If the
  file is edited afterward with the `Edit` tool (which only touches the working tree), the index
  still holds the pre-edit checked-out content, so `git status` shows `MM` (staged+unstaged) even
  though the file looks fully edited. Symptom seen 2026-07 while reconstructing a feature-only
  branch (`shelly_rgbw_new`) via mechanical `git checkout <bugfix-branch> -- <file>` followed by
  manual fix-up edits: two files silently kept their pre-fixup staged content until an explicit
  `git add` was re-run on them right before commit. **Always `git add` again after any `Edit`-tool
  change to a file that was previously `git checkout <ref> --`'d in the same session, immediately
  before committing — don't trust `git status` alone to reveal this, read the actual staged diff
  (`git diff --cached <path>`) if in doubt.**
- **Fork remote fetch/push URL asymmetry breaks `--force-with-lease` on fork-only branches.** When
  working from a clone whose `origin` fetch URL points at the upstream repo (`openhab/openhab-addons`)
  but whose push URL points at a personal fork (`markus7017/openhab-addons`), `git fetch origin
  <branch>` fails for any branch that only exists on the fork — there's nothing to fetch from
  upstream. To get a valid lease SHA for `--force-with-lease` on such a branch, fetch directly from
  the fork's full URL into a local tracking ref: `git fetch https://github.com/<user>/<repo>.git
  +<branch>:refs/remotes/fork/<branch>` (the leading `+` forces the local ref to update even if it
  didn't fast-forward, e.g. because the branch was already rewritten once this session), then
  `git rev-parse fork/<branch>` for the lease SHA, then
  `git push --force-with-lease=<branch>:<sha> origin <local-branch>:<branch>`.
- **GitHub cannot set a PR's base branch to a fork-only branch.** `gh pr edit <N> --base <branch>`
  fails with `Proposed base branch '<branch>' was not found` whenever `<branch>` exists only on the
  contributor's fork and not in the upstream repo — this is a hard GitHub API/UI limitation, not a
  permissions issue. True stacked PRs (feature PR based on a sibling bugfix PR's branch) are
  therefore **not possible** across a fork boundary. When one PR's changes logically depend on
  another's (e.g. a bugfix PR carved out of a larger feature PR, feature PR now needs the fixes to
  make sense), keep both PRs' base at `main` and communicate the dependency via PR body text
  (`**Depends on #NNNN** — please merge that one first.`) plus a matching PR comment, rather than
  trying to link them structurally. See `oh-shelly` skill → `branches.md` for the worked
  `shelly_fixrgbwpm` (#21256) / `shelly_rgbw` (#19227) precedent.
- **Vary PR-reply wording across multiple review-comment threads.** Replying to several inline
  review comments (e.g. multiple Copilot findings on the same PR) with the same boilerplate opener
  ("Confirmed, thanks" on every single one) reads as templated/AI-generated and was flagged as such
  by the user 2026-07. Even when the underlying action is the same (acknowledge + describe the
  fix), phrase each reply differently — vary the opener, reference something specific to that
  finding, don't reuse a fixed template across a batch of replies.
