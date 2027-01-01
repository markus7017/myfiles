# Backlog Archive

<!-- KEYWORDS: backlog archive, BACK-015, BACK-016, BACK-065, BACK-071, virtual components research, powered by shelly, getTimestamp, meta.ui.unit -->

Research texts of backlog rows removed from the index on 2027-01-02. The topics live in issues and branches; this file only keeps the background that is not in the issues. Moved verbatim.

| Was | Now |
|---|---|
| BACK-015 Virtual components | #19007, branch `shelly_vcomponents`, `devices/vcomponents.md` |
| BACK-016 Powered by Shelly | #21207 (closed, declined by the user 2027-01-01; reopen if someone asks) |
| BACK-065 `getTimestamp()` time zone | #20351, branch `shelly_fixtimestamp` (bundle B) |
| BACK-071 Virtual Number unit mapping | #21851, follow-up after the vcomponents PR |

---

### BACK-015 · Virtual Component integration · P2 · C3

`created: 2026-06-20` · `researched: 2026-06-20` · `planned: 2026-07-20`

**Status update (2026-09-13): implementation has progressed well past this design sketch.** A
substantial build exists on branch `shelly_vcomponents` (discovery, Boolean/Number/Text/Enum/Group/
Button channels, commands, README, tests; pushed, no PR yet) —
see `devices/vcomponents.md` for current design/status and `branches.md` for push/PR/cleanup status.
Tracking issue is **#19007** (original report) — #21206 below was closed as a duplicate in favor of
it, don't file or link against #21206 going forward. The research below (component types, API
pattern, sources) remains accurate background; treat `devices/vcomponents.md` as authoritative for
anything about what's actually implemented.

**Build plan:** `.claude/plans/powered_by_shelly/` (canonical, delete after this phase's PR lands) ·
Tracking issue: ~~[#21206](https://github.com/openhab/openhab-addons/issues/21206)~~ superseded by
#19007 (see status update above) · Phase 1 of 4, separate PR.

**Context:** Gen3+ (and some Gen2 Pro) devices support user-configurable virtual components that appear as first-class components in `Shelly.GetStatus` / `Shelly.GetComponents`. These are used by Shelly Scripts and the device web UI. HA already implements this.

**Component types:**
- `Boolean` — true/false, maps to openHAB `Switch`
- `Number` — numeric with unit config, maps to `Number`
- `Text` — string, maps to `String`
- `Enum` — fixed set of string values, maps to `String` with options
- `Button` — momentary trigger, maps to openHAB `Trigger Channel`
- `Group` — logical grouping, metadata only

**API pattern:** Each type follows the standard component interface:
- `{Type}.GetConfig` — label, unit, min/max (Number), values (Enum)
- `{Type}.GetStatus` — current value
- `{Type}.Set` — write new value
- Pushed via `NotifyStatus` on change

**Implementation approach:**
- `Shelly.GetComponents` → enumerate all virtual components on first poll
- Dynamically create `Thing` channels named by component key (e.g. `boolean:200`, `number:201`)
- Similar pattern to how PresenceZone dynamic keys were handled (TypeAdapterFactory in DTO)
- Breaking: channel IDs change if user adds/removes virtuals → re-discovery needed

**Sources:**
- `docs/DynamicComponents/Virtual/Virtual.md`
- `docs/Scripts/APIs/Virtual.mdx`
- Individual types: `docs/DynamicComponents/Virtual/{Boolean,Number,Text,Enum,Button,Group}.md`
- HA reference: https://github.com/home-assistant/core/tree/dev/homeassistant/components/shelly

---

---

### BACK-016 · "Powered by Shelly" — generic device integration · P3 · C3

`created: 2026-06-20` · `researched: 2026-06-20` · `planned: 2026-07-20`

**Build plan:** `.claude/plans/powered_by_shelly/` (canonical, delete after Phases 2-4 land) ·
Tracking issue: [#21207](https://github.com/openhab/openhab-addons/issues/21207) (Phases 2-4,
depends on #21206) · Confirmed real PBS model-ID prefixes found during planning: `S4PB-` (Cury scent
diffuser, `S4PB-00CU000002`, via `kb.shelly.cloud/knowledge-base/cury`) and `S3XT-` (XT family,
`S3XT-0S`).

**Context:** Shelly's "Powered by Shelly" (formerly "by Shelly") program lets third-party manufacturers embed Shelly Wi-Fi modules with custom firmware. These devices use the standard Gen2+ RPC API but have vendor-specific model IDs, component sets, and sometimes custom components (e.g. XT1 "Virtual Object").

**Known "Powered by Shelly" devices in API docs:**
- `docs/Devices/ShellyX/XT1/` — LinkedGo Smart HVAC Thermostat (XT1 platform, adds "Virtual Object" component type)
- KB: https://kb.shelly.cloud/knowledge-base/by-shelly

**Integration options:**
1. **Per-device explicit support:** add model IDs as needed when users report them (same as any new device)
2. **Generic fallback thing type:** auto-discover unknown model IDs using standard components (switch, pm1, sensor channels); expose as `shellyunknown` thing type; requires `Shelly.GetComponents` introspection
3. **Virtual Component integration (BACK-015) as base:** if virtual components are supported, most Powered by Shelly sensors/actuators can be represented automatically

**XT1-specific note:** XT1 adds a "Virtual Object" component beyond the standard virtual types. Would require dedicated handling if XT1 support is desired.

**Sources:**
- `docs/Devices/ShellyX/XT1/XT1.mdx`
- KB: https://kb.shelly.cloud/knowledge-base/by-shelly

---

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
