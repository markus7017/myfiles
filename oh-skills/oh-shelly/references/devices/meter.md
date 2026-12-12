# Meter / EMeter Channels

<!-- KEYWORDS: computePF, updateMeters, updateSimpleMeters, updateEMeters, updateAggregatedMeter, updateEmPhase, resolveNumMeters, areChannelsCreated, ShellyChannelMigration, getReplacementChannelName, currentPower, currentWatts, totalEnergy, totalKWH, returnedEnergy, returnedKWH, apparentPower, reactivePower, reactiveWatts, lastPower1, energyHistMin1, energyHistMin2, energyHistMin3, energyAvgLast3Min, accumulatedPower, accumulatedWatts, accumulatedReturnedEnergy, accumulatedReturned, accumulatedApparent, accumulatedWTotal, nmThreshold, nmTreshhold, emeter.pf, a_pf, b_pf, c_pf, isEMeter, numMeters, phaseIdx, applyEm1Data, channel rename, channel migration, createEMeterChannels, createMeterChannels, createChannel, chIndexed, label digit suffix, lastUpdate, phantom meter, non-PM Gen2, Plus 1 meter, resetTotals, CHANNEL_SCHEMA_VERSION, updateMeter, updateDimmerStatus, emeter.isValid, THING_TYPE_CAP_NUM_METERS, deprecated channel constants -->

## Gen2+ API References

Official component docs (not scraped into this repo — fetch when checking a field name/type against spec):

- EM (3-phase energy meter): https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/EM
- EM1 (single-phase energy meter, per-clamp): https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/EM1
- EM1Data (per-clamp accumulated data): https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/EM1Data
- EMData (3-phase accumulated data): https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/EMData
- PM1 (power meter, single relay/plug): https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/PM1
- Voltmeter: https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Voltmeter

## Routing in `updateMeters()`

```java
if ((profile.isRoller || profile.isRGBW2) && !profile.isGen2) → updateAggregatedMeter()
else if (profile.isEMeter)                                     → updateEMeters()
else                                                           → updateSimpleMeters()
```

Gen2 rollers and RGBW2 set `isEMeter=true` and are **not** sent to `updateAggregatedMeter()` — they write meter data inside `updateRollerStatus()` / `updateRGBW2Status()` instead. `isEMeter=true` is set unconditionally for all Gen2 devices (see Do-Not-Repeat) — never treat it as "has a power meter".

## `updateSimpleMeters()` (Gen1 relay)

- Source: `status.meters` (Gen1 only; always `null` for Gen2)
- Unit: `meter.total` in Watt-minutes → divide by `60_000` for kWh
- Guard: `status.meters != null`, `meter.counters.length > 0` before accessing `counters[0]`
- Don't mutate `meter.isValid = false` on the input DTO before `break` — removing a surplus loop entry doesn't require side-effecting the source list; `break` alone is enough.
- Hoist `areChannelsCreated()` before the loop into `boolean createChannels = !thingHandler.areChannelsCreated()` — calling it per-iteration is redundant and hides the intent.

## `updateEMeters()` (Gen1 3EM / all Gen2)

- Source: `status.emeters`
- Unit: `emeter.total` in Wh → divide by `1000` for kWh
- Iterates one entry per meter; group names are `meter1`, `meter2`, `meter3`, …
- Hoist `areChannelsCreated()` before both the `neutralCurrent` section and the emeter loop, same reasoning as above.
- **Channel creation for the loop's group must happen OUTSIDE the `if (emeter.isValid)` block**, with the loop counter `m++` also outside — otherwise a phase reporting `isValid=false` on the very first poll (e.g. no load on that leg) never gets its channel group created, and it's never retried once `channelsCreated=true`.

**Null guards (critical):** fields are `@Nullable Double` on Gen2 startup before the device reports energy data. Write the channel ONLY when the field is non-null:
```java
if (emeter.total != null) {
    double total = emeter.total / 1000;
    updated |= thingHandler.updateChannel(..., CHANNEL_METER_TOTALKWH, toQuantityType(total, ...));
    accumulatedTotal += total;
}
if (emeter.totalReturned != null) { ... accumulatedReturned += totalReturned; }
if (emeter.reactive != null)      { ... CHANNEL_EMETER_REACTPOWER ... }
```
`getDouble(null)` returns `0`, which silently zeroes the channel and overwrites any persisted value — never use it for optional energy fields.

## `updateAggregatedMeter()` (Gen1 roller/RGBW2 only)

Aggregates multiple `status.meters` entries into a single group. Same guards as `updateSimpleMeters()`. Never called for Gen2 devices.

## Channel Reference

| Channel constant | String ID | Unit | Notes |
|---|---|---|---|
| `CHANNEL_METER_CURRENTWATTS` | `"currentWatts"` | W | Active power |
| `CHANNEL_METER_TOTALKWH` | `"totalKWH"` | kWh | Accumulated consumed energy |
| `CHANNEL_EMETER_TOTALRET` | `"returnedKWH"` | kWh | Returned energy feed-in |
| `CHANNEL_EMETER_REACTPOWER` | `"reactivePower"` | VAR | Reactive power — unit is VAR, not Watts; the older name `reactiveWatts` was wrong and was a breaking rename, don't revert |
| `CHANNEL_EMETER_APPARENT` | `"apparentPower"` | VA | Apparent power; data-driven (`emeter.apparentPower != null`) |
| `CHANNEL_EMETER_VOLTAGE` | `"voltage"` | V | Pattern `%.2f` |
| `CHANNEL_EMETER_CURRENT` | `"current"` | A | |
| `CHANNEL_EMETER_FREQUENCY` | `"frequency"` | Hz | Data-driven; pattern `%.2f` |
| `CHANNEL_EMETER_PFACTOR` | `"powerFactor"` | dimensionless | Range −1.0 to 1.0 (signed); type `Number`, NOT `Number:Dimensionless` |
| `CHANNEL_DEVST_ACCUWATTS` | `"accumulatedWatts"` | W | Device-level **instantaneous** sum across meters in one poll cycle — not a time-integral, despite the name |
| `CHANNEL_DEVST_TOTALENERGY` | `"totalEnergy"` | kWh | Device-level energy total (active; replaces deprecated `"accumulatedWTotal"` / device-group `"totalKWH"`) |
| `CHANNEL_DEVST_ACCUAPPARENT` | `"accumulatedApparent"` | VA | Device-level apparent power sum (also instantaneous, not accumulated over time) |
| `CHANNEL_DEVST_ACCURETURNEDENERGY` | `"accumulatedReturnedEnergy"` | kWh | Device-level returned energy sum (active; replaces deprecated `"accumulatedReturned"`) |

**Deprecated device-group constants (migration stubs only — never write new logic against these):**

| Constant | String ID | Replaces with |
|---|---|---|
| `CHANNEL_DEVST_ACCUTOTAL` | `"accumulatedWTotal"` | → `CHANNEL_DEVST_TOTALENERGY` |
| `CHANNEL_DEVST_TOTALKWH` | `"totalKWH"` (device group, not per-meter!) | → `CHANNEL_DEVST_TOTALENERGY` |
| `CHANNEL_DEVST_ACCURETURNED` | `"accumulatedReturned"` | → `CHANNEL_DEVST_ACCURETURNEDENERGY` |

The write site in `ShellyComponents` deliberately still targets the **old** constant `CHANNEL_DEVST_ACCUTOTAL` — `ShellyBaseHandler.updateChannel()` forwards that write to both the old and the new channel, so old Things keep working without a second write call.

## Reactive Power and Power Factor

- **Gen2 `EM.GetStatus` does NOT include reactive power** — only `a/b/c_act_power` (W) and `a/b/c_aprt_power` (VA). `updateEmPhase()` never sets `emeter.reactive` for Gen2 devices.
- **Channel creation is gated:** `createEMeterChannels()`: `(always && !profile.isGen2) || emeter.reactive != null`. Gen1 3EM always creates it (legacy); Gen2 Pro3EM never does (field always null).
- **Power factor:** `computePF(emeter)` returns a `DecimalType` in `-1.0..1.0` — do not clamp to `0..1`. Returns `null` when power/voltage are both zero (no-load state); write `0.0` to the channel instead of skipping the `updateChannel` call (skipping leaves the channel at its last known value indefinitely — pattern: `getDecimal(pf != null ? pf : 0.0)`).

## Frequency Channel Guard

Use a **data-driven** guard only:
```java
addChannel(thing, newChannels, emeter.frequency != null, group, CHANNEL_EMETER_FREQUENCY);
```
Never `(gen2 && !profile.isEM50 && !profile.isRoller)` — that incorrectly creates the frequency channel for Gen2/Gen3 Plus 1PM devices with no frequency measurement. The Plus 1PM frequency channel exists only on Gen4+ firmware (`dc.pm10.freq`) — same data-driven guard applies, no separate generation check needed.

## `CHANNEL_DEVST_TOTALENERGY` — `device#totalEnergy`

**Priority:** `status.totalKWH` when non-null (device-reported hardware total from `em1data:0`/`emdata:0` on an HTTP poll), else `accumulatedTotal` (sum of per-meter `emeter.total / 1000`). Never fall back to `0`.

`status.totalKWH` is cycle-scoped: `fillDeviceStatus` resets it to `null` at the start of every call, and it's only re-set when `em1data:0`/`emdata:0` is present in the current payload. On WebSocket pushes those components are absent, so `accumulatedTotal` is used instead — keeping `device#totalEnergy` consistent with the per-meter channels either way.

`CHANNEL_DEVST_ACCUWATTS` (`device#accumulatedWatts`) is always updated with no null guard: `status.totalPower` if non-null, else the sum of per-meter `emeter.power`.

## `numMeters` Resolution

`ShellyDeviceProfile.resolveNumMeters()` runs from `initProfile()`. Priority order (first match wins):

1. **`fromDevice`** — device reports numMeters directly (Gen1 only; always `-1` for Gen2)
2. **`THING_TYPE_CAP_NUM_METERS`** — static capability map in `ShellyDevices.java` (e.g. `SHELLYPROEM50 → 2`, `SHELLY3EM`/`SHELLYPRO3EM*` → `3`). Takes priority over device-config detection.
3. **`fromDeviceConfig`** — inferred from `Shelly.GetConfig`:
   ```java
   // pm1:0 → 1 (Plus 1PM Gen4); em:0 → 3 (Pro 3EM, 3-phase);
   // em1:0 alone → 1 (EM Mini, single clamp); em1:0 + em1:1 → 2 (Pro EM-50, 2 clamps).
   int fromDeviceConfig = dc.pm10 != null ? 1
           : dc.em0 != null ? 3 : dc.em10 != null ? (dc.em11 != null ? 2 : 1) : -1;
   ```
4. **Relay/roller count fallback** — `hasRelays && isRoller ? numRollers : numRelays`

**Do-Not-Repeat:** `em1:0` alone must give `fromDeviceConfig=1`, not `2` — the condition checks `dc.em11 != null` before returning `2`. Getting this wrong creates a phantom `meter2` group with dead channels for EM Mini.

**Whenever adding a new thing type (or new PM capability to an existing one), add its `THING_TYPE_CAP_NUM_METERS` entry in the same commit** — don't rely on the relay/roller fallback or `fromDeviceConfig` detection to happen to produce the right number (see `cross-cutting-rules.md`).

## Status List Allocation (Gen2)

```java
if (profile.numMeters > 0) {
    profile.status.emeters = new ArrayList<>(profile.numMeters);
    for (int i = 0; i < profile.numMeters; i++) {
        profile.status.emeters.add(new ShellySettingsEMeter());
    }
}
```
`status.meters` is **never** initialized for Gen2 devices (Gen1-only) — any code testing `status.meters` for Gen2 must null-guard it; the pre-allocated `emeters` list is the correct source.

## Apparent Power (Gen2+ EM)

`ShellySettingsEMeter.apparentPower` (field exists — never write apparent-power values into `totalReturned`):
- em1:x path: `em.aptrPower` → `emeter.apparentPower` (in `updateEmStatus(Shelly2StatusEm1)`)
- em:0 path: `em.xAprtPower` → `emeter.apparentPower` (via `updateEmPhase`); `em.totalAprtPower` → `status.totalApparent`

`updateEMeters()` reads `emeter.apparentPower` for `CHANNEL_EMETER_APPARENT`; `updateDeviceStatusTotals()` reads `status.totalApparent` for `CHANNEL_DEVST_ACCUAPPARENT`.

## emdata / em1data JSON Key Reference

All energy values are in **Wh** — divide by 1000 for kWh display, never multiply before storing.

`EM1Data.GetStatus` (Pro EM-50, Plus EM, EM Mini — single-phase clamps):

| JSON key | DTO field |
|---|---|
| `total_act_energy` | `totalActiveEnergy` (Gen4 also uses this key directly — treat as fallback for `totalActiveEnergyA`) |
| `total_act_ret_energy` | `totalActiveReturnedEnergy` (**not** `total_act_ret`) |
| `total_act` | `totalKWH` (device total; also present in emdata:0) |

`EMData.GetStatus` (Pro 3EM — 3-phase):

| JSON key | DTO field |
|---|---|
| `a/b/c_total_act_energy` | `totalActiveEnergyA/B/C` |
| `a/b/c_total_act_ret_energy` | `totalActiveReturnedEnergyA/B/C` (**not** `a_total_ret_energy` etc. — a firmware-key mixup that shipped once before) |
| `total_act` | `totalActiveEnergySum` |
| `total_act_ret` | `totalActiveReturnedEnergySum` (**not** `total_ret`) |

`applyEm1Data()` uses `emData.getTotalActiveEnergy()`/`getTotalActiveReturnedEnergy()` getters — the EMData-vs-EM1Data field-name fallback lives inside the DTO as a getter, not as an inline ternary at the api-client call site, so "which JSON variant reports what" stays DTO-owned knowledge that survives future call sites without duplicating the fallback.

## em1data Multi-Clamp Routing

`em1data:N` belongs to exactly one clamp (`em1:N`). `applyEm1Data(status, slotIdx, emData)`:
1. Sets `status.emeters.get(slotIdx).total` from `emData.getTotalActiveEnergy()`
2. Sets `emeter.totalReturned` from `emData.getTotalActiveReturnedEnergy()`
3. For `slotIdx==0`: also sets `status.totalKWH = emData.totalKWH` (single-clamp device total)

Don't read `totalActiveEnergyB`/`C` from `em1data:0` expecting phase-B/C data — those fields are absent for single-phase clamp responses. A multi-clamp device's clamp-1 energy comes from `result.em1data1.totalActiveEnergyA`, never `result.em1data0.totalActiveEnergyB`.

## Phantom Channel Anti-Pattern

A phantom channel is created in `ShellyChannelDefinitions` but its value is never written by `ShellyComponents` — it stays permanently UNDEF. Recurring root cause: gating channel creation on a field that's present on the DTO but never populated for that device class (e.g. gating `ACCURETURNED`/`ACCUAPPARENT` on `status.emeters != null`, which is true for relay-PM devices even though `updateRelayStatus()` never sets `totalReturned`/`apparentPower` there). Fix pattern: gate on the actual device-class flag that owns the field (`profile.is3EM || profile.isEM50`), not on the presence of the parent DTO object.

## `resetTotals`

`CHANNEL_EMETER_RESETTOTAL` / `CHANNEL_DEVST_RESETTOTAL` both resolve to the same channel-id string `"resetTotals"`, placed in a different group depending on device class:
- Pro 3EM (`profile.is3EM`): single `resetTotals` in the `device` group → `EM.ResetTotals` RPC (resets all phases atomically).
- Everything else with a meter (Pro EM-50, Plus/Pro PM devices): `resetTotals` in each `meterN` group → independent per-meter reset.
- Never wire it to `CHANNEL_GROUP_METER` for Pro 3EM — that would need one API call per phase, which is wrong for an atomic reset. RPC dispatch by component type lives in `Shelly2ApiRpc.resetMeterTotal()`.

## Minute-Energy Channels (energyHistMin1/2/3, energyAvgLast3Min)

All `Number:Energy` / Wh:

- `CHANNEL_METER_ENERGYHISTMIN1/2/3` (`"energyHistMin1/2/3"`) — energy of the previous 1/2/3 complete minutes. Independent samples, NOT averages.
- `CHANNEL_METER_ENERGYAVGLAST3MIN` (`"energyAvgLast3Min"`) — `(minute1 + minute2 + minute3) / 3`, only written once all three minutes are present. The only genuinely averaged channel in the set. (An earlier design had these three as rolling averages instead of independent samples — superseded; don't reintroduce per-slot averaging on minute2/3.)

`lastPower1` (deprecated, `CHANNEL_METER_LASTMIN1`) coexists but is **never created for new devices** — see `cross-cutting-rules.md`. Write sites still post both `lastPower1` (W) and `energyHistMin1` (Wh) for Things that already carry the old channel; `getReplacementChannelName(CHANNEL_METER_LASTMIN1)` returns `null` by design (the W→Wh unit mismatch rules out a dual-write migration rule).

- **Gen2+ `aenergy.by_minute` is mWh** → `Shelly2ApiClient.byMinuteToWh()` divides by 1000; slot 0 must be non-null or the whole array is treated as absent (clock not synced).
- **Gen1 `counters[]` is W-min**: `lastPower1` = raw value (numerically the avg W of that minute); `energyHistMin1` = value ÷ 60 (Wh). Never multiply by 60.
- `createChannel()`'s label digit-suffix logic must not fire for `energyHistMin1/2/3`/`lastPower1` — see `cross-cutting-rules.md` for the general rule; mechanics in `developer.md`.
- DTO: `ShellySettingsEMeter.energyByMinute` is `@Nullable Double @Nullable []` (both dims nullable). JDT does not track array-element flow — copy `byMinute[i]` into a local before null-check + use.
- CoIoT v1 "energy counter 1/2 [w-min]" are ignored (only counter 0 is used). CoIoT v2 has no per-minute counters.

## Channel Migration Architecture

- `ChannelMigrationRule` ids use an explicit exact/wildcard syntax: `"group#name"` (exact — matches only that group) or `"groupPrefix*#name"` (wildcard — matches every group whose name starts with `groupPrefix`, e.g. `meter*#totalKWH` matches `meter`, `meter1`..`meter4` but not `device`). Build ids via `mkChannelId()`/`mkWildcardChannelId()` in `ShellyUtils` — there is no implicit bare-name-matches-any-group behavior; a bare name with no group matches nothing.
- Rules for singleton groups (`device`, `nmeter`) use `mkChannelId()`; rules for the indexed `meter` group use `mkWildcardChannelId(CHANNEL_GROUP_METER, name)` so one rule covers all instances.
- **All migration rules landing in one PR must share a single schema version** — `CHANNEL_SCHEMA_VERSION` is `CHANNEL_MIGRATION_RULES.stream().mapToInt(ChannelMigrationRule::version).max()`, but don't increment per-commit within the same PR; squash to one version.
- **`migrateChannels()` must only stamp the schema version when `updated==true`.** An unconditional stamp lets a fresh Thing with nothing to migrate reach the latest version immediately, permanently skipping any future rule added at that same version without a version bump.
- `device#totalKWH` has no `ChannelMap` definition anymore — old Things carry the channel instance, but `getDefinition("device#totalKWH")` throws `IllegalArgumentException` (it throws for unknown ids, never returns null). `updateDeviceStatusTotals` writes the same value to both `CHANNEL_DEVST_ACCUTOTAL` and `CHANNEL_DEVST_TOTALKWH` so both deprecated device-total channels keep updating.
- Migration logic (`ChannelMigrationRule`, `CHANNEL_MIGRATION_RULES`, `CHANNEL_SCHEMA_VERSION`, `migrateChannels()`, `applyMigrationRule()`, `findChannels()`/`findChannel()`) lives in its own class, **`ShellyChannelMigration`** (`handler/ShellyChannelMigration.java`), not in `ShellyBaseHandler` — kept out of the handler god-class. Entry point: `ShellyChannelMigration.migrateChannels(this)`, called from both `initialize()` and the status-poll path. `ShellyThingInterface.updateThingChannels(...)` exists because `editThing()`/`updateThing()` are `protected` on `BaseThingHandler` and otherwise unreachable from outside the handler — composition via the interface, not inheritance (the handler already extends `BaseThingHandler`, Java has single inheritance).
- `ShellyChannelDefinitions.CHANNEL_DEFINITIONS` is populated in the constructor — tests must instantiate it once with a mocked `ShellyTranslationProvider` in `@BeforeAll`.

## Do-Not-Repeat

- **`THING_TYPE_CAP_NUM_METERS` entry is mandatory for every meter-capable thing type, every time** — any thing type whose device reports power/energy data (any `pm1:N`/`em:N`/`em1:N` component, or embedded PM fields) needs an explicit entry in `THING_TYPE_CAP_NUM_METERS` (`ShellyDevices.java`) in the same commit that adds the thing type or turns on its PM capability; skipping it doesn't error, `resolveNumMeters()` silently falls through to the relay/roller-count fallback so no meter channels are created. For no-PM multi-relay devices specifically (`SHELLYPRO2`, `SHELLYPRO3`, `SHELLYPLUS1L`, `SHELLYPLUS2L`, …) the entry must be explicit **`→ 0`** — without it, `initProfile()` falls back to `numMeters = numRelays`, producing spurious `device#accumulated*` channels on devices with no meter at all. When adding/auditing a meter-capable device, check the full current list against every real `THING_TYPE_*` in `devices/registry.md` — don't assume sibling thing types were already covered.
- **`updateEmPhase()` bounds check must include `phaseIdx < 0`:** guard is `phaseIdx < 0 || phaseIdx >= status.emeters.size()`. `applyEm1Data()` is the reference implementation — always mirror its pattern.
- **`isEMeter=true` does NOT mean the device has a power meter:** it's set unconditionally for all Gen2 devices in `Shelly2ApiClient.getDeviceProfile()`. Non-PM Gen2 relay devices (Plus 1, Plus 1 Mini) have `isEMeter=true` but `emeter.isValid` always false. Check `emeter.isValid`, not `isEMeter`.
- **`lastUpdate` in `createEMeterChannels()`/`createMeterChannels()` must stay gated on `!newChannels.isEmpty()`:** never revert to unconditional `true` — that causes a phantom `meter#lastUpdate` channel on non-PM Gen2 devices.
- **Deprecated channel constants must never be added in `create(E)MeterChannels()`:** these functions only run once, on first-ever channel creation for a Thing (`!areChannelsCreated()`). A deprecated channel added there "for backward compat" goes onto every brand-new device too, not just pre-existing ones that already had it.
- **`accuChannel` condition is `numMeters > 1 && !isRoller && !isRGBW2`** — don't add `hasRelays` as a requirement. Dedicated meter devices like Pro EM-50, whose relay output has no PM (dry-contact only), still need device-level accumulated channels.
- **`totalKWH` per-meter channel safety net:** gate on `profile.is3EM || profile.isEM50 || emeter.total != null` — `emdata:0` may be absent on the first HTTP poll.
- **`createEMeterChannels` is pure data-driven** — never add a blanket `gen2 ||` guard. Channel creation runs during the first HTTP poll, once all device-supported fields are already present.
- **`emCh1`, `emCh2`, `em1data1` on `Shelly2DeviceStatusResult` must be `@Nullable`** — absent from non-Gen3 device JSON, so Gson leaves them null; without `@Nullable` the JDT null-analysis won't catch an unguarded access at compile time.
- **`meterApparentPower` channel-type needs `<category>Energy</category>`** in `shellyGen1_relay.xml`, matching its sibling power/energy channel-types — otherwise it has no UI icon on semantic equipment cards.
- **`profile.is3EM` is true for BOTH Gen1 (SHEMS-1 3-phase) and Gen2 3EM devices** — don't assume it means "Gen2 only". `ShellySettingsEMeter.apparentPower` is Gen2-only and Gen1 SHEMS-1 never populates it, so the apparentPower channel-creation condition needs `(always && profile.isGen2) || emeter.apparentPower != null`, never bare `always`.
- **`DIGITS_VAR` (= 2) exists for reactive-power quantities** — don't reuse `DIGITS_WATT` for VAR channels.
- **A channel-creation condition must match its DTO field's actual lifecycle:** before writing `always || emeter.X != null`, check whether the field is documented Gen2/Gen3/Gen4-only and whether it needs a `@SerializedName` for a differing JSON key. If the field stays null for some device class, gate creation accordingly.
- **`accumulatedApparent`/`accumulatedPower` descriptions must say "instantaneous"**, not "Accumulated" — these are single-poll-cycle sums across meters, not time-integrals; "Accumulated" is semantically wrong for W/VA channels.
- **Every new channel write inside a method returning an aggregate boolean (`updated`/`meterUpdated`) must OR its result into that flag** — a write left out of the aggregate can make `lastUpdate` silently fail to refresh when only that channel changed. Grep every existing `updated |=` line in the method first and match the style.
- **Dispatch/gating logic that branches on device-capability flags must check every real device satisfying more than one flag, most-specific-first** — e.g. Pro EM-50 has both `isEM1=true` and `hasRelays=true` (a dry-contact relay); checking `hasRelays` first silently misroutes it. Before adding a branch, list every `THING_TYPE_*` in the flag's group and check the README/spec for each — a group name ("EM1 clamp-meter") doesn't imply mutual exclusivity with another flag. A comment claiming a device group is "standalone"/"has no relay" needs the same per-device check, not an assumption from the group's primary use case.
- **A shared channel-type description (i18n + XML) used in more than one semantic context must be worded generically** — e.g. `meterResetTotals` is used both per-meter and device-level (3EM); a description written for only the first context read wrong for the other. Check every `addChannel()` call site referencing a channel-type before wording its description.
- **README channel-availability claims must match the code's actual gating condition, not the common case** — state the real precondition (e.g. "requires at least 3 per-minute samples") whenever a channel's creation is conditional on more than its parent group's presence.
- **Every `ShellySettingsEMeter.isValid` write must go through the shared `updateMeter(status, id, emeter, channelUpdate)` helper** (derives `isValid` from `emeter.current/voltage/power/total/energyByMinute != null`, plus bounds guards) — never hand-roll `emeter.isValid = true`. Any new `update<X>Status()` method that writes an emeter must call this helper.
- **A README meter-table audit must cover every thing type in the relevant `GROUP_*_THING_TYPES` set, not just the ones a task's title names:** the "Shelly Duo Color" and "Shelly Duo RGBW Color Bulb" README sections (both `SHCB-1`, thing-type `shellycolorbulb`, in `GROUP_DUO_THING_TYPES`) documented only `currentPower` while the plain Duo and Vintage sections in the same group had the full channel table — a stale gap, found only by checking `GROUP_DUO_THING_TYPES`'s full membership against every affected README section, not by re-reading just the two devices a PR's title mentioned (2026-09-27).

## Precision Constants

`DIGITS_VOLT` = **2**, `DIGITS_FREQUENCY` = **2** (both raised from 1 in openHAB 5.x — devices report e.g. `232.97 V` and `49.99 Hz`; single decimal loses real precision). XML `pattern` for `meterVoltage`/`meterFrequency` in `shellyGen1_relay.xml`: `%.2f %unit%`.

## Historical: openHAB 5.x Breaking Changes

A past migration (Things must be deleted and re-discovered) renamed `meterN#reactiveWatts`→`reactivePower`, `device#accumulatedWTotal`→`totalEnergy`, changed `powerFactor`'s type from `Number:Dimensionless` to `Number`, made `apparentPower` data-driven instead of always-created, and raised voltage/frequency display precision to `%.2f`. All of this is reflected as current-state fact in the sections above — this note exists only so a "why did my item link break" question has somewhere to point. `meterN#lastPower1` was deprecated with no replacement (kept alive only for pre-existing Things, see Minute-Energy Channels above); `currentWatts`, per-meter `totalKWH`, `returnedKWH`, and `accumulatedWatts` string IDs were not touched by this change.
