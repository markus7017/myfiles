# Firmware update status/trigger — build plan (shelly_fwupdate)

<!-- KEYWORDS: firmware update, FirmwareProvider, FirmwareUpdateHandler, FirmwareStatus, shelly_fwupdate, OTA, firmware proxy, ShellyManagerOtaPage, beta firmware, issue #21272 -->

Tracking issue: #21272 (openhab/openhab-addons). Discussion originated on #21228.

## Background

The binding can already detect when a newer firmware version is available for a device, but
today that's only exposed through the existing "update available" channel — there's no status
shown on the Thing itself, and no way to trigger an update from openHAB.

openHAB core already provides a native framework for exactly this: a binding registers a
`FirmwareProvider` (supplies `Firmware` objects — version, description, changelog — for a Thing)
and, on the handler, a `FirmwareUpdateHandler` (performs the update, reports progress). Core
derives a `FirmwareStatus` (`UP_TO_DATE` / `UPDATE_AVAILABLE` / `UPDATE_EXECUTABLE`) from that
automatically, keyed off the Thing's `firmwareVersion` property, which the binding already sets.
Main UI's Thing detail page already renders all of this — status badge, available version,
changelog, and a working "Update" button — with no further UI work needed. The binding just
needs to feed it.

Shelly Manager already provides the firmware-download proxy this also wants for regular Things:
`ShellyManagerOtaPage` resolves firmware URLs by device type (Shelly's cloud catalog for current
stable/beta, a community archive for older versions) and can have the device fetch through
openHAB itself rather than reaching the internet directly. That logic is directly reusable here.

`FirmwareProvider`/`FirmwareUpdateHandler`/`FirmwareStatus` are not new core API — present at
least as far back as the `org.openhab.core.thing` 5.1.0 sources, so no core-side blocker is
expected for openHAB 5.1.x, 5.2.0, or 5.2.1. Re-verify against the actual minimum-supported core
version at implementation time in case any DTO/REST detail changed between those releases.

## Build plan — 2 PRs

**PR 1 — status/update integration (steps 1-4).**

1. **Implement `FirmwareProvider`.** New OSGi service that, for a given Thing, resolves the
   available stable/beta firmware (version + changelog) by device type — reusing the lookup
   already implemented in `ShellyManagerOtaPage`/`ShellyManagerConstants` (`FWREPO_PROD_URL` for
   current builds, the archive URLs for older ones). *Effort: Medium.*
2. **Normalize the `firmwareVersion` property.** Currently stored as `"<version>/<date>"`; core's
   version comparison needs a plain version string, so this needs a compatible format (or a
   wrapper) before `FirmwareProvider`/`FirmwareStatus` will compare versions correctly.
   *Effort: Small.*
3. **Implement `FirmwareUpdateHandler`** on the device handlers, wrapping the already-existing
   `api.firmwareUpdate()` call and wiring up `ProgressCallback` so Main UI's progress/result
   reporting works. Gen1 (`/ota?url=`) and Gen2+ (`Shelly.Update` with a `url` parameter) both
   already support being pointed at a specific URL, so this covers both generations, not just
   "latest stable/beta". *Effort: Small-Medium.*
4. **Binding config option for beta updates.** Disabled by default: status reflects only a new
   stable release. Enabled: status reflects a new stable *or* beta release, whichever is newer.
   *Effort: Small.*

**PR 2 — firmware proxy as a security feature (step 5).**

5. **Route the firmware download through the openHAB host**, by extending Shelly Manager's
   existing local-proxy mode so the binding-triggered update path can use it too. Controlled by a
   binding config option that enables/disables the proxy (default off). *Effort: Medium.*

## Out of scope (checked, not achievable without changes outside this binding)

- **A clickable link to release details.** `Firmware.getOnlineChangelog()` exists in core's Java
  API but isn't part of the REST-serialized `FirmwareDTO` and isn't rendered by Main UI.
- **A distinct indicator on the Thing overview/list.** Firmware status in Main UI only appears on
  a Thing's own detail page; there's no list-level equivalent to plug into. Flagged on the issue
  for andrewfg/lsiepel as a possible Main UI feature request instead.
