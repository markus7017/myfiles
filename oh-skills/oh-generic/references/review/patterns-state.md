# openHAB Binding — Review Patterns: State & Event Paths (§14–§23)

<!-- KEYWORDS: partial payload, push path NPE, NotifyStatus, sibling parity, command mode matrix, override completeness, unit trace, item-type vs state, request validity, required parameters, shared flag regression, behaviour change gate, automated finding verification, ultra review false positive, CONFIRMED, PLAUSIBLE, reviewer history cross-check, SHA anchor, gh api pulls comments, event path vs poll path, component-addressed event -->

Continues `openhab-base.md` (§1–§13); `patterns-model.md` has §24–§32.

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
  `git-history.md §Fold-Into-Originating-Commit`) invalidates plain file:line references the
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


