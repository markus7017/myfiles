# Binding Review — Pre-Merge Gate

<!-- KEYWORDS: pre-merge, final gate, merge checklist, CI green, BLOCKER clear, breaking change documented, community verified, tests present -->

**Trigger:** user explicitly says "pre-merge check", "ready to merge?", or "final review".

**Goal:** Verify the PR is merge-ready. This is a checklist, not a new review pass. If a full review hasn't been run yet, run `binding-standard.md` or `binding-large.md` first.

---

## Checklist

Run each check and report ✅ / ❌ / ⚠️.

### 1. CI Status

```bash
gh pr checks <PR#>
# or check manually:
mvn clean install -pl :<binding-module>
```

- [ ] Build passes (0 errors)
- [ ] 0 compiler warnings in production source — verified by grepping the build log for the
      warning text, not by the build verdict (`mechanical-checks.md §7`)
- [ ] No `@SuppressWarnings` added by this PR in production source (`mechanical-checks.md §6`)
- [ ] Markdownlint passes (0 errors on modified `.md` files)
- [ ] Spotless violations: 0 (build would fail otherwise)

**BLOCKER if any CI check fails.**

### 2. No Open BLOCKERs / MAJORs

```bash
# Check review_results.md if it exists
cat .claude/review_results.md 2>/dev/null | grep -E "BLOCKER|MAJOR"
```

- [ ] No unresolved BLOCKER findings
- [ ] No unresolved MAJOR findings (or explicitly accepted with written rationale)

**BLOCKER if open BLOCKERs remain.**

### 3. Breaking Changes Documented

- [ ] If any channel ID / type / group was renamed or removed: `## Breaking changes` section present in PR body
- [ ] Re-discovery note present: `**You need to delete and re-discover Things and adapt your rules.**`
- [ ] Dedicated issue created with `(potentially) not backward compatible` label
- [ ] Label set on the PR

**BLOCKER if breaking change exists but is undocumented.**

### 4. PR Labels & Issue Links

- [ ] Primary label set (`enhancement` / `bug` / `documentation`)
- [ ] `work in progress` label removed (if it was added at PR creation)
- [ ] `PR pending` label added to all issues in `## Closing`
- [ ] Issue comment `"Just addressed in PR #NNN"` posted on each linked issue
- [ ] If "Verified by Community" is unchecked: `additional testing preferred` label present

### 5. Test Coverage

- [ ] Unit tests cover the bug fix (regression test for each BLOCKER/MAJOR fixed)
- [ ] New device/channel additions have at minimum a creation test
- [ ] No test was deleted unless the feature it tested was also removed

**MAJOR if bug fix has no regression test.**

### 6. i18n Completeness

Run `mechanical-checks.md §1–§4` and paste the output; these four are the whole of this section.

- [ ] Every `@text/` key referenced from XML resolves in the EN properties file (§1)
- [ ] Every channel type has an EN label (§2)
- [ ] No `@text/...` placeholders where the XML should carry literal text (§3)
- [ ] No stale index in duplicated per-index XML blocks (§4)
- [ ] No non-EN files modified

**MAJOR if any command printed output** — each of these has reached a reviewer before.

### 7. Scope Hygiene

Run `mechanical-checks.md §9`.

- [ ] No out-of-scope files in diff
- [ ] Every hunk in a shared file (README, i18n properties, device/test lists) attributable to this PR
- [ ] No Javadoc-only edits to files not otherwise modified
- [ ] No accidental reformatting of unrelated code

### 8. Variant Registration Complete

Only when the PR adds a device variant, profile, mode or capability flag (`patterns-model.md §24`).

- [ ] Sibling flag named and site census run (`mechanical-checks.md §5`)
- [ ] Every RPC/dispatch site routes the new variant, or explicitly does not
- [ ] Every channel the PR can create has a command branch (§16) and a data source
- [ ] Thing XML, i18n, README device row and README channel rows all list the variant
- [ ] Discovery add *and* remove paths resolve the same UID

**MAJOR per missing dispatch or command registration.**

### 9. Review Threads Settled

- [ ] Every thread marked resolved verified against the working tree (`self-review.md §7`)
- [ ] Every deliberately-unapplied suggestion answered in its thread rather than resolved silently

---

## Final Verdict

| All BLOCKER items ✅ | Recommendation |
|---|---|
| Yes | Merge-ready |
| No (1+ BLOCKER open) | Do NOT merge — resolve BLOCKERs first |
| MAJOR open with rationale | Merge with caution — document accepted risk |

## Commits Added After an Approval (2026-11-05, PR #21960)

When a contributor adds commits after a maintainer approved, review them as a scope change: the approval covers what was there. For each new commit ask whether it is needed for the PR's stated goal, or whether it is a follow-up. Check that new behavior doesn't send contradicting signals (e.g. a heartbeat channel saying "alive" while the watchdog takes the Thing OFFLINE). Contributor comments drafted by an AI often bundle sound fixes with broader proposals; judge each point separately, and push workarounds for unexplained device behavior towards a root-cause issue first. Recommend which commits to keep and that the contributor confirms the tests to the approver again.
