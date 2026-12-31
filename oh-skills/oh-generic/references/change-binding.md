# Changing an Existing Binding

<!-- KEYWORDS: bug fix, feature, definition of done, incremental refactor, big-bang refactor, file size limit, maintenance -->

## Definition of Done (any change, any size)

Before considering a change (bug fix, feature, or new binding) finished:

- [ ] `mvn spotless:apply` run, `mvn clean install` clean (no compiler warnings, no PMD/checkstyle/
      SpotBugs findings, all tests passing) — see `topics/build.md §Build`.
- [ ] New/changed public behavior has test coverage (`topics/tests.md §Test Conventions`).
- [ ] `@Nullable` correctness: DTO/config fields that may be absent are annotated, and access sites
      either null-check explicitly (when the null matters for control flow) or use a null-guard
      helper with a sensible default (when it's a cosmetic fallback). Never silently swallow a null
      that should have surfaced a malformed response.
- [ ] Crisp Javadoc on classes, non-trivial public methods, and non-obvious private methods/fields —
      the *why*, not a restatement of the method name. Skip Javadoc on anything self-evident.
- [ ] No class file has grown past roughly 1000 lines; split by responsibility before that happens.
- [ ] README (and DEVELOPER.md, if present) updated for any thing/channel/config model change.
- [ ] Thread safety reviewed **only** where state genuinely crosses threads (scheduler callbacks,
      discovery vs. handler lifecycle, dispose racing in-flight work) — see §Maintenance Mode below.

## Maintenance Mode: Incremental Refactoring, Not Big-Bang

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
