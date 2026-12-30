# Binding Review — Interactive Fix Workflow

<!-- KEYWORDS: interactive fix, iterative review, fix loop, propose fix, confirm fix, re-evaluate, review_results.md, BLOCKER fix, MAJOR fix, fix workflow, severity order -->

This workflow runs after any review profile completes and findings are reported — either as `review_results.md` or as an in-memory list from a console summary.

---

## The 7-Step Workflow

### Step 1 — Detect & Sort

Load `review_results.md` (or the in-memory findings list if results were not written yet).

Sort findings by severity: BLOCKER → MAJOR → MINOR → NIT.

Count: how many BLOCKERs? MAJORs? Inform the user:
```
Review complete. Found: X BLOCKER(s), Y MAJOR(s), Z MINOR(s), W NIT(s).
Starting with BLOCKERs. Approve each fix before I apply it.
```

### Step 2 — Present the First Finding

For the current finding (start with the highest-severity):

```
[BLOCKER] <file>:<line>
<one-sentence summary>

Failure scenario: <concrete inputs/state → wrong output/crash>

Proposed fix:
<exact code diff or description>

Apply this fix? (yes / skip / skip-all-nits)
```

### Step 3 — Wait for User Confirmation

- **yes / y** → apply the fix (Step 4)
- **skip / s** → record as "user deferred", move to next finding
- **skip-all-nits** → mark all remaining NIT findings as deferred, continue with MINORs
- **explain** → provide more detail about why this is a problem, re-present
- **won't fix / wf** → record rationale from user, mark ACCEPTED-AS-IS, move on

### Step 4 — Apply the Fix

Apply the code change. Then:
1. Run a targeted test if possible: `mvn test -pl :<module> -Dtest=<TestClass>`
2. Report the result inline: `✅ Tests pass` or `❌ Test failed: <reason>`
3. If the test fails, diagnose and propose a corrected fix (return to Step 2 for this finding).

### Step 5 — Re-Evaluate After Each BLOCKER/MAJOR Fix

After fixing a BLOCKER or MAJOR:
- Check if the fix introduced new issues in the same area (quick scan of the changed function).
- Check if other open findings in the same file are now also resolved or invalidated.
- Mark the finding FIXED with the commit SHA — in `review_results.md` if one was written, otherwise state it in the console reply.

### Step 6 — Iterative Loop

Return to Step 2 for the next finding. Continue until:
- All BLOCKERs and MAJORs are resolved (fixed or explicitly accepted as-is)
- User says "stop", "enough", or "done with review"

### Step 7 — Final Summary

```
Review complete.

Fixed:   X findings (list)
Deferred: Y findings (list with reason)
Accepted as-is: Z findings (list with rationale)

Next step: run binding-premerge.md checklist before merge.
```

Give the final status of every finding — update `review_results.md` if one was written, otherwise summarize in the console reply.

---

## Rules

- **One finding at a time.** Never present multiple fixes in one message.
- **Never apply a fix without explicit confirmation.** User types "yes" — that's the gate.
- **Never skip a BLOCKER silently.** If the user says "skip" on a BLOCKER, warn: `"This is a BLOCKER — skipping it means the PR should not be merged. Confirm: skip anyway?"`.
- **Minimal fixes.** Don't refactor surrounding code while fixing a finding. The fix should be the smallest change that eliminates the defect.
- **Run tests after every applied fix.** Never batch-apply and test once at the end.
- **No new findings from the fix.** If applying a fix reveals a new issue, surface it as a new finding (add to `review_results.md`) rather than silently expanding the fix scope.
- **"Fix all" mode.** When the user answers the Decisions Requested list with "fix all", the one-at-a-time gate is waived: apply the fixes grouped by topic, run the full build once per group at minimum and always before committing, and commit per topic (status handling / command handling / channel definitions+docs / cleanup) so a reviewer can still read the history. Keep the Intentionally Unchanged list and report it in the final summary.
- **A failing new test is not automatically a code bug.** When a test you wrote during the fix loop fails, first check its expectation against the sibling device/path semantics and the existing tests before touching production code — expectations written from the review notes are as likely to be wrong as the code (e.g. brightness > 0 legitimately implies `on=true`; a power channel only exists in one mode). Change the test when the code follows an established convention, and say so.
- **Gate new behaviour, don't reinterpret old.** When the user chose "no behaviour change for existing devices", every fix touching a shared path is gated with the narrowest flag combination and a named helper (`patterns-state.md §20`), and a test for the existing device's unchanged behaviour is added alongside the test for the new one.
