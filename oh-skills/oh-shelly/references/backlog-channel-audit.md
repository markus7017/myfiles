# Shelly Backlog — Channel Definition & Wiring Audit Findings

<!-- KEYWORDS: channel audit findings, backlog, wiring audit, 2026-07-10, BACK items -->

Split from `backlog.md`; BACK numbering is shared. Quick overview: `backlog-summary.md`.


Found via the full-binding cross-check documented in the `oh-shelly` skill's
`channel-audit.md`. Out of scope for `shelly_fixmeters` (#20805, meter-only) —
each needs its own branch. See `channel-audit.md` for the general audit
methodology these were found with.

### BACK-049 · Roller `#event` trigger wired to `system:button` instead of `eventTrigger` · P2 · C1

`created: 2026-07-10`

**Problem:** `ShellyChannelDefinitions.java` registers `CHANNEL_EVENT_TRIGGER` for
`CHGR_ROLLER` against typeId `"system:button"` (core Button-trigger type), while
`ShellyBaseHandler.java` posts raw string payloads `ROLLER_OPEN`/`ROLLER_CLOSE`/
`ROLLER_STOP` to it. A purpose-built type `eventTrigger` already exists in
`shellyGen1_relay.xml` declaring exactly those option values, but is never
referenced from Java — dead code sitting right next to the bug.

**Fix:** change the `.add()` call for `CHGR_ROLLER`/`CHANNEL_EVENT_TRIGGER` to use
typeId `"eventTrigger"` instead of `"system:button"`. Compiles either way (no
exception), so this needs an actual rule/trigger test on a roller Thing to verify
the corrected payload options are exposed, not just a build pass.

**Impact:** rules bound to roller open/close/stop events likely never fire
correctly today since the payload doesn't match what a `system:button` trigger
channel's UI/rule tooling expects.

---

### BACK-050 · DW2 temp-over/under alarm trigger channel never created · P2 · C1

`created: 2026-07-10`

**Problem:** `ShellyBaseHandler.java` (~line 1000) dispatches
`SHELLY_EVENT_TEMP_OVER`/`SHELLY_EVENT_TEMP_UNDER` (DW2 sensor) via
`triggerChannel(group#event, ...)` using the shared `CHANNEL_EVENT_TRIGGER`
constant — but `ShellyChannelDefinitions.java` only ever `.add()`s that channel
for `CHGR_ROLLER`. DW2's sensor group never gets an `#event` channel created, so
the trigger silently targets a channel that doesn't exist on that Thing.

**Fix:** add a `.add(new ShellyChannel(m, CHGR_SENSOR, CHANNEL_EVENT_TRIGGER,
"eventTrigger", ...))`-style entry (paired with BACK-049's typeId fix) gated on
the DW2 capability flag, plus a channel-type block (or reuse of `eventTrigger`
with TEMP_OVER/TEMP_UNDER as valid options — check whether `eventTrigger`'s
existing `<options>` need extending or whether DW2 needs its own trigger type).

**Impact:** DW2 temperature alarm rules are currently unreachable — no error
logged, the event is just dropped.

---

### BACK-051 · itemType mismatches: `uptime`/`sensorSleepTime`/`sensorPPM` · P3 · C1

`created: 2026-07-10`

**Problem:** `ShellyChannelDefinitions.java` builds these three channels with
plain `ITEMT_NUMBER`, but their XML `<channel-type>` declares a dimensioned type:
- `uptime` (`device.xml`) → XML says `Number:Time`
- `sensorSleepTime` (`shellyGen1_sensor.xml`) → XML says `Number:Time`
- `sensorPPM` (`shellyGen1_sensor.xml`) → XML says `Number:Dimensionless`

**Fix:** add/use `ITEMT_TIME`/`ITEMT_DIMENSIONLESS`-style constants (check
`method-signatures.md` for existing item-type constants before adding new ones)
and update the three `.add()` calls. Low risk, but changes the item type that
existing linked Items expect — verify whether this requires a re-discovery note
or if openHAB tolerates a channel-type item-type widening without breaking
existing links (likely fine since dimensioned Number types are compatible with
plain Number links, but confirm before shipping as non-breaking).

---

### BACK-052 · Unguarded `ds.ison = value.output` in dimmer/RGBW WS status parsers · P2 · C1

`created: 2026-07-10`

**Problem:** `Shelly2ApiClient.java` `updateDimmerStatus()` and
`updateRGBWStatus()` both assign `ds.ison = value.output;` with no null check,
unlike sibling parsers `updateRelayStatus()`/`updateBreakerStatus()`, which guard
with `if (rs.output != null) { ... }`. A partial WS `NotifyStatus` delta for
`dimmer:0`/`rgbw:0` that omits the `output` key nulls the previously-cached
`ison` value.

**Effect today:** for dimmers, this is currently masked by
`ShellyComponents.updateDimmers()`'s own `if (dimmer.ison != null)` guard, so no
wrong value reaches the channel — but the brightness/switch refresh for that
event is silently dropped, and the cached on/off state is corrupted until the
next full update. For RGBW, `updateRGBW()` doesn't read `ison` at all, so it's
currently inert but still a latent trap if `ison` is ever wired to a channel.

**Fix:** add the same `if (value.output != null)` guard used by the relay/breaker
parsers before assigning `ds.ison`.

---

### BACK-053 · CoIoT `case "6103"` missing `break;`, falls into `case "6106"` · P2 · C1

`created: 2026-07-10`

**Problem:** `Shelly1CoIoTVersion2.java` `case "6103"` (roller `rollerStopReason`)
has no `break;` before `case "6106"` (flood alarm), so every CoIoT roller-stop-
reason update also executes the flood-sensor channel write using the value
parsed for 6103.

**Effect today:** low real-world impact — roller and flood are mutually
exclusive device classes, so the off-target `updateChannel(CHANNEL_SENSOR_FLOOD,
...)` call targets a channel that doesn't exist on a roller Thing and is
swallowed. Still a genuine fall-through bug, not something to rely on staying
harmless.

**Fix:** add `break;` after the `case "6103"` body.

---

### BACK-054 · Dead/orphaned XML channel-types (12 found) — cleanup, not urgent · P4 · C1

`created: 2026-07-10`

**Problem:** 12 `<channel-type>` definitions in `OH-INF/thing/*.xml` have zero
Java references (superseded by a rename to a different typeId, or a switch to a
`system:*` core type, without deleting the old custom type): `externalPower`,
`deviceTemp` (`device.xml`); `rollerDirection`, `inputState1`, `inputState2`,
`totalKWH` (relay-group name collision with the live `meterTotal` typeId),
`meterResetTotals`, `timestamp` (`shellyGen1_relay.xml`); `sensorTemp`,
`sensorHumidity`, `sensorExtTemp`, `sensorExtHum` (`shellyGen1_sensor.xml`).

**Explicitly deferred per user instruction (2026-07-10): do not delete yet.**
Before removing any of these, double check none is referenced by a user's
existing linked Item via a persisted channel instance from an old binding
version (deleting a `<channel-type>` definition doesn't retroactively remove
already-created Channel instances on existing Things, but does mean
`getDefinition()` can no longer resolve it for any future dynamic
create/refresh — verify via `ShellyChannelMigration` whether any of these are
still targets of a live migration rule before deleting each one).

**Fix:** once confirmed unreferenced by any migration rule, delete each
`<channel-type>` block and its XML comment references, in a dedicated cleanup PR
— not bundled with functional changes.

---

### BACK-056 · Shelly2RpcSocket BLU-routing null-guard + logging tweak · P3 · C1

`created: 2026-07-11`

**Context:** reviewer `lsiepel` asked to remove "excess changes that are not
directly related to the WS90 support" from PR #19893 (`shelly_bluweather`).
Two small unrelated hunks were bundled into that branch's `2f315f2075`
("Harden WS90/BLU changes") commit:

1. `Shelly2RpcSocket.java` (~line 363-398): simplifies a comment
   (`// known device — route to the BLU thing's own handler` → `// known
   device`), extracts `bluApi.getRpcHandler()` into a local `handler`
   variable before calling `onNotifyEvent()`, adds a null-guard
   `e.blu != null ? e.blu.addr : "unknown"` in a debug log call, and adds the
   exception object `e` to another debug log call's format args
   (`logger.debug("{}: Unable to process Rpc message ({}): {}", thingName,
   e.getMessage(), receivedMessage, e)`).
2. `ShellyApiConfigurationTest.java` (line 252): `RuntimeException` →
   `AssertionError` in a test helper's catch block (SAT-motivated). This one
   turned out to be moot — `main`'s own `274d43f0ff` (#20805) independently
   made the identical change, so after rebasing `shelly_bluweather` onto
   `main` the file already matches; nothing left to drop for this file.

**Fix:** dropped hunk 1 from `shelly_bluweather` during the 2026-07-11
rebase (`git checkout main -- Shelly2RpcSocket.java`). The null-guard and
exception-in-log-call are legitimate small hardening improvements on their
own merits — worth a tiny standalone PR (touches only
`Shelly2RpcSocket.java`, no functional/behavioral risk) rather than being
reintroduced silently into an unrelated branch.

---

### BACK-059 · `device#alarm` trigger channel missing from Point-creation UI flow · P3 · C1

`created: 2026-07-11`

**Context:** found in issue #19984 comments (alaub81) while auditing PR
#20966 (`shelly_floodg4`, merged 2026-07-28) linkage. When using the "select all channels →
create items" / model Point-creation flow in the UI, the `device#alarm`
trigger channel doesn't get offered, even though it exists on the Thing.
Reporter notes this reproduces on other Shelly device types too, not just
Flood Gen4 — may be an openHAB core UI/model gap around trigger channels
generally, not a binding-specific bug. Needs confirming against core before
assuming this is fixable here.

---

### BACK-060 · Shelly EM Gen3 missing meter1/meter2 channels · P2 · C2

`created: 2026-07-11`

**Context:** found in issue #19984 comments (ajaysanan) while auditing PR
#20966 (merged 2026-07-28) linkage. Shelly EM Gen3 (`S3EM-002CXCEU`) only shows Relay and Device
Status channel groups; no `meter1`/`meter2` (`currentPower`, `voltage`,
etc.) appear even under Advanced. Likely a channel-creation gating gap for
this specific EM Gen3 model — same family of bug as BACK-017.

**Fix:** not investigated yet — needs a `GetDeviceInfo`/`GetStatus` dump from
an EM Gen3 device to check what `ShellyDeviceProfile`/`createMeterChannels()`
sees for this model.

---

### BACK-061 · Unsynchronized concurrent access to `profile.status`/`relayStatus` (Gen2 poll vs. WS notify) · P2 · C3

`created: 2026-07-15`

**Context:** requested "intense review" of `Shelly2ApiClient`/`Shelly2ApiRpc`
caching, triggered by continued community reports (PR #21140,
`alaub81`/`dk8pn`, device `shellyplugsg3-xxxxxxxxxxxx`, build
`5.3.0.202607110712`) of a relay/output channel briefly flipping to the wrong
value ~2-3s after Thing disable→enable, then self-correcting ~60s later on
the next regular poll — a *different, more specific* symptom than the one
BACK-055 originally fixed.

**Findings, two distinct defects:**

1. **Fixed 2026-07-15** — `Shelly2ApiClient.initProfile()` unconditionally
   reset `status.hasUpdate`/`status.update.hasUpdate` to `false` on *every*
   profile refresh, not just first init, wiping the correct value `getStatus()`
   had just computed moments earlier in the same `refreshStatus()` cycle.
   Exactly reproduced dk8pn's `device#updateAvailable` ON→OFF flip. Fix: only
   default the flag when it's still unset (`null`), never blindly overwrite
   an already-known value.

2. **Open — root cause of the relay/output ON→OFF flip.** `onNotifyStatus()`
   and `onNotifyEvent()` run on the WebSocket message thread and mutate
   `profile.status` (including `status.relays`, via
   `fillDeviceStatus(..., channelUpdate=true)`, which pushes channels
   directly). This races, completely unsynchronized, against the scheduler
   thread's `refreshStatus()` → `api.getStatus()` /
   `getDeviceProfile()` → `initProfile()` path, which mutates — and on a
   relay-count change, rebuilds — the same `ArrayList`s
   (`profile.status.relays`, `relayStatus.relays`). No `synchronized`/lock
   anywhere in `ShellyBaseHandler`, `Shelly2ApiClient`, or `Shelly2ApiRpc`
   protects this shared mutable state across the two threads. This is a
   genuine data race (not just a logic/ordering bug): whichever thread's
   write lands last wins, so a stale or partially-applied value can
   transiently reach the channel. Matches the user's original hypothesis
   ("cached structures... uninitialized") — the mechanism is concurrent
   unlocked access rather than a lost `Shelly.GetStatus` call specifically.

**Proposed fix (not yet implemented):** add synchronization around the
read-modify-write sections of `profile.status`/`relayStatus` shared between
`refreshStatus()`/`initProfile()` (poller thread) and
`onNotifyStatus()`/`onNotifyEvent()` (WebSocket thread) — e.g. a single lock
object guarding those critical sections. Deliberately deferred: this is a
bigger, more invasive change than the two bugs above and touches core
threading behavior on a PR already mid-review; needs its own scoped pass.

**Also hardened while investigating (2026-07-15, low-risk, no behavior
change):** `Shelly2ApiClient.initProfile()`'s relay-list preserve/rebuild
guard now also checks `relayStatus.relays` size, not just
`profile.status.relays`, closing a latent (currently unreachable, but
reviewer-flagged) NPE risk if the two lists were ever assigned independently
in a future change.

---

### BACK-062 · `GEN2_VERSION_PATTERN` regex silently drops `-g<hash>` firmware suffix · P2 · C1

`created: 2026-07-16`

**Context:** [Issue #20948](https://github.com/openhab/openhab-addons/issues/20948) —
firmware version displayed as `1.7.5-` (trailing dash, hash missing) instead
of `1.7.5-g9979d16`.

**Root cause — confirmed by direct regex trace.**
`ShellyDeviceProfile.java:58`:
```java
private static final Pattern GEN2_VERSION_PATTERN = Pattern.compile("\\d+\\.\\d+\\.\\d+(-[a-fh-z0-9]*)?");
```
The suffix character class is `[a-fh-z0-9]` — **`g` is missing** (`a-f`,
then `h-z`, skipping `g`). Shelly firmware suffixes are `git describe`
short-hashes, virtually always prefixed with `g` (`g9979d16`, `g99f7e0b`,
`gfd4cc10`, `g623b41ec0` — all appear elsewhere in this same file's own
comments as examples). Tracing the regex against `1.7.5-g9979d16`: `-`
matches literally, then `[a-fh-z0-9]*` fails on the very first character
(`g`) and matches zero-width, so the whole optional group collapses to just
`-`. Result: `1.7.5-`, exactly reproducing the report.

`extractFwVersion()` (same file, line 443) is the single choke point used
for both Gen1 (`GEN1_VERSION_PATTERN`, which correctly uses `[a-z0-9]` — no
bug there) and Gen2 version strings, and also for `available_updates`
stable/beta version extraction (`Shelly2ApiRpc.java:671,676`) and the
ShellyManager overview page. A truncated suffix breaks any comparison that
relies on the suffix (e.g. beta/RC detection in
`ShellyVersionDTO.checkBeta()`), which may also explain the second symptom
in the same issue report (firmware-update switch staying ON after updating
to the latest stable).

**Fix:** change `[a-fh-z0-9]` → `[a-z0-9]` in `GEN2_VERSION_PATTERN`. One
character-class edit; add a unit test asserting
`extractFwVersion("1.7.5-g9979d16")` returns the full string, not `"1.7.5-"`.

---

### BACK-065 · `ShellyUtils.getTimestamp(zone, timestamp)` may double-apply timezone offset · P3 · C2 · needs device data

`created: 2026-07-16`

**Context:** [Issue #20351](https://github.com/openhab/openhab-addons/issues/20351)
— raised during #20347 (SAT/DST cleanup) as a design question, not a
reproduced bug report; flagging here so it isn't lost, not because it's
confirmed broken.

**The method (`ShellyUtils.java:309`):**
```java
public static DateTimeType getTimestamp(String zone, long timestamp) {
    try {
        ZoneId zoneId = zone.isEmpty() ? ZoneId.systemDefault() : ZoneId.of(zone);
        Instant instant = Instant.ofEpochSecond(timestamp);
        int delta = zoneId.getRules().getOffset(instant).getTotalSeconds();
        return new DateTimeType(Instant.ofEpochSecond(timestamp - delta));
    } catch (DateTimeException e) {
        return getTimestamp(); // falls back to *now*, not UNDEF
    }
}
```
Callers (all three in `ShellyComponents.java:260,446,704`) pass
`profile.settings.timezone` and a Gen1 `meter.timestamp`/similar field. If
that device field is already a normal UTC Unix epoch (the standard
assumption, and what `Instant.ofEpochSecond(timestamp)` treats it as), then
subtracting `delta` a second time shifts the result by a full timezone
offset — wrong by up to ±14h depending on zone. The method only makes sense
if Shelly Gen1 devices report meter timestamps as a "local epoch" (seconds
since 1970 *as if* in local civil time) — plausible given Gen1's
long-documented quirky time handling, but **not confirmed from a real device
payload** in this pass. Two more design smells noted by the original
reporter: (1) invalid zone silently falls back to `now()` instead of
`UNDEF`/`null`, which could mask a bad `timezone` setting as a plausible
timestamp; (2) truncation to whole seconds is inherent to
`Instant.ofEpochSecond` and not actually a bug.

**Before touching this:** capture a real Gen1 device's `/status` meter
`timestamp` field alongside its wall-clock time and `settings.timezone`, to
confirm whether the value is UTC epoch or local-epoch. Fixing blindly risks
trading one timestamp bug for another (this already happened once per
#20347's DST fix).

---

### BACK-066 · BLU H&T Display ZB never gets a numeric illuminance channel · P2 · C2 · work in progress

`created: 2026-07-16` · `updated: 2026-07-16`

**Context:** [Issue #21015](https://github.com/openhab/openhab-addons/issues/21015)
(related: #20317) — only `sensors#illuminance` (string category) shows up
for the H&T Display ZB; no `sensors#lux` (numeric) channel.

`ShellyBluApi.java:251-258`:
```java
if (e.blu.illuminance != null) {
    sensorData.lux.isValid = true;
    sensorData.lux.value = (double) e.blu.illuminance;   // → numeric sensors#lux channel
}
if (e.blu.lightLevel != null) {
    sensorData.lux.isValid = true;
    sensorData.lux.illumination = ... "dark"/"twilight"/"bright"/"unknown";  // → string sensors#illuminance channel
}
```
Both channels are wired and gated independently on `sdata.lux.isValid`
(`ShellyComponents.java:595-599`) — the numeric-channel code path itself
works for other BLU devices.

**2026-07-16 correction — my first pass was too quick to blame the device.**
BLU/BTHome advertisements are payload-size-constrained: a single event does
**not** necessarily carry every field the device supports, and Shelly BLU
devices are known to rotate which optional fields are included across
successive advertisements/events rather than sending a full snapshot every
time. So "field absent in the event(s) captured so far" does **not**
distinguish "device doesn't have this sensor" from "device has it but this
batch of events didn't happen to include it." Channel creation
(`ShellyChannelDefinitions`, gated by the same `channelsCreated` mechanism
as BACK-017) only runs off whatever fields happen to be present in the
event(s) seen up to that point — if `illuminance` simply never coincided
with a channel-creation pass, the channel is permanently missing even
though the hardware may genuinely support it. This is the same family of
bug as BACK-017, but specific to BLU's fundamentally event-partial (not
full-poll) update model.

**Two fix directions to weigh once data comes back (not yet decided):**
1. **Static/capability-based:** create the numeric lux channel whenever
   `isBLU && isSensor` (or a per-model capability flag, if H&T Display ZB
   is the only BLU sensor type with a light sensor) regardless of whether
   any event has shown `illuminance` yet — channel exists from discovery,
   simply stays `UNDEF` until the first real reading arrives. Simple, but
   risks a per-model capability list if not all BLU sensors have a light
   sensor.
2. **Sticky/latching flag (preferred direction, pending confirmation):**
   track "have we ever seen `illuminance` from this device" as a
   persistent flag (like `channelsCreated` itself, or similar to the addon
   hot-plug case in BACK-017's "Enhancement" note) and create the channel
   the first time it's seen, on any event — not just the specific event
   that happens to run channel creation. Self-adapts to whatever the
   device actually sends, no per-model table needed, but needs a home for
   the sticky state (per-Thing, survives across polls/events).

**Data needed before implementing either:** multiple TRACE-level captures
of `NotifyEvent`/`e.blu.*` payloads over time (not just one) from a real
H&T Display ZB, to see whether `illuminance` ever appears across a longer
window, and confirm the rotating-field hypothesis generally. Requested from
the reporter on the issue.

---

### BACK-068 · `oh-blu-scanner.js` silently drops a truncated known-type BTHome buffer with no log/alarm · P3 · C2

`created: 2026-07-21`

**Context:** found during the same BLU DTO/NPE hardening pass, reading
`BTHome_Decode()`'s object-parsing loop (`oh-blu-scanner.js:198-255`) while
cross-checking event-handling null-safety in `ShellyBluApi.java`.

**Root cause — confirmed by direct code read.** The loop has two distinct
early-exit paths for a malformed payload, and they behave inconsistently:
```js
let _bth = BTH[bthIdx];
if (typeof _bth === "undefined") {
  console.log("BTH: unknown type", bthIdx);
  result["alarmCode"] = "BTH_UNKNOWN_TYPE";
  break;
}

let valueSize = getByteSize(_bth.t);
let rawBuffer = buffer.slice(0, valueSize);
let _value = this.getBufValue(_bth.t, rawBuffer);

if (_value === null) {
  break;
}
```
- **Unknown object ID** (`BTH[bthIdx]` undefined): logs via `console.log`,
  sets `result["alarmCode"] = "BTH_UNKNOWN_TYPE"` (surfaced to the binding
  as `oh-blu.alarm`, handled by `ShellyBluApi`'s `SHELLY2_EVENT_BLUALARM`
  case), then `break`.
- **Known object ID but truncated buffer** (`getBufValue()` returns `null`
  because `buffer.length < getByteSize(type)`, i.e. the payload was cut
  short mid-value): silently `break` — no `console.log`, no `alarmCode`,
  no signal to the binding at all. The event is simply emitted with
  whatever fields were decoded before the truncation, indistinguishable
  from a legitimately short/partial BTHome packet.

This makes a real decode failure (corrupt/truncated advertisement) silently
indistinguishable from BTHome's intentionally-partial multi-packet model
(the same partial-payload behavior BACK-066 investigates) — anyone
debugging a "field X never shows up" report has no log line to rule out
truncation as the cause.

**Fix (not yet scoped):** mirror the unknown-type branch — add a
`console.log("BTH: truncated buffer for type", bthIdx, "need", valueSize,
"got", buffer.length)` (or similar) before the `break`. Whether it also
deserves its own `alarmCode` (e.g. `BTH_TRUNCATED`) vs. staying log-only is
an open question — the unknown-type case reaching the binding as a visible
`oh-blu.alarm` event says something meaningfully different than a merely
truncated read.

---

### BACK-069 · README: `firmware` channel row missing from BLU H&T/Distance/Remote tables · P3 · C1

`created: 2026-07-21`

**Context:** found while hardening PR #19893 (`shelly_bluweather`, WS90
support). WS90's `device` group table in the README lists a `firmware`
row; the sibling BLU device tables directly above it (H&T, Distance,
Remote) don't — H&T is missing its entire `device` group, including
`gatewayDevice`. The creation condition in
`ShellyChannelDefinitions.createDeviceChannels()`
(`!profile.fwVersion.isEmpty() || profile.isBlu`, and the identical
gate on `gatewayDevice`) applies to **every** BLU device class equally,
not just WS90, so this is a genuine README gap, not WS90-specific
documentation. Predates `shelly_bluweather` — the gating code was
introduced in `91c2251df6`/`3034465f6c`, both on `main` already.

A fix was drafted and briefly committed on `shelly_bluweather`
(commit `730a286322`) but dropped per explicit scope-discipline
feedback: this branch's PR should only touch what it itself introduces
or changes, and fixing pre-existing sibling-table gaps — even a
same-file README edit — is out of scope for a WS90-focused PR. Belongs
in its own small doc-only PR instead.

**Fix:** add a `firmware` row (and, for H&T, a full `device` group with
`gatewayDevice` + `firmware`) to the H&T, Distance, and Remote channel
tables in `README.md`, matching WS90's existing row wording
("Firmware version (may be empty — not all firmware versions
report it)"). Pure doc change, no code change needed — verify table
column alignment (one sentence per line, aligned columns) and run
`markdownlint-cli2` with `.github/markdownlint.yaml` before commit.

---

### BACK-070 · BLU watchdog fallback is a single wrong hardcoded value for every device type · P3 · C2

`created: 2026-09-08` · `researched: 2026-09-08`

**Context:** found while extending `shelly_fix_sleepreinit` (Gen1/Gen2+
sleep-device watchdog timeout fix, issue #21289) to ask whether BLU
devices have the same "watchdog never matches the real report interval"
problem. They do, but the fix is not a drop-in of the Gen2+ approach —
BLU devices have no queryable settings/status at all (no HTTP/RPC config
endpoint reaches the device itself), so any interval has to come from
the official spec, not from the device.

`ShellyBluApi.getDeviceProfile()` (`ShellyBluApi.java:167`) sets the
same fallback for **every** BLU device type with `hasBattery`:

```java
profile.settings.sleepMode.period = 720 + 10; // device should report fw + battery every 3h
```

The comment itself is wrong on its face — `720 + 10` minutes is 12h10m,
not 3h — but the real problem is deeper. Checked
`shelly-api-docs.shelly.cloud/docs-ble/Devices/BLU/*` per currently
supported type:

| Type | Unconditional periodic report | Interval | Configurable? |
|---|---|---|---|
| BLU H&T | yes, always on, doc says "there are no device specific settings" | fixed 1 minute | no |
| BLU TRV | yes, always on | fixed 8s | no — but the binding doesn't create Things for BLU TRV yet (`ShellyBluApi.java:309`, "we don't support BLU TRV yet"), so not actionable today |
| BLU Motion / DW / Button / WallSwitch4 / RCButton4 / Distance / Remote | only if the optional **Beacon mode** is turned on via the Shelly app (BLE GATT characteristic) | **undocumented** — not stated anywhere, default on/off state also undocumented | yes, opaquely — set only from the phone app, invisible to the gateway/binding |

So only H&T (and TRV, moot for now) have a real fixed number to use. For
every other type, "no report for N hours" is not evidence of a dead
device — it may just mean nothing happened (a Door/Window sensor that
hasn't opened in days is normal, not offline) — a period-based watchdog
is the wrong model for these unless/until beacon-mode state and its
interval become queryable.

Also confirmed while researching: `oh-blu-scanner.js`'s only dedup is by
BTHome `pid` (drops a literal retransmission of the same packet); it
does not suppress genuine unchanged-value periodic reports, so any
beacon that reaches a hub — event-triggered or periodic — does reach
`ShellyBluApi.onNotifyEvent()` → `restartWatchdog()` correctly. The gap
is purely in what fallback period `getDeviceProfile()` seeds before any
report has arrived, not in event delivery.

**Decision (2026-09-08):** explicitly deferred, not fixed. Presented as
a per-type split (real value for H&T, corrected/labeled conservative
fallback for the rest) — user declined: "skip, information is too
sloppy, could break the whole BLU support." Leave the existing
(stale-commented) fallback as-is; do not touch `ShellyBluApi.java:167`
without new information.

**If revisited:** the H&T-only case is the safe subset (single
documented, non-configurable, always-on interval) — start there rather
than attempting all BLU types at once. Confirm the 1-minute claim
against a second source (real device capture) before changing behavior,
since this session's evidence is docs-only (a `WebFetch`-summarized
page, not a primary-source quote).

---


### BACK-071 · Virtual Number: map `meta.ui.unit` to UoM item types · P3 · C2

`created: 2026-10-03` · `researched: 2026-10-03` (feasibility check only, nothing implemented) · issue #21851

**Scope extended (issue):** also map the display type (`meta.ui.view`: Field/Slider/Progress bar/Label/Hidden per device UI) — Label/Progress bar → read-only, Slider → min/max/step (Dimmer for % 0..100), Hidden → still create the channel as advanced. JSON values beyond `field` unconfirmed, capture from a device first.

**Idea:** a Virtual Number component with a unit (e.g. °C) should become a `Number:Temperature` channel, `%` a Dimmer, and other simple units their matching dimension, instead of the plain `Number` (`vcompNumber`) created today on branch `shelly_vcomponents`.

**Findings:**
- No new XML channel types are needed: openHAB core 5.2.1 `ChannelBuilder.withAcceptedItemType(String)` sets the item type per channel. Keep `vcompNumber` and set e.g. `Number:Temperature` in `createVirtualComponentChannels`. Main UI linking uses the channel's item type. Not yet verified on a running instance.
- The API docs (`/gen2/DynamicComponents/Virtual/Number`) list `meta.ui.unit` as a plain string (example `"$"`). They don't say whether it is free text and don't list the `view` values (only `field` documented; captures show `button`, `dropdown`). No real device sample with a unit exists. Treat the unit as user text and map through an explicit whitelist (trim, ignore case), never by trusting the openHAB unit parser.
- Trap: openHAB parses bare `C` as coulomb and `F` as farad. Special-case them to °C/°F. `°C`, `°F`, `%`, `W`, `kW`, `Wh`, `kWh`, `V`, `A`, `lx`, `s`, `min`, `h` parse correctly. Currency (`$`, `€`) stays plain `Number`.
- `%` → Dimmer only when min/max fit 0..100 (1:1), otherwise `Number:Dimensionless`. Don't scale an arbitrary min/max range onto Dimmer: the existing state description (min/max/step) already gives a slider in Main UI, and scaling hides the real value (a 15..30 set point of 22 would show as 47 %) and can drift on round-trip.

| Device unit   | Item type                                  |
| ------------- | ------------------------------------------ |
| °C, C         | Number:Temperature                         |
| °F, F         | Number:Temperature                         |
| % (0..100)    | Dimmer                                     |
| % (other)     | Number:Dimensionless                       |
| W / kW        | Number:Power                               |
| Wh / kWh      | Number:Energy                              |
| V / A         | Number:ElectricPotential / ElectricCurrent |
| lx            | Number:Illuminance                         |
| s / min / h   | Number:Time                                |
| anything else | Number (as today)                          |

**Touch points:**
- `ShellyChannelDefinitions.createVirtualComponentChannels`: set the item type from the unit.
- `ShellyVirtualComponents.updateVirtualComponents`: today replaces a channel only on a label change. Also replace it when the item type changes (unit edited on the device). Linked items must then be relinked; no migration, since Things are re-created.
- `updateVirtualComponentChannel`: publish `QuantityType`/`PercentType` instead of `DecimalType`.
- `handleVirtualComponentCommand`: convert the command to the device unit (`toUnit`) before the min/max check and `Number.Set`.
- `getStateDescription`: pattern `%.2f %unit%` for mapped types, literal unit for plain Number.
- README table plus parameterized tests for mapping, state publishing and command conversion.

**Placement:** fold into C3 ("Provide Enum options and Number range of Virtual Components") or add a separate C6.

### BACK-073 · Gen1 basic-auth auto-activation fails the request that succeeded · P2 · C1

`created: 2026-10-09` · `researched: 2026-10-09`

**Context:** found while reviewing `ShellyHttpClient` for PR #20386 (`shelly_refapi2rc`); out of that PR's thread-safety scope.

`ShellyHttpClient.httpRequest()` catches a 401 from a Gen1 device, sets `basicAuth = true` and retries with `innerRequest()`.
When the retry succeeds, the following rethrow condition still holds (`!e.isTimeout() && !apiResult.isHttpServerError() && !apiResult.isNotFound()`), so the original 401 exception is thrown.
The first request after auto-activation (after restart or password change) therefore fails; the next poll works because `basicAuth` stays set.

**Fix:** return `apiResult.response` directly after the successful basic-auth retry.

### BACK-074 · `ShellyHttpClient.innerRequest()` swallows the thread interrupt · P3 · C1

`created: 2026-10-09` · `researched: 2026-10-09`

**Context:** found in the same `ShellyHttpClient` review (PR #20386), not a thread-safety issue.

`innerRequest()` catches `InterruptedException` together with `ExecutionException | TimeoutException | IllegalArgumentException` and wraps it in `ShellyApiException` without `Thread.currentThread().interrupt()`.
`ShellyBaseHandler` cancels the poll job with `cancel(true)` on dispose; the interrupt is lost, so a running cycle keeps issuing HTTP calls until it ends by itself.

**Fix:** restore the interrupt flag in that catch block (separate `catch (InterruptedException e)` or `if (e instanceof InterruptedException)`).

### BACK-076 · BLU button index not bounds-checked · P3 · C1

`created: 2026-10-09` · `researched: 2026-10-09`

**Context:** found in the `ShellyBluApi` robustness review (PR #20386).

`onNotifyEvent()` reads `deviceStatus.inputs.get(bttnIdx)` without checking the index against the list size or the element for null.
A multi-button packet with more buttons than the profile created inputs for throws `IndexOutOfBoundsException` and drops the whole event.

**Fix:** skip (and log at debug) indexes outside `deviceStatus.inputs`, and null elements.

### BACK-077 · RuntimeException in the status poll cancels polling for good · P2 · C2

`created: 2026-10-09` · `researched: 2026-10-09`

**Context:** found in the `Shelly1HttpApi` robustness review (PR #20386).

`Shelly1HttpApi.getSensorStatus()` uses `status.tmp.units.equals(...)` for Sense devices without a null guard, so a missing `tmp`/`units` throws an NPE.
`ShellyBaseHandler.refreshStatus()` catches only `ShellyApiException`, and the status job is a plain `scheduleWithFixedDelay(this::refreshStatus, ...)`.
Any `RuntimeException` therefore suppresses all further runs silently; the Thing stays ONLINE with frozen values.

**Fix:** null-guard `tmp`/`units` in `getSensorStatus()`; catch `RuntimeException` in `refreshStatus()` (log + mark Thing offline/retry) so the scheduled job survives.

### BACK-078 · Plus Smoke never connects its outbound WebSocket · P2 · C2

`created: 2026-11-05` · `researched: —`

**Context:** reported by ErikDB87 in PR #21960 (comment 6642673055) for two Plus Smoke detectors, fw 2.0.3.

`Ws.GetStatus` shows `connected:false`; a tcpdump on :8080 stays empty on button and natural wake-up, and no NotifyStatus arrives. An initialized ONLINE Thing is not polled while asleep, so its data never refreshes and the watchdog takes it OFFLINE after about 27 h. The Gen1 Flood does push (CoIoT ~0.2 s before the announcement).

**Next:** get `Ws.GetConfig` (enable, server URL/port, ssl_ca) from the device and compare with what the binding installs during init. Fix the root cause first; "poll an ONLINE battery Thing on wake-up if no push arrived" is only a workaround.

### BACK-079 · Gen2 mDNS announcements are handled twice · P3 · C1

`created: 2026-11-05`

**Context:** PR #21960. Gen2 devices announce under `_http._tcp` and `_shelly._tcp`, each with its own participant, so `createResult` runs twice per announcement: two discovery HTTP calls and two `onDeviceWakeup()` calls (the second refresh is dropped by `statusRefreshRunning`).

**Fix:** handle the announcement in one participant only, or dedupe per service name within a short window.

### BACK-080 · mDNS discovery probes already-added Things on every announcement · P3 · C2

`created: 2026-12-12`

**Context:** PR #22788 field test (scheuerer, Shelly Camera fw 2.3.99-cam14): repeated `EOFException` on `GET /shelly` / `POST /rpc` and `Connection reset by peer` during discovery, camera Thing stays online. `ShellyMDNSDiscoveryParticipant.createResult` → `ShellyBasicDiscoveryService.createResult` runs `getDeviceInfo()` + `getDeviceProfile()` for each announcement, also when a Thing for the service name already exists; the inbox ignores that result anyway. Busy devices with little RAM (camera with RTSP + WebSocket) close the extra connection. EOF is classified by `isConnectionError()` and never retried. Analysis from code; tester's TRACE log pending.

**Fix idea:** when `thingTable` already has a Thing for the service name, skip the HTTP probe and only call `handleAnnouncement()`/`onDeviceWakeup()` (today it runs only when a result was built). Check that core doesn't need the result for known Things. Handle together with BACK-079 (double announcement). Separate PR, not camera scope; wait for user go.

