# Binding CI Checks

<!-- KEYWORDS: Spotless, spotless:apply, Google Java Format, markdownlint, MD012, MD056, compiler warnings, @NonNullByDefault, @Nullable, @author test, camelCase test, PMD, AvoidThrowingRawExceptionTypes, SUPPORTED_THING_TYPES, SAT, i18n completeness, redundant import, JDT warning -->

Run after collecting review findings. These are CI-enforced — they WILL block the PR.

---

## Formatting

```bash
mvn spotless:apply -pl :<binding-module>
mvn clean install -pl :<binding-module> -DskipTests -DskipChecks -Dmarkdownlint.skip=true
```

**Check for:**
- `[ERROR] Run 'mvn spotless:apply' to fix` — formatting violation (BLOCKER)
- Trailing whitespace or Windows line endings in new files
- After `spotless:apply`, verify no files were unexpectedly modified (run `git diff` to check scope)

**Markdown (MD012, MD056):**
- `MD012` — consecutive blank lines (most common around `---` dividers)
- `MD056` — table row column count mismatch (every row must equal the header column count)
- Run markdownlint standalone on modified `.md` files:
  ```bash
  npx markdownlint-cli2 "path/to/file.md" --config .github/markdownlint.yaml
  ```

---

## Compiler Warnings

Run full build with warning output:
```bash
mvn clean install -pl :<binding-module> 2>&1 | grep '\[WARNING\]' | grep -v '\[WARNING\] No artifact' | grep -v '\[WARNING\] Checksum'
```

`BUILD SUCCESS` is not the check — the eclipse compiler prints null-analysis findings at `[INFO]` level in this
repo, so a grep for `BUILD`/`Tests run` sees nothing. Grep the compile output for the warning text itself, and
compare against the merge base rather than reading the count in isolation: a bundle usually carries a few
pre-existing warnings, and what matters is whether the PR added any.

```bash
# capture the baseline, then the branch, and diff the two lists
git switch --detach $(git merge-base upstream/main HEAD) && mvn -o clean compile -pl :<mod> 2>&1 | grep -E 'Unsafe|Null pointer|never read' | sort > /tmp/warn-base.txt
git switch - && mvn -o clean compile -pl :<mod> 2>&1 | grep -E 'Unsafe|Null pointer|never read' | sort > /tmp/warn-head.txt
diff /tmp/warn-base.txt /tmp/warn-head.txt
```

**Red-flag patterns (must fix):**
- `Unsafe interpretation of method return type as @NonNull` on non-Mockito code
- `Unsafe null type conversion (type annotations)` — typically a value from an unannotated library API assigned to
  a local/field inside `@NonNullByDefault` code. Fix by not holding the un-annotated type: call the library method
  inline where the result is used, or pick an API that returns a concrete type (e.g. `JsonParser.parseReader(in)`
  instead of caching `gson.getAdapter(JsonElement.class)`). `@SuppressWarnings("null")` is rejected by reviewers.
- `Null pointer access: The variable X can only be null at this location`
- `Illegal redefinition of parameter` when overriding an unannotated library interface inside `@NonNullByDefault`
  code — annotate that one method `@NonNullByDefault({})`; the exemption also covers classes declared in its body.
- `The field X is never read` (unused field/assignment)
- Any warning in production source files (not test files) — these indicate real null-safety gaps

**Acceptable warnings (do not fix):**
- Mockito `Unsafe interpretation` in test classes (suppress with `@SuppressWarnings({ "null" })` at class level)
- Javadoc `{@link}` import "never used" — JDT false positive, keep the import

**WARNING-level `Potential null pointer access` in test files IS in scope to fix**, same as the
production-file red-flags above — it's a real gap (a field/local the JDT can prove nullable at that
point), just one the compiler downgrades because it's test code, not INFO-level Mockito return-type
noise. Fix it the same way as production code (extract to local, `Objects.requireNonNull`, or
restructure); don't leave it because "it's only a test." A full PR review checks for and fixes these
alongside production-file warnings — confirmed 2026-09 on `shelly_plus_pro_dimmer` (10 WARNING-level
sites across 3 test files, all pre-existing-pattern fixes, zero regressions). If the fix needs to
land in a specific historical commit rather than a loose fixup, see
`git-workflow.md §Fold-Into-Originating-Commit`.

---

## Test Quality

**Check:**
- Every test class has a class-level `/** ... @author ... - Initial contribution */` block, same as production code
  (an earlier version of this file claimed the opposite — that was wrong; verified against the existing test classes)
- No other comments or Javadoc inside test files — the test name and the assertions carry the intent
- All test method names: camelCase only (no underscores)
- `RuntimeException` not thrown in tests — use `AssertionError` or `throws Exception`
- `assertNotNull` present after every `gson.fromJson()` call before field access
- New channels/features introduced in this PR have at least one unit test covering their creation or update path
- No two test methods with identical bodies (`awk`/hash the method bodies; delete the duplicate rather than renaming it)
- Negative assertions name the channel/argument they protect — no `never().updateChannel(any(), any(), any())`-style blanket negatives (they break on the next legitimate push and get deleted instead of tightened)
- Push/notification consumers have at least one test with a minimal (one-field) payload — fixtures that set every field to a default hide the partial-payload NPE class
- Test setup does not repeat what the constructor/init path already sets (redundant `profile.flag = true` hides an init bug)

**Quick grep for violations:**
```bash
# Find test methods with underscores
grep -rn "void [a-z][a-zA-Z]*_" src/test/

# Every test class must appear here — a new test file missing from the list has no @author header
grep -rLn "@author" src/test/ --include='*.java'

# Find RuntimeException in tests
grep -rn "throw new RuntimeException" src/test/
```

---

## i18n Completeness

**Check:**
- Every new `<thing-type>`, `<channel-type>`, `<channel-group-type>` in XML has a matching `label` and `description` entry in the EN `.properties` file
- No `@text/...` in XML attributes — inline text only
- Non-EN files (e.g. `*_de.properties`) are NOT modified

```bash
# Find @text references in XML (should return empty)
grep -rn '@text/' src/main/resources/OH-INF/
```

---

## Scope Hygiene

**Check:**
```bash
git diff upstream/main HEAD --name-only
```

- Every file in the diff must be intentional to this PR's topic
- No Javadoc-only changes to files not otherwise modified (`{@link}` import additions/removals with no other change)
- No reformatted-only hunks unrelated to the PR (Spotless must have been run before the first commit)

---

## Severity

| Finding | Severity |
|---|---|
| Spotless formatting error (build fails) | BLOCKER |
| Markdownlint violation in committed `.md` file | MAJOR |
| Non-EN language file modified | BLOCKER |
| Missing `@author` Javadoc on a new test class | MINOR |
| Underscore in test method name | MINOR |
| Compiler warning in production source | MAJOR |
| Missing i18n entry (build fails) | BLOCKER |
| Out-of-scope file in diff | MINOR |
