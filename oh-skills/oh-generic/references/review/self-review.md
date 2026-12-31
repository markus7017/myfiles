# Self-Review of Your Own PR

<!-- KEYWORDS: self review, pre-push review, own PR, author bias, missed findings, review escaped, why did review not catch, mutation check, merge-base diff, checklist execution -->

**Trigger:** before pushing a branch that will go to a human reviewer, and before replying
"changes applied" to a review round.

This is not the same act as reviewing someone else's diff. There, the code is unfamiliar and every
line has to justify itself. Here, you wrote it, and you will read the diff as the code you *meant*
to write — the missing line, the case you never considered, and the assumption you made while
writing are all invisible on re-reading. The profiles in this directory (`binding-small/standard/
large.md`) assume the unfamiliar-code posture. The rules below exist because that posture doesn't
survive contact with your own work.

Every item below comes from a real escape — a defect a maintainer found in a PR that had already
been self-reviewed.

---

## 1. Execute the checks; don't reason about them

The single largest source of escapes. The checklists in `binding-ci-checks.md` and
`binding-premerge.md` already named several defects that later reached the reviewer — "0 compiler
warnings in production source" was on the list, and the warnings were sitting in the build output
unread, because the build was judged by `BUILD SUCCESS` and the test count.

**Rule:** for each check that has a command, run the command and read its output. A check you
satisfied by thinking about the code is not done. When reporting a self-review, be able to name the
command behind every ✅ — if you can't, the item is unchecked, not passed.

Corollary: grep the build for the *warning text*, not for the build verdict. In this repo the
eclipse compiler prints null-analysis findings without failing the build.

## 2. Review the whole merge-base diff, not the last commit

On a branch that grows over several sessions, self-review tends to re-examine only what changed
since the last review. Defects then live permanently in the first commit — the file placed in the
wrong XML, the participant registered without a rationale, the DTO carrying logic — because they
were reviewed once, early, when the shape of the feature was still uncertain, and never again.

**Rule:** `git diff $(git merge-base upstream/main HEAD)...HEAD` is the review scope, every round.
Re-read commit 1 after commit 8 exists; the later commits change what "correct" means for it.

## 3. Derive the checks from the feature's invariants, not from the diff's lines

Reading the diff top-to-bottom finds only defects that are visible *in* a line. The expensive class
— a missing write, an unconsidered concurrent path, an event that reaches the wrong instance — is
absent from the diff by construction. Before reading the diff, write down what must be true of this
feature and then go looking for each:

- **State ownership** — which field holds this value, who writes it, who reads it, on which thread?
  (`openhab-base.md §4`, `patterns-state.md §22`)
- **Both directions of every path** — if a value can arrive by event *and* by poll, check both, and
  check the transition between them.
- **Instance identity** — if the device can have more than one of something, does the code
  distinguish them? (`§23`)
- **The device's own contract** — what does the vendor API actually say this field means? Read the
  API docs for every new field before deciding how to interpret it. An assumption that survived
  manual testing on one device is still an assumption.
- **Failure/absence** — what happens when the field is missing, the list is empty, the config was
  never fetched?
- **Value over time** — what resets this value, which events trigger that reset, and what does the
  linked Item show afterwards? Items keep their last state, and an event can record a value and then
  trigger the reset that wipes it. (`patterns-model.md §31`)

## 4. Verify the tests fail against the unfixed code

A regression test written after the fix, from the same mental model as the fix, frequently asserts
something that was already true. The test then passes green forever and protects nothing.

**Rule:** for every test added for a bug fix, temporarily revert the fix (keep a copy of the file),
confirm the test **fails**, restore. If it still passes, the test is testing the wrong thing.

Read existing assertions as claims as well. A test named "skips X when unset" written alongside the
code documents the author's assumption, so it can't be evidence that the assumption is right.

Applies equally to the tests already on the branch: a suite of 15 parsing tests can give complete
confidence while covering zero behaviour. Ask what the existing tests actually exercise — parsing,
or the handler the bug lives in?

## 5. Apply the project's own conventions to new code

Conventions get applied to the code you edit and skipped on the code you create, because a new file
has no surrounding context to imitate. Before pushing, for each **new** file and each new
declaration, find its nearest sibling in the project and check placement and shape against it:
does a Gen2 thing type belong in the Gen2 XML? does this class name imply "data only"? does a new
class have the class-level author header? is a helper in the util class rather than the DTO?

## 6. Predict the reviewer's finding

For each change, ask what a maintainer who has reviewed this binding for years would object to. A
maintainer who has objected to the same thing twice in one PR will object a third time — after
fixing an instance of a class of finding, sweep the branch for the rest of that class instead of
fixing only the flagged line.

## 7. Verify every thread you marked resolved

Marking a thread resolved is a claim that the change is in the tree. A resolved thread that the
reviewer reopens with "still not fixed" — twice, three times, for a one-character change — costs
more than the defect ever did, because after that the reviewer re-checks everything you claim.

**Rule:** before replying to a review round, walk the reviewer's threads and grep the file at each
path for the requested change (`mechanical-checks.md §10`). Resolve only what the working tree
proves. When you deliberately did not apply a suggestion, say so in the thread instead of resolving
it silently.

## 8. A fix round has to close the finding, not narrow it

The second-largest source of extra rounds: the fix addresses the example in the reviewer's comment
rather than the invariant behind it. A race is answered by making one field `volatile`; a missing
dispatch is added at the one site the reviewer named; a null guard is added at the flagged line and
not at the three siblings.

**Rule:** for each finding, restate the invariant it violates in one sentence, then find every place
that invariant is at risk (`patterns-model.md §24`, `§20`) and fix the class. If you fix only part of
it, say which part and why — a reviewer who has to re-find the rest reads it as the fix not having
been understood.

Corollary: a fix that changes a nullability or ownership assumption invalidates code that depended
on the old one. After making a collaborator non-null, the now-dead null branches are compiler
warnings, not leftovers to tidy later — run `mechanical-checks.md §7` after every fix round, not
only before the first push.

## 9. Keep the branch to its own subject

A PR that carries unrelated hunks in shared files (README, i18n properties, test device lists)
invites the reviewer to ask whether the rebase went wrong, and that question stalls the whole
review regardless of the answer. Run `mechanical-checks.md §9` and be able to attribute every hunk
in a shared file to this PR's subject.

---

## 10. Get a second view on large changes

For a new binding or more than about 800 changed lines, let a fresh session or another model review the branch, with only the diff, the issue and the rules, not the history of how it was built.
Starting agents or paid reviews needs the user's OK.
Treat the results as in `patterns-state.md §21`.

## When findings still escape

Do a post-mortem on the escaped finding, not on the fix: for each item the reviewer found, name
which rule above would have caught it, and if none would have, add one. A rule that already existed
and wasn't run is a §1 failure, not a missing rule — don't respond to it by writing the rule again.

**Severity:** an escape that maps to an existing, unexecuted check costs a full review round-trip
and the reviewer's trust; treat it as `MAJOR` process feedback even when the underlying code defect
was `MINOR`.
