# openHAB Binding — Review Patterns: Model, Identity & Data (§24–§32)

<!-- KEYWORDS: variant registration matrix, sibling flag census, add/remove UID symmetry, list index vs component id, capability disappeared, dynamic channel removal, vendor API doc vs sample, TypeAdapter, JsonNull, UTF-8 decoding, derived state race, volatile not atomic, command acknowledgement, optimistic update, value lifecycle, reset, stale Item state, UNDEF on reset, nullable conversion, invented default -->

Continues `openhab-base.md` (§1–§13) and `patterns-state.md` (§14–§23).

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
