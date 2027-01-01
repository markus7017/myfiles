# Shelly Camera (Gen3) — Planning Notes

<!-- KEYWORDS: Shelly Camera, shellycamera, S1CM-0DXW00, Camera component, camera:0, CameraZone, camerazone:200, Streamer, Streamer.Offer, Streamer.GetAnswer, WHEP, WebRTC, RTSP, rtsp.enable, /stream/0, /stream/1, snapshot, /camera/0/snapshot, Camera.CaptureImage, Camera.Set, arm, privacy, motion, night_vision, Storage component, storage:0, Storage.List, media_ready, Camera.PlaySound, video stream access, Image channel -->

Status: **not implemented** — design discussion stage (2026-10-04).
Moved out of `unimplemented.md` because the topic now has its own design notes.

## Sources

| Source                                                                    | Content                                                    |
|---------------------------------------------------------------------------|------------------------------------------------------------|
| https://kb.shelly.cloud/knowledge-base/shelly-camera                      | Hardware spec, model ID, SSID, BLE ID                      |
| https://shelly-api-docs.shelly.cloud/gen2/Devices/Gen3/ShellyCamera/      | Component list                                             |
| https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Camera     | Camera methods, config, status, events, HTTP endpoints     |
| https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/CameraZone | Zone component                                             |
| https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Streamer   | WebRTC signaling (non-trickle)                             |
| https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Storage    | microSD media list/delete/format, pre-signed media URLs    |
| home-assistant/core `components/shelly/camera.py`                         | Reference integration: RTSP stream source + snapshot       |
| home-assistant/core issue #181507                                         | RTSP with auth fails with 5xx (fw `20260817-111828`)       |
| ioBroker.shelly PR #1618                                                  | App id `shellycamera`; states implemented there            |

## Device Identity

| Field              | Value                                                                       |
|--------------------|-----------------------------------------------------------------------------|
| Model ID           | `S1CM-0DXW00`                                                               |
| App / mDNS prefix  | `shellycamera` (verified on a real device)                                  |
| SSID               | `ShellyCamera-XXXXXXXXXXXX`                                                 |
| BLE model ID       | `0x5000`                                                                    |
| Generation         | Gen3 RPC API (always-on, USB-C 5 V/1 A — no sleep handling needed)          |
| Thing type ID      | `shellypluscamera` (mDNS `shellycamera-…` maps to it)                       |

Shelly Window Camera (KB `shelly-window-camera`, verified 2026-12-12): model `S1CM-0DXW10`, SSID `ShellyCamWindow-…` → mDNS `shellycamwindow`, BLE `0x5002`.
API doc `Devices/Gen3/ShellyWindowCamera.md`: same components as the Camera, but no `night_vision` config and no `vision` status (no IR, colour low-light sensor).
Mapped to the same thing type `shellypluscamera`; the night-vision channels are simply not created because they depend on the config field.

Hardware: 1920x1080, 110°/70° FOV, B/W IR night vision, mic + speaker (two-way audio), manual pan/tilt, microSD up to 512 GB (FAT32), dual-band Wi-Fi, BLE 4.2, scripting + MQTT.

## Components

`sys`, `wifi`, `ble`, `cloud`, `mqtt`, `ws`, virtual components, `script` (≤10), `camera:0`, `camerazone:<id>` (dynamic, ≤10 motion zones plus privacy zones), `streamer` (no config/status — methods only), `storage:0`.

## Camera Component (key facts)

- `Camera.Set {id, arm?, privacy?}` — the two main controls.
- `Camera.GetStatus` → `arm`, `privacy`, `motion`, `streamer` (`stopped|starting|running|stopping|unknown`), `streams` (active count), `recordings` (map keyed by UUID), `errors[]`.
- `Camera.GetConfig/SetConfig` → `led.enable`, `audio.input.enable`, `audio.output.volume`, `sounds.enable`, `motion.sensitivity` (`low|medium|high`), `motion.recording.enable`, `night_vision.mode` (`auto|day|night`), `night_vision.ir_leds`, `rtsp.enable` (**default off**), `video.*` (brightness/contrast/…/flip/mirror/antiflicker), `streams.<n>.resolution` (`"1920x1080@25"`) / `.bitrate`. `SetConfig` returns `restart_required`; `Sys.GetStatus.restart_required` is shown by the existing `device#restartReq` channel. Window Camera: optional parts (`night_vision`, `vision`) are only reported on models that have them, channels are created only for what `GetConfig`/`GetStatus` report, so no separate question.
- `Camera.GetCapabilities` → resolutions, bitrate range, detect types, max zones — use it instead of hardcoding stream profiles.
- `Camera.CaptureImage {stream?}` → `media_id`; `StartRecording {duration?, stream?}` → `rec_id`; `StopRecording {rec_id?}`.
- `Camera.AddZone/DeleteZone`; `Camera.PlaySound {sound: alert|ding-dong|notification}` or `{file: <.opus on device>}`.
- Webhook events: `camera.motion`, `camera.motion_end`, `camera.armed`, `camera.disarmed`, `camera.privacy_on`, `camera.privacy_off`; zone events `camerazone.motion`, `camerazone.motion_end`.
- Notifications: `media_ready` (`rec_id`, `media_id`, `mime_type`, `ts`), `upload_complete`, `upload_failed`.

## Video / Image Access Paths

| Path                       | Endpoint                                     | Auth                                    | Notes                                                    |
|----------------------------|----------------------------------------------|-----------------------------------------|----------------------------------------------------------|
| JPEG snapshot              | `GET /camera/<id>/snapshot`                  | Digest (device password)                | 502 if privacy on or streamer not running                |
| RTSP                       | `rtsp://[user:pw@]<host>/stream/<0\|1>`        | Device password; **broken with auth** on fw 20260817 (HA #181507) | Disabled by default (`rtsp.enable`), default port 554 assumed |
| WebRTC via RPC signaling   | `Streamer.Offer`/`Answer` or `Streamer.GetAnswer` | Normal RPC auth                     | Non-trickle: all ICE candidates embedded in SDP          |
| WHEP                       | `/camera/<id>/whep/<stream>`                 | "Token authentication not supported"    | Standards-based; media P2P browser↔camera                |
| Stored media               | `/storage/<media_id>/<signature>/<file>`     | Pre-signed, no auth                     | From `Storage.List` `url` field                          |

## Feature Scope Requested by User (2026-10-04)

- Arm/disarm and privacy mode (`Camera.Set`).
- Night vision mode `auto|day|night` + IR LEDs (`Camera.SetConfig night_vision.*`).
- Motion detection: global `motion`, per-zone `camerazone.motion`, sensitivity, alert triggers (armed/disarmed/privacy events).
- Audio sink for the speaker — `Camera.PlaySound` plays built-in sounds or an `.opus` file from the card; `Storage.UploadSound` uploads Opus files (chunked, base64, name ≤ 64 chars, stored under `sounds/`). No streaming, no play-from-URL, Opus only.
  A real openHAB `AudioSink` therefore needs to encode each sound to Opus and upload it, or the WebRTC/WHEP back-channel (sendrecv audio track — heavy, needs a Java WebRTC stack).
  Phase 1 realistic: built-in sounds + volume as channels.
- Microphone as audio source — only via RTSP/WebRTC audio track; no RPC to pull audio.
  Likely out of scope for phase 1; document it as reachable through the stream.
- microSD media: `storage:0` status (present/active/free/size/errors), last media (`media_ready` → `Storage.List` url → `Image` channel or URL), capture/record commands; delete only as Thing actions, never channels; format/eject are not planned.

## openHAB Framework Support & Prior Art (researched 2026-10-04)

- Main UI `oh-video` with `playerType: webrtc` (`oh-video-webrtc.vue`): browser creates the offer (sendrecv video+audio transceivers), waits for ICE gathering (`candidatesTimeout`), then `POST <src>` with form field `data=base64(offerSdp)` and expects the **base64 SDP answer as the response body**.
  `sendAudio` adds the browser mic to the audio track → that is the "Talk" feature (needs HTTPS for `getUserMedia`).
  Matches Shelly's non-trickle `Streamer.GetAnswer {sdp, ice_servers, stream_id}` 1:1 — a thin servlet is enough, no go2rtc.
- Precedent servlets: `org.openhab.binding.unifi` `protect/media/PlayStreamServlet.java` (`@HttpWhiteboardServletPattern`, accepts raw or base64 SDP, proxies to go2rtc) and `org.openhab.binding.dahuadoor`; both expose a read-only `webrtc-url` String channel.
- DoorBird binding: `motionImage` + `motionHistoryIndex/Timestamp/Image` + montage Image channels, and `DoorbirdAudioSink` — template for activity history and speaker sink.
- System channel types: `system.motion` (Switch), `system.volume` (Dimmer), `system.mute` (Switch). Semantic tags: Equipment `Camera`, Property `Motion`.
- HA core `shelly`: `camera.py` (one entity per stream, RTSP `/stream/<n>`, stream 1 disabled by default, unavailable while `privacy`), `camera_motion` binary sensor, `camera_privacy` switch — nothing else yet.

## Proposed PR Split (issue #21865, 2026-10-04)

1. Basic device: thing type, arm/privacy/motion, streamer state, night vision, motion settings, LED, volume/mic mute/`playSound`, event trigger, RTSP URL properties (no credentials) + RTSP enable.
2. Snapshot Image channel, activity log channels (last event type/zone/time/preview, optional history), zone channels.
3. Live view + talk: SDP proxy servlet `/shelly/camera/<thingUID>/webrtc/<stream>` → `Streamer.GetAnswer`, `webrtc-url` channels.
4. Thing actions (base of the binding's Thing actions + camera actions: playSound, listSounds, uploadSound, deleteSound, listMedia, deleteMedia, startRecording, stopRecording; `thing-actions.md`). Planned addition (#23082, user decision 2026-01-01): `zones#enable<id>` Switch per motion zone via `CameraZone.SetConfig {id, config:{enable}}`; part 2 creates channels only for enabled zones, so part 4 must create them for disabled zones too (read `enable` from `Shelly.GetComponents` config). +110-140 lines incl. tests.
5. microSD channels: `storage#present/active/freeSpace/totalSize/error`, `storage#lastMedia/lastMediaUrl/lastMediaType/lastMediaTimestamp` (from `media_ready`), `camera#takePhoto`, `camera#recording`, upload events, camera errors (bad file system, card needs formatting), recording encryption status (`recording_encryption.configured`); NFS target (host/path) explicitly not planned. Estimate 725-895 lines incl. tests/OH-INF/README. Channel IDs are a proposal, not decided; open: does the device report a running recording?
6. AudioSink research — blocked on missing upload/play-URL RPC.

Out of scope: Shelly-app player controls (client side), AI detection/translation and cloud recordings (cloud services), mic as `AudioSource`.

## openHAB Integration Gotchas (design-time)

- openHAB core has no video channel type.
  Realistic options: snapshot as `Image` channel (`RawType`), stream URLs as read-only `String` channels / Thing properties for UI widgets, NVR or the ipcamera binding, or a WHEP/snapshot proxy servlet in the binding.
- A snapshot proxy servlet would follow `Shelly2EventServlet` (`@Component(service = HttpServlet.class)`) and hide Digest auth from the browser.
- Do not embed the device password in a channel state (stream URL); expose a credential-less URL and document how to add credentials.
- Snapshot polling on every status refresh is wasteful; fetch on `camera.motion`, on `media_ready`, or on an explicit command/REFRESH.
- Privacy mode makes snapshot return 502 — skip fetching rather than logging an error.

## Do-Not-Repeat

- **Field feedback (#21865, 2026-10-09):** the tester ran 3 openHAB instances against one camera, so each opened its own WebSocket and polled the device, which multiplies load and can explain HTTP 429/streamer instability. Ask testers to enable the Thing on one instance only. A mirrored image (also visible in the Shelly app), RTSP 500 errors and power-cycle recovery are firmware-side; flip/mirror channels are a possible later addition. Discovery not working despite the correct mDNS `shellycamera` → thing type `shellypluscamera` mapping: TRACE log requested.

- (2026-10-04) The `shelly-api-docs` MCP returned 502 in this session; the docs above were fetched via WebFetch from `shelly-api-docs.shelly.cloud`.
  The Device page doesn't list RTSP paths — those come from HA's `camera.py` and HA issue #181507.

- (2026-10-04) `ShellyBaseHandler.handleCommand` switches on bare channel ids before `handleDeviceCommand`, so a new device channel whose id matches a base case (`mute` = smoke `CHANNEL_SENSOR_MUTE`) gets swallowed.
  Grep the base switch for every new channel id; delegate to `handleDeviceCommand` when the base case doesn't apply.
- (2026-10-04) Before removing a wildcard static import, grep the file for every constant prefix the class exports (`SHELLY2_CAMERA_*` as well as `Shelly2Camera*`), or the build breaks.

## Implementation (PR 1, branch shelly_camera, 2026-10-04)

- Thing type `shellypluscamera`, model `S1CM-0DXW00`, mDNS/device id prefix `shellycamera-` — verified on a real device (fw 2.1.99-cameraprod10, `gen:3`, `app:"Camera"`).
- Logic lives in `handler/ShellyCameraHandler` (extends ShellyBaseHandler, created via `GROUP_CAMERA_THING_TYPES` in the factory): `handleDeviceCommand` for commands, `updateDeviceStatus` for channels, static `mergeStatus`/`applyEvent`/`buildConfig`/`computeVolume`. DTOs in `api2/dto/ShellyCameraJsonDTO`. Keep new camera code there instead of growing ShellyComponents/Shelly2ApiClient/ShellyBaseHandler (user request).
- Channel layout (user decision 2026-10-04): reuse existing channels where the definition fits. `control#armed/privacy`, `sensors#motion/motionTimestamp`, `sensors#event` (static trigger in group-type `cameraSensors`, since only `system:button` is created dynamically as TRIGGER), `media#volume` (system:volume), `media#mute` (system:mute; name `mute` if r/w, `muted` if r/o), `media#sounds/playSound`, `device#statusLed` (ON = LED disabled, inverted vs `led.enable`; Gen2 `setLedStatus` routes the camera to Camera.SetConfig), and settings in `camera#*`. PR 2 activity channels (lastEvent, lastEventTimestamp, lastEventZone, lastEventImage) go to `camera`.
- `device#alarm` and `roller#event` were rejected for camera events: alarm is health-alarm with dedupe/stats, event is roller-only. The Wall Display Player channel doesn't fit (no playback state). The WD branch was switched to `system:volume` too.
- NotifyStatus is a delta: `ShellyCameraHandler.mergeStatus` overwrites only non-null fields. Camera.SetConfig is partial: the setter re-reads Camera.GetConfig rather than merging.
- NotifyEvent: component `camera:0` events are handled before the main event switch. `Webhook.ListSupported` on the device confirms camera.motion/motion_end/armed/disarmed/privacy_on/privacy_off, plus camerazone.motion/motion_end (component `camerazone:N`, not matched by the `camera:` prefix — PR for zones).
- Real GetStatus also carries `recording_encryption{configured}` and `streamer_version` (string), not mapped yet. Real GetConfig includes `video.*`, `streams.{0,1}.{bitrate,resolution}` and `storage:0` (nfs host/path).
- `Camera.GetCapabilities {id:0}` (real device, 2026-10-04): `{"resolutions":["1920x1080@30","1920x1080@25","1280x720@30","1280x720@25","640x360@10","320x180@10"],"bitrate_range":[512,2048],"detect":["motion"],"max_zones":10,"zone_type":["rectangle"]}`. Use it to build state options/limits for the stream settings channels (`streams.N.resolution`, `streams.N.bitrate`) and to gate zone channels (`max_zones`) in later PRs, instead of hardcoding the values.

## Implementation (PR 2, branch shelly_camera_pr2, 2026-10-04)

- Snapshot: `GET /camera/0/snapshot` via `ShellyHttpClient.httpGetBinary`, which handles Digest auth itself. HA2 must use the real method (`buildAuthResponse(HttpMethod, ...)`), because the old helper hardcoded POST. Returns 502 in privacy mode, so the fetch is skipped while privacy is on.
- Fetch the snapshot only on a global `camera:0` motion event (also updates `lastEventImage`) and on REFRESH of `camera#snapshot`. REFRESH is consumed in `ShellyBaseHandler.handleCommand` before `handleDeviceCommand`, so the camera handler overrides `handleCommand`. Run the fetch via `scheduler.execute` so the WebSocket thread never blocks.
- Zones: CameraZone is a dynamic component (ids 200+) and is **not** part of `Shelly.GetConfig` (dk8pn's device, 2026-12-16). `initProfile` reads them for cameras with `Shelly.GetComponents` (`dynamic_only`, `include:[config]`, paged by `offset`/`total`, DTOs `Shelly2CameraZoneList*`); `ShellyCameraHandler.parseZones` keeps enabled `type=motion` zones. Channels are `zones#motion<id>`, built with ChannelBuilder from the `sensors#motion` definition and labelled with the zone name.
- Events: `camerazone:N` motion/motion_end are routed in `onNotifyEvent` to `onCameraEvent(id, event)`. `camera:` is not a prefix of `camerazone:`. Camera and zone motion arrive in either order. Global motion=false resets every zone channel to OFF, which recovers a missed motion_end.
- `parseAuthChallenge` dedupes the Digest header parsing shared by Shelly2ApiClient and Shelly2ApiRpc.
- Build ids: PR 1 `camera`, PR 2 `camerapr2` (contains PR 1); keep only the top branch's build in myfiles.
- Do-Not-Repeat (2026-10-04): `getDefinition` used to collapse every channel starting with `input`/`button`/`lastEvent`/`eventCount` to the indexed base definition. A new channel such as `lastEventTimestamp` silently took on `lastEvent`'s label and type. The fix collapses `lastEvent` only when it has a numeric suffix. Before naming a new channel with one of those prefixes, check `createCameraChannels`-style output in a test (assert type id and item type, not just presence).
- `camera#takeSnapshot` (Switch): ON triggers `refreshSnapshot(false)` via the scheduler and resets the switch with `updateChannel(mkChannelId(...), OFF, true)`, the same pattern as `meter#resetTotals`.
- Do-Not-Repeat (2026-10-04): auto-update only *predicts* ON for a Switch command (`ItemStatePredictedEvent`), so the item never changes and a later OFF from the binding is OFF→OFF with no change event; the UI stays ON. For a momentary Switch publish ON forced in the command handler, then OFF forced after the device round trip (`takeSnapshot`). `meter#resetTotals` may need the same.
- Do-Not-Repeat (2026-10-04): the camera can report motion through NotifyStatus (`camera:0.motion=true`) without a `camera.motion` NotifyEvent. Don't hang behaviour that must follow motion (the `lastEventImage` fetch) on the event path alone. Use the motion rising edge in `updateDeviceStatus`, which both paths reach.
- Do-Not-Repeat (2026-10-04): the camera sends motion, arm and privacy changes only as NotifyStatus, never NotifyEvent. lastEvent/lastEventTimestamp and the `sensors#event` trigger are derived from status edges (`detectEvent`, compares with the cached OnOffType so init with NULL raises nothing). Zone events go through `onCameraZoneEvent` and only set the zone channel plus `lastEventZone`.

## PR 1 preparation (branch shelly_camera_pr1, 2026-12-12)

- `shelly_camera`'s 3 commits squashed into one and rebased onto origin/main f8d24491d0 as `shelly_camera_pr1`, then split into 5 reviewable commits (tip 537e0e79c0, each one built and tested), full build 1673 tests green. Draft PR #22788, test jars under build id `camera` (5.3.0 and 5.2.5).
- main had split `Shelly2ApiJsonDTO` into `dto/Shelly2ConfigJsonDTO` / `dto/Shelly2StatusJsonDTO` and merged the WD Media component (`CHANNEL_GROUP_MEDIA`, `CHANNEL_MEDIA_VOLUME`, `media#volume` = `system:volume`), so the camera reuses those instead of its own duplicates.
- Camera RPCs moved off `ShellyApiInterface` (no default stubs) to public methods on `Shelly2ApiRpc`; the handler checks `api instanceof Shelly2ApiRpc`.
- The status-edge event trigger (`detectEvent`) moved from PR 2 into PR 1, because the device never sends NotifyEvent for motion/arm/privacy and the PR 1 trigger would otherwise never fire. `handleCameraEvent` no longer triggers itself (no double events). PR 2 must be rebased onto this and only add the lastEvent* updates inside `detectEvent`.
- Do-Not-Repeat: `ShellyComponentMedia.updateChannels` removes all `media#*` channels when `status.media` has no playback. It runs for every Gen2 device from `ShellyComponents.updateDeviceStatus`, so it removed the camera's `media#volume` on every poll and the camera handler re-created it. Guarded with `status.camera != null`. Any future device that reuses a channel id of a component class must check that component's remove path.
- Camera XML switched to the `<point>`/`<property>` tag format (plain `<tag>` is deprecated and warns at build).
- Open API gaps from the 2026-12 doc review (not in PR 1): `onvif.enable/user/pass` (RTSP can't be disabled while ONVIF is on, so `rtspEnabled` OFF then fails), `vision.state` (effective day/night), `errors[]` (`streamer_fs_bad`), `sounds[]` in GetCapabilities (playSound options are hardcoded), `night_vision.light_threshold/sensitivity`, `video.*`, `osd.*`, `restart_required` of SetConfig ignored, `media_ready`/`upload_*` events only logged at debug. RTSP auth is now documented (device account digest, or the ONVIF account for Basic/MD5-only clients).

## PR 2 rebase onto PR 1 (2026-12-12)

- `shelly_camera_pr2` rebased onto `shelly_camera_pr1` as one commit d1c63d9af3; full build 1685 green, force-pushed.
- main's `Shelly2ApiClient.parseAuthChallenge` is now regex-based (any parameter order, case-insensitive), so PR 2 no longer moves the old split-based version to `ShellyHttpClient`. The snapshot download (`getCameraSnapshot` + `newBinaryRequest`) lives in `Shelly2ApiRpc` (Gen2-only, Jetty 12 `request.headers(h -> h.add(...))`), `ShellyHttpClient` only gains the `buildAuthResponse(HttpMethod, ...)` overload for the GET HA2. `ShellyHttpClientTest` was dropped (main's `Shelly2ApiClientAuthChallengeTest` covers the parser).
- `detectEvent` came in twice after the auto-merge (PR 1 void version + PR 2 boolean version with lastEvent*); only the PR 2 version is kept.
- PR #22788 body got `## Closing` / `- Closes #21865` once PATCH on api.github.com was allowed (2026-12-12); GitHub lists #21865 as closing issue, so merging PR 1 closes #21865 although PR 2 is still open.

## First field test PR 1 (scheuerer, 2026-12-12)

- Setup: Shelly Camera `S1CM-0DXW00`, fw `2.3.99-cam14`, openHAB 5.2.5 on RPi 5, jar `5.2.5-SNAPSHOT-camera` (DEV/TEST/PROD). No regressions on WS90, H&T and other Shelly Things.
- PASS: online, armed/disarmed, privacy on/off (stream stops/resumes after ~8-9 s), night vision Auto/Day, motion sensitivity, status LED, RTSP, restoring config.
- Not yet tested: real motion + MOTION/MOTION_END, `motionTimestamp`, volume, mute, Window Camera (no hardware; tester offered to buy one, user has none either).
- Armed state "not immediately apparent in the UI" although items updated correctly in the log: watch whether this is a UI refresh issue or a delayed NotifyStatus.
- Free RAM fell 2,957,312 → 2,723,840 bytes during the observation; tester keeps monitoring, no leak claim yet.
- 5.2.5 jar reports bundle version `5.3.0.<timestamp>`: expected, the DEV build compiles 5.3 code against 5.2.5 core (user already answered this in the PR).
- EOFException on `GET /shelly` and `POST /rpc` plus `Connection reset by peer` ("43 discovery-related"): analysis from code, not yet confirmed by a log. `ShellyMDNSDiscoveryParticipant.createResult` probes the device over HTTP on every announcement (GET /shelly, then POST /rpc for `getDeviceProfile`), also for devices that already have a Thing. The camera (RTSP + WebSocket open, <3 MB free) drops the extra connection; `ShellyApiException.isConnectionError()` counts EOF as connection error, so discovery doesn't retry and only logs at debug. No functional impact, the Thing stays online. Not camera-specific and not changed by PR 1 → BACK-080. TRACE log requested in the PR (does each exception follow a `Shelly device discovered` line?).


## PR plan after first field test (2026-12-14, posted in issue #21865 comment 7707761858)

- PR 2 (fork only until #22788 is merged): snapshot/activity/zones + planned additions `vision.state`, `errors[]`, `sounds[]` → playSound options, night vision `light_threshold`/sensitivity, `osd.*`, `restart_required` after SetConfig.
- PR 3 (live view/talk) + `video.*`, `onvif.*`. PR 4 (microSD media) + `media_ready`/`upload_*`. PR 5 AudioSink blocked. Separate PR: mDNS BACK-079/080.
- Zone `config_changed` must not go to `onCameraZoneEvent` (it would reset the zone motion channel to OFF); it takes the common refresh path like `camera:0`.
- Do-Not-Repeat (2026-12-14): "create PR 2" in a multi-step request was withdrawn by the user right after — the user keeps follow-up PRs local while the base PR is open. Before opening a dependent PR, confirm it should go public now.
- Sandbox: markdownlint step needs the company npm mirror (blocked) → build with `-Dmarkdownlint.skip=true` and lint with the cached `~/.npm/_npx/*/node_modules/markdownlint-cli2/markdownlint-cli2-bin.mjs`.
- Test build PR 2 (2026-12-14): build id `camerapr2`, contains PR 1 (users replace the `camera` jar). 5.2.5 needs, on top of dev-builds.md 5.2.x steps, the snapshot download in `Shelly2ApiRpc` moved to Jetty 9: imports `org.eclipse.jetty.client.api.ContentResponse/Request`, `request.header(HTTP_HEADER_AUTH, authHeader)` instead of `headers(h -> h.add(...))`. The `-3` revert left a duplicate `org.eclipse.jetty.client.ContentResponse` import in `ShellyManagerOtaPage` → delete it.
- Zone rename: `updateThingChannels` only adds missing channels, so a renamed zone keeps its old channel label (lastEventZone uses the new name). Candidate fix for PR 2: replace zone channels whose label differs.

## Stacked branch workflow (user decision 2026-12-15)

Stack: `main` ← `shelly_camera_pr1` (#22788) ← `shelly_camera_pr2` (fork, no PR) ← `shelly_camera_pr3` (fork, no PR). Development continues on the upper branches while PR 1 is in review; the user expects no major PR 1 review changes, PR 2/3 extend the existing structure, and accepts extra rebase effort if a bigger change comes.
- Order is always bottom-up. Before each rebase tag the old tips (`cam-pr1-base`, `cam-pr2-base`, lightweight tags in the main repo).
- Review change on PR 1: `git rebase --onto shelly_camera_pr1 cam-pr1-base shelly_camera_pr2`, then `git rebase --onto shelly_camera_pr2 cam-pr2-base shelly_camera_pr3` (or `git rebase --update-refs` from pr3 when pr3 contains pr2). Re-tag afterwards.
- PR 1 merged (openHAB squash-merges): `git rebase --onto origin/main <final pr1 tip> shelly_camera_pr2` — drops PR 1's commits; then PR 2 becomes a normal PR against main. Same for PR 3 after PR 2 merges.
- `rerere.enabled=true` globally (2026-12-15), so repeated conflict resolutions carry over through the stack.
- Keep each PR's code in its own classes (PR 3: servlet + `ShellyComponentCameraStream`-style class), only one-line calls in shared files → fewer rebase conflicts.
- Full build after every rebase of each branch; force-push only with `--force-with-lease=<branch>:<old sha>` (pr2/pr3 stay fork-only until the PR below is merged — no PR before that, user decision 2026-12-14).
- Test jar from the top branch (contains everything), keep only the top build in myfiles (`camerapr2`, later `camerapr3`).

Current plan (posted in issue #21865, 7707761858): PR 1 basic+storage (#22788) · PR 2 snapshot/activity/zones (+ vision.state, errors[], sounds[], night-vision threshold, osd.*, restart_required) · PR 3 live view + talk (WebRTC proxy servlet → `Streamer.GetAnswer`, `webrtc-url` channels; + video.*, onvif.*) · PR 4 microSD media (+ media_ready/upload_*) · PR 5 AudioSink (blocked) · separate mDNS PR (BACK-079/080).

## PR 3 implementation (branch shelly_camera_pr3, 2026-12-15)

- Commit d571be6153: `ShellyCameraStreamServlet` (api2) at `/shelly/camera/<token>/<stream>` (POST; form field `data` = base64 offer as sent by Main UI `oh-video` webrtc → base64 answer; raw `application/sdp` → 201 + SDP), `ShellyComponentCameraStream` (token, URL channels, `Streamer.GetAnswer` with `ice_servers: []`, stream 0/1), DTO `ShellyStreamerJsonDTO`, channels `camera#webrtcUrlMain/Sub` (types cameraWebRtcUrlMain/Sub). 64 KiB offer limit, device error → 502.
- Security decision: oh-video calls the URL without openHAB auth → random 24-byte URL token per handler instance (constant-time compare), regenerated on handler re-creation; README tells users to bind the widget src to the item state. Anyone who can read the item can open the live view.
- Servlet registration: use `@Component(service = Servlet.class)` + `@HttpWhiteboardServletName/Pattern` (like ShellyManagerServlet). `@WebServlet` + `service = HttpServlet.class` (as on the event servlets) produces no whiteboard pattern property in the DS descriptor — verify `OSGI-INF/*Servlet.xml` shows `osgi.http.whiteboard.servlet.pattern`.
- Talk (oh-video "send audio") not verified against the device — not claimed in README; ask testers.
- Channel trade-off (user decision 2026-12-15): only settings that make sense to change at runtime get channels; one-time setup and occasional tuning stay in the Shelly app, so the Thing isn't overloaded. Therefore no channels for `video.*` (image tuning, flip/mirror, antiflicker), `osd.*`, `streams.*`, `night_vision.light_threshold/sensitivity`, `onvif.*` (enable + account). README lists them as app settings.
- be6b2c6f9e `camera#visionState` (read-only day/night from status `vision.state`; moved here from the PR 2 plan). Created when status and `night_vision` config exist (Window Camera has none). `mergeStatus` keeps the last vision, so `getVisionState` returns UNDEF unless streamer=running and privacy off.
- a1122241db `onvif.enable` parsed only (never user/pass); `isRtspLocked`: rtspEnabled OFF while ONVIF on → warn + restore ON, no RPC.
- Full build 1714 green. Candidates still open: `streams` count (active viewers), `errors[]`.
- Additions (2026-12-31): image setting channels (`imageBrightness` … `antiFlicker`, `ShellyComponentCameraVideo`) and `onvifEnabled` (ON also enables RTSP). This replaces the 2026-12-15 trade-off above for `video.*` and `onvif.enable`.
- Live view URL: token is renewed in `initialize()` and `dispose()`, the servlet skips stopping Things, `getLogValue()` masks both URL channels in the binding's debug log. `events.log` and persistence still contain it (README says so).
- `mergeFullStatus()` for a polled status (a missing `vision` clears the state), `mergeStatus()` for `NotifyStatus` deltas.
- Live view session end: `oh-video` closes its peer connection directly with the camera and never calls the servlet, so the binding can't notice a closed browser. The Shelly docs describe `Streamer.StopStream {session_id}` but no session timeout, auto-release or stream limit ("three streams in total", as written in #23155, has no documented source). Decision 2026-12-31: no code change, the reopen test in #23155 shows whether the camera frees sessions; `Camera.GetStatus.streams` gives the active count.
- API doc 2026-12: `Storage.UploadSound` exists (opus files under `sounds/`, played with `Camera.PlaySound file`) → PR 5 AudioSink is no longer blocked by a missing upload RPC (needs transcoding to Opus).

## Commit layout for cherry-picking (user request 2026-12-15)

- A fix for a lower stack branch (e.g. PR 2 zone issue) is its own small commit on that branch — never folded into the feature commit while upper branches exist — so it can be cherry-picked into the upper branch (`git cherry-pick <fix>` on pr3) without conflicts. Squash into the feature commit only when the PR is opened.
- Upper-branch code stays in its own classes/commits and does not edit lines the lower PR owns, so lower fixes apply cleanly.

## Status at the switch to 5.4 (2026-12-29)

- #22788 (PR 1) still draft. Field tests: scheuerer (Camera fw 2.3.99-cam14/cam18, OH 5.2.5 and 5.3.0, PR 2 jar), SeveranExp/Pedro (fw cam18, OH 5.3, PR 1 jar), dk8pn. All core functions PASS.
- Open answers: scheuerer's extended PR 2 report (2026-12-27: discovery OK, snapshot ~715 ms, event image ~2.5 s, both RTSP streams, enabling a motion zone matters) and Pedro's report (2026-12-26: no auto-discovery on his setup, manual add works; motion sensitivity has 3 levels in the binding vs. 5 in the app; unmapped image/video settings, which stay app-only per the channel trade-off).
- Zone fix 94918105f0 (GetComponents) on `shelly_camera_pr2` is not yet in a published jar; rebuild `camerapr2` before asking dk8pn to retest zones.
- Candidate follow-ups: 5-level motion sensitivity (check the API values), discovery miss on Pedro's setup (ask for a DEBUG discovery log).

## API Research Results (2026-01-01)

From the Shelly API docs (Camera, CameraZone, Storage) and aioshelly/HA; mirrored in the planning issue.

- **Recording state:** `Camera.GetStatus.recordings` (object keyed by `rec_id`, only while one runs: `ts`, `stream`, `duration`, `trigger`) also lists motion-triggered recordings. `Camera.StopRecording` without `rec_id` stops all. `Camera.StartRecording {duration (default 60), stream (default 0)}` → `rec_id`.
- **Photo:** `Camera.CaptureImage {stream}` → `media_id`; `media_ready` event `{rec_id, media_id, mime_type, ts}` (image/jpeg or video/mp4); URL via `Storage.List` (pre-signed, `limit` ≤ 100, `after`/`before` UTC). `upload_complete` / `upload_failed` are cloud uploads. `Storage.GetStatus.rev` changes on every storage change — use it to skip `Storage.List`.
- **Errors:** card errors are `Storage.GetStatus.errors` (`needs_formatting`, `mounting`, `formatting`, `format_failed`, `ejected`, `eject_failed`, `mount_failed`, `mounting_nfs`, `unmounting_nfs`, `unmount_failed`, `resolving_nfs_host`, `filesystem_error`); camera errors are `Camera.GetStatus.errors`, currently only `streamer_fs_bad` (streamer file system version mismatch, may need reflash). Don't mix them: "bad file system on the card" is `needs_formatting`.
- **Existing channels:** part 1 already has `device#storageState/storageSize/storageFree`; part 5 replaces them by a `storage` group (decision 2026-01-01). `visionState` (`Camera.GetStatus.vision.state`, only with night vision and a running streamer) is in part 3.
- **Config fields not mapped yet:** `night_vision.light_threshold` and `.sensitivity` (0–100), `video.{brightness,contrast,saturation,sharpness}` (0–100), `video.{tint,temperature}` (-256–256), `video.{flip,mirror}`, `video.antiflicker` (`50Hz`/`60Hz`), `osd.datetime.{enable,position,format}` (Go layout, no time zones, ≤ 59 chars), `osd.name.{enable,position}` (stream 0 only), `onvif.{user,pass}` (extra account for NVRs, `pass` write-only, stored in the clear), `streams.N.{resolution,bitrate}` (limits from `GetCapabilities`). `SetConfig` returns `restart_required`; `Sys.GetStatus.restart_required` is shown by the existing `device#restartReq` channel. Window Camera: optional parts (`night_vision`, `vision`) are only reported on models that have them, channels are created only for what `GetConfig`/`GetStatus` report, so no separate question.
- **Sounds:** `Camera.GetCapabilities.sounds` lists the built-in names (`alert`, `ding-dong`, `notification`); `PlaySound` needs `sounds.enable` and no privacy mode; `file` is a path relative to the card root, no `..`, Opus only.
- **NFS:** camera runs as UID/GID 1000, export needs a writable `DCIM/`; not planned.

## Open Questions (device needed, clarify during implementation)

- Part 4: Does `Camera.PlaySound` block for the playback duration (RPC timeout for long files)? `Storage.UploadSound` limits (chunk/file size, Opus sample rate/channels)? Validity of the pre-signed URLs from `Storage.List`? Is a disabled `camerazone` listed in the component list with `enable`, and is a change of `enable` pushed?
- Part 5: `CaptureImage`/`StartRecording` without card and without cloud (is `media_ready` sent, is the media retrievable)? `Storage.List` without card? Are `recordings` and `vision` pushed with NotifyStatus or only visible on polling? `StopRecording` without id vs. `recordOnMotion`? `upload_complete`/`upload_failed` without cloud subscription?
- Part 6: Opus parameters the speaker accepts, maximum sound length.

## Audio Sink and Opus (checked 2026-01-01)

- openHAB core `AudioTranscoder` (`org.openhab.core.audio.transcode`, used by `AudioManagerImpl` and the voice dialog) is pure Java and handles only WAV, PCM (signed/unsigned/A-law/µ-law) and FLAC as source and target. `AudioFormat` has no Opus codec (MP3, Vorbis, AAC only as labels). So core can't produce the Opus the camera plays.
- ffmpeg or any external encoder is not an option (user decision). The remaining route is a pure Java Opus encoder plus an Ogg writer as new binding dependencies (not verified: library choice, license, size, openHAB dependency rules); not moderate, so no part 7 is planned.

## Decision: Settings as Channels (2026-01-01)

The setting additions in the plan (#23155: night vision light threshold and sensitivity, on-screen display, video settings, stream resolution/bitrate, ONVIF) become channels, not app-only settings (user decision).
The part 3 README still says these settings are "not mapped to channels, configure them in the Shelly app": replace that sentence in the same commit that adds the first of these channels.
