# Gen2+ Protocol Deep-Dive, Binding Constraints, HA Comparison, Root/SSH Research

<!-- KEYWORDS: RPC protocol, Digest auth, nonce, WsServer, aioshelly, home assistant shelly integration, wss, TLS, root access, SSH, UART, esptool, enhanced_security, protocol comparison -->

Research pass 2026-09-10, branch `shelly_fixfw20` (no PR yet, nothing to check there).
Sources: `shelly-api-docs.shelly.cloud` (RPC protocol, Ws component, Authentication pages),
`github.com/home-assistant-libs/aioshelly` (source read via raw.githubusercontent.com),
this repo's own `Shelly2RpcSocket.java`/`ShellyApiConfiguration.java`, and
the private network audit (`.claude/network-audit.md` in the bundle) (2026-07-28 audit — canonical for binding
constraint findings; this file adds the protocol-spec background and the HA comparison, it doesn't
re-litigate the audit).

---

## 1. RPC Protocol Reference

### Request/response envelope (same shape over HTTP and WebSocket)

```json
// Request
{"jsonrpc":"2.0","id":1,"src":"user_1","method":"Switch.GetConfig","params":{"id":2}}
// Response
{"id":1,"src":"shellypro4pm-xxxxxxxxxxxx","dst":"user_1","result":{"was_on":false}}
```

`result`/`error` are mutually exclusive. The protocol is symmetric — either peer can call methods
or send notifications, which is what makes the outbound-WS-to-device and inbound-WS-from-device
cases both "just RPC channels" rather than different protocols.

### Notifications (no `id`, pushed unsolicited)

`NotifyStatus` (delta), `NotifyFullStatus` (full, sent once on WS connect), `NotifyEvent`
(discrete events e.g. button push). Same `src`/`dst` addressing as a response.

### Digest auth (firmware 2.0+ nonce semantics — confirms/extends `knowledge-fw2.md`)

- Challenge: HTTP 401 (or WS error frame) carries `realm` (=device id), `nonce` (base64, **valid
  1 hour**), `algorithm=SHA-256`, optional `stale=true`.
- `ha1 = SHA256(user:realm:password)` (precomputable, cacheable).
- Response = `SHA256(ha1:nonce:nc:cnonce:auth:ha2)`.
- **WebSocket/RPC uses dummy method/URI for `ha2`** (`"dummy_method"`/`"dummy_uri"`) instead of the
  real HTTP method/path — a real protocol quirk, not a binding shortcut.
- **A single nonce is good for up to 30,000 requests** by incrementing `nc`. When it is exhausted or
  expired, the device returns 401 with `stale=true`: refresh the nonce, don't re-authenticate from scratch.

### `Ws` component (outbound-from-device WebSocket — the channel battery/always-on devices use to reach openHAB)

- Config: `enable`, `server` (a `wss://host:port/path`-style URL — **`wss://` prefix is how the
  device itself decides to use TLS for its outbound leg**, confirming TLS is a first-class,
  device-native option, not something the binding would have to work around), `ssl_ca` (`"*"` =
  TLS without cert validation, `"user_ca.pem"` = user-supplied CA, `"ca.pem"` = built-in bundle).
- On connect, the device sends `NotifyFullStatus` unsolicited, then `NotifyStatus`/`NotifyEvent`
  as they occur — this is exactly the inbound path `Shelly2EventServlet`/`Shelly2RpcSocket` already
  implement, just documented from the device's side.
- **This confirms the callback URL the binding registers via `WSSetConfig` could be `wss://`
  on the device side**.

---

## 2. Binding Constraint Check

Findings and their status are kept only in the private network audit (`.claude/network-audit.md` in the bundle).

---

## 3. Comparison: openHAB binding vs. Home Assistant's `aioshelly`

See [`ha-inspiration.md` §10](ha-inspiration.md).

---

## 4. Root/SSH Access Research

**Conclusion: no official or practically-usable root/SSH/telnet access exists on stock Gen2+
firmware ("ShellyOS", ESP32-based).** Findings, all from official docs / community sources
(2026-09-10 search — nothing found contradicts this):

- Shelly's documented remote-access surface is exactly what's already in `api-gen2.md`: RPC over
  HTTP/WS, MQTT, the sandboxed mJS **Scripts** engine, and — for external peripherals only — a
  **UART API** (`shelly-api-docs.shelly.cloud/gen2/Scripts/APIs/UART/`) plus a **UART Add-On**
  hardware accessory. Neither of those UART surfaces is a device-OS debug console; the API talks
  to whatever external serial device you've wired to the add-on, not to ShellyOS itself.
  Firmware/pinout differs per SKU, so "does this model even expose the pins" has to be checked
  per device — not something to assume for a specific Presence/Flood/etc. unit without a datasheet
  check first.
- The only real "get closer to the metal" path documented anywhere (forums, ESPHome/Tasmota
  community docs) is **physical UART download-mode flashing via `esptool`** — soldering to an
  exposed or hidden programming header, forcing ESP32 boot-ROM download mode, and **replacing the
  entire firmware** with ESPHome/Tasmota. That is firmware replacement, not a root shell on stock
  ShellyOS — it loses all Shelly cloud/app functionality and isn't reversible without re-flashing
  official firmware. Some newer Gen3/4 SKUs (e.g. "Plus 1 Mini") reportedly need bodge-wire access
  to unlabeled test points rather than a clean header — physically invasive, device-specific, and
  not documented by Shelly.
  Not something to pursue for binding development — no debugging benefit over the legitimate API
  surface below, and it bricks the device's normal function for the duration.
- No evidence anywhere (official docs, GitHub, community forum search) of a documented or
  known-backdoor SSH/telnet service, debug shell, or root-access mode on stock firmware for any
  Gen2+ generation.

**Practical implication for binding debugging (why root/SSH isn't needed here):** everything a
debugging session would want from a shell is already available through the documented RPC surface,
and this branch (`shelly_fixfw20`) is actively building on exactly that: `Shelly.GetStatus`/
`GetConfig`/`GetDeviceInfo`, `Sys.GetStatus` (uptime, reset reason, RAM/FS usage), KVS for
persisted key/value inspection, and — per this branch's own recent commits — **real-time Debug Log
streaming** and a **periodic HEALTH diagnostics line**, which is the legitimate, documented
equivalent of "tail a log over a shell" for this device class. No root-access research is needed to
unblock binding work; a UART bring-up would only be worth it for a firmware-level ShellyOS bug that
the documented API/log stream genuinely can't surface — which hasn't come up.

---

## Do-Not-Repeat

- Before proposing changes to the inbound WebSocket endpoint, read the decisions in the private network audit.
- Don't research root/SSH/telnet access again without a concrete new lead — the 2026-09-10 pass
  found nothing beyond "physical UART + esptool + full firmware replacement," which is a dead end
  for binding-debugging purposes (see §4). If a real need comes up, it's almost certainly better
  served by the RPC/log-streaming surface this branch already builds on.
