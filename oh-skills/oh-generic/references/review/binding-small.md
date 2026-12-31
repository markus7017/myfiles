# Binding Review — Small PR Profile

<!-- KEYWORDS: small PR, <200 lines, 1-4 files, quick review, bug-only review, null safety, lifecycle, breaking change, BLOCKER, MAJOR -->

**Applies to:** PRs with < 200 changed lines OR 1–4 files changed.

**Goal:** Fast correctness pass. Find BLOCKERs and MAJORs only. Skip cleanup/NIT unless they are in the same hunk as a bug.

---

## Review Angles (Run All)

### Angle 1 — Diff Scan (Correctness)

Read every hunk in the diff. For each changed line ask:
- What input or state makes this line wrong?
- Is any null guard removed without replacement?
- Is any error path swallowed silently?
- Is any condition inverted?
- Is there a wrong-variable copy-paste?

Report: up to 5 candidates.

### Angle 2 — Breaking Change Detector

Check the diff for XML changes in `thing-types.xml`, `channel-types.xml`, `channels.xml`:
- Channel ID renamed or removed?
- Channel type changed?
- Group renamed or removed?

If yes → verify the PR body has `## Breaking changes` + re-discovery note.

Report: BLOCKER if breaking change is undocumented.

### Angle 3 — CI Quick Check

Verify:
- Class-level `@author` Javadoc present in every new class, tests included
- No underscore in new test method names
- No non-EN `.properties` file modified
- No `@text/...` reference in new XML

Report: up to 3 candidates.

---

## Output

Report findings (console by default, `review_results.md` only if requested — see `README.md` step 5). Maximum **6 findings** total (BLOCKERs + MAJORs only). Discard MINOR/NIT.

Then enter `binding-interactive-merge.md` for the fix loop.

Regardless of size, run `mechanical-checks.md` — it is under a minute and covers the classes a
small-PR read skips by design.
