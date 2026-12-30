# Binding Review — Large PR Profile

<!-- KEYWORDS: large PR, >800 lines, >20 files, phased review, architecture review, integration risk, module boundary, refactoring, migration -->

**Applies to:** PRs with > 800 changed lines OR > 20 files OR > 2 modules affected.

**Goal:** Phased review — architecture first, then implementation, then integration risk. Large PRs cannot be reviewed exhaustively in one pass; focus on the highest-risk sections.

---

## Phase 1 — Architecture & Scope (Always First)

Before reading any implementation detail:

1. **Scope map:** `git diff <base>...HEAD --name-only` — group files by subsystem.
2. **Hot spots:** which subsystems changed the most? Rank by LOC changed.
3. **New abstractions:** are there new classes/interfaces? Do they have a clear single responsibility?
4. **Breaking surface:** any XML changes? Any public API changes (method signatures, return types)?
5. **Unreviewed areas:** explicitly name subsystems you will NOT cover given the size.
6. **Variant matrix:** if the PR adds a device variant, profile or capability flag, run the census in
   `mechanical-checks.md §5` and walk `patterns-model.md §24` before reading implementation detail. On
   a large PR this is where most of the real findings are, and it is far cheaper than finding them
   one dispatch site at a time.
7. **Commit shape:** if the branch contains fixup commits that patch earlier commits of the same PR (a test added in one commit and deleted three commits later, a comment contradicted by a later commit), propose squashing first — take a backup ref (`git branch backup/<branch>-pre-squash`) — and review the squashed history. Commit-by-commit review of unsquashed fixups produces findings that are already fixed in the final tree.

Report findings here as `MAJOR` (architectural concerns) or `MINOR` (design suggestions).

---

## Phase 2 — Implementation (Top Hot Spots Only)

Run the Standard profile angles (A, B, C, D) on the **top 3 hot-spot subsystems** identified in Phase 1.

For a thorough ("ultra") review, run the angles as parallel rounds split by **area**, not by angle — e.g. commit history, XML/i18n/channel definitions, handler/update paths, API conformance/identifiers, profile/discovery/tests. Each round writes its findings with `file:line @ <sha8>` and a `CONFIRMED`/`UNVERIFIED` tag to a shared scratch file. Then dedupe: a finding reported independently by two rounds is a confidence signal, not noise, and a `CONFIRMED` tag that carries no reproducing line reference is downgraded to `UNVERIFIED`. Compile each commit (`git rebase --exec 'mvn -o -q compile'` or a loop) when the PR claims bisectable history.

Before any finding from this phase is written to `review_results.md` as `CONFIRMED`, run it through `patterns-state.md §21` (Automated-Finding Verification Gate) — cross-check against the PR's own inline comment history for a thread that already resolved this exact code. An ultra review has no memory of prior review rounds on the same PR and will re-flag deliberately-resolved code as if it were new; catching that before acting is cheaper than reverting a wrong fix afterward.

Where identifiers come from external firmware (mDNS names, model IDs, RPC method/parameter names), verify them against an independent open-source integration's fixtures or the vendor's API documentation rather than against the PR's own tests — a test asserting the wrong name passes.

For large migration/refactor PRs, also run the Removed-Behavior Auditor (Angle B) across the entire diff — deleted invariants are the highest risk in refactors.

Report: up to 8 findings from this phase.

---

## Phase 3 — Integration Risk

1. **Cross-module boundaries:** are there callers in other modules? Grep for changed public methods at repo root.
2. **Config migration:** if config keys or thing type IDs changed, is there a migration path?
3. **Test coverage:** are the new hot spots covered by unit tests? Are tests testing the old behavior or the new behavior?
4. **Rollback risk:** what happens if this PR is reverted after it reaches some users? Any irreversible state (persisted item configs, channel renames)?
5. **Mechanical battery** (`mechanical-checks.md`): run all of it — on a large diff the greppable
   classes (i18n keys, `@text/` placeholders, stale indices, suppressions, scope hygiene) are the
   ones a phased read is guaranteed to miss.
6. **Shared-flag regression sweep** (`patterns-state.md §20`): every existing thing type sharing a flag the PR gates on is checked for a silent behaviour change, and any breaking-vs-compatible choice is put to the user as a numbered decision.

Report: up to 4 findings from this phase.

---

## Output

Write findings to `review_results.md`. Maximum **15 findings** total (more than standard due to size).

**Mandatory section in review_results.md for large PRs:**
```markdown
## Unreviewed Areas
The following subsystems were not reviewed due to PR size:
- [list files/subsystems]
Recommend follow-up review or additional testing for these areas.
```

Then enter `binding-interactive-merge.md` for the fix loop. For large PRs, fix BLOCKERs interactively; present remaining findings as a list for the user to prioritize.
