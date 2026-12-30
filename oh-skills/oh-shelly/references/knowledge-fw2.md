# Firmware 2.0 — Breaking Changes & Compatibility

<!-- KEYWORDS: firmware 2.0, FW2, BLE.SetConfig, HTTP HTTPS redirect, TLS, enhanced_security, OTA, breaking changes, beta, unreleased -->

Status: **stable, released 2026-07-13** (rolling out in phases — not all devices receive it immediately). Previously beta1/beta2 as of 2026-06-22.
Source: `https://shelly-api-docs.shelly.cloud/gen2/changelog/`, `https://community.shelly.cloud/announcement/44-firmware-200-for-gen2-shelly-devices-released-firmware-200-f%C3%BCr-gen2-shelly-ger%C3%A4te-ver%C3%B6ffentlicht/`

---

## Breaking Changes

These require binding code or configuration changes when 2.0 reaches stable.

| Area | Change | Binding impact |
|---|---|---|
| BLE | `BLE.SetConfig` global `enable` flag removed; scanning auto-activates; only `rpc.enable` remains (MCP-verified 2026-12-29) | `ShellyBluApi` must not send the enable flag; check init sequence |
| BLE RPC | Unauthenticated BLE RPC calls now rejected (pairing required) | May affect BLU gateway init handshake |
| HTTP | HTTP→HTTPS redirect enforced when `enhanced_security` is on | `Shelly2ApiClient` HTTP client needs to follow redirects or detect 301 |
| TLS | Certificate date/time validation enforced | Devices without valid system clock will fail TLS — impacts cold-start |
| OTA endpoint | Auth bypass on `/ota` removed | No binding impact (we don't use that endpoint) |

---

## New Capabilities (Added in 2.0 beta)

These are additions — no binding change required, but worth implementing.

| Area | Feature |
|---|---|
| RGBWW PM | New `hf_mode` property on Pro RGBWW PM |
| Switch/Cover/Light/RGB/RGBW/CCT | Optional `tag` argument on all control RPCs |
| EM/EM1/PM1 | Over/under alarms + webhooks for power/current/voltage |
| Dimmer Gen3/Gen4 | Gamma correction + warmup features |
| Pro Sensor Add-On | Supported in beta2 |
| LNM | Local Network Messaging via UDP multicast (new component) |
| BLE pairing | `BLE.StartPairing/StopPairing/ListPairedDevices/DeletePairedDevice`, `BLE.AdvertiseOnce` (2.0.0); `BLE.SendBTHomeCommand` (2.2.0) |
| HTTPS certs | `Shelly.PutHTTPServerCert`, `Shelly.PutHTTPServerKey`, `Shelly.PutHTTPServerCABundle` |

---

## Notable Bug Fixes in 2.0

- BTHome negative sensor value parsing fixed (relevant to BLU temperature sensors)
- MQTT status updates after reboot/power loss fixed
- CCT `ct_range` application in night mode fixed

---

## Platform Changes

- NimBLE updated to 1.9.0 (may affect BLE script compatibility)
- IDF updated to 5.5.2 / mbedtls updated to 3.6.3.1

---

## Later releases (MCP changelog, checked 2026-12-29)

| Version | Date | Binding-relevant |
|---|---|---|
| 2.0.1 | 2026-09-23 | LNM: `btn_down` event, brightness/ct/rgb/rgbcct changes now sent, `stats.since` fix; Digest nonce slot leak fixed; Pro Dimmer empty `source` after double push fixed |
| 2.2.0 | 2026-11-11 | `Switch.SetAll` / `Switch.SetMany`; LoRa AU915, payload length limit, SheLR dynamic component; Zigbee `profile_id` |
| 2.2.1 | 2026-11-13 | Pro 3EM BLE relay restored |

Virtual components: `owner`/`access`/`role` moved from `<Type>.GetConfig` to `Shelly.GetComponents` `attrs` in 2.0.0 (see `devices/vcomponents.md`).

## Work Items for Binding Compatibility

1. **BLE init:** Remove `enable` flag from `BLE.SetConfig` call in `ShellyBluApi` — verify what the current call sends
2. **HTTP redirect:** Test `Shelly2ApiClient` HTTP client follows 301 when `enhanced_security` is on
3. **RGBWW PM `hf_mode`:** Add to `Shelly2GetConfigLight` DTO once semantics are clear
4. **EM alarms:** New alarm channels for over/under power/current/voltage thresholds (separate PR)
