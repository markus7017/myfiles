# Shelly Channel Definition & Wiring Audit

<!-- KEYWORDS: channel-type, ShellyChannelDefinitions, XML sync, addChannel, updateChannel, phantom channel, itemType mismatch, orphaned channel-type, dead channel-type, category, tags, event vs poll, CoIoT fallthrough, WS notify, data-driven condition -->

Standing PR-review aspect for any PR touching `ShellyChannelDefinitions.java`, any
`OH-INF/thing/*.xml`, or an `addChannel()`/`updateChannel()` call site. Run this in
addition to the generic `oh-generic` review checklist (`review/openhab-base.md §8/§9`
cover the generic version of #2/#3 below; this file adds the Shelly-specific
mechanics and the event-vs-poll dimension that the generic checklist doesn't know
about).

## 1. XML `<channel-type>` ⟷ Java `ShellyChannelDefinitions` sync

Every `.add(new ShellyChannel(m, group, CHANNEL_CONST, "typeId", ITEMT_X))` call in
`ShellyChannelDefinitions.java` pairs a Java channel constant with an XML
`<channel-type id="typeId">` block (in one of `OH-INF/thing/*.xml`) — unless
`typeId` is a `system:*` core reference, which resolves to openHAB core instead.

**Check every time one side changes:**
- The `typeId` string has a matching `<channel-type id="...">` somewhere in
  `OH-INF/thing/*.xml`. A missing one throws `IllegalArgumentException` at runtime
  from `getDefinition()`/`createChannel()` — this is the failure mode that made the
  1-line `relay*#output` migration rule change safe to verify by grep+read alone
  (see recent PR #20805 work): always confirm the XML side exists before trusting a
  new `.add()` call.
- The Java `ITEMT_X` matches the XML `<item-type>` for that same `typeId` exactly
  (e.g. `Number:Time` vs plain `Number` is a real mismatch, not a nit — it affects
  unit conversion and persistence).
- Every `<channel-type>` in the XML is referenced by at least one `.add()` call OR
  appears as a `<channel>` member inside a `<channel-group-type>` static block. A
  `<channel-type>` with neither is dead: either a leftover from a past rename (the
  live constant now points at a different, similarly-named typeId — this exact
  pattern caused ~10 orphaned types found in 2026-07: `externalPower`, `deviceTemp`,
  `rollerDirection`, `inputState1/2`, `totalKWH` (relay group), `meterResetTotals`,
  `timestamp`, `sensorTemp`/`sensorHumidity`/`sensorExtTemp`/`sensorExtHum` — the
  last four superseded by `system:indoor-temperature` / `system:atmospheric-humidity`
  / `system:outdoor-temperature` without deleting the now-dead custom type), or a
  genuinely unwired feature.
- For a channel exposed under multiple groups via `mkWildcardChannelId`/indexed
  groups (meter, meter1..N, relay, relay1..N): the Java `group` constant used in
  `.add()` must correspond to how the channel actually surfaces — dynamic groups
  (built via `addChannel()` at runtime, e.g. `relayChannel`, `meter`, `nmeter`,
  `sensorData`) intentionally have NO static `<channel>` members in their
  `<channel-group-type>` block; only groups that are statically populated (e.g.
  `deviceStatus`, `bulbControl`, RGBW/RGBWpm color groups) should be cross-checked
  for member-list agreement.

**Severity:** `MAJOR` for typeId/itemType mismatch (runtime error or wrong unit);
`MINOR` for an orphaned XML type (dead weight, confusing for future maintainers,
not user-visible).

## 2. Trigger channels — a distinct failure mode

Trigger-kind channels (`ChannelKind.TRIGGER`, typeId `"system:button"` or a custom
type like `eventTrigger`) are dispatched via `triggerChannel()`/`postEvent()` from
event-handling code (`ShellyBaseHandler`'s CoIoT/WS event switch), not from the
regular poll-driven `updateChannel()` path. Two failure modes seen in practice:

- **Wrong type substituted:** a purpose-built trigger type (e.g.
  `eventTrigger` in `shellyGen1_relay.xml`, which declares the actual
  `ROLLER_OPEN`/`ROLLER_CLOSE`/`ROLLER_STOP` option values) exists in the XML but
  the Java `.add()` call wires the generic core `"system:button"` type instead —
  the channel still gets created (no exception), so this is easy to miss in
  testing; only a payload/value inspection catches it. Grep for every custom
  trigger `<channel-type>` and confirm each one is actually referenced by name in
  `ShellyChannelDefinitions.java`, not silently replaced by `system:button`.
- **Channel never created for the group the event dispatcher targets:** if
  `ShellyBaseHandler`'s event switch does `channel = CHANNEL_EVENT_TRIGGER;` (or any
  shared trigger constant) for more than one logical device class (e.g. roller
  open/close/stop AND DW2 temp-over/under alarms both target the same constant),
  confirm the channel was actually `.add()`-ed for **every** group that class of
  event can resolve to (`profile.getControlGroup(idx)` et al.), not just the first
  group that constant happens to be defined for. A shared constant reused across
  device classes is a strong signal to check this explicitly — it silently
  compiles and only fails at the specific device class whose group was never wired.

**Severity:** `MAJOR` — both patterns make an alarm/event permanently unreachable
by rules with no error logged.

## 3. `addChannel()` condition audit (creation-time gating)

Classify every creation condition as **data-driven** (`status.field != null`),
**logical/capability-flag** (`profile.isRGBW2`, `profile.numMeters > 0`), or
**unconditional**.

- Flag any **unconditional or flag-only** creation whose corresponding
  value-update site is gated by a **stricter, data-driven** null-check elsewhere —
  the channel can be created but never receive a value on some devices in that
  capability class (permanently-UNDEF phantom channel). This includes TRV
  setTemp/position/sensorState-style channels created purely on `profile.isTRV`
  while the update site additionally requires `t.tmp != null`/`t.pos != null`.
- Flag a capability flag that creates a channel more broadly than the data can
  ever populate it (e.g. a channel created for all light-profile devices but only
  updated when `profile.inColor` — verify the *creation* condition isn't broader
  than necessary just because it's harmless today; `ShellyChannelCache` silently
  swallows updates to non-existent channels, so a mismatch here is a latent bug
  waiting for the cache behavior to change, not a currently-visible one).

**Severity:** `MAJOR` if the phantom channel is user-visible and stays UNDEF in
normal operation; `NIT` if masked by a downstream guard today but still an
inconsistency worth tightening.

## 4. `updateChannel()` poll-vs-event coverage audit

Shelly devices have up to three update paths: HTTP poll (`updateStatus()` and the
per-domain `update*()` methods in `ShellyComponents.java`), Gen1 CoIoT push
(`Shelly1CoIoTVersion1/2.java`), and Gen2+ WebSocket push (`Shelly2ApiClient.java`
`onNotifyStatus`/`onNotifyEvent` dispatch and the `update*Status()` parsers it
calls). BLU devices are event-only (gateway-relayed, no poll path).

- For a channel that exists on a device class supporting both poll and push,
  confirm it is actually written from both paths. A channel only ever written from
  the poll path on a device that also pushes WS/CoIoT updates means users relying
  on push for low-latency updates never see it change until the next poll cycle.
- In event-parser code, an unguarded field assignment (`ds.ison = value.output;`
  with **no** `if (value.output != null)`) is a real risk **whenever a sibling
  parser for the same kind of entity (relay vs breaker vs dimmer vs RGBW) does
  guard the same field** — a partial WS delta that omits the field silently nulls
  a previously-good cached value. Compare the parser you're reviewing against its
  siblings (`updateRelayStatus`/`updateBreakerStatus` guard `rs.output != null`;
  if `updateDimmerStatus`/`updateRGBWStatus` don't, that's an inconsistency to
  flag even if a downstream `if (x.ison != null)` guard in `ShellyComponents`
  currently absorbs the null) — the bug is in the parser's contract, not just its
  observable effect today. **Status (2026-07):** `updateDimmerStatus` in
  `Shelly2ApiClient.java` fixed (guarded with `if (value.output != null)`) as part
  of the Plus/Pro Dimmer PR (#19226). `updateRGBWStatus` (~line 1207, same file)
  still has the unguarded write — pre-existing, out of scope for that PR, affects
  RGBW2 devices only. Still open; pick up in an RGBW2-focused session.
- In Gen1 CoIoT tables (`Shelly1CoIoTVersion1.java`/`Shelly1CoIoTVersion2.java`),
  each numeric sensor-ID `case` must end in `break;` unless intentional
  fall-through is commented. A missing `break` after a `case` that calls
  `updateChannel(...)` executes the **next** case's body too, writing an unrelated
  channel using the wrong `value`/`valueStr` (seen: `case "6103"` roller-stop-reason
  falling into `case "6106"` flood-sensor with no `break`). Low real-world impact
  when the two channels belong to mutually-exclusive device classes (the
  off-target channel doesn't exist on that Thing, so the write is swallowed), but
  still a genuine correctness bug to fix, not to wave off as harmless — the
  swallowing is incidental, not designed.
- Only flag a poll-only channel as a gap if a **sibling channel of the same kind
  is present in the CoIoT/WS table** but this one isn't — an isolated poll-only
  channel with no push equivalent anywhere is usually an intentional protocol
  limitation, not a bug.

**Severity:** `MAJOR` for an unguarded event-parser field write that can null a
good cached value on a partial payload, or a CoIoT `case` fall-through that writes
live device data to the wrong channel; `MINOR` for a poll/push coverage gap that's
a UX/latency issue but never produces wrong data.

## 5. Label/description/category/tags quality (Shelly-specific additions to
`oh-generic/references/review/openhab-base.md §9`)

- Compare the channel-type being changed against its **immediate siblings in the
  same XML file** (e.g. `meterVoltage`/`meterCurrent`/`meterFrequency`,
  `sensorFlood`/`sensorSmoke`/`sensorMute`). If siblings all carry `<category>` +
  `<tags>` and the one being touched doesn't, that's a drift/oversight, not an
  established binding pattern — flag it.
- When a channel has a deprecated dual-write partner (old/new pair from a channel
  migration rule), check both descriptions agree on unit/wording — drift between
  the pair (e.g. old channel's description explicitly states "in Watts", new one
  omits the unit) is a common regression introduced when only one side of the pair
  is edited.
- **`DIGITS_xxx` ⟷ display pattern ⟷ source resolution, three-way check
  (`oh-generic/references/review/openhab-base.md §9`'s precision rule, Shelly-specific mechanics):** every
  `toQuantityType(value, DIGITS_X, unit)` call site has a `DIGITS_X` constant in
  `ShellyBindingConstants.java` that must match the `<state pattern="%.Nf ...">`
  decimal count for that same channel-type, and both must in turn match the real
  resolution of the field on the wire — Gen1 CoIoT/HTTP field spec, Gen2+ RPC
  status field spec, or (for BLU devices) the BTHome object's scale factor in
  `oh-blu-scanner.js` (see `blu-audit.md §1`). Don't assume an existing `DIGITS_X`
  constant is correct just because it's already there and compiles — verify it
  against the spec/scanner table the same way a *new* constant would be verified.
  A direct `new QuantityType<>(value, unit)` construction that bypasses
  `toQuantityType()` entirely (skipping rounding) is itself a finding if every
  sibling field in the same update method goes through the shared helper — the
  inconsistency, not just a wrong digit count, is the bug (found 2026-07 in WS90's
  pressure field: pressure alone skipped `toQuantityType()`/`DIGITS_PRESSURE`
  while every other WS90 sensor field used it).
- **Inline per-instance `<channel-group id="X"><label>...</label></channel-group>` labels
  (thing-type-scoped, not channel-group-type-scoped) need their own i18n key —
  `thing-type.shelly.<thingTypeId>.group.<groupId>.label` — separate from the
  `channel-group-type.shelly.<typeId>.label`/`.description` pair covered above. Easy
  to miss because both the channel-group-type-level bullet above AND the thing-type's
  own top-level `.label`/`.description` can be present and correct while this
  per-instance-group key is still missing; the build stays green and nothing crashes,
  it's a silent translation gap. Found by reviewer (lsiepel) on PR #21256, 2026-08-08:
  `shellyplusrgbwpm`'s `light1..4` channel-group instances had inline XML labels
  ("LED Channel 1".."4") with no matching `.group.light1..4.label` entries — my own
  prior i18n audit on that same PR checked channel-group-*type* coverage and missed
  this per-instance-group key pattern entirely. Grep the thing-type's XML for
  `<channel-group id=` blocks that carry an inline `<label>`, then confirm each one
  has a matching `thing-type.shelly.<thingTypeId>.group.<id>.label` line in
  `shelly.properties` (EN only).
- Any channel-type description or label edited during a PR must be applied to
  **both** the XML `<channel-type>` block and the matching
  `channel-type.shelly.<id>.label`/`.description` entry in
  `OH-INF/i18n/shelly.properties` (EN only — never touch non-EN language files,
  see `translations.md`) in the same commit. Grep both locations before
  considering a label/description edit complete; a partial edit is easy to miss
  because the build stays green either way (found 2026-07: `sensorRain`'s XML
  description was reworded to describe its actual latching behavior but the
  `.properties` copy was left with the old, now-inaccurate text).
