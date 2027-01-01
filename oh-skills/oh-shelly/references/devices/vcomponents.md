# Virtual Components (Gen3 / Gen4 / Gen2 Pro)

**Status:** Implemented on branch `shelly_vcomponents` (pushed, no PR yet, 2026-10-02); full review in the bundle's `review_results.md`. Tracked by #19007 (#21206 closed as duplicate).

**Availability:** Gen3, Gen4 and Gen2 "Pro" devices — **not** Gen2 Plus. The official API doc (written pre-Gen4) only says "Gen3 and Gen2 Pro*", but Shelly's own KB confirms Gen4 Mini devices (Shelly 1 Mini Gen4, 1PM Mini Gen4, ...) also expose virtual components, so Gen4 is in scope across the whole line, not just a "Pro"-named subset. Don't hard-gate on a Pro/Plus name split — probe via `Shelly.GetComponents` (an empty/absent dynamic-component result on an unsupported device is harmless) or a generation check (Gen3 || Gen4 || (Gen2 && Pro)). Preview API since firmware 1.1.0-beta3 — **subject to change**. Max **10 instances per device**, IDs in range `[200..299]` — this id range is shared with LNM, PresenceZone and BTHome sensor dynamic components, so components must be distinguished by their `<type>:` key prefix, not by id alone.

**Ownership (fw 1.5.0+, MCP-verified 2026-12-29):** components can be owned by a service or script; `Shelly.GetComponents` reports `attrs.owner` (e.g. `script:1`), `attrs.access` (`*`, `C`, `c`, `w`, `r`, `m`) and `attrs.role`.
Since 2.0.0 these live only in `attrs`, before that in `<Type>.GetConfig`.
Owned components accept `owner` + `role` instead of `id` on `GetStatus/GetConfig/SetConfig/Set/Button.Trigger`; respect `access` (read-only `r` must not get a writable channel). `Virtual.Delete` takes `key` (`boolean:200`), not `id`.

## API Spec

- Overview: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/Virtual/
- Boolean: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/Virtual/Boolean
- Number: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/Virtual/Number
- Text: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/Virtual/Text
- Enum: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/Virtual/Enum
- Group: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/Virtual/Group
- Button: https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/Virtual/Button
- Enumeration: `Shelly.GetComponents` (see `api-gen2.md`) — no dedicated `Virtual.List`.

## Component Types & RPC Methods

Key format: `<type>:<cid>`, e.g. `"boolean:200"`. Each type has its own `<Type>.GetConfig` / `<Type>.SetConfig` / `<Type>.GetStatus` / `<Type>.Set` method group (`Boolean.Set`, `Text.Set`, `Number.Set`, `Enum.Set`, `Group.Set`; `Button.Trigger` instead of `.Set`).

| Type | Config fields (beyond `id`/`name`/`meta`/`persisted`/`default_value`) | Status (`value` type) | Webhook event |
|---|---|---|---|
| `boolean` | — | `boolean` | `boolean.change` |
| `number` | `min`, `max` (no unit) | `number` | `number.change` |
| `text` | `max_len` | `string` | `text.change` |
| `enum` | `options` (array of allowed string values, required) | selected option (string/null) | `enum.change` |
| `group` | — (no `persisted`/`default_value`) | array of member keys, e.g. `["boolean:200","enum:200"]`, settable via `Group.Set` | — |
| `button` | — (no `persisted`/`default_value`) | `GetStatus` returns `{}` (stateless) | `button.single_push` / `double_push` / `triple_push` / `long_push` via `Button.Trigger(id, event)` |

`meta` is an optional object per instance for UI metadata (icon etc.) — not detailed in the public docs beyond "object or null"; not needed for the channel mapping below.

**Webhook event names above are the device's own webhook-action identifiers** (for the device to call an external URL) — they are unrelated to how the binding observes changes. The binding path is the existing `NotifyStatus` push already used for every other component: `{"method":"NotifyStatus","params":{"ts":...,"boolean:200":{"value":false}}}` (confirmed in #19007's captured trace, partial-payload shape identical to relay/meter status pushes).

## Design (as implemented, branch `shelly_vcomponents`, 2026-10-02)

Earlier designs (a `vgroup<cid>` channel group per virtual Group, a thing-type swap so Main UI renders Group sections, migration code for old channels) were dropped. Don't revive them: openHAB channel groups belong to the thing type and can't be added per instance, so every attempt needed a thing-type swap that broke handler startup and channels. The backup branch of that design was deleted 2026-10-03.
No migration or cleanup code is kept, because existing Things are expected to be re-created; don't add any back without asking.

### Discovery and refresh (`Shelly2ApiRpc.refreshVirtualComponents`)

- `Shelly.GetComponents` with `dynamic_only`, `include:[status,config]` and **paged** by `offset`/`total`. Several dynamic families share the list, so a single page can miss components.
- Gate everything on `profile.vComponentsSupported = ShellyVirtualComponents.isSupported(profile)` (`isGen2 && alwaysOn && fw >= SHELLY2_API_FW_VCOMPONENTS` "1.6.1", set in `getDeviceProfile`): init probe, poll refresh, NotifyStatus parsing and Button events. The user mandates the 1.6.1 minimum; Gen1, battery devices and BLU are skipped entirely (2026-10-03).
- Probe on every init (`forceProbe=true`). `vComponentsProbed` means "a read succeeded". A failed read keeps the previous list, so a transient error never removes channels. The 10-cycle refresh skips only a device that was read and has none; an unprobed device is retried.
- Re-read only when needed: the `vComponentsDirty` flag is set by a push that names an unknown component or a changed group membership, then `requestUpdates(1,false)`. A safety refresh runs every `VCOMP_REFRESH_CYCLES` (10) poll cycles. The safety refresh exists because the device does not notify deletes.
- `ShellyVirtualComponentsParser` filters on the `<type>:` key prefix (presencezone/lnm/bthomesensor share ids 200-299). It maps `config` straight into `ShellyVCComponent` with Gson; `type`/`value` are `transient` and filled from key/status.

### Channels

- All channels live in one group, `vcomponents`, and are named `<type><id>` (`boolean200`). `getDefinition()` strips the trailing digits for this group.
- Group components get **no channel**. Skip them in `createVirtualComponentChannels`, because no `vcomponents#group` definition exists and `getDefinition` throws IllegalArgumentException.
- Groups show up as a **label prefix** instead: "Living Room, Heating: Set point" (names of all named groups whose `value` array contains `type:id`).
- `ShellyVirtualComponents.updateVirtualComponents` runs on every status update (gated on `isGen2 && vComponentsProbed`). It diffs the desired channels against `getChannelsOfGroup(vcomponents)`: missing ones are added, relabeled ones replaced and obsolete ones removed. Removing obsolete channels is functional (component deleted on the device), not migration.
- The group must be declared in the thing XML of every Gen2+ thing type. Check new thing types for it, because the review found 4 types without it.

### State descriptions

Generated on demand in `ShellyStateDescriptionProvider` → `ShellyVirtualComponents.getStateDescription(profile, channel)`, not pushed via `setStateOptions`, so they always match the current profile:
- Enum: options with titles from `meta.ui.titles` (object option→title, **some firmware sends an array**, index-aligned), with the raw option as fallback.
- Number: min/max (skip the ±999999999999999 "never customized" sentinels), `meta.ui.step`, and the pattern `"%.2f " + unit` with `%` escaped as `%%`.
- The vcomp channel types have no `<state>` in the XML, so `originalStateDescription` is null for them. The provider must not return early on null before the vcomp branch.

### Push / events

- `Shelly2RpcSocket` stores the raw message in the transient `json` field of `Shelly2RpcNotifyStatus`. `onNotifyStatus` (when supported) calls `parseVirtualComponentStatus(json)` (regex prefilter on `"<type>:<id>"`, then params or result; button excluded) and `updateVirtualComponentValues`.
- Push vs. refresh race: the WS thread writes `vc.value` and `vc.update = ++profile.vComponentsUpdates` under `profile.vComponentsLock`. The refresh snapshots the counter (`getPushedUpdates`) before the request, and `replaceVirtualComponents` copies newer pushed values into the new list under the lock before swapping.
- An Enum without a default value reports JSON `null` after a reboot, so publish UNDEF.
- The HTTP `Shelly.GetStatus` poll does **not** read virtual values. Without the socket, values update only through the 10-cycle GetComponents refresh.
- Virtual Button: `onNotifyEvent` routes `component` `button:<id>` **before** the physical-input switch, because that input path is guarded by `id < numInputs`. The event goes to `triggerVirtualButton`, which ignores an empty trigger.

### Commands

`handleVirtualComponentCommand` validates the command (Number min/max, Text `max_len`) and calls `ShellyApiInterface.setVirtualValue(type, id, value)`. The method name is `<Type>.Set`, derived by capitalizing the type. Gen1 throws "Request not supported". Validate locally so the log names the configured limit; the device would only return an RPC error.

### API-spec key coverage (verified against the live docs, 2026-09-08)

Every `GetStatus`/`GetConfig` field across all 6 types was cross-checked against the live API docs. `value` (all types), `min`/`max` (number), `max_len` (text), `options` (enum), `name` (all types, feeds channel label), and the group `value` member-key array are all parsed and processed. `meta`, `persisted`, `default_value` (config-side) and `source`, `last_update_ts` (status-side) appear consistently on every type but are **not** mapped to a channel — intentional, not a gap: this binding doesn't surface these particular metadata fields as channels for *any* Gen2+ component (e.g. relay/switch status also carries `source` with no corresponding channel), so vcomponents follow the same established precedent rather than inventing new channels for them.

### Implementation notes (from the actual build, 2026-09-08)

- **Virtual Button events need a separate dispatch path in `Shelly2ApiRpc.onNotifyEvent()`.** The existing physical-input push-event handling is guarded by `id < profile.numInputs`, which silently drops a virtual button's event (its id is 200-299, never `< numInputs`) with no log trace. Route on `Shelly2NotifyEvent.component` (`component.startsWith(CHANNEL_VCOMP_BUTTON + ":")`) *before* the physical-input `switch(event)` block, not by trying to widen the existing guard.
- **`ShellyBaseHandler.triggerButton()` doesn't fit a vcomponent's trigger channel** — it hardcodes the physical-input channel-naming convention (`CHANNEL_BUTTON_TRIGGER + inputSuffix`), also touches `CHANNEL_LAST_UPDATE` and conditionally calls `requestUpdates()`. A vcomponent needs a small dedicated helper that maps the event the same way (`mapButtonEvent(mapValue(MAP_INPUT_EVENT_ID, event))`) but calls `ShellyThingInterface.triggerChannel(group, channel, event)` directly (`ShellyVirtualComponents.triggerVirtualButton`, always group `vcomponents`).
- **String-collision gotcha:** `CHANNEL_VCOMP_BUTTON` and the pre-existing `CHANNEL_BUTTON_TRIGGER` (physical-input trigger channel base name) are both the literal string `"button"`. `ShellyChannelDefinitions.getDefinition()`'s channel-name-normalization `if/else-if` chain checks `CHANNEL_BUTTON_TRIGGER` first, so a `startsWith(CHANNEL_VCOMP_BUTTON)` branch added after it is unreachable dead code (harmless here since both branches normalize to the same string, but don't add one — extend the comment on the existing `CHANNEL_BUTTON_TRIGGER` branch instead). Same applies to any other `boolean chIndexed = ... || channelName.startsWith(...)` OR-chain in that file — check for an existing prefix with the same string value before adding a new disjunct.
- **Test-mocking order matters:** `ShellyHttpClient` caches `profile` from `thing.getProfile()` at construction time. A test must `when(thing.getProfile()).thenReturn(profile)` *before* constructing `Shelly2ApiRpc`, not after.

### Open ideas

- BACK-071 (`backlog-archive.md`), issue #21851: map a Virtual Number's `meta.ui.unit` to UoM item types per channel, and its display type (`meta.ui.view`) to read-only/slider behavior (feasibility checked 2026-10-03, not implemented).
- Display types offered by the device UI for a Number (2026-10-03 screenshot): Field, Slider, Progress bar, Label, Hidden. Only `field` is in the API docs; capture the real JSON values from a device before mapping them.
- User tutorial tracked by issue #21852 (Task, label documentation): setup, Main UI slider/stepper walkthrough, Button in rules, scripts on the device updating components, restrictions.

### Do-Not-Repeat

- Restoring files "to main" on a long-lived branch: use `git merge-base origin/main HEAD`, not `origin/main`. Main moved ahead (new constants), and the restored files didn't compile (2026-10-01).
- `parseVirtualComponentStatus` re-parses every NotifyStatus. Keep any added work there cheap, or prefilter, because it runs for every Gen2 device.
- Clear `vComponentsDirty` before the GetComponents request, not after, or a push arriving during the request is lost.
- A `@NonNullByDefault` parser result assigned to a field of the unannotated `Shelly2ApiJsonDTO` raises an "Unsafe null type conversion" warning. Declare the field's type arguments `@NonNull` (`Map<@NonNull String, @NonNull JsonObject>`). The 1220-test build still shows `BUILD SUCCESS`, so grep the output for warnings in the touched main files (2026-10-02).
- `updateVirtualComponents` runs every status cycle. This is safe because `updateThingChannels` and `removeChannels` skip `updateThing` when nothing changed, so don't flag it as a per-poll cost in reviews. A failed initial probe is now retried by the 10-cycle refresh (2026-10-03).
- Thread model: the scheduler (poll, list swap, channel edits) and the WebSocket thread (NotifyStatus writes `vc.value`, sets dirty), plus the command and UI threads (reads). Swapping the volatile `vComponents` list is safe without `synchronized` because lists are never mutated after publication. Per-element fields written later (`value`) must be `volatile`. A push during GetComponents is kept by the lock/sequence merge (2026-10-03).
- Battery Gen2 and BLU are skipped entirely: there's no probe at init, no poll refresh, and NotifyStatus isn't parsed (the socket passes the raw `json` in `Shelly2RpcNotifyStatus`; `onNotifyStatus` parses only when `!hasBattery`). Folding fixups into a reorganized series: rebuild from C1 (`checkout -B tmp C1`, apply the C1 part, amend), cherry-pick C2..C(n-1) resolving conflicts and applying each commit's part, then create the last commit with `git checkout <final> -- .` plus `commit -C <orig>`, so the final tree is identical by construction. Test-compile every intermediate commit (2026-10-03).

## Wall Display XL motion (2026-12-30, #19007)

- The Wall Display XL (`SAWD-3A1XE10EU2`) reports `motion:0` with `{"id":0,"motion":false}`; mapped to `sensors#motion` on branch `shelly_vcomponents` (`Shelly2ApiClientMotionTest`). Not tested on a real device yet.
