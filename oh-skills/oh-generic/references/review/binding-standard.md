# Binding Review — Standard PR Profile

<!-- KEYWORDS: standard PR, 200-800 lines, 5-20 files, full review, correctness, cleanup, BLOCKER, MAJOR, MINOR, NIT, breaking change, cross-file, null safety, thread safety -->

**Applies to:** PRs with 200–800 changed lines OR 5–20 files.

**Goal:** Full correctness + targeted cleanup. Find all BLOCKERs/MAJORs; surface MINORs and NITs but mark them clearly.

---

## Review Angles (Run All in Parallel)

### Angle A — Line-by-line Diff Scan

Read every hunk in the diff. For each changed line ask: what input, state, timing, or platform makes this line wrong? Specifically look for:
- Inverted/wrong conditions
- Off-by-one errors
- Null/boxed dereference without guard
- Error path swallowed in catch
- Wrong-variable copy-paste
- Missing `return` or `break` after state change

Read the enclosing function for each changed hunk — bugs in untouched lines of a touched function are in scope.

Report: up to 6 candidates.

### Angle B — Removed-Behavior Auditor

For every deleted or replaced line: name the invariant it enforced. Search the new code for where that invariant is re-established. If you cannot find it:
- Removed guard → candidate BLOCKER/MAJOR
- Narrowed validation → candidate MAJOR
- Deleted test covering a real case → candidate MINOR

Report: up to 4 candidates.

### Angle C — Cross-File Tracer

For each changed function, find its callers (grep for the symbol). Check:
- Does the change break any call site? (new precondition, changed return shape, new exception)
- Does a parallel change in the same PR make a callsite unsafe?

Report: up to 4 candidates.

### Angle D — OH Base Rules

Run `openhab-base.md` checks (§1–§13), then `patterns-state.md` (§14–§23) and `patterns-model.md` (§24–§32):
- OSGi lifecycle (§1)
- Channel model (§2)
- Null safety (§3)
- Thread safety (§4)
- Network resilience (§5)
- Breaking change (§6)
- i18n completeness (§7)
- Channel creation audit (§8) — condition vs. DTO field lifecycle; phantom channels
- Label/description quality (§9) — units in descriptions, "Accumulated" vs. instantaneous, sign conventions
- Push-path partial payload (§14) — every push consumer tolerates a one-field payload
- Sibling-path parity (§15) — guards present in the sibling family's method are present here
- Command × mode matrix (§16) — no silently ignored command, stale values cleared on mode switch
- Override completeness (§17) — label/description/item type follow the override, not the default
- Numeric unit trace (§18) — item type, pushed State, XML state range, README agree
- Outgoing request validity (§19) — required/at-least-one API parameters, no forced side effects
- Shared-flag regression sweep (§20) — every thing type carrying the flag checked for behaviour change
- Event/poll state coherence (§22) — the event path writes the cache the poll republishes from
- Component-addressed routing (§23) — whole-key match, not prefix, on multi-instance components
- Variant registration matrix (§24) — every dispatch/creation/command/doc point for a new variant
- Identity & index mapping (§25) — list index vs component id, forward/reverse bijection, DTO arity
- Capability lifecycle (§26) — present→absent and config-toggle transitions reconcile channels
- Vendor contract fidelity (§27) — implemented against the API doc, not a captured sample
- Deserialization contract (§28) — adapter nulls, JsonNull components, lossy charset decode
- Derived-state ordering (§29) — compound state derived and published as one transition
- Command acknowledgement (§30) — no handled no-op, correct optimistic target, triggers not deduped
- Value lifecycle (§31) — set → reset → publish clears the Item; resets don't wipe what the same event recorded

Report: up to 8 candidates.

### Angle E — CI Checks

Run `binding-ci-checks.md`:
- Formatting, compiler warnings, test quality, scope hygiene

Report: up to 4 candidates.

### Angle F — Cleanup / Simplification

Look at the changed code for:
- Re-implementation of something the codebase already has (grep shared utilities)
- Redundant or derivable state
- Deep nesting that a guard clause would flatten
- Dead code left behind

Report: up to 3 candidates, all tagged MINOR or NIT.

### Angle G — Test Fixture Audit

Tests can be green and still encode the wrong model. Look at the tests the PR adds or touches for:
- Byte-identical or near-identical test bodies under different names (hash the bodies; the second copy is dead weight and usually a sign the author lost track of what each test proves)
- Fixtures that populate every DTO field with a default (`field = 0`) — they mask the partial-payload class (§14); at least one test per push consumer must use a minimal payload
- Over-broad negative assertions (`verify(x, never()).update(any(), any(), any())`) — they fail on the next legitimate addition and get deleted instead of tightened; require the negative to name the channel it protects
- Setup that repeats what the constructor/initialisation already does (`profile.flag = true` right after the constructor that sets it) — it hides whether the production init path is actually correct
- Test names or class Javadoc that state a model the PR has since corrected

Report: up to 3 candidates, MINOR or NIT.

### Angle H — Mechanical Battery

Run `mechanical-checks.md` end to end and report the output of each command. These checks are cheap
and cover the finding classes that keep escaping human reading: i18n key integrity, `@text/`
placeholders in XML, stale indices in duplicated XML blocks, suppressed warnings, compiler
warnings, and out-of-scope hunks in shared files.

A finding here is not a judgement call — the command either printed something or it did not. Report
every non-empty output as a finding, and report which commands you ran; an angle reported without
its commands is unrun.

Report: every non-empty result.

---

## Output

Report findings (console by default, `review_results.md` only if requested — see `README.md` step 5). Maximum **10 findings** total. Rank: BLOCKERs first, then MAJORs, MINORs, NITs. If more than 10 survive, cut from the bottom (NITs first).

Then enter `binding-interactive-merge.md` for the fix loop.
