# Shelly Device Registry

<!-- KEYWORDS: SHELLYDT_*, THING_TYPE_SHELLY*, ThingTypeUID, model ID, mDNS service name, device registry, shellyem3, THING_TYPE_SHELLY3EM, shellyplus, shellypro, shellyblu, ShellyDevices, THING_TYPE_BY_SERVICE_NAME -->

Authoritative mapping of device name → model IDs → mDNS service names → Thing Type IDs.

**Update trigger:** only when new devices are integrated or existing mappings are corrected.

**⚠️ Change gate rule:** Before adding or changing any model ID (`SHELLYDT_*`), mDNS service name (`THING_TYPE_BY_SERVICE_NAME` key), or Thing Type UID string — **ask the user**. These identifiers are persisted in openHAB item configs. Changing them forces re-discovery by all users. Valid reasons NOT to change or to use a different approach: the old string is in a released version; the device reports multiple model IDs across hardware revisions; the thing type string is already used in user rules.

Source of truth: `ShellyDevices.java` (constants + maps). This file is a reading shortcut — the code is always authoritative.

---

## Gen1

| Device | Model ID(s) | mDNS service name(s) | Thing Type ID |
|---|---|---|---|
| Shelly 1 | `SHSW-1` | `shelly1` | `shelly1` |
| Shelly 1PM | `SHSW-PM` | `shelly1pm` | `shelly1pm` |
| Shelly 1L | `SHSW-L` | `shelly1l` | `shelly1l` |
| Shelly 2 | `SHSW-21` | `shelly2` ⚠️ (not yet in code — PR #21027) | `shelly2-relay` / `shelly2-roller` |
| Shelly 2.5 | `SHSW-25` | `shelly25` ⚠️ (not yet in code — PR #21027) | `shelly25-relay` / `shelly25-roller` |
| Shelly 4Pro | `SHSW-44`, `SHPSW04P` | `shelly4pro` | `shelly4pro` |
| Shelly Plug EU | `SHPLG-1` | `shellyplug` | `shellyplug` |
| Shelly Plug S | `SHPLG-S` | `shellyplugs` | `shellyplugs` |
| Shelly Plug US/UK | `SHPLG-U1`, `SHPLG-US` | `shellyplugu1` | `shellyplugu1` |
| Shelly EM | `SHEM` | `shellyem` | `shellyem` |
| Shelly 3EM | `SHEM-3` | `shellyem3` | `shellyem3` |
| Shelly i3 | `SHIX3-1` | `shellyix3` | `shellyix3` |
| Shelly Dimmer | `SHDM-1` | `shellydimmer` | `shellydimmer` |
| Shelly Dimmer 2 | `SHDM-2` | `shellydimmer2` | `shellydimmer2` |
| Shelly Bulb | `SHBLB-1` | `shellybulb` | `shellybulb` |
| Shelly Duo | `SHBDUO-1` | `shellybulbduo` | `shellybulbduo` |
| Shelly Duo RGBW | `SHCB-1` | `shellycolorbulb` | `shellycolorbulb` |
| Shelly Vintage | `SHVIN-1` | `shellyvintage` | `shellyvintage` |
| Shelly RGBW2 | `SHRGBW2` | `shellyrgbw2` | `shellyrgbw2-color` / `shellyrgbw2-white` |
| Shelly Button 1 | `SHBTN-1` | `shellybutton1` | `shellybutton1` |
| Shelly Button 2 | `SHBTN-2` | `shellybutton2` | `shellybutton2` |
| Shelly H&T | `SHHT-1` | `shellyht` | `shellyht` |
| Shelly Smoke | `SHSM-01` | `shellysmoke` | `shellysmoke` |
| Shelly Flood | `"SH-FLOOD "` ⚠️ trailing space in constant | `shellyflood` | `shellyflood` |
| Shelly Door/Window | `SHDW-1` | `shellydw` | `shellydw` |
| Shelly Door/Window 2 | `SHDW-2` | `shellydw2` | `shellydw2` |
| Shelly Motion / Motion 2 | `SHMOS-01`, `SHMOS-02` | `shellymotion`, `shellymotionsensor`, `shellymotion2` | `shellymotion` |
| Shelly Uni | `SHUNI-1` | `shellyuni` | `shellyuni` |
| Shelly Gas | `SHGS-1` | `shellygas` | `shellygas` |
| Shelly TRV | `SHTRV-01` | `shellytrv` | `shellytrv` |
| Shelly Sense | `SHSEN-1` | `shellysense` | `shellysense` |
| Shelly Eye | `SHEYE-1` | `shellyseye`, `shellyeye` | `shellyseye` |

---

## Plus / Gen2 / Gen3 / Gen4

Note: `shellyplus*` thing type IDs are used across all generations. mDNS service names differ per generation — firmware uses `<name>g3` / `<name>g4` format for Gen3/4; both the firmware name and `shellyplus*` alias are registered.

| Device | Model ID(s) | mDNS service name(s) | Thing Type ID |
|---|---|---|---|
| Plus 1 (G2/G3/G4/UL) | `SNSW-001X16EU`, `S3SW-001X16EU`, `S4SW-001X16EU`, `SNSW-001X15UL` | `shellyplus1`, `shelly1g3`, `shelly1g4` | `shellyplus1` |
| Plus 1PM (G2/G3/G4/UL) | `SNSW-001P16EU`, `S3SW-001P16EU`, `S4SW-001P16EU`, `SNSW-001P15UL` | `shellyplus1pm`, `shelly1pmg3`, `shelly1pmg4` | `shellyplus1pm` |
| Plus 1L (G3/G4) | `S3SW-0A1X1EUL`, `S4SW-0A1X1EUL` | `shellyplus1l`, `shelly1lg4` | `shellyplus1l` |
| Plus 2L (G3/G4) | `S3SW-0A2X4EUL`, `S4SW-0A2X4EUL` | `shellyplus2l`, `shelly2lg4` | `shellyplus2l` |
| Plus 2PM (G2/G3/G4/UL) | `SNSW-002P16EU`, `SNSW-102P16EU`, `S3SW-002P16EU`, `S4SW-002P16EU`, `SNSW-002P15UL` | `shellyplus2pm-relay`, `shellyplus2pm-roller`, `shelly2pmg4` (fallback, relay mode; mode-aware resolution via `RELAY_THING_TYPE_BY_DEVICE_TYPE`/`ROLLER_THING_TYPE_BY_DEVICE_TYPE` takes precedence when the model ID is known) | `shellyplus2pm-relay` / `shellyplus2pm-roller` |
| Plus Shutter (Gen3) | `S3SH-0A2P4EU` | `shellyplusshutter` | `shellyplusshutter` |
| Plus i4 (G2/G3) | `SNSN-0024X`, `S3SN-0024X` | `shellyplusi4`, `shellyi4g3` | `shellyplusi4` |
| Plus i4DC (Gen2) | `SNSN-0D24X` | `shellyplusi4dc` | `shellyplusi4dc` |
| Plus H&T (G2/G3) | `SNSN-0013A`, `S3SN-0U12A` | `shellyplusht` | `shellyplusht` |
| Plus Smoke (Gen2) | `SNSN-0031Z` | `shellyplussmoke` | `shellyplussmoke` |
| Plus Flood (Gen4) | `S4SN-0071A` | `shellyplusflood`, `shellyfloodg4` | `shellyplusflood` |
| Plus Uni (Gen2) | `SNSN-0043X` | `shellyplusuni` | `shellyplusuni` |
| Plus Plug S (G2/G3/AZ) | `SNPL-00112EU`, `SNPL-10112EU`, `S3PL-00112EU`, `S3PL-10112EU` | `shellyplusplug`, `shellyplusplugs`, `shellyplugsg3` | `shellyplusplug` |
| Plus Plug IT (Gen2) | `SNPL-00110IT` | `shellyplusplugs` | `shellyplusplug` |
| Plus Plug UK (Gen2) | `SNPL-00112UK` | `shellyplusplugs` | `shellyplusplug` |
| Plus Plug M Gen3 | `S3PL-30110EU` | `shellyplugmg3` | `shellyplusplug` |
| Plus Plug Outdoor Gen3 | `S3PL-20112EU` | `shellyplusplugs`, `shellyoutdoorsg3` | `shellyplusplug` |
| Plus Plug PM Gen3 (no relay) | `S3PL-30116EU` | `shellyplugpmg3`, `shellyplugpmgen3` | `shellyplusplugpm` |
| Plus Plug US (Gen2) | `SNPL-00116US` | `shellyplusplugus`, `shellyplugus` | `shellyplusplugus` |
| Plus Plug US (Gen4) | `S4PL-00116US` | `shellyplugusg4` | `shellyplugusg4` |
| Plus Plug CPM (Gen4) | `S4PL-00116EU` | `shellyplusplugcpm` | `shellyplusplugcpm` |
| Power Strip Gen4 | `S4PL-00416EU`, `S4PL-10416EU`, `S4PL-00415US` | `shellypstripg4` (EU; US unconfirmed) | `shellyplusstrip` |
| Plus Dimmer US (G2/G4) | `SNDM-0013US`, `S4DM-0A102US` | `shellypluswdus`, `shellydimmerg4us` | `shellypluswdus` |
| Plus Dimmer (G2/G3) | `SNDM-0011EU`, `S3DM-0A101WWL` | `shellydimmerg3`, `shellyplusdimmer` | `shellyplusdimmer` |
| Plus Dimmer 0/1-10V (G2/G3) | `SNDM-00100WW`, `S3DM-0010WW` | `shellyplus10v` | `shellyplus10v` |
| Plus RGBW PM (Gen2) | `SNDC-0D4P10WW` | `shellyplusrgbwpm` | `shellyplusrgbwpm` |
| Plus EM (Gen3) | `S3EM-002CXCEU` | `shellyplusem`, `shellyemg3` | `shellyplusem` |
| Plus 3EM-63 (Gen3) | `S3EM-003CXCEU63` | `shellyplus3em63`, `shelly3em63g3` | `shellyplus3em63` |
| Plus BLU Gateway (G2/G3) | `SNGW-BT01`, `S3GW-1DBT001` | `shellyblugw`, `shellyblugwg3` | `shellyblugw` |
| Wall Display (Gen2) | `SAWD-0A1XX10EU1` | `shellywalldisplay` | `shellywalldisplay` |
| Duo Bulb E27 (Gen3) | `S3BL-D010009AEU` | `shellyduobulbg3`, `shellyplusduobulb` | `shellyplusduobulb` |
| Multicolor Bulb E27 (Gen3) | `S3BL-C010007AEU` | `shellypluscolorbulb` | `shellypluscolorbulb` |
| Presence (Gen4) | `S4SN-0U61X` | `shellypluspresence`, `shellypresenceg4`, `shellypresence` (older firmware) | `shellypluspresence` |
| Camera (Gen3) | `S1CM-0DXW00` | `shellycamera`, `shellypluscamera` | `shellypluscamera` |
| Window Camera (Gen3) | `S1CM-0DXW10` | `shellycamwindow` | `shellypluscamera` |

---

## Plus Mini

| Device | Model ID(s) | mDNS service name(s) | Thing Type ID |
|---|---|---|---|
| Mini 1 (G2/G3/G4) | `SNSW-001X8EU`, `S3SW-001X8EU`, `S4SW-001X8EU` | `shelly1mini`, `shelly1minig3`, `shelly1minig4` | `shelly1mini` |
| Mini 1PM (G2/G3/G4) | `SNSW-001P8EU`, `S3SW-001P8EU`, `S4SW-001P8EU` | `shelly1pmmini`, `shelly1pmminig3`, `shelly1pmminig4` | `shelly1pmmini` |
| Mini PM (G2/G3) | `SNPM-001PCEU16`, `S3PM-001PCEU16` | `shellypmmini`, `shellypmminig3` | `shellypmmini` |
| Mini EM (Gen4, renamed from PM) | `S4EM-001PXCEU16` | `shellyemmini`, `shellyemminig4` | `shellyemmini` |

---

## Pro Series

| Device | Model ID(s) | mDNS service name(s) | Thing Type ID |
|---|---|---|---|
| Pro 1 (v1/v2/v3/UL) | `SPSW-001XE16EU`, `SPSW-101XE16EU`, `SPSW-201XE16EU`, `SPSW-201XE15UL` | `shellypro1` | `shellypro1` |
| Pro 1PM (v1/v2/v3/UL) | `SPSW-001PE16EU`, `SPSW-101PE16EU`, `SPSW-201PE16EU`, `SPSW-201PE15UL` | `shellypro1pm` | `shellypro1pm` |
| Pro 1CB | `SPCB-01VENEU` | `shellypro1cb` | `shellypro1cb` |
| Pro 2 (v1/v2/v3) | `SPSW-002XE16EU`, `SPSW-102XE16EU`, `SPSW-202XE16EU` | `shellypro2` | `shellypro2` |
| Pro 2PM (v1/v2/v3) | `SPSW-002PE16EU`, `SPSW-102PE16EU`, `SPSW-202PE16EU` | `shellypro2pm-relay`, `shellypro2pm-roller` | `shellypro2pm-relay` / `shellypro2pm-roller` |
| Pro Dual Cover PM | `SPSH-002PE16EU` | `shellypro2cover` | `shellypro2cover` (SSID `ShellyPro2Cover-`, mDNS unconfirmed) — [KB](https://kb.shelly.cloud/knowledge-base/shelly-pro-dual-cover-pm) |
| Pro 3 | `SPSW-003XE16EU` | `shellypro3` | `shellypro3` |
| Pro 4PM (v1/v2) | `SPSW-004PE16EU`, `SPSW-104PE16EU`, `SHPSW04P` | `shellypro4pm` | `shellypro4pm` |
| Pro EM-50 | `SPEM-002CEBEU50` | `shellyproem50` | `shellyproem50` |
| Pro 3EM (v1/v2) | `SPEM-003CEBEU`, `SPEM-003CEBEU120` | `shellypro3em` | `shellypro3em` |
| Pro 3EM-3CT63 | `SPEM-003CEBEU63` | `shellypro3em63`, `shellypro3em3ct63` | `shellypro3em63` |
| Pro 3EM-400 | `SPEM-003CEBEU400` | `shellypro3em400` | `shellypro3em400` |
| Pro Dimmer 1PM | `SPDM-001PE01EU` | `shellyprodimmer1pm`, `shellyprodm1pm` | `shellyprodimmer1pm` |
| Pro Dimmer 2PM | `SPDM-002PE01EU` | `shellyprodm2pm` | `shellyprodm2pm` |
| Pro Dimmer 0/1-10V PM | `SPCC-001PE10EU` | `shellyprodimmer10v`, `shellypro0110pm` | `shellyprodimmer10v` |
| Pro RGBWW PM | `SPDC-0D5PE16EU` | `shellyprorgbwwpm` | `shellyprorgbwwpm` |

---

## BLU / Zigbee

Note: BLU devices don't use mDNS — discovery goes through the BLU Gateway. The "service name" column shows the `app` prefix used in `THING_TYPE_BY_SERVICE_NAME`. BTHome model class prefixes (SBBT, SBHT, SBDW, SBMO, SBDI, SBRC) are also mapped as class-level fallbacks.

| Device | Model ID | Service name | Thing Type ID |
|---|---|---|---|
| BLU Button1 | `SBBT-002C` | `shellyblubutton` | `shellyblubutton` |
| BLU Button Tough 1 ZB | `SBBT-102C` | (class: `SBBT`) | `shellyblubutton` |
| BLU Wall Switch 4 | `SBBT-004CEU` | `shellybluwallswitch4` | `shellybluwallswitch4` |
| BLU RC Button 4 | `SBBT-004CUS` | `shellyblurcbutton4` | `shellyblurcbutton4` |
| BLU RC Button 4 ZB | `SBBT-104CUS` | (class: `SBBT`) | `shellyblurcbutton4` |
| BLU H&T | `SBHT-003C` | `shellybluht` | `shellybluht` |
| BLU H&T ZB | `SBHT-203C` | (class: `SBHT`) | `shellybluht` |
| BLU H&T Display ZB | `SBHT-103C` | (class: `SBHT`) | `shellybluht` |
| BLU Door/Window | `SBDW-002C` | `shellybludw` | `shellybludw` |
| BLU Door/Window ZB | `SBDW-103C` | (class: `SBDW`) | `shellybludw` |
| BLU Motion | `SBMO-003Z` | `shellyblumotion` | `shellyblumotion` |
| BLU Motion ZB | `SBMO-103Z` | (class: `SBMO`) | `shellyblumotion` |
| BLU Distance | `SBDI-003E` | `shellybludistance` | `shellybludistance` |
| BLU Remote | `SBRC-005B` | `shellybluremote` | `shellybluremote` |

---

## In-Progress / Pending Integration

Devices added in open PRs but not yet in `main`. **Re-verify against `branches.md` before trusting a
row here** — this table previously listed 5 devices whose PRs had actually already merged (found and
fixed 2026-09-13; they're now in their permanent category tables above). Values are read directly
from the open PR's branch, so they may still change before merge.

| Device | PR | Model ID | mDNS service name | Thing Type ID |
|---|---|---|---|---|
| Plus Dimmer (Gen4 EU) | #19226 | `S4DM-0A101WWL` | (shares `shellyplusdimmer` family) | `shellyplusdimmer` |
| Plus Dimmer 0/1-10V (Gen4) | #19226 | `S4DM-0010WW` | (shares `shellyplus10v` family) | `shellyplus10v` |
| Plus DALI Dimmer (G3/G4) | #19226 | `S3DM-0A1WW`, `S4DM-0A1WW` | `shellyddimmerg3`, `shellyddimmerg4` | `shellyplusdalidimmer` (new) |

---

## Model ID Naming Conventions (Gen3/Gen4)

Decoding the `app` field returned by `Shelly.GetDeviceInfo`:

```
S{gen}{type}-{series}{channels}{amps}{region}
  gen:      3 = Gen3, 4 = Gen4
  type:     SW = switch, PL = plug, SN = sensor, PM = power meter,
            DM = dimmer, EM = energy meter, GW = gateway, DC = light controller
  series:   00 = standard, 10 = AZ/variant, 20 = outdoor, 30 = M-size
  channels: single digit (1, 2, 4, ...)
  amps:     08 = 8A (mini), 10 = 10A, 12 = 12A EU, 16 = 16A, 15 = 15A US
  region:   EU, US, UK, CN; suffix EUL = live-only (no neutral)
```

Examples: `S3PL-00112EU` = Gen3 Plug S EU · `S3PL-30116EU` = Gen3 Plug PM 16A (pm1:0, no relay) · `S4SW-001X16EU` = Gen4 Plus 1 (no PM) · `S4SW-001P16EU` = Gen4 Plus 1PM.

**Prefix families:**
- Gen2 Plus: `SNSW-`, `SNPL-`, `SNSN-`, `SNPM-`, `SNDM-`, `SNGW-`
- Gen3: `S3SW-`, `S3PL-`, `S3SN-`, `S3PM-`, `S3DM-`, `S3EM-`, `S3GW-`
- Gen4: `S4SW-`, `S4PL-`, `S4EM-`
- Pro: `SPSW-`, `SPCB-`, `SPEM-`, `SPDM-`, `SPDC-`
- BLU: `SB??-` (SBBT, SBHT, SBDW, SBMO, SBDI, SBRC)

**L-series (live-only, no neutral):** Gen3 mDNS service name keeps the `shellyplus` prefix (`shellyplus1l`, `shellyplus2l`), but Gen4 firmware drops it — confirmed 2026-06-20 against a real device's `Shelly.GetDeviceInfo` response: `shelly1lg4` / `shelly2lg4`, NOT `shellyplus1lg4` / `shellyplus2lg4`. Thing type IDs still keep the `shellyplus*` prefix regardless (that's a binding convention, not tied to the firmware name). This corrects an earlier (wrong) note in this file that claimed the `shellyplus` prefix applied to all generations — always trust a `Shelly.GetDeviceInfo` capture over a naming-pattern guess.

**Immutability:** `SHELLYDT_*` constant values and `THING_TYPE_*` UID strings are **never renamed or removed** once published. Existing entries stay stable forever; new entries are appended only. See change-gate rule at top of file.

**Java identifier vs persisted string — Pro Dimmer 2PM precedent (2026-07):** the Java
constant is named `THING_TYPE_SHELLYPRODIMMER2PM` (matches sibling naming convention
`SHELLYPRODIMMER1PM`/`SHELLYPRODIMMER10V`), but its **string value stays
`"shellyprodm2pm"`** — the real, already-released UID (confirmed via the device's
actual Wi-Fi AP SSID `ShellyProDM2PM-XXXXXXXXXXXX`). This is the general pattern for
any future rename request: Java identifier names carry no runtime meaning and can be
freely aligned with sibling naming conventions; only the **string literal** (UID
constructor arg, XML `<thing-type id="...">`, i18n key prefix, `THING_TYPE_BY_SERVICE_NAME`
key, README `thing-type:` value) is subject to the change-gate rule and immutability
above. When in doubt about a device's true mDNS/service name, verify against the
device's real AP SSID (product docs/manual) rather than guessing from the model
naming pattern — `shellyprodm1pm`/`shellyprodm2pm`/`shellypro0110pm` were all
confirmed this way and added as extra `THING_TYPE_BY_SERVICE_NAME` aliases alongside
the more readable `shellyprodimmer*` keys.

## Gen3 Plug Family — KB Pages (single model ID per page, verified 2026-09-26)

Check the KB page first for model ID, SSID prefix and BLE ID; the API docs MCP carries no model strings.
The AP SSID prefix hints at the mDNS service name, but Plug PM is written `PMGen3`, not `PMG3` — the service name is unconfirmed until a real `Shelly.GetDeviceInfo` `app` value is seen.

| Device | Model ID | SSID prefix | BLE ID | KB page |
|---|---|---|---|---|
| Plug S Gen3 | `S3PL-00112EU` | `ShellyPlugSG3-` | `0x1805` | https://kb.shelly.cloud/knowledge-base/shelly-plug-s-mtr-gen3 |
| Outdoor Plug S Gen3 | `S3PL-20112EU` | `ShellyOutdoorSG3-` | `0x1853` | https://kb.shelly.cloud/knowledge-base/outdoor-plug-s-gen3 |
| Plug M Gen3 | `S3PL-30110EU` | `ShellyPlugMG3-` | `0x1865` | https://kb.shelly.cloud/knowledge-base/shelly-plug-m-gen3 |
| Plug PM Gen3 | `S3PL-30116EU` | `ShellyPlugPMGen3-` | `0x1854` | https://kb.shelly.cloud/knowledge-base/shelly-plug-pm-gen3 |

`ShellyThingCreator` sends any service name starting with `shellyplug` to the legacy Gen1 Plug branch unless it is excluded there (`plugus`, `plugsg3`, `plugmg3`, `plugpmg3`, `plugpmgen3`) — extend that list when adding a new `shellyplug*` Gen3 name.


**mDNS prefix source (2026-10-04):** KB page AP SSID only (`ShellyPStripG4-…` → `shellypstripg4`, `ShellyAZHT-…` → `shellyazht`, `ShellyI4G4-…` → `shellyi4g4`, `ShellyEMG4-…` → `shellyemg4`).
