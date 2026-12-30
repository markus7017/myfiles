# Review Results — [PR Title / Branch Name]

**Date:** [YYYY-MM-DD]
**Profile:** [small / standard / large / premerge]
**Branch:** [branch-name]
**Base:** [upstream/main or PR base]
**Lines changed:** [N] (+X / -Y)
**Files changed:** [N]

---

## Summary

| Severity | Count | Fixed | Deferred | Accepted |
|---|---|---|---|---|
| BLOCKER | 0 | 0 | 0 | 0 |
| MAJOR | 0 | 0 | 0 | 0 |
| MINOR | 0 | 0 | 0 | 0 |
| NIT | 0 | 0 | 0 | 0 |

---

## Findings

<!-- One entry per finding. Copy this block and fill in. Each finding must record the commit SHA
it was read against (see patterns-state.md §21). If the branch's history gets rewritten afterward
(rebase, fold-into-originating-commit), that anchor goes stale — re-resolve file:line against the
new SHA before acting on a still-open finding, don't assume the old reference still points at the
same hunk. -->

### [BLOCKER/MAJOR/MINOR/NIT] — [short title]

**File:** `path/to/file.java:line` (read at commit `sha8`)
**Status:** OPEN / FIXED (commit `sha`) / DEFERRED / ACCEPTED-AS-IS
**Confidence:** CONFIRMED (verified against code + PR comment history, see `patterns-state.md §21`) / PLAUSIBLE (not yet cross-checked — do not act on this yet)

**Finding:**
[One-sentence description of the bug or issue.]

**Failure scenario:**
[Concrete inputs/state → wrong output/crash or concrete cost.]

**Fix:**
[Proposed or applied change.]

---

## Decisions Requested

<!-- Numbered so the user can answer compactly ("1. fix all, 2: compatible, 3: yes"). One line per decision: the choice, the default you recommend, and what it affects. Typical: fix scope (all / BLOCKER+MAJOR only), breaking vs. compatible gating, channel/item type change, identifier renames (change-gated), squash before push. -->

1. …

---

## Intentionally Unchanged

<!-- Findings deliberately not fixed because they follow an existing convention or need hardware verification. Name the convention so the next reviewer doesn't re-raise them (e.g. "return value means 'a channel changed' — used to feed the watchdog, same as the relay/dimmer paths"). -->

*None.*

---

## Unreviewed Areas

<!-- Large PRs only — list files/subsystems not covered -->

*None.*

---

## Final Verdict

- [ ] All BLOCKERs resolved
- [ ] All MAJORs resolved or accepted with rationale
- [ ] Pre-merge checklist: `binding-premerge.md`

**Merge-ready:** YES / NO / PENDING
