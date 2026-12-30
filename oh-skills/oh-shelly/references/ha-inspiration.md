---

name: ha-inspiration
description: Home Assistant Shelly integration — features and patterns worth adapting to the openHAB binding. Actionable items only; no internal comparison.
metadata:
  type: reference
---

# HA Shelly Integration — Binding Improvement Ideas

<!-- KEYWORDS: HA Shelly, Home Assistant, binding improvement, data-driven channel creation, removal_condition -->

Sourced from `homeassistant/core` + `aioshelly` (reviewed 2026-06-14).

---

## 1. Data-Driven Channel Creation (Priority: High) — ✅ Done

`createEMeterChannels()` is now purely data-driven (verified in source, 2026-09-13): the blanket `gen2 ||`
override is gone, replaced by an `always` flag scoped only to the two device classes that genuinely need
it (3EM's fixed 3-phase layout, EM-50's variable clamp count) plus per-field null checks for everything
else — matching HA's `removal_condition` approach this section originally proposed. See
`devices/meter.md` for detail.

---

## 2. Virtual Components (Priority: High) — superseded by `devices/vcomponents.md`

**What HA does:** calls `Shelly.GetComponents({"dynamic_only": True})`, enumerates keys 200–299, and maps each virtual component type to an entity platform (boolean/toggle → switch, number/slider → number entity, enum/dropdown → select, text → text, button → button).

This HA comparison is what originally prompted the feature — the actual design and implementation went
well beyond the rough sketch first drafted here (topic DTO, Group/Button support, StateDescription
options, dedicated command dispatch). **Don't use the old 4-step sketch below as a task list — it's kept
only as the historical HA reference.** For current status and the real design, see
`devices/vcomponents.md` and `branches.md` (branch `shelly_vcomponents`: substantial implementation
done, not yet merged/PR'd as of 2026-09-13).

**Note:** virtual component IDs 200–299 are user-definable — hardcoding DTO fields per ID is not viable. Dynamic enumeration is required (this held up in the actual implementation too).

---

## 3. BLU TRV — Climate Thing Type (Priority: High) — superseded by `backlog.md` BACK-013

**What HA does:** models BLU TRV (`SBTR-001AEUV`) as a climate entity — `current_temperature`/`target_C`,
HVAC action from valve position, external-temperature override, HEAT-only mode, BLE-MAC unique ID.

Still genuinely unimplemented (confirmed 2026-09-13: `ShellyBluApi.java` explicitly ignores BLU TRV
status fields with a "we don't support BLU TRV yet" comment) — but **`backlog.md`'s BACK-013 is now the
authoritative source**, not the sketch below: it has a real device API dump, a corrected RPC method
name (`Trv.*`, not `TRV.*`), the actual nested response shape, and an explicit MVP-scoped build plan.
This section's original HA-side description remains useful background; treat the old "Binding action"
steps as superseded rather than a task list.

---

## 4. Meter Count via `Shelly.GetComponents` (Priority: Medium)

**Problem in current binding:** `numMeters` is inferred from DTO field presence (`dc.pm10 != null`, `dc.em10 != null`, `dc.em11 != null`) — fragile and historically buggy (see `devices/meter.md` §`numMeters` Resolution).

**HA approach:** `aioshelly` calls `Shelly.GetComponents` at setup and iterates the component list, counting all `pm1:N`, `em:N`, `em1:N` keys. The count is exact, device-reported, and requires no guessing.

**Binding action:** in `Shelly2ApiClient.initProfile()`, after `Shelly.GetConfig`, optionally call `Shelly.GetComponents` and count meter component keys to set `numMeters`. Keeps the existing DTO-fallback path as a safety net.

**Caveat:** adds one HTTP round-trip at init. Only worthwhile if the current DTO heuristics continue to cause bugs. Mark as **maybe**.

---

## 5. OTA Firmware Update Channels (Priority: Medium)

**What HA does:** exposes two `update` entities per device — stable channel and beta channel. Beta is disabled by default. Shows available version string, current version, and live progress percentage.

**Binding action:**
- Add `device#firmwareAvailable` (String, read-only) showing available stable version.
- Add `device#firmwareBeta` (String, read-only) showing available beta version (disabled by default).
- Populate from `status.sys.available_updates.stable.version` / `beta.version` (Gen2+) or `status.update.new_version` (Gen1).
- OTA trigger: existing Shelly Manager / thing action already handles this; these are informational channels only unless a trigger channel is also desired.

---

## 6. KVS (Key-Value Store) Read/Write (Priority: Maybe)

**What HA does:** exposes `Shelly.GetKVS` / `Shelly.SetKVS` as device actions, allowing scripts and automations to read/write persistent key-value pairs stored on the device.

**Binding action:** could be a thing action (`getKVS(key)` → String, `setKVS(key, value)`) rather than channels, since the key space is arbitrary. Useful for script-integration workflows.

**Note:** niche use case; consider only after virtual components are implemented.

---

## 7. Button Events as Named Trigger Channels (Priority: Low / Already adequate)

**What HA does:** models button press events as `EventEntity` instances with typed `event_types` lists (`single_push`, `double_push`, `triple_push`, `long_push`). Entities have history and are first-class UI objects.

**Current binding:** uses `postEvent()` → `device#button` trigger channel. Functionally equivalent; HA's model is more discoverable in the UI but not a bug or missing feature.

**No action required** unless trigger channel discoverability becomes a user pain point.

---

## 8. Orphaned Channel Cleanup (Priority: Low)

**What HA does:** on every device re-init, runs `async_remove_shelly_rpc_entities()` using regex matching on unique IDs to remove entities whose component no longer exists (e.g. virtual component deleted from device via script).

**Current binding:** `updateChannelDefinitions()` is additive only — stale channels from deleted virtual components or mode changes persist until the thing is deleted and re-added.

**Update (2026-09-13): the mechanism this section asked for now exists**, proven on a real device class —
`ShellyComponents.reconcileLoraChannels()` computes an obsolete-channel set and calls
`ShellyThingInterface.removeChannels(Set<String>)` to drop them. This is exactly the reconciliation
pattern needed for virtual components too; `devices/vcomponents.md` already calls for reusing it rather
than inventing a new one. No new general-purpose mechanism is needed — just apply the existing
`removeChannels()` pattern when virtual components (or any other dynamic-component family) merge.

---

## 9. BLU/BTHome/WS90-specific comparison (Priority: informational — no code changes made)

Targeted follow-up to the general review above, done in response to a direct "verify our BLU/WS90
implementation against HA" request on `shelly_bluweather`/#19893. Findings only, nothing implemented.

**HA's official Shelly integration has no WS90 support at all.** Multiple 2025/2026 community threads
confirm the WS90 is not discovered or decoded by `homeassistant/components/shelly` even when relayed
through a Shelly BLU Gateway that HA *does* see — users resort to manual template sensors on the raw
gateway BTHome payload. An open, unanswered GitHub discussion
(`home-assistant/discussions#1502`, Oct 2025) asks for exactly this feature. **There is no HA/aioshelly
reference implementation to compare our WS90 decode/channel logic against** — on this device class the
openHAB binding is ahead, not catching up.

**Real bug class found by analogy, not present in our code:** `home-assistant/core#92758` — HA's
BTHome parser threw `KeyError` on an unrecognized object ID/value (a BLU button's periodic "beacon"
packet carrying no keypress), which re-fired the *last* button-press event on every beacon instead of
being ignored. Checked our button-trigger path for the same class of bug — not applicable, since BLU
buttons aren't part of the accumulator pattern and beacon packets simply produce empty decode results
here, not stale-event replay. No fix needed, but worth a regression eye if trigger-style channels are
ever added to an accumulator device class.

**Confirmed correct-by-spec, not a bug:** `oh-blu-scanner.js`'s `unpack()` (`BTH: unknown type` →
`break`, line ~201) abandons the rest of a BTHome payload on hitting an unrecognized object ID. This
looks alarming next to HA's crash bug above, but BTHome encodes no explicit per-object length — an
unknown type ID means the byte length can't be determined, so any parser (ours or `bthome-ble`) must
stop rather than guess and misparse subsequent bytes as garbage object IDs. This is inherent to the
format, not a defect. It does reinforce why `blu-audit.md §3`'s multi-packet accumulation matters: if
a WS90 firmware update ever prepends a not-yet-supported object ID to a packet, every field normally
decoded from *that specific packet* silently stops updating (console.log only, no user-facing warning)
until the scanner's `BTH[...]` table is extended — the other packets in the same accumulation cycle are
unaffected.

**Gap closed (confirmed 2026-09-13):** the encrypted-BTHome-advertisement silent-failure gap this
finding described is now fixed, and better than the "log a warning" fallback originally suggested here —
`ALARM_TYPE_BTH_ENCRYPTED` (`ShellyBindingConstants.java`) is a first-class alarm code surfaced when a
device reports an encrypted advertisement, and the encryption/version pre-check moved on-device into
`oh-blu-scanner.js` (see `BTHomeDecoder.java`'s header comment) so it's caught before the payload is
even forwarded. HA's ecosystem (`bthome-ble`) still only supports a configurable bind key for actually
*decoding* encrypted payloads — that remains a gap on both sides, not something either implementation
has solved, but a misconfigured/encrypted BLU device is no longer silent here.

**Real, HA/aioshelly-documented bug class that also affects us, root-caused outside our code:**
`home-assistant/core#126988` — a Shelly BLE gateway's *default* scan interval/window (320 ms / 30 ms)
is narrow enough that a sensor's burst of advertisement packets can be systematically missed for
minutes to hours; fixed on the HA side by users manually tuning the gateway's own `BLE.SetConfig` scan
parameters (200 ms / 50 ms), not by any client-side code change. WS90's multi-packet split
(`blu-audit.md §3`) makes it *more* exposed to this than single-packet BLU devices, since every
additional packet a full snapshot depends on is another chance to fall in a scan gap — a systematically
missed wind-only packet, for example, would leave `windSpeed`/`windDirection` stale indefinitely with
no local timeout to flag it. Potential feature (not implemented): a documented recommendation in the
binding's README/WS90 device page to tune gateway scan interval/window for WS90 setups, and/or a
staleness/last-seen-per-field timeout so an indefinitely-stuck accumulated value can be surfaced
instead of silently treated as current.

**User-reported feature gap, not an implementation target:** a HA community discussion notes the WS90
only broadcasts *cumulative* rainfall via BTHome, not a daily total — a WS90 firmware/BTHome-spec
limitation, not something either HA's or our decode layer can fix. A derived "rain since local
midnight" channel computed client-side from the cumulative value would be a possible binding feature,
independently of anything HA does, if the user wants it.

## 10. Connection/Transport Layer (Priority: see individual items) — 2026-09-10 pass

Targeted follow-up comparing `aioshelly`'s `rpc_device/wsrpc.py`/`device.py` against
`Shelly2ApiRpc`/`Shelly2RpcSocket`, prompted by a request to cross-check the binding's Gen2+
connection-handling constraints (full detail: the private network audit (`.claude/network-audit.md` in the bundle);
protocol-spec background: `gen2-protocol-deepdive.md`).

- **TLS/WSS support (Priority: High — validates audit finding F1).** `aioshelly` connects via
  `ws_connect(scheme="https" if use_ssl else "http", ...)` with an explicit `ssl=verify_ssl` flag
  (unvalidated by default, matching Shelly's self-signed device certs). The binding has none —
  hardcoded `ws://`/`http://` throughout (`ShellyApiConfiguration.java`, `Shelly2RpcSocket.java`).
  HA's shipped implementation proves this is a solved, well-trodden design, not speculative work —
  raises confidence for the private network audit (`.claude/network-audit.md` in the bundle) Phase 3.
- **WS-channel auth retry (Priority: High — validates audit finding A3).** `aioshelly`'s
  `_rpc_call_with_auth_retry()` catches a 401 arriving over the WebSocket channel and retries the
  *same* in-flight call with the fresh challenge. The binding's WS path only updates cached
  `authInfo` for *future* calls — the request that triggered the 401 is dropped.
- **Digest `nc` increment (Priority: Medium — validates audit finding A2).** `aioshelly` increments
  `nc` per nonce reuse, matching the spec's documented nonce-reuse model (a nonce is valid for up
  to 30,000 requests via incrementing `nc`, not a fixed value). The binding always sends
  `nc="00000001"`.
- **Device-ID-based inbound resolution (Priority: Medium — validates audit finding E1).**
  `aioshelly`'s inbound `WsServer` identifies a connecting device by parsing the `src` field of the
  first frame (MAC-derived), falling back to source IP only if no id-based subscriber matches. The
  binding does the reverse for native Gen2+ (IP-only; BLU already has a working MAC-based
  precedent per E1). Independent convergence on the same design is a strong signal E1 is worth
  prioritizing.
- **No inbound auth (Priority: none — confirms an existing decision, not a gap).**
  `aioshelly`'s `WsServer.websocket_handler()` completes the WS upgrade unconditionally, no
  credential/IP check at all. Same property as the binding's `Shelly2EventServlet` (audit finding
  D1). Reinforces that D1's "out of scope, trusted-LAN deployment assumption" call is an accepted
  industry-wide tradeoff, not an oversight unique to this binding.
- **Transport model difference (informational, not a gap).** The binding polls via HTTP
  continuously (~60s) *in addition to* the persistent WS; `aioshelly` treats WS as primary and only
  polls selectively for the few calls with no push equivalent. The binding's heavier model is more
  resilient to a silently-dead WS session (see audit finding F2) at the cost of more baseline
  traffic — a legitimate tradeoff, not a defect, but it explains why F2 matters less urgently here
  than it would in a WS-only design.

## Sources (§1-8, 2026-06-14 pass)

- `homeassistant/core` — `homeassistant/components/shelly/` (sensor.py, coordinator.py, entity.py, switch.py, climate.py, event.py, update.py, diagnostics.py, const.py)
- `aioshelly` — `rpc_device/device.py`

## Sources (§9, BLU/BTHome pass, this session)

- `bthome.io` BTHome v2 spec (encryption, object-ID length semantics)
- `home-assistant/core` issues #92758, #126988
- `home-assistant/discussions#1502`
- Shelly/Ecowitt community threads on WS90 + Home Assistant (community.home-assistant.io, community.shelly.cloud)
- Local: `oh-blu-scanner.js` (`unpack()`), `ShellyBluJsonDTO.java`

## Sources (§10, connection/transport pass, 2026-09-10)

- `aioshelly` — `rpc_device/wsrpc.py` (`WsRPC`, `WsServer` classes), `rpc_device/device.py` (`RpcDevice`)
- Local: `Shelly2RpcSocket.java`, `Shelly2ApiRpc.java`, `ShellyApiConfiguration.java`
- the private network audit (`.claude/network-audit.md` in the bundle) (findings F1, F2, A2, A3, E1, D1)
