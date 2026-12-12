# openHAB Binding — Base Review Rules

<!-- KEYWORDS: OSGi lifecycle, @Activate, @Deactivate, @Modified, channel model, updateChannel, updateState, breaking change, thread safety, volatile, synchronized, network resilience, timeout, NPE, null safety, @NonNullByDefault, @Nullable, partial payload, push path NPE, sibling parity, command mode matrix, override completeness, unit trace, item-type vs state, request validity, required parameters, shared flag regression, behaviour change gate, automated finding verification, ultra review false positive, CONFIRMED, PLAUSIBLE, reviewer history cross-check, PR comment history, SHA anchor, gh api pulls comments, value lifecycle, reset, stale Item state, UNDEF on reset, counter wiped by re-initialization -->

These rules apply to **every** openHAB binding review regardless of profile.

---

## 1. OSGi Lifecycle

**Check:**
- `@Activate` must not make outbound network calls. Network setup belongs in `initialize()` / `startScan()` or deferred jobs.
- `@Deactivate` must cancel all scheduled jobs and close all network connections before returning. Leaving a dangling timer or socket causes state pollution in the next bundle activation.
- `@Modified` callbacks must update runtime config in-place and invalidate downstream state that depends on it. If a binding reconstructs the full connection on `@Modified`, verify it also tears down the old one first.
- No state held in static fields that survive bundle reload unless explicitly documented as intentional.

**Severity:** `BLOCKER` if `@Deactivate` leaks threads/sockets; `MAJOR` if `@Modified` ignores the new config.

---

## 2. Channel Model

**Check:**
- All state writes route through the binding's cache/dedup layer — not `updateState()` directly.
- No channel write of a default/zero value when the source field is `null`. Writes must be conditional: only when the value is actually present.
- New channels added in this PR must have: (a) a constant in the constants file, (b) a channel definition, (c) an i18n entry, (d) a thing-type XML entry (static) or a channel factory call (dynamic).
- Removed or renamed channels need a `## Breaking changes` section in the PR body and a migration note (re-discovery required).

**Severity:** `MAJOR` for unconditional null-field writes; `BLOCKER` for channel rename without migration docs.

---

## 3. Null Safety

**Check:**
- Every field that may be null is annotated `@Nullable`.
- No direct dereference of a `@Nullable` field without a null check.
- Boxed DTO fields (`Boolean`, `Double`, `Integer`) must never be auto-unboxed before checking for null.
- Compound conditions guard mutable fields with locals — see `conventions.md §Common Pitfalls`.
- Ternary expressions on nullable types extracted to locals before use.
- Qualified nested-type `@Nullable` placed before the simple name, not before the qualifier.

**Severity:** `BLOCKER` for unconditional dereference of a nullable that reaches a real null in production; `MAJOR` for patterns that JDT flags as warnings (they signal real risk even if currently safe).

---

## 4. Thread Safety

**Check:**
- Any field written in a callback thread (WebSocket, CoAP, HTTP response) and read in the scheduler/timer thread must be `volatile` or guarded by `synchronized`.
- Shared maps and collections must be guarded. A new field added to a class that has existing `synchronized` methods must also be accessed under that lock.
- No long-held locks that include network I/O or blocking calls.
- No new `static` mutable fields unless they are `volatile` or otherwise safe.

**Severity:** `MAJOR` for missing `volatile` on a callback-written field; `BLOCKER` for unguarded shared map writes.

---

## 5. Network Resilience

**Check:**
- Every network call must handle timeout exceptions and translate them to a binding-appropriate error state (OFFLINE with a status detail), not a log + silently-continue.
- Retry logic must have a finite bound or exponential back-off. Unbounded tight-loop retries on error are a BLOCKER.
- NPE guards on API response data: device APIs return optional fields; code must handle `null` on any field it did not get from a test stub.
- **Never `Thread.sleep()` to delay a retry** — not on event/callback threads, and not on the poll or
  command thread either: those are shared with every other thing on the same scheduler, so blocking
  one stalls all of them. Delay a retry by rescheduling it (the binding's own poll job, `scheduler.schedule()`,
  or an equivalent bounded async mechanism) instead of parking the calling thread.
- **"Fix this" about an already caught-and-logged exception isn't necessarily "log it more quietly."**
  Check first whether the caught exception represents a fixable root cause — a request that's timing
  out for a reason, a response that's malformed for a reason — before assuming the user just wants
  the noise reduced.

**Severity:** `BLOCKER` for unbounded retry loops or unhandled NPE on a common API path; `MAJOR` for missing timeout handling or a `Thread.sleep()`-based retry delay.

---

## 6. Breaking Change Detection

Run this check on every PR:

```bash
git diff <base>...HEAD -- '**/channels.xml' '**/thing-types.xml' '**/channel-types.xml'
```

If any of the following appear in the diff: channel ID rename, channel type change, channel group rename, channel removal — this is a breaking change. Verify the PR body has:

- `## Breaking changes` section with before/after table
- Re-discovery note: `**You need to delete and re-discover Things and adapt your rules.**`
- Dedicated issue with `(potentially) not backward compatible` label
- Label set on the PR

**Severity:** `BLOCKER` if breaking change is undocumented.

---

## 7. i18n Completeness

**Check:**
- Every new `<thing-type>`, `<channel-group-type>`, `<channel-type>` has matching label + description in the EN `.properties` file.
- No `@text/...` references in XML — inline text only.
- Non-EN files are NOT modified.

**Severity:** `MAJOR` for missing label/description (fails build); `BLOCKER` if a non-EN file is modified (Crowdin conflict).

---

## 8. Channel Creation Audit

**Check:**
- For every `addChannel(thing, channels, condition, group, channelId)` in the diff: verify the condition matches the actual device capability.
- Cross-check the condition against DTO field comments (`// Gen2 only`, `// Gen4`, `@Nullable`, missing `@SerializedName`). A field annotated `// Gen2 only` is never populated on Gen1 devices — a channel gated only on a generation flag will be permanently UNDEF on the older generation.
- Flag any unconditional (`true`) or generation-flag-gated condition where the DTO field may never be populated for that device class.
- Flag phantom channels: created unconditionally (or via a generation flag alone) but whose corresponding update site is data-driven (`if (field != null)`). If the update site never writes when the field is null, the creation condition must be equally restrictive.

**Severity:** `MAJOR` for a channel that will be permanently UNDEF in normal device use; `BLOCKER` if the phantom channel overwrites a persisted state without ever receiving real data.

---

## 9. Label/Description Quality Audit

**Check:**
- Every channel description must include the unit (W, kWh, Wh, A, V, Hz, VA, VAR, etc.). A description such as "Current power" with no unit stated is incomplete.
- Flag "Accumulated" in a description when the value is an instantaneous sum (not a time-integral). Use "Total instantaneous … across all meters" instead.
- Flag descriptions that mention firmware reset behavior (e.g. "might reset on restart") without specifying which device generation this applies to.
- Flag missing sign-convention explanation for signed quantities (power factor range, reactive power sign).
- Label must be 3–5 words and must not include a unit suffix (units belong in the channel-type `<dimension>` / `<unit>` metadata, not the label).
- The `<state pattern="...">` decimal precision (e.g. `%.1f`) must match the precision the value is
  actually rounded/stored to on the code side before being written to the channel (whatever rounding
  mechanism the binding uses — a shared digits constant/helper, explicit `setScale`, etc.), which in
  turn should trace back to the real resolution of the underlying API/protocol field the value comes
  from. All three — stored precision, display pattern, and source-data resolution — must agree.
  Whenever any one changes, re-check the other two rather than assuming they still line up.
- `<category>` and `<tags>` must match the channel's actual semantic domain. Cross-check against
  sibling channel-types in the same file; for a genuinely new domain with no in-binding sibling,
  cross-check against a directly comparable binding that already models the same kind of
  sensor/actuator rather than guessing or omitting them.
- Whenever a channel-type's label or description is edited in the XML `channel-type` block, the
  matching EN-only `.properties` i18n entry for that same `channel-type` id must be updated to match
  — they are two independent copies of the same text (the i18n key overrides the XML default at
  runtime), so editing only one leaves stale/contradictory text visible to the user even though the
  build stays green. §7 only checks that the key *exists*, not that its content still agrees with
  the XML — this is a distinct check, run it every time either side is touched.

**Severity:** `MINOR` for missing unit in description or oversimplified label; `MAJOR` if a sign-convention omission causes incorrect interpretation of a negative value (e.g. power factor, reactive power), if a display pattern's precision silently disagrees with the source-data resolution (misleads the user into thinking the device is more/less precise than it is), or if the XML and `.properties` text for the same channel-type have drifted apart (whichever the user actually sees is now wrong or stale).

---

## 10. Markdown Formatting (MUST — non-negotiable)

Applies to every `.md` file touched by the PR (README, doc/*.md). This is a MUST, not a suggestion: never present a `.md` edit as done without having verified it against every point below. "I edited the paragraph" is not the same as "I verified one-sentence-per-line and table alignment on the result" — a partial edit that only touches a fragment of a paragraph or table row is the most common way this rule gets silently violated (e.g. merging a two-line note into one bullet during an unrelated edit).

**Check (every one, every time a `.md` file is touched, not just in the lines you directly edited but in the surrounding paragraph/table you touched):**
- One sentence per line — never wrap a paragraph into hard-broken multi-sentence lines, never put two sentences on one line. This includes list items/bullets: a bullet with two sentences must become two bullets or the second sentence moved to its own line.
- Within one table, every row has the same total width; each column has the same width in all rows (pad with spaces). Verify this programmatically (script or careful visual check of pipe alignment), not by eye only — misalignment by 1-2 spaces is easy to miss.
- Table header separator row matches the column widths.
- Run `markdownlint-cli2` with the repo config before commit; the build enforces it (`frontend-maven-plugin` markdownlint goal). markdownlint does NOT catch one-sentence-per-line or table column-width violations — those require a separate manual/scripted check every time, they are not covered by the automated linter.

**Severity:** `MAJOR` if violated in a file this PR touches — always fix before commit, do not defer as "MINOR/cosmetic." CI fails on markdownlint errors, but the one-sentence-per-line and column-alignment rules can pass markdownlint while still being wrong — verify both independently.

---

## 11. Hardening Requests (STRICT)

When the user asks to "harden" code or make changes backward compatible:

**Rules:**
- Work in small, verifiable steps; re-read the surrounding code before each edit — hardening edits touch mature code paths where regressions are expensive.
- After the changes, ALWAYS run the full compile and check for new compiler/SAT/JDT null-analysis warnings — not only test failures. `mvn install` output must be scanned for `WARNING`/`[WARN]` deltas in the touched files.
- Fix every new warning introduced by the change before committing; do not leave "cosmetic" warnings behind.
- Verify old behavior is preserved: units, channel ids, group names, persisted-state compatibility (no orphan links, no channel-type-not-found on upgraded Things).

**Severity:** treat any new compiler/SAT warning introduced by a hardening change as `MAJOR`.

---

## 12. Comment Style (STRICT — never violate when writing code)

**Never create decorative separator or section-banner comments**, e.g.:

```java
// ── DTO parsing ───────────────────────────────
// ── Getters ──────────────────────────────────
// ==== helpers ====
// ---------- section ----------
```

Reviewers flag and reject these; they add zero information and pollute diffs.
If a class needs section markers, it is too large — split it instead.
Test method names must be camelCase without underscores (SAT MethodName check flags `foo_bar_baz()`).

**Never reference a specific PR/issue number, build, or test-history detail in a code comment**
(e.g. "PR #20805", "interim test builds already stamped...", "as discussed in review"). That
context belongs in the commit message and PR description, not in code that outlives the PR.

**Comments must earn their line.** Before writing one, ask: would a competent reviewer already
know this from reading the surrounding code? If yes, don't write it — restating what a rename,
an if/else, or an obvious guard already shows is cosmetic noise, not documentation. Only write a
comment for a genuinely non-obvious WHY (a hidden invariant, a firmware/API quirk, a workaround
for a specific bug class). Keep it to the minimum needed to convey that WHY — no multi-sentence
narration, no restating the rule's own history.

**Line style: `//` for one line, `/* */` for more than one.** A comment that needs more than one
line reads as a block, not as a stack of trailing remarks — use `/* ... */` (or `/**\n * ...\n */`
for the multi-line body) once the WHY doesn't fit on one line. Don't let that become an excuse to
write more: a comment that still runs 4+ lines inside `/* */` is almost always restating the code
or narrating history that belongs in the commit message — cut it back to the one or two sentences
that carry the actual invariant, and drop the rest instead of reformatting it as a block.

**Severity:** `MINOR`, but always remove before commit.

---

## 13. Pre-Push Self-Review — Foreseeable AI-Reviewer Findings

Before pushing any commit that adds a new channel, new dispatch branch, or new device-capability
flag, run this checklist so an AI reviewer (Copilot, etc.) doesn't have to catch it later. Every
item below is a real finding class seen in practice, not a hypothetical.

**Check:**
1. Every new `updateChannel()`/state-write call inside a method with an aggregate `boolean
   updated`/`*Updated` return value is OR'd into that return — grep the method's existing
   `updated |=` lines and match the style; a bare statement that skips the aggregate silently
   breaks any "did anything change" logic (e.g. `lastUpdate` refresh) downstream.
2. Every new dispatch branch on a capability flag (`hasX`/`isX`) is ordered most-specific-first,
   and checked against every real device/thing-type in that flag's group for an overlapping
   second flag — don't assume a group name implies mutual exclusivity with another flag.
3. Every new branch/flag combination that can co-occur on a real device has an explicit test case,
   not just the "pure" single-flag case.
4. Any comment or description claiming a device/group is "standalone", "no relay", etc. is checked
   against the actual device list for every member of that group, not just the primary example.
5. Any label/description (i18n + XML fallback) reused across more than one group/context is worded
   generically for all call sites that reference it, not just the first one written.
6. Any doc claim (README, PR body) about a new feature's availability states its actual gating
   precondition in code, rather than the common case.
7. Any new field's generation/version lifecycle (old vs new hardware/firmware/API revision) is
   checked against the DTO's own comments/annotations before writing the creation-gate condition.
8. Migration/schema-version code only stamps the new version when something actually changed
   (`if (updated)`), never unconditionally.
9. Any new capability-group constant is cross-checked against the project's device/thing-type
   registry for the full member list before trusting an assumption about what it excludes.

**Severity:** `MINOR` individually if caught pre-push (that's the point — cheaper than a review
round-trip); treat as the same severity as the underlying rule it maps to (§1–§9 above) if it
reaches review undetected.

---

## 14. Push-Path Partial-Payload Audit

Event/push updates (WebSocket notifications, CoAP/CoIoT, MQTT deltas) usually carry only the fields
that changed, while the poll path returns the full object. Any consumer written against the full
object and then reused for the push path is a candidate NPE.

**Check:**
- List every DTO consumed by both the poll and the push path. For each field, ask: can the push
  omit it? If yes, find every unboxing consumer (`getInteger(x)`, `x.intValue()`, assignment to a
  primitive, passing to an `int` parameter) and confirm a null guard or an early return exists.
- Prefer one early `return` at the top of the consumer ("nothing to push") over sprinkling
  per-field guards — it keeps the "did anything change" return value honest.
- Check what catches an exception escaping the push handler. A socket/reader loop that only
  catches the binding's own exception types lets a `NullPointerException` kill the connection
  thread, which turns a missing guard into a silent Thing OFFLINE.
- Check the tests: fixtures that populate every field with a default (`white = 0`) hide exactly
  this class. Require at least one test per push consumer with a minimal payload (one field set).

**Severity:** `BLOCKER` when the push is a normal runtime event (every state change from the
device app); `MAJOR` when it needs an unusual trigger.

---

## 15. Sibling-Path Parity

Bindings implement the same lifecycle for several device families (relays vs. lights vs. sensors,
Gen1 vs. Gen2). A guard that one family has and its sibling lacks is a bug in the sibling far more
often than a deliberate difference.

**Check:**
- For every new or changed method that has a sibling for another family (`fillXSettings` /
  `updateXStatus`, `applyXStatus`), read the sibling side by side and diff the guards, not the
  logic: null checks, "only create when missing" conditions, early returns, aggregate `updated`
  handling.
- Grep for the pattern being introduced (e.g. `profile.status.<field> = new`) across the class and
  verify each occurrence is guarded the same way. Overwriting persisted status on every profile
  refresh is a typical miss: it blanks the last-known state, and the next partial push then
  publishes zeros/OFF for the fields it didn't carry.
- When you find a difference, ask which side is right; the older, longer-lived sibling usually
  encodes a lesson.

**Severity:** `MAJOR` when the missing guard affects a normal refresh/re-init path; `MINOR` when
it needs an unusual trigger.

---

## 16. Command × Mode Matrix

Devices with runtime modes (color/white, relay/roller, heating/cooling, day/night) accept every
command channel in every mode — the question is what happens. "Silently ignored" is a bug, not a
safe default, because the user sees the item change and the device do nothing.

**Check:**
- Write the matrix: rows = command channels (including the colour picker's HSB/percent/increase
  variants), columns = modes. Fill each cell with "applies", "switches mode then applies", or
  "ignored". Every "ignored" needs an explicit justification (README statement or a reason the
  command cannot be meaningful in that mode).
- Trace the mode through every copy of the command state: helper/value objects copied via a copy
  constructor or `merge` must carry the mode field; a mode set on the original and lost in the copy
  is invisible in unit tests that only assert on the original.
- Check the reverse direction too: when the device switches mode by itself, which channels become
  meaningless and are they cleared (`UNDEF`) rather than left with the last value?
- The README must describe the switching rule in one sentence per direction.

**Severity:** `MAJOR` for a command that is ignored without documentation; `MINOR` for a stale
value left behind after a mode switch.

---

## 17. Override Completeness

Whenever code substitutes one identifier for another (channel-type override, alternate thing type,
alias key, replacement constant), every property derived from the original lookup must follow the
substitute — label, description, item type, category, state description, i18n key, README row.

**Check:**
- Find the lookup the override bypasses. List every property that lookup produced. Verify each one
  is now produced from the override, not from the default definition with only the ID swapped.
- Prefer an override that resolves to a complete definition object (registered once, next to the
  defaults) over patching individual properties at the call site — partial patching is what
  produces a channel with the right type ID but the wrong label and item type.
- A string literal used as an override ID with no corresponding definition entry is a smell: it
  cannot be unit-tested and it is what allows the drift.

**Severity:** `MAJOR` when the user sees text or an item type from the wrong definition; `MINOR`
when only internal naming is affected.

---

## 18. Numeric Channel Unit Trace

For every numeric channel that is new or whose type changed, write the chain and check each hop
agrees with its neighbours:

`device unit → DTO field type → internal representation → State type pushed → XML item-type →
<state min/max/step/pattern> → README type column → description text`

**Check:**
- Item type vs. pushed state: `Dimmer` with `PercentType` only; a `<state min="2700" max="6500">`
  on a `Dimmer` is a contradiction — one side is wrong (this usually means the channel should be
  `Number:Temperature`/`Number` with the real unit).
- Scaling factors: a `PercentType` built from a value already in 0–100 multiplied by a `MAX_*`
  constant, or a percent computed from a Kelvin range and then treated as Kelvin. Follow every
  arithmetic step with the unit written next to it.
- When a `Number:<Dimension>` is pushed, the `QuantityType` unit must be the unit the description
  and the pattern promise (`%.0f %unit%`), and commands arriving as `QuantityType` must be converted
  to the device unit before being sent, not truncated to their numeric value.
- The README type column and description text must state the same type and range as the XML.

**Severity:** `MAJOR` for a scale/unit mismatch the user sees (wrong values, impossible ranges);
`MINOR` for documentation-only drift.

---

## 19. Outgoing Request Validity

Requests assembled from optional parameters can end up empty or violate an API's "at least one of"
/ mutually-exclusive rules. The device then rejects them, and the binding logs an error for a
command that looked valid.

**Check:**
- For each outgoing request builder, read the API documentation for required parameters and
  parameter constraints. Identify every parameter map the handler can pass in (including maps with
  parameters the target component doesn't understand, e.g. RGB values sent to a white-only
  component) and confirm the builder either returns early or fills the required minimum.
- When the code fills a required parameter with a default to satisfy the API (e.g. `on=true`),
  check the side effect: forcing a power state to send a colour change switches the device on. Repeat
  the current known state instead of forcing a value, and fall back to a default only when no state
  is known.
- Encode the API constraint in the transport stub used by unit tests (make the stub throw on an
  invalid payload). This turns every future dispatch test into an API-conformance test for free.

**Severity:** `MAJOR` when a normal command produces a rejected request or an unwanted side
effect; `MINOR` when the path is currently unreachable but one refactor away.

---

## 20. Shared-Flag Regression Sweep

New behaviour is usually gated on an existing capability flag (`isDuo`, `isDimmer`, `hasBattery`).
Every thing type that already carries that flag inherits the new behaviour — including shipped
devices the PR never mentions.

**Check:**
- For each flag used in a new or changed condition, list every thing type that sets it (grep the
  profile initialisation) and, per thing type, decide whether the new behaviour is right, wrong, or
  a breaking change (channel type/item type/semantics of an existing channel).
- If any shipped thing type would change, present the choice explicitly to the user as a numbered
  decision ("breaking change with re-discovery note" vs. "gate the new behaviour narrower"), rather
  than deciding silently. The usual compatible fix is to combine the flag with a generation or model
  flag (`isX && isGen2`) and give the combination a named helper so the gate is written once.
- After gating, re-run the check in the other direction: does the older device still get the
  behaviour it had before the PR, including the channels it used to create and the value semantics
  (brightness 0 vs. power channel, percent vs. Kelvin)?
- Add a test for the older device asserting the unchanged behaviour, not only tests for the new one.

**Severity:** `MAJOR` for an undocumented behaviour change on a shipped device; `BLOCKER` if it
changes an existing channel's item type without a breaking-change note.

---

## 21. Automated-Finding Verification Gate

An automated/ultra review (multi-agent, cloud-based, or any pass run without the full PR context)
can re-flag code that is already the deliberate, resolved outcome of an earlier reviewer request —
the finding matches a real-looking pattern but is wrong in this specific case. Treat every such
finding as `PLAUSIBLE`, not `CONFIRMED`, until verified.

**Check, before acting on (fixing, reverting, or replying to) any automated finding on a branch
with an open PR:**
- Search the PR's inline review-comment history for a thread already covering this exact code —
  `gh api repos/<owner>/<repo>/pulls/<N>/comments --jq '.[] | {id, in_reply_to_id, path, line,
  body}'` (the top-level `gh pr view --comments` does not include inline threads). If a maintainer
  explicitly requested the current form, the finding is a false positive — do not apply it.
- Read the actual code at the flagged location, not just the finding's description — an automated
  review's suggested fix can itself introduce the bug it claims to solve.
- Only after both checks pass, mark the finding `CONFIRMED` and proceed.
- Anchor the finding to the commit SHA it was read against (`file:line @ <sha8>`), not file:line
  alone — a review session that spans a rebase or a fold-into-originating-commit pass (see
  `git-workflow.md §Fold-Into-Originating-Commit`) invalidates plain file:line references the
  moment history is rewritten, silently pointing at the wrong hunk on re-check.

**Real incident (2026-08, PR #19226):** an ultra review flagged
`ShellyChannelDefinitions.createDimmerChannels()`'s DALI channel-gating condition
(`dstatus.daliScanActive != null`) as wrong, suggesting `dstatus.daliCgCount != null` instead. That
exact suggested condition was the code *before* an earlier, already-resolved reviewer thread
requested the current form (`cg_count` stays null until a scan completes, so gating on it would hide
the channel on a fresh device). The fix was applied first and only caught by chance when the PR
comment history was checked afterward for an unrelated reason — the verification must happen
*before* acting, not as a recovery step.

**Severity:** treat an unverified fix that reverts a deliberate, already-resolved review decision as
a full wasted review round-trip — the cost this gate exists to avoid, not a hypothetical.

---

## 22. Event-Path / Poll-Path State Coherence

A binding that serves the same channel from two paths — an event/notification handler and a
periodic poll — almost always has a status cache in the middle: the poll path rebuilds channel
state *from the cache*, so the event path must write the cache too, not just the channel. An event
handler that calls `updateChannel()` alone looks correct in a unit test and in manual testing
(the value does appear), then silently reverts on the next poll or on the next partial push that
triggers a full republish. This is invisible in the diff, because the missing line is the one that
isn't there.

**Check, for every channel written from an event/notify handler:**
- Trace the *other* writer of the same channel. Where does it read its value from? That location is
  the cache; the event handler must assign it before or instead of publishing.
- Conversely, for every cache field the poll path publishes, check whether an event can change the
  underlying device state without touching that field.
- Write the test as a sequence, not a single call: event → poll/republish → assert the channel still
  holds the event's value. A test that only asserts the `updateChannel()` call right after the event
  passes against the broken code.
- The cache is written on the callback thread and read on the scheduler thread — apply §4.

**Severity:** `MAJOR` — the channel shows a correct value briefly and then a stale one, which reads
to users as a flapping or unreliable device rather than as a bug with an obvious cause.

---

## 23. Component-Addressed Event Routing

Modern device APIs address events by a component key (`switch:0`, `input:1`, `presencezone:203`,
BTHome object IDs, MQTT subtopics). When a device exposes *several instances* of one component
type, matching only the type prefix routes every instance's event to the same channel — the last
one to fire wins, and the symptom is a channel that reacts to the wrong physical trigger.

**Check:**
- For every new event branch keyed on a component name: does it compare the whole key, or a prefix
  / `startsWith` / `contains`? A prefix match is only correct when the device can have exactly one
  instance — verify that against the API docs, not against the test device.
- When only one instance is meant to drive a channel, find where the device says *which* one
  (a config field like `main_zone`, an index in the thing config) and match against that, with a
  documented default when the field is absent.
- The instance-selecting config must be re-read whenever the config is re-read, not only at
  discovery — users change it on the device.
- Test both sides: an event from the selected instance updates the channel, and an event from a
  different instance does **not**. The negative test is the one that would have caught this.

**Severity:** `MAJOR` — a multi-instance device reports the wrong instance's state; `MINOR` when
the API guarantees a single instance for every supported model.


---

## 24. Variant Registration Matrix

The single most expensive finding class when a PR adds a device variant, profile, or mode: the
variant is registered at *some* of the places the binding requires and missing at the rest. Each
missing registration is a separate defect, each is invisible in the diff (the missing line is the
one that isn't there), and each costs its own review round. A reviewer finding one of them will
find the others.

The registration points differ per binding, but the shape is always the same: the codebase already
carries a *sibling* variant that works, and the sibling's registrations are the checklist.

**Procedure — do this once per new variant, before the first push:**

1. Name the sibling. For a new capability flag, that is the existing flag whose behaviour the new
   one is meant to mirror (`isBulb` for `isRGBBulb`, `isRelay` for a new relay family, …).
2. Census both. `grep -rn 'profile\.<sibling>' src/main/java | wc -l` versus the same for the new
   flag. A large gap is the finding list, not a coincidence — visit every sibling site and decide
   explicitly whether the new variant belongs there.
3. Walk the registration points and record a yes/no per point:
   - every **RPC/protocol dispatch site** — status read, set-state, set-brightness/level,
     set-config/timer, parameter write. A variant routed correctly in one of these and left on the
     default branch in the others fails on the device while passing every test.
   - **channel creation** — the dynamic-channel builder and the capability gate it uses
   - **command handling** — every channel the creation step can produce (`§16`)
   - **polling/update path** — the status→channel mapper's own capability conditions
   - **thing XML** — descriptor exists and is registered; channel groups referenced actually exist
   - **i18n properties** — label/description for every new type, and every *corrected* description
     changed in both the XML fallback and the properties copy
   - **README** — device table row, channel table rows, and any channel the code adds unconditionally
     (a writable channel the code always creates but the table omits is a doc defect, not a nit)
   - **discovery maps** — both the add path and the remove path (`§6`, and the symmetry rule below)
   - **DTO arity** — see `§25`
4. Reuse is not registration. Pointing a new thing type at an existing channel group imports every
   channel in that group, including ones the new variant's code path cannot service. Before reusing
   a group or a channel type, enumerate its channels and confirm each is either wired or
   deliberately dropped — a `white` option on a component that has no white output, or a `power`
   channel on a group with no meter, reaches users as a control that silently does nothing.

**Add/remove symmetry:** discovery that computes a thing UID in two places (result creation and
service removal) must compute the *same* UID from the same inputs. When the add path resolves a
model or mode and the remove path does not, the inbox entry can never be withdrawn. Test removal,
not only discovery.

**Severity:** `MAJOR` per missing dispatch or command registration (the feature is advertised and
does not work); `MINOR` for a missing README/i18n row. Treat the *pattern* — three or more missing
points for one variant — as evidence the matrix was never walked, and walk it before replying to
the review.

---

## 25. Identity & Index Mapping Integrity

Device APIs address components by an id that is scoped to the component *type* (`RGB:0`, `CCT:0`,
`light:1`), while bindings usually flatten them into one list and derive channel-group numbers from
the list position. Three different numbers then exist for the same thing — list index, device
component id, and group suffix — and code that uses one where another is meant is wrong only on
hybrid or multi-type devices, which is exactly the case a new variant introduces.

**Check:**
- For every place a loop index is passed to the device (`GetStatus(id=i)`, `Set(id=i)`), confirm the
  value is the *component-local* id and not the flat list position. Keep them in separate variables
  with names that say which is which; a single `i` used for both is the defect.
- Every forward mapping (component → channel group) needs its reverse (channel group → component)
  to be its exact inverse. Test it as a round trip over every supported profile, not by inspection —
  an off-by-one here routes a command to a different physical output than the one the user touched.
- **Fixed-arity DTOs:** a DTO that declares `input0..input3` silently drops the fifth input of a
  model that has five, and the count derived from it can never reach the real value. When adding a
  model, check every numbered DTO field group and the loops that read them against that model's
  actual component count.
- **Per-component vs profile-wide configuration:** ranges, units and limits that the API exposes per
  component (a colour-temperature range, a scaling factor) must be read and applied per component.
  A profile-wide fallback produces plausible-looking but wrong percentages, and the error is
  invisible unless a test asserts the resulting value for a non-default range.
- **Indexed copy-paste:** blocks duplicated per index in XML are where label/description keys keep a
  stale index. This is mechanically checkable — see `mechanical-checks.md`.

**Severity:** `MAJOR` — commands reach the wrong component or values are scaled against the wrong
range; both read to users as a broken device.

---

## 26. Capability Lifecycle Reconciliation

Dynamic channel creation is usually written one-way: when the capability appears, add channels.
Nothing removes them when it disappears, and derived properties are only ever written, never
cleared. The device then loses an add-on, or the user toggles a feature off, and the Thing keeps
channels that can no longer be served plus a property that permanently misreports the hardware.

**Check:**
- For every capability-gated channel group, name the transition in both directions: absent→present
  *and* present→absent. If a "channels created" latch makes the second one impossible, that latch is
  the defect, not an optimisation.
- The same applies to configuration toggles that gate a subset of channels — re-reading the config
  must be able to both add and remove.
- Properties derived from a capability (firmware/version/serial of an add-on) need clearing on the
  present→absent transition.
- Tests: one for present→absent, one for the configuration toggle. Creation-only tests pass against
  the broken code.

**Severity:** `MINOR` when the capability realistically never disappears for a given model;
`MAJOR` for pluggable add-ons and user-toggled features, where it is a normal user action.

---

## 27. Vendor Contract Fidelity

Several findings per PR come from implementing against a captured sample or a device on the desk
rather than against what the vendor documents. The sample is a snapshot of one firmware on one
configuration; the doc describes the contract every firmware must satisfy.

**Check, for every new field, event and request:**
- Open the vendor's page for that component and read it before deciding the field's meaning. Fields
  whose names imply accumulation frequently are not accumulating (a "total air time" that is
  actually a rolling 60-minute window); a channel description and README text derived from the
  guess ship the wrong semantics to users and are then hard to change.
- Compare the documented *event payload shape* with the one the code parses. Firmware revisions move
  fields into nested objects; code that only recognises the older flat shape parses nothing and
  fails silently, because "no match" is not an error. When both shapes are live in the field, handle
  the documented one and keep the legacy shape as an explicit fallback.
- Check the documented model matrix before asserting what a model supports (which profiles, how many
  outputs, whether a mode switch exists). The device on the desk is one configuration of several.
- Requests: confirm required and at-least-one-of parameters (`§19`) against the doc, and confirm the
  request does not carry unrelated properties — a config write that also sends a `name` derived from
  an index will rename a component the user named.
- Cite the doc URL in the PR/commit when the interpretation is not obvious. It converts a future
  reviewer's objection into a lookup.

**Severity:** `MAJOR` when a documented shape is unhandled (the feature silently never fires);
`MINOR` for wording/semantics in descriptions, which are cheap now and breaking later.

---

## 28. Deserialization & Decoding Contract

Custom `TypeAdapter`s, generic map-of-component deserializers, and byte→text conversions all have
contracts that are wider than the happy path the author had in mind, and their failures land outside
the binding's own exception handling.

**Check:**
- A custom collection/array adapter that tolerates `null` elements hands the consumer an array whose
  elements are nullable. Every index read on that array needs a null check; without one the NPE
  escapes the `ApiException` catch and kills the reader thread rather than skipping a field.
- Generic per-component deserializers (`for each key matching "<type>:*"`) must skip `JsonNull`
  values. `fromJsonTree(JsonNull)` returns null, the null enters the component list, and the
  dereference happens far away from the parse.
- Short/empty arrays: an adapter that returns the array as received will hand back fewer elements
  than the code indexes.
- `new String(bytes, UTF_8)` never fails — malformed input becomes replacement characters. When the
  payload can legitimately be binary, decode with a `CharsetDecoder` set to report malformed input
  and publish text only when the decode succeeds, keeping the raw value intact regardless.
- Suppressing the resulting null warnings is not handling them. `@SuppressWarnings("null")` on a
  field read turns a compiler-detected defect into a runtime one; assign the nullable field to a
  local, check the local, use the local (this also removes the re-read warning the compiler emits
  when a nullable field is checked and then read again).

**Severity:** `BLOCKER` when the throw is on a normal receive path; `MAJOR` otherwise.

---

## 29. Derived-State Publication Ordering

`§4` covers field-level visibility and `§22` covers writing the cache as well as the channel. The
case both miss: a channel whose value is *computed* from several shared fields, and computed by two
threads — an event callback and the poll. Making the inputs `volatile` fixes visibility and changes
nothing about the interleaving. The poll reads the inputs, an event updates them and publishes the
new derived value, and the poll then publishes the value it derived from the stale inputs.

**Check:**
- For every channel value derived from more than one shared field, identify all threads that derive
  and publish it. If more than one does, the read-derive-publish sequence has to run as one ordered
  transition (a lock or single-writer handoff per thing/sensor), with the event writer participating
  in the same ordering.
- Prefer not storing derived state in a DTO shared between the poll and the event path at all —
  a shared mutable DTO that both paths hand to the same consumer makes any writer able to publish
  any other writer's stale snapshot.
- The test has to interleave deliberately: derive with old inputs, apply the event, then let the
  first path publish, and assert the newer value survives. Sequential tests establish only that the
  read path does not mutate.

**Severity:** `MAJOR` — an intermittently wrong channel value, which is the most expensive kind for
users to report and for you to reproduce.

---

## 30. Command Acknowledgement Fidelity

A handler that returns "handled" is a promise to the framework that the command took effect. Three
ways that promise gets broken, all of them invisible without a handler-to-transport test:

- **Handled no-op.** The handler accepts the command and delegates to a serializer whose own
  condition excludes the current mode, so nothing is sent. The channel keeps the commanded value in
  the UI and the device never changed. For every command branch, trace to the actual request payload
  and confirm the commanded value appears in it for *every* mode the branch is reachable in.
- **Optimistic update aimed at the wrong group.** Handlers that update state immediately after
  sending frequently target a hard-coded group that was correct when there was one component. On a
  multi-component thing, a command to `light1` then rewrites `control`'s state — corrupting a
  channel the user did not touch. Derive the update target from the same group/component the command
  arrived on.
- **Triggers de-duplicated as if they were states.** Event/trigger channels represent occurrences,
  not values. A generic "post event" helper that suppresses repeats of an unchanged value will drop
  the second of two identical events, so two datagrams or two button presses in quick succession
  produce one trigger. Force transient events past the de-duplication and test two consecutive
  identical events.

**Severity:** `MAJOR` for all three — each one presents as an unreliable device with no error
anywhere in the log.

---

## 31. Value Lifecycle: Resets vs. Item State

A channel value has a life over time, and the diff shows only one moment of it. openHAB keeps the
last state on a linked Item until something publishes a new one, so clearing a binding-side field
or cache changes nothing the user sees. "Publish only when set" looks correct on every line and
leaves the old value on display forever. The defect is the absent `else`, which line-by-line review
cannot see.

The opposite failure is just as invisible: a counter that the same event both increments and resets
reads 0 in every real run, while a unit test that sets the field and publishes it stays green.

**Check, for every channel the PR publishes:**
- List what resets its source: re-initialization, config change, reconnect, a replaced stats or
  status object, a capability turning off. Read the code that does the reset instead of assuming
  when it runs.
- Walk each value through set → reset → publish. A value that becomes unset has to publish `UNDEF`
  (or its defined zero value), so a guard of the form `if (x != null) { updateChannel(...) }` or
  `if (x > 0) { ... }` needs a reason why x can never return to unset once it has been set.
- List every event that triggers the reset, and check whether the same event also writes the value.
  Trace it across consecutive polls, because a value recorded on poll N can be wiped on poll N+1.
  Lifetime wording in the README or a channel description ("since the Thing was initialized") is a
  claim to verify against those triggers: does a user expect a device restart to clear this?
- Write the test as a sequence through the real reset path: set → reset → publish. A test that
  constructs a fresh object only proves how the publisher treats an empty object, and a test that
  asserts "nothing is published when unset" records this defect as intended behaviour.
- After finding one instance, sweep all channels the PR adds (`self-review.md §8`).

**Severity:** `MAJOR` when a channel stays stale or misleading indefinitely, or never shows what it
documents; `MINOR` when the next regular report corrects it.


## 32. Null-Safety Conversion: Fallback Fidelity

A PR that marks DTO fields `@Nullable` replaces every former direct access with a guard, a
`getInteger()`/`getBool()`/`getString()` helper or a `x != null ? x : <default>` fallback. Each one
compiles warning-free and can no longer throw, so a review that checks null safety line by line
signs them all off. The old code threw an NPE there, and the caller's error handling kept the
previous state. The new code continues with an invented value, and that is a behaviour change
that the null-safety check cannot see (PR #22416, 2026-11-22: HTTP status overwritten with 0, and a
720-minute fallback shown as the device's configured wakeup period).

**Check, for every fallback the conversion adds:**
- Follow the default to where it ends up: a channel, a status/result field (HTTP code, error code),
  a profile flag, a request parameter. A default is fine only if "missing" and "default" mean the
  same thing there. Otherwise skip the write (keep what a lower layer already set) or publish
  `UNDEF`.
- A setter that overwrites a value another source already provided (transport status, cached
  state) must only run when the field is present: `if (code != null) builder.httpCode(code)`, not
  `builder.httpCode(getInteger(code))`.
- A "was it reported?" flag must test the same value the fallback replaces, not its parent object.
  `assumed = sleep == null` is wrong when `sleep.wakeupPeriod` can be missing on its own; use
  `assumed = wakeupPeriod == null`.
- Compare with the base branch: when the old line already used the same helper, the behaviour is
  unchanged and out of scope. Only fallbacks the PR introduces count.
- "The base threw an NPE here" does not clear a fallback that gets published. An NPE kept the
  previous channel state, while the default now shows a measurement that never happened. Follow it
  through every mapping step, because a mapper can turn the default into a plausible value
  (PR #22416, 2026-11-24: a missing Wi-Fi status became RSSI `0` dBm, which `mapSignalStrength()`
  publishes as the best signal level, 4). Carry the value as `null` and publish `UNDEF`.
- After finding one instance, sweep the whole diff (`mechanical-checks.md §13`).

**Severity:** `MAJOR` when an invented value reaches a channel or overrides a real status (for
example authentication handling); `MINOR` when it only affects a log line or a value that the next
report overwrites.
