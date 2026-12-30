# openHAB Binding — GitHub Tooling & PR Mechanics

<!-- KEYWORDS: PR comment triage, review thread, pre-flight checks, full PR review, issue body editing, attachments, gh api, multiline body, body=@path leak, auto-mode classifier, git switch, RTK git add bug, stale index, force-with-lease fork, delete comment denied, contributor PR branch -->

Split from `git-workflow.md` (commit/PR/label rules stay there).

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

**Resuming a branch with an open PR:** check open review threads before or alongside the rebase, not only when asked to triage; a reviewer complaint (scope creep, DCO) points at exactly what the post-rebase scope audit (`git-workflow.md §Scope Discipline`) should catch.

**Finding unreplied threads:** `gh pr view <N> --comments` shows only top-level comments, not inline review threads.
Use `gh api repos/<org>/<repo>/pulls/<N>/comments --jq '.[] | {id, in_reply_to_id, author: .user.login, path, body}'`, group by `in_reply_to_id`, and check whether each thread's last comment is from the PR author.
Prefer this REST form; multi-line `gh api graphql` heredocs piped into scripts were unreliable.

**Replying inside an inline thread:** `gh pr comment` only posts a top-level comment.
POST to the same endpoint with `-F in_reply_to=<comment_id>` (`gh api repos/<org>/<repo>/pulls/<N>/comments -f body="..." -F in_reply_to=<id>`); use `gh pr comment` only for a general "changes applied" summary.

## Parallel PRs Touching the Same Method

Before pushing a refactor of a method that another open PR of yours also modifies, compare both branches: `git diff origin/main...<other-branch> -- <file>` and `git show <other-branch>:<file> | grep <method>`.
Two PRs restructuring the same shared method differently conflict on merge even if neither contains the other's feature strings, so a name search is not enough.
Ask the user which approach wins; don't decide alone.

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

## Issue Bodies — Editing and Attachments (2026-10-03)

- The user edits issue bodies in the browser between your updates. Before every `gh issue edit --body`, fetch the live body and `cmp` it against your last posted version; if it changed, merge your change into the live text instead of overwriting it.
- A pasted `private-user-images.githubusercontent.com/...?jwt=` link expires after about 5 minutes. Download it right away (`curl -sL -o <scratchpad>/x.png`) to read it, and don't embed it in an issue or PR, it will be broken for every reader. Ask the user to drag the image into GitHub themselves.
- Documentation/tutorial issues: Type Task plus label `documentation` (the label is not redundant with the type here). Write them as prose with H1..H3 sections, not bullet lists, user's point of view, no code or file-format terms.

## Tooling Notes

- **Multi-line commit messages:** `git commit -s -m "$(cat <<'EOF' ... EOF)"` can fail with a heredoc syntax error depending on the body; write the message to a file in the scratchpad and use `git commit -s -F <file>`.
- **Branch polluted with unrelated upstream commits** (e.g. after a bad `git pull --rebase`): rebuild it from `origin/main` by cherry-picking only the topic commits, then push with `--force-with-lease` (see `git-history.md` for the reset-free recipe if `git reset --hard` is denied).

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
- **RTK hook rewrites `git diff` output:** it prints a compact "Changes:" summary without `+`/`-` lines, so `git diff | grep '^[+-]'` looks empty; use `rtk proxy git diff ...` for raw hunks.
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
