# Shelly BLU / BTHome Audit

<!-- KEYWORDS: BLU audit, BTHome, oh-blu-scanner.js, ShellyBluJsonDTO, ShellyBluApi, BTHome object ID, BTHome spec, multi-packet, partial payload, sensorData accumulation, WS90, BLU device -->

Standing PR-review aspect for any PR touching `oh-blu-scanner.js`, `BTHomeDecoder.java`,
`ShellyBluJsonDTO.java`, `ShellyBluApi.java`, or adding/changing a BLU device class (button, remote,
distance, H&T, door/window, WS90, etc.). Run this in addition to the generic `oh-generic` review
checklist and `channel-audit.md` — BTHome-over-BLE decoding has failure modes neither of those
checklists knows about.

**Architecture (as of `shelly_fixohscanner`, 2026-07):** full BTHome object decoding lives in
`BTHomeDecoder.java` on the binding side. `oh-blu-scanner.js` only pre-filters BTHome advertisements
(encryption/version flag, packet-id duplicate dropping) and forwards raw hex — it no longer decodes
object payloads itself. This was a direct fix for #21276 (Gen3 Plug S / BLU Gateway devices running
the on-device script out of memory). Everywhere below that used to say "the JS `BTH[...]` table", read
`BTHomeDecoder.BTH`.

## 1. BTHome object-ID table accuracy

`BTHomeDecoder.BTH`'s table maps each BTHome object ID (hex) to a Java type, byte length, and scale
factor, which drives what gets decoded out of the raw advertisement and what JSON key it's published
under. Any PR adding or changing an entry in this table must be cross-checked against the
official spec (`bthome.io/format/`) field by field: hex ID, type, byte length, scale factor. Do not
accept an entry as correct because it "looks plausible" or matches a similar existing entry — verify
it against the spec directly, including extended-range IDs (`0x40`+) that are easy to assume are
non-standard homebrew but are often officially defined (e.g. `0x5E Direction`, `0x5F Precipitation`
are real BTHome IDs, not scanner-specific extensions).

**Severity:** `MAJOR` — a wrong scale factor or byte length produces a silently wrong numeric value
with no error, not a crash.

**This table's scale factor is also the authority for the binding-side precision chain** — see
`channel-audit.md §5`'s `DIGITS_xxx` ⟷ display-pattern ⟷ source-resolution check. A BTHome object
with `f: 0.01` justifies a 2-digit `DIGITS_xxx` constant and a matching `%.2f` display pattern; don't
let the Java-side constant drift from what this table actually says the wire resolution is.

## 2. Decode → DTO field-name matching

`BTHomeDecoder` emits JSON keys directly from each BTHome object's `name` field. The Java
DTO's `@SerializedName` in `ShellyBluJsonDTO.Shelly2NotifyBluEventData` must match that string
exactly, including case (`"UVIndex"` vs `"uvIndex"` would silently deserialize to `null` forever,
no exception). When two different object IDs decode to the same display name (e.g. BTHome `0x02`
int16×0.01 and `0x45` int16×0.1 both decode to `"Temperature"`), the DTO field can't tell which one
produced a given value after the fact — if a PR's README or channel description claims a specific
object ID was used, verify that claim against the actual raw-byte test fixture (does the encoded
value match a ×0.01 or ×0.1 scale?), not just accept it on faith. Document ambiguous cases with a
comment noting which ID the target device is known to send.

**Severity:** `MAJOR` for a field-name mismatch (silent permanent null); `MINOR` for an unverified/
undocumented object-ID claim in docs.

## 3. Event granularity — one BLE packet per event, not one device-snapshot per event

`oh-blu-scanner.js` emits one `oh-blu.data` event per received BLE advertisement packet, not one
event per logical "device snapshot." A multi-sensor BLU device (e.g. WS90, which reports
temperature/humidity/wind/rain/pressure/etc.) routinely splits its readings across multiple
sequential packets. Any new BLU-consuming code must treat every sensor field as independently
optional on every event — never assume two fields that logically belong together will arrive in the
same packet.

The established pattern for handling this (see `ShellyBluApi.onNotifyEvent()`) is:
- A **persistent, class-level `sensorData` instance** that survives across calls, so later packets
  add to what earlier packets already established rather than replacing it.
- **Independent `!= null` guards at both hops**: DTO field → `sensorData` accumulator, and
  `sensorData` accumulator → channel update. A field wired at only one of the two hops either loses
  data silently (missing accumulator guard: a later null-payload packet could overwrite a
  good value — check this specifically, since the DTO field itself is transient per-event, only
  `sensorData` is durable) or crashes/misbehaves on a partial payload (missing channel-update guard).

Flag any new field wiring that skips either guard, or that reads directly from the per-event DTO
instead of the accumulated `sensorData` when producing a channel update.

The same rule applies to **derived state that is remembered between packets**, not just to channel
values — this is the easy one to miss, because such code often *legitimately* needs to know whether
the current packet carried a field. Keep the two questions apart: "is this value currently true?"
must be answered from `sensorData` (the accumulator), while "did *this* packet report it, so may I
refresh a timestamp / count an event?" is the only thing `blu.<field> != null` may be used for.
Writing `boolean x = blu.f != null && <accumulator condition>` conflates them and silently resets
the remembered state on every packet that happens not to carry `f`. Found 2026-08-30 on
`shelly_ws90ext`: `lastKnownRaining` was derived that way, so any atmospheric-only packet turned
the WS90 `rainSwitch` OFF mid-rain with `rainSwitchHoldoff = 0` (bug-509).

Multi-packet state like this is also written on the BLU event thread and read on the polling thread
(`getSensorStatus()`) — declare such fields `volatile`.

**Severity:** `MAJOR` — a missing guard either loses previously-good data on the next partial packet
or throws/produces a wrong value on first partial receipt.

## 4. Channel creation vs. data-driven update split

Creation-time gating of the form `profile.isWS90 || field != null` (or the equivalent capability
flag for other BLU device classes) intentionally creates every channel for a *known* device class
up front, independent of which packets have arrived yet — this avoids a chicken/egg problem where a
channel can never be created because the field that would trigger data-driven creation hasn't shown
up in the first packet. This is **not** the same anti-pattern `channel-audit.md §3` flags for an
unconditional gate on a channel with no device-specific justification — a capability-flag gate for a
device class is a legitimate, intentional design choice here.

What still must hold: the **update** path (`ShellyComponents.java`'s per-field `if (sdata.x != null)`
checks) keeps its own independent null guard even though creation is unconditional for the class.
Verify a PR doesn't "simplify" this by making the update path also unconditional just because
creation already is — that would write default/zero values to channels that have genuinely never
received data yet, which is exactly the phantom-channel problem `channel-audit.md §3` describes, just
via update instead of creation.

**Severity:** `MAJOR` if the update path becomes unconditional (phantom zero/UNDEF-masking value);
`NIT` if the creation gate is merely inconsistent in phrasing across sibling device classes.

## 5. Multi-packet integration test coverage

DTO-deserialization tests that prove a single partial payload parses correctly (e.g. an
"atmospheric-only" or "wind-only" fixture asserting the *other* fields deserialize to `null`) are
necessary but not sufficient — they only prove the decode step, not the accumulation step. Require
at least one test per BLU device class with multi-packet behavior that drives the real handler entry
point (`ShellyBluApi.onNotifyEvent()` or equivalent) with **two or more sequential partial payloads**
and asserts the resulting accumulated/channel state holds the **union** of both, not just each
payload's fields in isolation. A device class with only isolated-payload DTO tests and zero
multi-call integration tests has an unverified accumulation path, even if the code looks correct on
read-through — this is the one thing DTO-level tests structurally cannot catch.

**Severity:** `MAJOR` test-coverage gap for any BLU device class with more sensor fields than fit in
one advertisement packet; `MINOR`/not applicable for single-field device classes (button, motion)
where there's nothing to accumulate.
