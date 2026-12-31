# Skill Structure Optimizer

<!-- KEYWORDS: skill optimization, optimize skill, keyword dispatch, canonical sources, redundancy, deduplication, KEYWORDS header, load bundles, routing table, skill structure, quick answers -->

**Trigger:** user says "optimize skill", "optimize [skill-name]", or "skill structure review".

You are an expert in Claude skill structure optimization. Apply the following procedure to the target skill.

---

## Standard Layout (all `oh-*` skills, STRICT)

```
oh-<name>/
├── SKILL.md       dispatcher only: session protocol additions, quick answers, keyword routing, load bundles, cross-cutting digest
├── references/    every other text file; topic subfolders allowed for a self-contained group (oh-shelly devices/, oh-generic review/)
└── scripts/       optional: helper scripts and config files referenced from references/
```

- No reference file next to `SKILL.md`; new files always go to `references/`.
- Same topic, same file name in every skill (`personal.md`, `esaca-setup.md`, `translations.md`, `method-signatures.md`, ...); the binding file holds only the delta.
- Inside a skill, files are named relative to `references/` (`protocol.md`, `devices/meter.md`); cross-skill links name the skill (`oh-generic` → `esaca-setup.md`).
- A rule is only added if it is openHAB-specific, contradicts usual practice, or comes from a real finding. What a capable agent does anyway stays out.
- Rules are written once in `topics/`; build and review files refer to them.
- The add-ons repo's `AGENTS.md` files are loaded there automatically: don't copy them. Last compared with revision `97355c2e97` (2026-12-31); on update check only `git log 97355c2e97.. -- AGENTS.md '**/AGENTS.md'`.
- Every new file gets, in the same change, a `<!-- KEYWORDS: -->` header and a keyword-routing row in `SKILL.md`; routing lives in that table, not in loose paragraphs.
- Applies on every skill edit, not only on "optimize skill".

## Persisting Changes

The master of all `oh-*` skills is `myfiles/oh-skills` (Mac: `~/Dev/myfiles/oh-skills`, symlinked into `~/.claude/skills`; ESACA sandbox: `/home/esaca/workspace/myfiles/oh-skills`).
In the ESACA sandbox `~/.claude/skills/oh-*` are symlinks to the master too; never use or edit the account-synced copies (`anthropic-skills:oh-*`).
After every skill change, in the same session:

```bash
cd <myfiles> && git status --short          # only the intended oh-skills files may show up
git add oh-skills && git commit -m "oh-<skill>: <what changed>" && git push
```

`myfiles` is a **public** repo: never commit tokens or keys, real device MACs/IDs, GPS coordinates, private SSIDs, company data or private security notes (those live in the bundle's untracked `.claude/` folder). Allowed personal data: GitHub id, name, private email.
Commit only `oh-skills` paths with a topic message, not via `push.sh` (it stages everything and commits "updated"); verify with `git log -1 --stat`.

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

SKILL.md loads in full on every activation, so it holds only: a quick-answer table, a keyword → file routing table, load bundles, and one-line cross-cutting rules.
Everything else (incident narratives, worked examples, status tables) lives in reference files.
Target: SKILL.md ≤ ~8 KB; a typical question loads one reference file of ≤ ~15 KB.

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
- At least one row per reference file; merge rows that point at the same file
- Specific terms preferred over generic ones (e.g. `@NonNullByDefault, @Nullable, boxed DTO` not just "null safety")
- Prefer exact method/class/constant names as keywords — these are how engineers actually search

### Canonical sources (optional, keep out of SKILL.md when possible)

Where a topic is authoritative; prefer stating this in the canonical file's own header over a SKILL.md table:

```markdown
| Information | Canonical File | Do NOT also look in |
|---|---|---|
| DCO commit rules | `git-workflow.md §Commit Rules` | `topics/*.md` |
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

## Phase 4 — Split Large Reference Files

Split any reference file > ~20 KB by topic so a typical question loads one small file.
Keep global section numbers when splitting a numbered rule file, update every cross-reference (`grep -rn '<file>.md §'`), and give each new file its own KEYWORDS header.
A responsibility table, if wanted, goes into a reference file or README, not SKILL.md:

```markdown
| File | Canonical For | Links To |
|---|---|---|
| `topics/*.md` | Null safety, thread safety, channel update pattern | `git-workflow.md` |
```

---

## Phase 5 — Load Bundles

Define 3–5 context bundles for the most common usage patterns:

```markdown
| Context | Load These Files |
|---|---|
| Code review (any PR) | `review/README.md` + profile + `openhab-base.md` (+ `patterns-*.md` per README) + `binding-ci-checks.md` |
| PR commit work | `git-workflow.md` + `git-workflow.md §Commit Rules` |
```

---

## Quality Criteria (Verify After Optimization)

- A typical question is answerable in ≤ 1 file
- Every reference file has a `<!-- KEYWORDS: -->` header
- No information appears identically in more than 2 files
- The `skill.md` quick-answer table covers ≥ 30% of typical questions without a file load
- Every reference file is reachable from at least one routing row
- No broken `file.md §Section` cross-references after moving content
- Standard Layout holds; binding skills contain no generic rule copies and no references to other binding skills

---

## Applying to Binding Skills (`oh-shelly`, `oh-xsense`, ...)

Each binding skill must be usable on its own together with `oh-generic`, and never depend on another binding skill.

1. Anything that applies to every binding (build, DCO, null safety, i18n, PR labels, git/gh mechanics, review, session protocol, sandbox) lives only in `oh-generic`; delete the binding copy instead of leaving a pointer stub, since `oh-generic` is always loaded alongside.
1. Keep a short pointer only where a binding-specific trigger (a class or file name) has to lead to the generic rule.
1. Binding-specific rules (device IDs, protocol quirks, class names) stay in the binding skill; generic rules may cite them as worked examples but must not depend on them.
1. When a generic and a binding rule contradict each other, ask the user which is right and fix the wrong one.
