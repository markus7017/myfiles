# Light Device Intensive Audit — Methodology

<!-- KEYWORDS: light audit, color profile audit, RGB audit, UoM audit, light device audit, audit all light devices, intense audit, light README audit, light test coverage audit, LOC optimization lights -->

A repeatable, end-to-end audit procedure for the Shelly binding's light/color device
surface: RGBW2, Plus RGBW PM, Pro RGBWW PM, Gen1 bulbs (Bulb, Duo, Color Bulb,
Vintage), Gen3 bulbs (Duo Bulb G3, Multicolor Bulb G3). Not the Dimmer family
(`devices/dimmer.md` has its own narrower audit surface) unless a finding turns out
to be shared plumbing.

Run this **top to bottom in order** — later stages assume earlier stages already
correctly identified the device's real capabilities; skipping ahead risks auditing
against a wrong mental model (see `devices/bulb.md`'s "trust maintainer review over
prior session notes" Do-Not-Repeat: this exact binding area has previously shipped
an incorrect capability model that a later stage's checks would have silently
validated instead of catching, because the earlier stage was skipped).

This file is the light-specific specialization of the generic `channel-audit.md` —
run that file's §1-§5 too for any XML/Java channel-wiring change; this file adds the
color-profile, dispatch, UoM, and README/test-optimization dimensions specific to
light devices that the generic checklist doesn't cover.

## Device Family Matrix — audit unit of work

Treat each row as one audit pass. Don't batch two rows into one pass even when they
share code — the whole point is to verify each family's actual wire behavior
independently, not to assume shared code means shared behavior.

| Family | Thing types | Profile flags | API surface | Reference file |
|---|---|---|---|---|
| RGBW2 (Gen1) | `shellyrgbw2` (color/white variants) | `isRGBW2` | HTTP + CoIoT | `devices/light.md` |
| Plus RGBW PM | `shellyplusrgbwpm` | `isRGBW2`, per-channel `hasColorTag` | Gen2 RPC (`Light.*`/`RGB.*` per channel tag) | `devices/light.md` |
| Pro RGBWW PM | `shellyprorgbwwpm` | `isRGBW2`, `isProRgbwwPm` | Gen2 RPC | `devices/light.md` |
| Gen1 bulbs | `shellybulb`, `shellybulbduo`, `shellycolorbulb`, `shellyvintage` | `isBulb`, `isDuo`, `isVintage` | HTTP + CoIoT | `devices/bulb.md`, `devices/light.md` |
| Gen3 bulbs | `shellyplusduobulb` (cct:0 only), `shellypluscolorbulb` (rgbcct:0 only) | `isDuo`, `isRGBCCT` | Gen2 RPC | `devices/bulb.md` |

Before auditing a family, re-derive its real capability from the **official
per-device Shelly API doc** (`shelly-api-docs.shelly.cloud/gen2/Devices/...` for
Gen2+; Gen1 has no equivalent per-device doc, use the CoIoT/HTTP field tables
already captured in `devices/light.md`/`api-gen1.md`) — never from this binding's
own code or a prior session's notes alone. That is exactly how the `isRGBBulb`
model (PR #20909) survived multiple sessions: the wrong model was internally
consistent with itself.

## 1. Channel Implementation Audit

For the family's thing-type(s) in `OH-INF/thing/shellyGen{1,2}_lights.xml`:

- List every `<channel-group>` the thing-type declares and match each one against
  a real, wired code path — not just "does the group-type XML exist" (that's
  `channel-audit.md §1`'s job) but "does this device's hardware actually have this
  capability at all." A channel-group that's syntactically valid but describes a
  capability the device doesn't have is a **model-correctness bug**, not a wiring
  bug — `channel-audit.md` won't catch it because nothing is orphaned or
  mismatched from Java's point of view.
- Cross-check the group's control typeId choice against sibling naming: bulb form
  factors (E27/GU10) should use the bulb-style control group (no LED-strip framing
  in the label); LED-strip/PM controllers should use the strip-style control group.
  A bulb thing-type using `rgbwpmColorControl` ("LED Strip Control") is a naming
  smell worth flagging even if functionally harmless.
- Confirm color-capable groups match the real component: a device with an
  `rgb:0`/`rgbcct:0`-family component should have a `color` group with **no**
  separate `white` sub-channel (there's no discrete white LED) — the CCT/white
  capability, if any, belongs in a separate `white` group instead. A `colorSettingsRGBWpm`-style
  group (with an inline `white` channel) belongs only to families with a true 4th
  white LED (Bulb Gen1, RGBW2, Plus/Pro RGBW(W) PM).
- Run `channel-audit.md §1-§3` for the mechanical XML⟷Java sync, item-type match,
  and creation-gate audit on every channel this family exposes.

**Severity:** `MAJOR` for a channel-group describing a nonexistent hardware
capability (misleads users into expecting a control that silently no-ops or 404s);
`MINOR` for a control-group naming/framing mismatch.

## 2. Color Profile / Capability-Flag Audit

List every profile flag the family sets (`isRGBW2`, `isBulb`, `isDuo`, `isRGBCCT`,
`isVintage`, `isProRgbwwPm`, per-channel `hasColorTag`/`inColor`) and, for each
flag, grep **every** method in `ShellyDeviceProfile`, `ShellyLightHandler`,
`ShellyComponents`, `Shelly2ApiClient`, `Shelly2ApiRpc`, and
`ShellyChannelDefinitions` that reads it. Build a small table: flag → method →
does this method's branch produce the behavior the family's real hardware needs.

- A flag combination that's structurally possible in code but never actually
  occurs on real hardware (e.g. `isDuo && isRGBW2` both true) is not itself a bug,
  but any branch that silently assumes such combinations are mutually exclusive
  without a comment explaining why is worth flagging — the next new device might
  combine them.
- Any flag introduced or changed by the PR under review must be checked against
  **every sibling flag's own dispatch surface**, not just the status/read path —
  see `devices/bulb.md`'s "RPC Dispatch Coverage" Do-Not-Repeat, which lists the
  exact method set (`getLightStatus`, `lightSetMethod`/`duoMethod`,
  `autoTimerTarget`, `setLightParms`, `setLightMode`) that a partial fix
  historically missed, leaving controls silently broken while status still read
  fine (PR #20909 review comments #11-#14). Treat that method list as the minimum
  dispatch surface to check for **any** new/changed light capability flag, not just
  bulb-specific ones.
- Verify `hasColorTag(lightId)`/`inColor` semantics aren't confused with the
  device-level flags above: per-channel tag state (which LED channel on a
  multi-channel PM controller is configured RGB vs white) is orthogonal to
  device-family flags (which component/RPC family the device uses at all) — a
  branch that conflates the two is a latent bug even if today's test fixtures
  happen not to exercise the divergent case.

**Severity:** `BLOCKER`/`MAJOR` for a flag whose dispatch coverage is incomplete
(silently broken control on real hardware); `MINOR` for an un-commented but
harmless flag-combination assumption.

## 3. Code-Path Tracing (command → wire, wire → channel)

For each command a light channel can receive (ON/OFF, brightness, HSB, color-temp,
RGB component, auto-on/off timer, mode switch), trace the **full round trip**:

1. `ShellyLightHandler.handleDeviceCommand()` (or the base handler, if unhandled
   here) — confirm a `case` exists for the channel and calls the right API method.
   A channel that exists and updates from status but has no command case is a
   silent read-only regression on a channel documented as `r/w`.
2. The API method (`Shelly1HttpApi`/`Shelly2ApiRpc`) — confirm it dispatches to the
   RPC method/component this family actually has (see §2 above), and that the
   method sets every parameter the target RPC call needs (e.g. `RGBCCT.Set`
   needing an explicit `mode` field or risking a silent mode reset — see
   `devices/bulb.md`).
3. The response/status parser (`Shelly1CoapHandler`/`Shelly2ApiClient`'s
   `fill*Settings`/`update*Status`) — confirm every field the command could have
   changed is actually read back into the profile/status DTO, and every DTO field
   is null-guarded against partial responses (see `devices/bulb.md`'s
   `applyLightStatus()` null-guard rule — an unconditional field write from a
   partial WS/CoIoT delta silently erases persisted state).
4. The channel update call (`ShellyComponents.update*`/`ShellyLightHandler`) —
   confirm the value reaches `updateChannel()` under the same gating condition
   used to *create* the channel (see `channel-audit.md §3`) and is converted with
   the correct UoM (see §5 below).

Do this once per **distinct command type per family** — don't assume brightness
handling generalizes to HSB handling within the same family; they frequently take
different code branches (see `sendColors()`'s brightness=0/`autoOn` interaction in
`devices/bulb.md`).

**Severity:** `BLOCKER` for a command that silently no-ops or targets the wrong
component on real hardware; `MAJOR` for a partial round trip (command works but
status readback misses a field).

## 4. Channel-Update Path Coverage (poll / WS push / CoIoT push)

Apply `channel-audit.md §4` per family, plus these light-specific checks:

- For Gen2+ families, confirm `ShellyComponents.updateRGBW()`'s (or equivalent)
  push-vs-poll gate list — historically gated on `isRGBW2` alone — includes every
  family that has a working WS `NotifyStatus` path. A family left out of the gate
  still works via polling (so it's not a correctness bug) but silently loses
  instant push updates — flag as a `MINOR` UX gap, not a defect, unless the family
  is documented/marketed as instant-update capable.
- For families with a mode switch (color vs white/CCT sharing one physical LED
  set), confirm the **inactive** mode's channels don't show stale values after a
  mode switch — a null-guarded parser (correct for partial-response safety) can
  also incorrectly preserve a stale value across an intentional mode switch where
  the device legitimately omits the inactive mode's field. See `devices/bulb.md`'s
  "Stale CCT Temp on Mode Switch" fix for the shape of this bug and its fix
  (explicit clear on mode-switch detection, not a blanket null-guard removal).
- Confirm `updatesWhiteChannels()` (or the family's equivalent gate) includes
  every family whose white/CCT channels should populate during **normal polling**,
  not only after a command response. Test by checking whether the gate is a
  positive allow-list (`profile.isBulb || profile.isDuo || ...`) or a
  double-negative fallback clause — a fallback clause added for one family can
  silently fail to cover a structurally similar new family (this happened with
  Gen3 Duo/Multicolor Bulb, both `isGen2 && !isRGBW2`, falling through a clause
  that was only ever true for Gen1/RGBW2 cases).

**Severity:** `MAJOR` for a channel that never updates during normal polling;
`MINOR` for a push-vs-poll latency gap.

## 5. Unit-of-Measure (UoM) Correctness Audit

For every numeric light channel, verify the **triple match**: wire value range →
binding conversion → openHAB item type/unit, using the same three-way method as
`channel-audit.md §5`'s `DIGITS_xxx` rule, applied to light-specific units:

- **Brightness:** wire is typically `0..100` (Gen2 RPC) or `0..255` (Gen1 CoIoT
  gain-style fields, RGBW2 `gain`) — confirm the conversion to/from the `Dimmer`
  item's `0..100%` is applied consistently, and that a raw `0..255` field is never
  passed straight through without the `/255*100` (or inverse) scaling.
- **Color temperature:** must be a `Number:Temperature` channel in Kelvin
  (`QuantityType<Temperature>` with `Units.KELVIN`), with `minTemp`/`maxTemp`
  matching the real hardware range per family (Bulb Gen1: 3000-6500K; Duo-family
  including both Gen3 bulbs: 2700-6500K — see `devices/bulb.md`'s Temperature
  Channel section). A hardcoded range constant reused across a family whose
  members actually differ (e.g. treating Vintage — no CCT at all — as if it had a
  Duo-style range) is a real bug, not just a nit.
- **RGB components:** confirm whether the channel is documented/implemented as
  `0..255` or `0..100%` per component — the README table and the actual
  `Dimmer`/`Number` item type and conversion code must agree; a mismatch here is
  exactly the kind of drift §6 (README) exists to catch, but the root cause lives
  in the conversion code, so fix both together.
- **Energy/power (where wired at all):** must go through the shared
  `toQuantityType()` + `DIGITS_x` helper like every other meter field in the
  binding (`channel-audit.md §5`'s three-way check) — don't let a light-specific
  meter field skip the shared helper just because it's on a different handler
  class than the relay/meter code paths.

**Severity:** `MAJOR` for a raw wire value passed through without the correct
scale/unit conversion (wrong displayed value, not just wrong precision); `MINOR`
for a precision/digit-count mismatch.

## 6. README Consistency Audit

For each family's README section (`README.md`, one `###` heading per thing-type):

- Every channel-group/channel row in the table must exist in the XML for that
  exact thing-type (not a sibling's) and describe its **actual** read-only/read-write
  state, value range, and unit — cross-check against §5's findings, not just the
  XML `<state>` element (the XML can be technically correct while the README
  prose describing *why* a value behaves a certain way is stale — see the Gen3
  bulb README rewrite in PR #20909, which had inherited an earlier, since-reversed
  architecture decision and described the two bulbs' capabilities backwards
  relative to the shipped code).
- Any prose paragraph following the table that claims cross-channel interaction
  (e.g. "sending brightness 0 turns the bulb off", "the device switches mode via
  X") must be re-verified against the current code path traced in §3 — these
  paragraphs are exactly the kind of content that silently rots when the
  underlying implementation changes but the surrounding prose isn't touched in
  the same commit.
- Confirm the family's row in the top-of-file device overview table (model
  numbers, thing-type IDs) doesn't repeat a capability claim (e.g. "with Power
  Meter") that §1/§4 already found to be unwired for this specific thing-type,
  even if a sibling/legacy thing-type in the same table legitimately has it.

**Severity:** `MAJOR` for a README claim that actively contradicts shipped
behavior (misleads users into filing bug reports for "broken" documented
behavior); `MINOR` for a stale-but-harmless capability list.

## 7. Test Coverage & Count Optimization

Goal: maximize real coverage of the round trip in §3 while minimizing test *count*
and LOC — more tests is not better if they're redundant with each other or with
what compile-time typing already guarantees.

- **Classify every existing test for the family** into one of: (a) DTO/Gson
  mapping only, (b) reflection-based private-method unit test (e.g.
  `lightSetMethod`/`autoTimerTarget` dispatch selection), (c) transport-stubbed
  dispatch test (asserts the actual RPC method/params sent, via a stub
  `apiRequest` override — see `devices/bulb.md`'s `Shelly2ApiRpcDuoBulbDispatchTest`
  pattern), (d) full handler-level integration test.
- **A family relying solely on (a) has a real coverage gap** even if every test is
  green — DTO tests can't catch a dispatch bug (wrong RPC method/component
  selected), which is exactly the failure class §2/§3 exist to find. This was the
  root cause PR #20909 review comment #19 flagged: a `Shelly2*ProfileTest` that
  only verified Gson field mapping let `Light.*`/`RGB.*` dispatch regressions ship
  behind a fully green test suite. Every family should have at least one (c)-class
  test per distinct command type traced in §3.
- **Before adding a new test, check for an existing one covering the same branch**
  — a new (c)-class test that duplicates an existing one differing only in which
  literal brightness value is asserted adds LOC without adding coverage. Prefer
  parameterizing an existing test (`@ParameterizedTest` / a small loop table) over
  adding near-duplicate `@Test` methods, when the only difference between them is
  input data, not code path.
- **When a class's stated purpose no longer matches what it verifies** (see
  `devices/bulb.md`'s "test files referencing a removed flag" Do-Not-Repeat), a
  rename plus Javadoc/test-name rewrite is required, not just keeping the tests
  green — a passing test with a wrong name/comment teaches the next reader the
  wrong architecture.
- **Count check as the last step:** after adding coverage, tally test-method count
  and total LOC added per family and sanity-check against the number of distinct
  code paths actually traced in §3 — if the ratio is far above 1:1 without a
  parameterization reason, look for consolidation opportunities before finishing.

**Severity:** `MAJOR` for a family with zero (c)-class dispatch tests (green suite,
real dispatch bugs undetectable); `NIT` for redundant/near-duplicate test methods.

## Running the Full Audit

For a single-family PR: run §1-§7 against that family only, using the matrix above
to pull in the right reference file per section.

For "audit all light devices" (the full sweep): iterate the Device Family Matrix
row by row, running §1-§7 per row, then do one final cross-family pass checking
that no two families' fixes contradict each other (e.g. one family's channel-group
rename affecting a shared `<channel-group-type>` used by another family — always
grep for other thing-types referencing a shared group-type ID before renaming or
restructuring it). Record findings per family, not as one combined list — a
family-scoped finding list makes it much easier to scope a follow-up PR to a
single family, which keeps PRs reviewable (see `oh-generic`'s PR-scoping
guidance).
