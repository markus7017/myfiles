# openHAB Binding — Base Review Rules

<!-- KEYWORDS: OSGi lifecycle, @Activate, @Deactivate, @Modified, channel model, updateChannel, updateState, breaking change, thread safety, volatile, synchronized, network resilience, timeout, NPE, null safety, @NonNullByDefault, @Nullable, i18n completeness, channel creation audit, label quality, markdown formatting, hardening, comment style, pre-push self-review -->

Core rules for **every** openHAB binding review (§1–§13).
Defect-pattern audits continue in `patterns-state.md` (§14–§23: push/poll/event paths, commands, units, requests, flags, finding verification) and `patterns-model.md` (§24–§32: registration, identity, capability lifecycle, vendor contract, decoding, derived state, acks, resets, null fallbacks).
Section numbers are global across the three files.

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
- Compound conditions guard mutable fields with locals — see `topics/null-safety.md §Common Pitfalls`.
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
- Widening a column (a new longer cell) re-pads the **whole** table: header, separator and every existing row; generate the block with a script (`str.ljust()` on the measured max width) and diff it against the file instead of hand-editing spaces.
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

