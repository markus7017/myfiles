# X-Sense Binding Architecture

<!-- KEYWORDS: thing types, channels, bridge model, handler design, discovery design, roadmap, phases, Scan button, getServices, ThingHandlerService, Eclipse debug, app.bndrun, openhab-distro -->

Status 2026-07-12: phase 3 complete on branch `xsense_beta` (renamed from `x-sense_initial`).
History rewritten into a buildable 12-commit series (post-2026-07-13 reorg, see `pr-plan.md` and
`SKILL.md`'s "Commit series on `xsense_beta`?" row for the full per-commit breakdown): skeleton +
Cognito SRP auth → cloud API DTOs/REST client → account bridge handler → hierarchy path/labels/
channel utilities → home/station/sensor thing types → discovery service → security-accessory thing
types → SigV4 signer/shadow-request infra → arm/disarm wiring → mute/muteAll → XSense Manager →
DEVELOPER.md. Zero compiler/PMD/checkstyle/SpotBugs findings. Live channel states beyond
safeMode/mute (i.e. full MQTT shadow push) are the next phase. `DEVELOPER.md` in the bundle root
is the contributor entry point.

Additional building blocks (beyond the phase-2 core):

- `config/XSenseBindingConfiguration` — binding-level defaults (`refreshInterval`), parsed from
  the framework map in the factory (`@Activate`/`@Modified`, volatile, `Supplier<>` into the
  account handler); thing config overrides (0 = inherit).
- `handler/XSenseChannelLabeler` — runtime channel labels `<Name>: <Function>` with base-label
  cache (no prefix stacking on rename) for unique item auto-naming.
- `manager/XSenseManagerServlet` + `XSenseManagerPage` — `/xsense/manager` whiteboard servlet
  (javax.servlet), tree overview with masked config + uniqueId, POST actions rescan/reconnect
  (303 redirect), pure renderer unit tested; account handler exposes `reconnect()`/`isLoggedIn()`.
- `api/XSenseDtoUtil` — null-guard helper (`orDefault`/`orEmpty`/`orZero`) for descriptive DTO
  fields; control-flow-critical ids still use explicit null checks, deliberately not routed
  through the helper (a malformed response should surface, not silently fall back).
- Handler entry points are named `updateFromInventory` (not `updateFromCloud`) precisely because
  they are meant to be source-agnostic — see `oh-generic` DEVELOPER.md guidance on reusing entry
  points instead of adding parallel update paths when MQTT/WSS lands.

## Thing model (4 levels, implemented)

```text
Bridge xsense:account   (email, password, refreshInterval)  — cloud session, API client owner
 └─ Bridge xsense:home     (houseId)                        — home/house of the account
     └─ Bridge xsense:station  (stationSn)                  — SBS50 base station
         └─ Thing xsense:smoke | co | smokeco | heat | water | thermohygro
                  | listener | driveway | mailbox | door | motion | strobe | keypad  (deviceSn)
```

- Multiple accounts, multiple homes per account, multiple stations per home, multiple devices
  per station are supported.
- Representation properties: `houseId` (home), `serialNumber` (station/device).
- WiFi-direct devices (later) hang directly under `home`.
- Config classes: `XSenseAccountConfiguration`, `XSenseHomeConfiguration`,
  `XSenseStationConfiguration`, `XSenseDeviceConfiguration`.

## Package layout (`org.openhab.binding.xsense.internal`)

| Package | Content |
|---|---|
| (root) | `XSenseBindingConstants`, `XSenseHandlerFactory` |
| `config` | thing configuration classes |
| `api` | `XSenseApiClient` (REST/bizCodes/MAC-hash + shadow REST), `XSenseCognitoSrp` (pure-Java SRP), `XSenseAwsSigV4` (pure-Java SigV4 signer), `XSenseShadowRequests` (shadow payload builder), `XSenseSafeMode` (Disarmed/Home/Away enum), `XSenseApiException`, `dto/XSenseApiDto` (Gson DTOs) |
| `handler` | `XSenseAccountHandler` (auth + inventory polling), `XSenseHomeHandler`, `XSenseStationHandler`, `XSenseSensorHandler`, `XSensePath` (hierarchy path/unique id) |
| `discovery` | `XSenseCloudDiscoveryService` (`AbstractThingHandlerDiscoveryService` on account handler) |

## Data/notification flow

Account handler polls (default 300 s, min 30 s): `getHouses()` + `getStations(houseId)` per house
→ atomic `Inventory` snapshot (volatile) → notifies home handlers → homes notify stations →
stations notify sensors. Each level receives its DTO plus the parent `XSensePath`.
Discovery service registers as `CloudDataListener` and re-publishes results after every poll.

## Discovery (progressive)

Background discovery enabled; also triggered by manual scan (`startScan` → `requestRefresh`).
**Gotcha (fixed 2026-07-12, bug-070):** an `AbstractThingHandlerDiscoveryService` with
`@Component(scope = PROTOTYPE, service = ThingHandlerService.class)` is only instantiated if the
bridge handler ALSO overrides `getServices()` returning the service class — without it there is
no Scan button in Main UI and no background discovery at all. `XSenseAccountHandler.getServices()`
returns `List.of(XSenseCloudDiscoveryService.class)`.
Inbox requires parents to exist: homes appear when account is online → stations after their home
thing is added → sensors after their station thing is added. Unsupported device models are logged
at debug level. Labels: "X-Sense Home <name>", "X-Sense Base Station <name>", "X-Sense <model> <name>".

## Channel model (defined in XML; live states come with MQTT phase)

| Group | Channel | Type | Things |
|---|---|---|---|
| `info` | `path` | String (RO, advanced) | home, station, all sensors — JSON `{"account":..,"home":{id,name},"station":{sn,name},"device":{sn,name}}`, levels below the thing omitted |
| `device` | `battery` | system.battery-level | all sensors |
| `device` | `lowBattery` | system.low-battery | all sensors |
| `device` | `signal` | Number (rfLevel 0-3) | all sensors |
| `alarm` | `smoke` | Switch (RO) | smoke, smokeco |
| `alarm` | `co` | Switch (RO) | co, smokeco |
| `alarm` | `coPpm` | Number:Dimensionless | co, smokeco |
| `alarm` | `water` | Switch (RO) | water |
| `alarm` | `alarm` | Switch (RO) | listener, driveway, mailbox |
| `alarm` | `selfTest` | Switch (RO, advanced) | listener |
| `alarm` | `mailNotice` | Switch (RO) | mailbox |
| `control` | `mute` | Switch (RW) | smoke, co, smokeco, heat, water, listener, driveway, mailbox — **mute always in `control#mute`** |
| `control` | `muteAll` | Switch (RW, momentary) | home — cascades to every mute-capable device below it; see `devices.md §Mute` for the per-model shadow-field mapping |
| `control` | `light` | Switch (RW, declared not wired) | strobe |
| `sensor` | `temperature` | Number:Temperature | thermohygro |
| `sensor` | `humidity` | Number:Dimensionless | thermohygro |
| `sensor` | `contact` | Contact (RO) | door |
| `sensor` | `motion` | system.motion | motion |
| `security` | `safeMode` | String (RW, Disarmed/Home/Away) | station — the only working command; see below |
| `security` | `armed` | Switch (RO) | keypad |

**safeMode command path** (implemented 2026-07-12, unverified live): station handler →
`XSenseAccountHandler.setStationSafeMode(house, sn, mode)` → `XSenseApiClient.updateStationShadow`
→ SigV4-signed `POST https://{mqttRegion}.x-sense-iot.com/things/SBS50{sn}/shadow?name=2nd_appmode`
with the HA-verbatim appMode body (`XSenseShadowRequests.appModeDesiredState`, Gson HTML escaping
off for `"userParam":"source=1"`). Retries once on 401/403 after refreshing AWS creds (101003);
no optimistic channel update (reconciles via `requestRefresh()`); failure = warn-log only, thing
stays ONLINE. Persistent 403 ⇒ IAM policy is MQTT-only, defer to MQTT phase (BACKLOG).

Channel updates only via the per-handler `updateChannel()` dedup cache (never `updateState()`
directly); REFRESH clears the cache entry. Semantic tags validated against 5.2 vocabulary:
`COSensor`, `HeatDetector`, `LeakSensor`, `SignalStrength`, `CO` (no `CODetector`/`RFPower`) —
branch rebased onto the 5.3.0-SNAPSHOT base 2026-07-12; re-check the vocabulary hasn't changed
before the next semantic-tag-touching commit.

## Key design decisions

1. **No AWS SDK for auth** — pure-Java Cognito SRP (BigInteger/HMAC). Keeps bundle lean.
2. **Discovery phase is REST-only** — MQTT not needed to enumerate the tree.
3. **MQTT/WSS shadows = next phase, committed** (real-time alarms matter for safety devices;
   5-min polling insufficient). Core MQTT transport unusable (no query string on WS path) →
   embed `hivemq-mqtt-client` (queryString support) or AWS IoT device SDK
   (worxlandroid precedent). Model already keeps `mqttServer`, `mqttRegion`, shadow names.
4. **Local**: no local API exists; local discovery limited to presence/IP enrichment.
   rtl_433 RF path documented in protocol.md (user-level alternative, not binding scope).
5. Token handling: access token ~1 h; refresh via REFRESH_TOKEN_AUTH with
   `SECRET_HASH = Base64(HMAC-SHA256(secret, username + clientId))` where username =
   `USER_ID_FOR_SRP` captured at login (NOT the raw secret, NOT necessarily the email);
   falls back to full SRP re-login. Volatile `accessToken` (lock-free `isLoggedIn()`),
   refresh serialized under `sessionLock`. Exponential backoff 30 s → 900 s; auth failures
   (bad credentials) do NOT auto-retry. OFFLINE with `@text/offline.*` status keys.
6. Thread safety: volatile `disposed` flag prevents job rescheduling after `dispose()`;
   job/listener/config fields volatile; `Inventory` snapshot immutable + volatile;
   handler monitor only serializes `connect()`/`poll()`, `dispose()` never blocks on it.
7. Unique technical id: `XSensePath.getUniqueId()` = `account/houseId/stationSn/deviceSn`,
   also set as `uniqueId` thing property on every level.

## Local Eclipse debug wiring

Running/debugging the binding via the openHAB demo launcher (Eclipse bndtools) requires two files
in the **separate `openhab-distro` repo**, not just `bundles/pom.xml` + the BOM inside
`openhab-addons` (which only make xsense buildable as part of the addons reactor):

- `launch/app/pom.xml` — add `org.openhab.addons.bundles:org.openhab.binding.xsense` as a
  `runtime`-scope dependency (copy the existing shelly entry).
- `launch/app/app.bndrun` — add `bnd.identity;id='org.openhab.binding.xsense'` to `-runrequires`
  and `org.openhab.binding.xsense;version='[5.3.0,5.3.1)'` to `-runbundles` (copy the shelly line;
  xsense needs no extra companion bundles beyond core — only Jetty HttpClient + Gson, already
  present). **The version range must track whatever `openhab-addons` main is on** — it broke once
  already (2026-07-12) when `xsense_beta` was rebased from a 5.2.0-SNAPSHOT base onto the
  5.3.0-SNAPSHOT main and the range wasn't bumped in lockstep; `mvn dependency:list` in `launch/app`
  silently resolves the wrong/no artifact if the ranges disagree with the built JAR version.

Both were missing for xsense until 2026-07-12, which is why the bundle wasn't runnable/debuggable
from Eclipse despite building fine via Maven. Verify with `mvn dependency:list` in
`launch/app` — it must show `org.openhab.binding.xsense:jar:...:runtime` resolved, with a version
matching the `openhab-addons` reactor's current version (check `pom.xml`'s
`org.openhab.addons.reactor` artifact, not the folder name — `openhab-5.3` as a directory name does
not guarantee the checked-out branch is actually on 5.3.0-SNAPSHOT).

## Roadmap

1. ✅ Skeleton (renamed `xsense`)
2. ✅ Cloud discovery (account/home/station/sensor handlers + REST client + SRP + progressive discovery + path channel + unit tests)
3. ✅ Security line thing types (listener/driveway/mailbox/door/motion/strobe/keypad) + station arm/disarm via shadow REST + pure-Java SigV4
4. ▶ MQTT shadows → live channel states, mute/test/light commands
5. WiFi-direct devices, alarm history channels, thermo on-demand reporting, keypad key codes (407001–407005)
6. Cameras (evaluate), local API if ever available

## Open questions

- Exact station/device enumeration bizCode payloads (verify against HA `async_xsense.py`
  with a live account; capture real JSON for DTO tests). bizCodes used: 101001 client info,
  101003 AWS credentials, 102007 houses, 103007 stations.
- `batInfo` scale semantics (0-3) — verify with real hardware.
- Whether STH data flows without explicit `2nd_apptempdata` request.
- Whether the `mac` field secret matches the decoded Cognito client secret for all bizCodes
  (currently assumed; verify on live login).
