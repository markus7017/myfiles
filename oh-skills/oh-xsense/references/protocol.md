# X-Sense Cloud Protocol

<!-- KEYWORDS: Cognito, SRP, bizCode, MAC-hash, api.x-sense-iot.com, MQTT, WSS, shadow, SigV4, presigned, local API, rtl_433, RF protocol -->

Sources: `theosnel/python-xsense` (docs/protocol.rst, docs/code-list.txt),
`Jarnsen/ha-xsense-component_test` (self-contained API client, v1.3.15 / Jul 2026, 526 commits).
Verified 2026-07-04.

## Authentication

- AWS Cognito user pool, **SRP flow** (`USER_SRP_AUTH`) against `https://cognito-idp.us-east-1.amazonaws.com`.
- Cognito client ID + user pool ID are obtained via **unauthenticated** REST call bizCode `101001`
  (separate app registrations for iOS and Android).
- Two-step SRP: send username + SRP_A → server responds salt/verifier/secret block → compute
  password claim (HMAC-SHA256/BigInteger math) → receive `access_token`, `id_token`, `refresh_token`.
- Pure-Java implementation: BigInteger + SHA-256 + HMAC-SHA256, no AWS SDK needed
  (pattern: pycognito / warrant `aws_srp.py`).
- REST calls authenticate with header `Authorization: <access_token>`.

## REST API

- Single endpoint: `POST https://api.x-sense-iot.com/app`.
- Body (JSON) always contains:
  - `bizCode` — command code (see below)
  - `clientType` — `1` iOS, `2` Android
  - `appVersion` — e.g. `v1.17.2_20240115`
  - `appCode` — numeric app version, e.g. `1172`
  - `mac` — **MD5 integrity hash** over the values of all custom request fields + secret key
    (fixed literal `abcdefg` for some unauthenticated requests). NOT a network MAC.
    Note: hash is order-sensitive; python doc warns key ordering matters — mimic the HA client.

### Key bizCodes (full list: python-xsense docs/code-list.txt)

| Code | Purpose | Auth |
|---|---|---|
| 101001 | Cognito client ID + user pool (login bootstrap) | no |
| 101003 | Temp AWS credentials for MQTT (`accessKeyId`, `secretAccessKey`, `sessionToken`, `expiration`) | yes |
| 102007 | Query houses → `houseId`, `houseName`, `houseRegion`, `mqttRegion`, `mqttServer`, `loraBand` | yes |
| 102008 | Query rooms (per house) | yes |
| 103011 | Query composite alarm params (station) | yes |
| 108004 | Query composite alarm params (device) | yes |
| 103030 | Query OTA version | yes |
| 104001/104006 | House alarm history (daily/monthly) | yes |
| 104007/104008 | Station history | yes |
| 104009/104010 | Device CO ppm history/details (104014/104015 station-level) | yes |
| 104020 | Temp/humidity chart history | yes |
| 107002 | User profile (`userId`, `nickName`) | yes |

Station/device enumeration: houses (102007) → per-house station+device list (see HA
`async_xsense.py` — `get_house/get_station` style calls; devices carried in station data with
`sn`, `type` = model code, room assignment).

## MQTT (AWS IoT device shadows) — live states

- Broker: per-house `mqttServer` (from 102007), AWS IoT endpoint; connect
  `wss://{mqttServer}/mqtt` on port 443.
- URL must be **SigV4-presigned** with the temporary credentials from 101003; re-sign if older
  than ~5 min at (re)connect time. MQTT username: `?SDK=iOS&Version=2.26.5`, empty password.
- Topics:
  - `$aws/things/{thingName}/shadow/name/+/update` — station shadows ({thingName} = station shadow
    name; also house-level: `$aws/things/{houseId}/shadow/name/+/update`)
  - ignore suffixes `/update/accepted`, `/update/documents`, `/update/rejected`
  - `$aws/events/presence/+/{thingName}` — station online/offline
  - `@xsense/events/+/{houseId}` — house events
- On-demand thermo data: publish to shadow `2nd_apptempdata`
  (`$aws/things/{station}/shadow/name/2nd_apptempdata/update`) with
  `state.desired = {shadow:"appTempData", deviceSN:[...], source:"1", report:"1", reportDst:"1",
  timeoutM:"5", userId, time:yyyyMMddHHmmss, stationSN}` — STH sensors then report for N minutes.
- QoS: publish 0, subscribe 1.

### openHAB implementation constraint

`org.openhab.core.io.transport.mqtt` `MqttBrokerConnection` uses HiveMQ
`webSocketWithDefaultConfig()` — fixed `/mqtt` path, **no query string** → cannot use SigV4
presigned URLs. Options (both have addons precedent):

1. Embed `com.hivemq:hivemq-mqtt-client` directly — `MqttWebSocketConfig` supports
   `serverPath` + `queryString` (≥1.2).
2. `software.amazon.awssdk.iotdevicesdk:aws-iot-device-sdk` + `aws-crt` (worxlandroid does this).
3. SigV4 signing: hand-rolled (~100 lines HMAC-SHA256) or `uk.co.lucasweb:aws-v4-signer-java`
   (salus does this).

## Account sessions

The same account cannot be logged in to the app and an integration at the same time (HA README); use a second account with shared devices.

## Local

The SBS50 publishes to a user-chosen MQTT broker on the LAN, see `local-mqtt.md`.
There is no local API for inventory, names or hierarchy.
SBS50: 2.4 GHz Wi-Fi (802.11 b/g/n) to cloud; proprietary RF to sensors.

- RF layer (community reverse engineering, HA forum "X-Sense Link+ (SC07-W) via rtl_433"):
  915 MHz (US; EU presumably 868 MHz), GFSK, 10 kbps, 8-byte packets, signature `0x5898`,
  CRC-8; message types: 130 smoke alarm, 31 test, relay, pairing, standby. Receive-only,
  needs RTL-SDR hardware — documented option for users, not binding scope.

## History channels (future)

104xxx bizCodes provide alarm history, CO ppm curves, temp/humidity charts — candidates for
future channels/rule actions.

## Shadow names by station type (HA client)

SBS50 and SBS0A: `2nd_mainpage`, info `2nd_info_<sn>`.
SBS10: `mainpage`, info `info_<sn>`.
WiFi-direct devices have no station `mainpage` shadow (404); their state comes from house-level pages.
