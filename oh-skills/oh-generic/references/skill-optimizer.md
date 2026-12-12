# Skill Structure Optimizer

<!-- KEYWORDS: skill optimization, optimize skill, keyword dispatch, canonical sources, redundancy, deduplication, KEYWORDS header, load bundles, routing table, skill structure, quick answers -->

**Trigger:** user says "optimize skill", "optimize [skill-name]", or "skill structure review".

You are an expert in Claude skill structure optimization. Apply the following procedure to the target skill.

---

## Phase 0 — Analysis (Always First)

Before making any changes:

1. List all reference files in the skill directory.
2. For each file: read its `<!-- KEYWORDS: -->` header (or first 20 lines if no header).
3. Identify:
   - **Redundant content:** same rule or fact appearing in 2+ files (quote the text + both file paths)
   - **Missing KEYWORDS headers:** files without a `<!-- KEYWORDS: ... -->` line
   - **Thin files:** files < 30 lines (candidate for merging)
   - **Overloaded files:** files > 400 lines (candidate for splitting)
   - **Missing routes:** concepts used in the codebase not covered by any keyword row in `skill.md`

Report the analysis. **Wait for user confirmation before writing any changes.**

---

## Phase 1 — skill.md Keyword Dispatch Table

Replace or update the keyword routing table in `skill.md` with three sections:

### Section A — Direct Quick Answers (no file load needed)

Create a table of the 15–20 most-asked yes/no questions about this skill's domain with immediate answers. Goal: ≥30% of typical questions answered without opening a reference file.

Format:
```markdown
| Question | Answer |
|---|---|
| Should I use `updateState()` directly? | No — always via `updateChannel()` cache layer |
| Can I edit `*_de.properties`? | No — Crowdin only |
```

### Section B — Keyword → File Routing

Compact routing table: left column = comma-separated keywords (6–10 per row), right column = `filename.md §Section` (optional section anchor).

Rules:
- At least one row per reference file
- At least 50 rows total across all reference files
- Specific terms preferred over generic ones (e.g. `@NonNullByDefault, @Nullable, boxed DTO` not just "null safety")
- Prefer exact method/class/constant names as keywords — these are how engineers actually search

### Section C — Canonical Sources

Table declaring where each major topic is authoritative (= complete, not duplicated):

```markdown
| Information | Canonical File | Do NOT also look in |
|---|---|---|
| DCO commit rules | `git-workflow.md §Commit Rules` | `conventions.md` |
```

---

## Phase 2 — KEYWORDS Headers

Add or update the `<!-- KEYWORDS: ... -->` header in every reference file as the second line (after the `# Title`):

- 15–30 keywords per file
- Use exact class names, method names, constant names, and config keys that appear in the file
- Same terms used in the `skill.md` routing table (consistency = fast lookup)
- No generic terms ("information", "details", "overview")

---

## Phase 3 — Canonical Deduplication

For each redundancy identified in Phase 0:

1. Decide which file is the canonical home for this information.
2. In the non-canonical file, replace the duplicated content with a one-line redirect:
   ```markdown
   → See [`canonical-file.md §Section`](canonical-file.md#section)
   ```
3. Exception: do NOT remove context that is necessary to understand surrounding content (e.g. a brief quote needed for argument context). Replace the full detailed version, keep a one-line summary.
4. Rule: no identical rule should appear verbatim in more than 2 files.

---

## Phase 4 — Dispatch / Responsibility Table

Add or update a responsibility table in `skill.md`:

```markdown
| File | Canonical For | Links To |
|---|---|---|
| `conventions.md` | Null safety, thread safety, channel update pattern | `git-workflow.md` |
```

---

## Phase 5 — Load Bundles

Define 3–5 context bundles for the most common usage patterns:

```markdown
| Context | Load These Files |
|---|---|
| Code review (any PR) | `review/README.md` + profile + `openhab-base.md` + `binding-ci-checks.md` |
| PR commit work | `git-workflow.md` + `conventions.md §Commits` |
```

---

## Quality Criteria (Verify After Optimization)

- A typical question is answerable in ≤ 1 file
- Every reference file has a `<!-- KEYWORDS: -->` header
- No information appears identically in more than 2 files
- The `skill.md` quick-answer table covers ≥ 30% of typical questions without a file load
- Every reference file has exactly one row in the canonical sources table

---

## Applying to oh-shelly

When optimizing the `oh-shelly` skill:
1. Check that generic rules (DCO, null safety, i18n, PR labels) point to `oh-generic` instead of being duplicated.
2. Add `→ See oh-generic/references/conventions.md §Commits` style redirects in `oh-shelly/references/pr-templates.md` and `developer.md` for content that moved.
3. Keep shelly-specific rules (device model IDs, `isEMeter`, `rIdx`, etc.) in `oh-shelly` — do NOT move those to `oh-generic`.
