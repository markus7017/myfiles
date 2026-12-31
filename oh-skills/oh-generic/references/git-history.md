# openHAB Binding — Git History Work

<!-- KEYWORDS: sequential PR split, multi-PR, phased contribution, large binding, stacked PR, fold into originating commit, fixup, autosquash, rebase --onto, checkpoint, branch cleanup, safe-delete, squash merge, git cherry, PR head SHA -->

Split from `git-workflow.md` (commit/PR/label rules stay there).

---

## Large Contributions — Sequential Multi-PR Split

When a new binding (or other large contribution) is too big for one reviewable PR (rule of thumb:
more than about 1500 lines), land it as **several sequential PRs against upstream `main`** instead of one
giant PR or a parallel PR stack. Established during the X-Sense binding contribution (~6600 loc,
split into 5 PRs); see `oh-xsense/references/pr-plan.md` for a worked example including the exact git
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
appending fixup commits.
This is a multi-step, history-rewriting sequence; on 3+ fold targets, checkpoint it so an
interrupted session (context compaction, crash) can resume without re-deriving state:

1. **Before touching history**, snapshot every fix as a standalone patch and write down the
   oldest-to-newest target-commit list: `git diff -- <file> > /tmp/<scope>/<target-sha>.patch` per
   file, plus `git log --oneline -S"<distinctive string>" <base>..HEAD -- <file>` to confirm which
   commit each patch belongs to. This list *is* the checkpoint — cheap to write, expensive to
   reconstruct from memory mid-fold.
2. **Process strictly oldest-to-newest.** For each target: `git switch --detach <target-sha>`, apply its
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
`gh-tooling.md §Tooling Notes`. A patch generated against the tip can fail `git apply --check` at an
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

## Commit Reorg Without `git reset --hard`

The auto-mode classifier denies hard resets.
Commit the WIP state, branch it as `<branch>_wip`, `git switch --detach origin/main`, rebuild the commits one by one (`git checkout <wip> -- <file>` per fix), verify `git diff <wip> -- src/main` is empty, then `git branch -f <branch>`.
Fold later fixes with `git commit --fixup=<sha>` + `GIT_SEQUENCE_EDITOR=: git rebase -i --autosquash`, and build every commit in a scratch worktree (`mvn -o test`) to prove cherry-pickability.

## Buildable Commit Series (pre-PR)

When a local branch has grown organically and needs restructuring into a clean series before
opening a PR:

1. Back up the final tree in a throwaway branch.
2. Before touching anything, check risk per file: `git show --stat --format="" <sha>` for each
   existing commit shows which files it touches. Disjoint file sets across commits mean a
   low-risk split (whole-file `git checkout` per stage); files shared across commits you want to
   separate need hunk-level surgery instead (Edit the file by hand at each stage, verifying with
   `git diff HEAD -- <path>` before committing) — know which situation you're in before starting.
3. `git switch --detach` to the last shared/base commit (no hard reset, see §Commit Reorg Without `git reset --hard`).
4. Re-stage each logical commit with `git checkout <historical-ref> -- <paths>` for untouched
   files, or targeted `Edit` calls for files whose content must be split across multiple target
   commits, building and running the full test suite after every stage (check the exit code,
   don't just grep output).
5. Verify the final tree is byte-identical to the backup (`git diff <backup> HEAD` empty) — any
   surviving diff should be exactly the intentional changes made along the way (e.g. a comment
   reworded mid-reorg), nothing else.

Each commit should be independently buildable and carry its own tests — a reviewer bisecting the
PR should never land on a broken intermediate state.
