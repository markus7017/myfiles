# openHAB Binding Lifecycle — Creation, Review, Maintenance

<!-- KEYWORDS: new binding, create_openhab_binding_skeleton.sh, binding skeleton, discovery mechanism decision, definition of done, maintenance mode, incremental refactor, big-bang refactor, file size limit, review tier reuse, buildable commit series, jar deployment, myfiles, PR summary maintenance, linked issue -->

This file groups the rules that apply across the whole life of a binding — from creating it to
reviewing a PR to maintaining it for years — so they don't drift apart between bindings. It
complements, rather than duplicates: `conventions.md` (code-level rules), `git-workflow.md`
(commit/PR mechanics), `review/README.md` (review tiers).

---

## 1. Creating a New Binding

1. Run `bundles/create_openhab_binding_skeleton.sh` from the `openhab-addons` repo root (or the
   `.cmd` variant on Windows) to scaffold the Maven module, package layout, and boilerplate
   (`XSenseHandlerFactory`-style factory, `addon.xml`, `feature.xml`, `pom.xml`).
2. **Before writing handlers, research and decide the discovery mechanism** — don't default to
   "no discovery" or copy whatever the last binding did. Check: does the vendor have mDNS/UPnP/
   Bonjour advertisement? A cloud account API that enumerates devices? A local scan protocol? This
   decision shapes the thing model (is there an account/bridge level at all?) and should be made
   once, deliberately, before the handler skeleton is filled in.
3. Design the thing model (bridge hierarchy, representation properties, config classes) before the
   first channel — retrofitting a bridge level later is a breaking change for existing users.
4. Support **both** dynamic discovery and manual `.things` file configuration from day one: handlers
   must work from `getConfigAs()` alone, with discovery as an optional convenience layer on top,
   never a hard dependency.

## 2. Definition of Done (any change, any size)

Before considering a change (bug fix, feature, or new binding) finished:

- [ ] `mvn spotless:apply` run, `mvn clean install` clean (no compiler warnings, no PMD/checkstyle/
      SpotBugs findings, all tests passing) — see `conventions.md §Build`.
- [ ] New/changed public behavior has test coverage (`conventions.md §Test Conventions`).
- [ ] `@Nullable` correctness: DTO/config fields that may be absent are annotated, and access sites
      either null-check explicitly (when the null matters for control flow) or use a null-guard
      helper with a sensible default (when it's a cosmetic fallback). Never silently swallow a null
      that should have surfaced a malformed response.
- [ ] Crisp Javadoc on classes, non-trivial public methods, and non-obvious private methods/fields —
      the *why*, not a restatement of the method name. Skip Javadoc on anything self-evident.
- [ ] No class file has grown past roughly 1000 lines; split by responsibility before that happens.
- [ ] README (and DEVELOPER.md, if present) updated for any thing/channel/config model change.
- [ ] Thread safety reviewed **only** where state genuinely crosses threads (scheduler callbacks,
      discovery vs. handler lifecycle, dispose racing in-flight work) — see §4.

## 3. Review — Reuse the Existing Tiers

Don't invent a new review process per binding. `review/README.md` auto-selects the profile by PR
size (`binding-small.md` / `binding-standard.md` / `binding-large.md`) and `binding-premerge.md`
is the pre-merge gate; `binding-interactive-merge.md` covers the fix/confirm loop. This applies
identically whether the PR is a brand-new binding, a bug fix, or an incremental refactor.

## 4. Maintenance Mode: Incremental Refactoring, Not Big-Bang

Production bindings accumulate small imperfections. The sustainable way to fix that:

- **Refactor the code you're already touching for a bug fix or feature**, when it directly helps
  (extract a confusing block, tighten a null check, rename a misleading variable, add the Javadoc
  that would have prevented the bug). This is expected, not optional.
- **Do not** turn a bug-fix or feature PR into a rewrite of code you didn't otherwise need to
  change. A reviewer approving "fix the mute channel" should not have to review an unrelated
  handler restructuring in the same diff — split it into a separate PR if it's worth doing at all.
- Thread safety and file-size cleanup follow the same rule: fix it where you're already working,
  don't schedule a dedicated "refactor everything" pass. Over months, this converges the whole
  codebase toward the target state without ever taking on big-bang-refactor risk.
- When rewriting local commit history for readability (buildable commit series), **never do this
  after a PR has been opened** without checking whether it invalidates pending review comments —
  reviewers' inline comments are anchored to specific commits/diffs on GitHub. Once a PR exists,
  prefer additional commits over history rewriting; rewrite freely only on a local-only branch
  before the PR is created.

## 5. Buildable Commit Series (pre-PR)

When a local branch has grown organically and needs restructuring into a clean series before
opening a PR:

1. Back up the final tree in a throwaway branch.
2. Before touching anything, check risk per file: `git show --stat --format="" <sha>` for each
   existing commit shows which files it touches. Disjoint file sets across commits mean a
   low-risk split (whole-file `git checkout` per stage); files shared across commits you want to
   separate need hunk-level surgery instead (Edit the file by hand at each stage, verifying with
   `git diff HEAD -- <path>` before committing) — know which situation you're in before starting.
3. `git reset --hard` to the last shared/base commit.
4. Re-stage each logical commit with `git checkout <historical-ref> -- <paths>` for untouched
   files, or targeted `Edit` calls for files whose content must be split across multiple target
   commits, building and running the full test suite after every stage (check the exit code,
   don't just grep output).
5. Verify the final tree is byte-identical to the backup (`git diff <backup> HEAD` empty) — any
   surviving diff should be exactly the intentional changes made along the way (e.g. a comment
   reworded mid-reorg), nothing else.

Each commit should be independently buildable and carry its own tests — a reviewer bisecting the
PR should never land on a broken intermediate state.

## 6. Local Build Deployment

After a meaningful round of changes, copy the built JAR to a per-binding folder outside the repo
for manual testing on real hardware, named to distinguish builds:

```text
~/Dev/myfiles/<binding-short-name>/org.openhab.binding.<bindingId>-<ohVersion>-<buildLabel>.jar
```

**`buildLabel` comes from the branch name**, not a commit hash and not a timestamp: branches
follow the pattern `<bindingId>_<buildLabel>` (e.g. `shelly_extmeters`, `xsense_beta`), so the
label is the branch name with the `<bindingId>_` prefix stripped (`extmeters`, `beta`). Reuse the
same label across a whole branch's builds — it should read as a changelog entry per branch when
listing the directory, e.g. `org.openhab.binding.xsense-5.2.0-SNAPSHOT-beta.jar`. Only fall back to
an ad-hoc descriptive label (`initial`, `discovery2`) if the branch name doesn't follow that
pattern.

After copying the JAR, run `~/Dev/myfiles/push.sh` to commit and push the `myfiles` build-artifact
repo — this is the standard hand-off step so builds are available outside the dev machine, the
same as the existing shelly workflow. Check `git status --short` first to confirm only the
intended files are touched — `push.sh`'s `git stage *` is a shell glob and does **not** match
deleted files, so a removed file needs an explicit `git rm --cached <file>` first or the deletion
silently stays uncommitted.

**Two separate README files, do not conflate them:**

- `~/Dev/myfiles/<binding-short-name>/README-<buildLabel>.md` (HYPHEN) — a **plain snapshot copy**
  of the binding's real `README.md` at the time of that build (`cp README.md README-<buildLabel>.md`),
  co-located with the jar. It is not a changelog and gets no added content — it exists purely so an
  older build's docs stay retrievable after `README.md` is overwritten by a newer build's copy.
- `~/Dev/myfiles/<binding-short-name>/READMEbeta.md` (no hyphen) — a generic, timeless "how to
  install/update/troubleshoot a DEV build" guide, structured as: intro/disclaimer, supported
  versions & downloads table (one row per still-relevant openHAB version, pointing at the current
  jar), install/update/troubleshooting/logging/reporting sections. Keep build-specific narrative
  ("what changed in this build", issue numbers being fixed) **out** of this file — at most a short
  parenthetical next to the download link. A per-build changelog does not belong in either file;
  the commit message and the GitHub issue/PR comment are the record of what changed.

This workflow is binding-agnostic, not shelly-specific — first applied outside `shelly` on
2026-08-02 for `mqtt` (fix for #21210/#20288, branch `mqtt_fix_rollershutter_formatbeforepublish`,
buildLabel `fixrollershutter`). An initial pass got it wrong by adding a "what's in this build"
section directly into `READMEbeta.md` and skipping `README-<buildLabel>.md` entirely — corrected
by moving build-specific content out and adding the missing snapshot copy, per the rules above.

## 7. Keeping a PR Current

Once a PR is open, its description is a living document, not a one-time submission:

- Keep the summary in sync with the current diff: scope, what changed, what it fixes — written for
  a reviewer arriving cold, not a running log of commits added since.
- If the PR addresses a tracked issue, add a comment on the issue linking back
  ("Addressed in PR #NNN") so the two stay discoverable from either direction.
- See `git-workflow.md §Label Workflow` for the `PR pending` label rule (issue only, never the PR).
