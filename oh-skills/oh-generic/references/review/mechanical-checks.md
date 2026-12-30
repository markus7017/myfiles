# Mechanical Review Checks — Run, Don't Reason

<!-- KEYWORDS: mechanical checks, greppable review, i18n key integrity, @text placeholder, indexed label mismatch, capability flag census, suppression scan, compiler warnings, scope hygiene, resolved thread verification, executable checklist -->

Most escaped findings in review history map to a rule that already existed and was satisfied by
thinking rather than by running something (`self-review.md §1`). The checks below exist to remove
that option: each is a command that produces output, and a check without its output is unchecked.

Run the whole battery before pushing a branch that will go to a human reviewer, and again before
replying "changes applied". It takes under a minute; each item below has caught a real finding.

Paths assume an openHAB binding module; adjust `src/main/resources/OH-INF` and the module name.

---

## 1. i18n key referential integrity

Every `@text/<key>` referenced from XML must exist in the default properties file. A case-only
mismatch (`enableLora` vs `enableLoRa`) renders the raw key in the UI and is invisible in review.

```bash
grep -rhoE '@text/[A-Za-z0-9_.\-]+' src/main/resources/OH-INF | sed 's|@text/||' | sort -u > /tmp/keys.used
grep -oE '^[A-Za-z0-9_.\-]+[[:space:]]*=' src/main/resources/OH-INF/i18n/<binding>.properties \
  | sed 's/[[:space:]]*=$//' | sort -u > /tmp/keys.def
comm -23 /tmp/keys.used /tmp/keys.def        # referenced but undefined — must be empty
```

## 2. Every channel type has a label in properties

Catches a new channel type whose i18n entry was never added.

```bash
grep -hoE '<channel-type[^>]*id="[^"]+"' src/main/resources/OH-INF/thing/*.xml \
  | sed -E 's/.*id="([^"]+)".*/channel-type.<binding>.\1.label/' | sort -u > /tmp/ct.exp
grep -oE '^[A-Za-z0-9_.\-]+' src/main/resources/OH-INF/i18n/<binding>.properties | sort -u > /tmp/ct.def
comm -23 /tmp/ct.exp /tmp/ct.def              # must be empty
```

## 3. No `@text/` placeholders where literal text belongs

openHAB expects the XML to carry the readable fallback; the properties file carries the
translation. Reviewers ask for this every time it appears.

```bash
grep -rn '@text/' src/main/resources/OH-INF/thing/
```

## 4. Indexed label/description keys match their element index

Blocks duplicated per index are where a stale index survives (`channel-group id="light5"` carrying
`...rgbw2Channel4.label`). Flags any element whose id ends in digits referencing a `@text` key whose
name ends in different digits.

```bash
cat > /tmp/idxchk.awk <<'AWK'
function tail(s,   t) { t = s; if (match(t, /[0-9]+$/)) return substr(t, RSTART, RLENGTH); return "" }
/id="[^"]*"/ { if (match($0, /id="[^"]*"/)) cur = substr($0, RSTART+4, RLENGTH-5) }
/@text\/[A-Za-z0-9_.\-]+/ {
  if (match($0, /@text\/[A-Za-z0-9_.\-]+/)) {
    key = substr($0, RSTART+6, RLENGTH-6); n = split(key, p, "."); name = p[n-1]
    ci = tail(cur); ki = tail(name)
    if (ci != "" && ki != "" && ci != ki)
      printf "%s:%d  id=\"%s\" -> %s  (index %s vs %s)\n", FILENAME, NR, cur, name, ci, ki
  }
}
AWK
awk -f /tmp/idxchk.awk src/main/resources/OH-INF/thing/*.xml
```

## 5. Capability-flag registration census (`patterns-model.md §24`)

Compare the new flag's site count against the sibling flag it mirrors. A large gap is the list of
places the new variant was never registered.

```bash
grep -rno 'profile\.is[A-Z][A-Za-z]*' src/main/java | sed 's/.*://' | sort | uniq -c | sort -rn
grep -rn 'profile\.<newFlag>' src/main/java        # visit every site of the sibling, not just these
```

## 6. Warning suppressions in production source

A suppression added in the PR is almost always a null-analysis finding hidden rather than fixed.

```bash
git diff $(git merge-base upstream/main HEAD)...HEAD -- src/main/java | grep -n '^+.*@SuppressWarnings'
```

## 7. Compiler warnings — read the text, not the verdict

The Eclipse compiler prints null-analysis findings without failing the build.

```bash
mvn -o clean install -pl :<module> 2>&1 | tee /tmp/build.log
grep -nE 'WARNING|potential null|Null (comparison|type mismatch)|dead code' /tmp/build.log
```

## 8. Formatting and markdown

```bash
mvn spotless:check -pl :<module>      # or spotless:apply before committing
mvn -pl :<module> -Dmarkdownlint.skip=false install
```

## 9. Scope hygiene — the diff contains only this PR's subject

Rebases pull unrelated hunks into shared files (README, properties). Reviewers read that as a
broken rebase and stop reviewing.

```bash
git diff $(git merge-base upstream/main HEAD)...HEAD --stat
git diff $(git merge-base upstream/main HEAD)...HEAD -- README.md src/main/resources/OH-INF/i18n/
```

For each hunk in a shared file, be able to say which part of this PR it belongs to. If you cannot,
it does not belong in the branch.

## 10. Resolved threads actually resolved (`self-review.md §7`)

Before replying to a review round, verify each thread you marked resolved against the working tree.

```bash
gh api "repos/<owner>/<repo>/pulls/<N>/comments?per_page=100" --paginate \
  --jq '.[] | select(.user.login != "<you>") | "\(.user.login) \(.path):\(.line // .original_line)  \(.body[0:160])"'
```

Then grep the file at each path for the requested change. A thread reopened by the reviewer with
"still not fixed" costs more trust than the original defect did.

## 11. Test reachability of every new branch

For each new conditional branch added in the PR, confirm a test actually enters it — temporarily
invert or remove the branch and confirm a test turns red (`self-review.md §4`). A test that sets up
only the fallback path passes identically against the new code and the old.

## 12. Publish guards without a reset path (`patterns-model.md §31`)

List every guarded channel publish the PR adds, then give each hit one sentence on why the value can
never become unset after being set. Without that sentence, it publishes `UNDEF` in the other branch.

```bash
git diff $(git merge-base upstream/main HEAD)...HEAD -- '*.java' \
  | grep -E -A2 '^\+\s*if \(.*(!= null|> 0|!.*isEmpty\(\))' | grep -E -B2 'updateChannel|updateState'
```

Then list what the reset path clears, and read each caller, so the triggers come from the code.

```bash
grep -n 'resetStats\|cache.clear\|= new .*Stats' -r src/main/java   # adjust to the binding's reset points
```

---

## Reporting

When reporting a self-review or answering "did you check X", name the command and paste or
summarise its output. `✅` without a command behind it is the failure mode this file exists to
prevent.

## 13. Fallbacks introduced by a null-safety conversion (`patterns-model.md §32`)

List the lines the PR adds that turn a missing field into a default, then compare each one with
the base line it replaced. A hit is a finding unless the base already had the same fallback, or
you can name why "missing" and the default mean the same thing at the point where it is used.

```bash
git diff $(git merge-base upstream/main HEAD)...HEAD -- '*.java' ':!**/dto/**' ':!**/*DTO.java' \
  | grep -E '^\+.*(get(Integer|Double|Long|Bool|String)\(|!= null \? [^:]+ : |== null;)'
```

Check especially the setters that overwrite another source's value (status codes, cached state),
and `assumed`/`missing` flags derived from a parent object instead of the field itself.
A base line that dereferenced the field directly (and so threw an NPE) is not "the same
fallback": if the new default reaches a channel, possibly through a mapper such as a signal-level
or enum mapping, it is a finding.
