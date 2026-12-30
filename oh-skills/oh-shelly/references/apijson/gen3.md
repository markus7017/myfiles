# Gen3 API — Schema Deltas vs Gen2

<!-- KEYWORDS: Gen3 JSON sample, slot field, S3SW, S3GW, BLU Gateway G3, blugw, bthome, /shelly gen 3 -->

Gen3 devices use the identical RPC protocol and `Shelly2ApiJsonDTO` as Gen2 — see
[`gen2.md`](gen2.md) for the full set of representative component samples (switch, meter, battery
sensor, etc.), which apply unchanged. This file only documents what's *different* about Gen3
captures. MAC addresses are `1234XXXXXXXX`, IPs are mapped into `172.16.x.y`.

## New field: `slot` in `/shelly`

```json
{
  "name": "Test - Shelly 1 G3",
  "id": "shelly1g3-XXXXXX",
  "mac":"1234XXXXXXXX",
  "slot": 1,
  "model": "S3SW-001X16EU",
  "gen": 3,
  "fw_id": "20240331-104633/1.2.2-1g3prod0-g082bd47",
  "ver": "1.2.2-1g3prod0",
  "app": "S1G3",
  "auth_en": false,
  "auth_domain": null
}
```

`slot` (active firmware slot / dual-bank identifier) first appears here — it's absent from Gen2
`/shelly` responses. It's informational only; nothing in `Shelly2ApiJsonDTO` currently keys
behavior off it, but a Gen2-only parser that assumes a fixed field set for `/shelly` should not
choke on it.

Model IDs also shift prefix: Gen3 uses `S3SW-*`/`S3GW-*`/… vs Gen2's `SNSW-*`/`SPSW-*` — see
`devices/registry.md` for the full `SHELLYDT_*` mapping.

## BLU Gateway G3 — `Shelly.GetStatus`

```json
{
  "ble": {}, "blugw": {}, "bthome": {},
  "cloud": {"connected": true}, "mqtt": {"connected": false},
  "sys": {
    "mac":"1234XXXXXXXX", "uptime": 151641,
    "cfg_rev": 63, "kvs_rev": 0, "schedule_rev": 0, "webhook_rev": 0, "reset_reason": 3
  },
  "wifi": {"sta_ip": "192.168.1.2", "status": "got ip", "ssid": "SSID", "rssi": -64},
  "ws": {"connected": false}
}
```

`blugw`/`bthome` are the top-level markers that this device *is* a BLU Gateway (both are empty
objects in the always-on status view — the interesting per-scanned-device data lives in dynamic
`blutrv:N`/`bthomedevice:N`/`bthomesensor:N` components, not here). See
[`blu.md`](blu.md) for a full `Shelly.GetComponents` enumeration of those, and
[`api-blu.md`](../api-blu.md) for the handler/DTO side (`ShellyBluApi`, `ShellyThingTable` MAC routing).

## Data Quality Summary

No Gen3-specific data-quality issues beyond what's already noted for Gen2 (battery-device schema
drift, partial-phase meter captures) — Gen3 samples in the source corpus were consistently well-formed.
