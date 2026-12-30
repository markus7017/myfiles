# BLU/BTHome API — Representative JSON Samples

<!-- KEYWORDS: BLU JSON sample, Shelly.GetComponents, blutrv, bthomedevice, bthomesensor, blugw, BLU Gateway components -->

Curated, anonymized excerpt of a `Shelly.GetComponents` enumeration from a BLU Gateway G3, showing
how a paired BLU TRV surfaces across the gateway's component list. For the handler/DTO side
(`ShellyBluApi`, `ShellyThingTable` MAC routing, packet-ID dedup, BTHome object-ID decoding) see
[`api-blu.md`](../api-blu.md) — this file is the raw-shape companion to it. For the BLU Gateway's
own `/shelly`/`GetStatus` shape (as a Gen3 device in its own right) see [`gen3.md`](gen3.md). MAC
addresses are `1234XXXXXXXX`, BLE peer addresses are zeroed (`00:00:00:00:00:00`).

## `/rpc/Shelly.GetComponents` (BLU Gateway G3, one paired BLU TRV)

```json
{
  "components": [
    {"key": "ble", "status": {}, "config": {"enable": true, "rpc": {"enable": true}}},
    {"key": "blugw", "status": {}, "config": {"sys_led_enable": false}},
    {
      "key": "blutrv:200",
      "status": {
        "id": 200, "rssi": -59, "battery": 100, "packet_id": 141,
        "last_updated_ts": 1729073263, "paired": true, "rpc": true, "rsv": 7
      },
      "config": {
        "id": 200, "addr": "00:00:00:00:00:00", "name": "BLU TRV", "key": null,
        "trv": "bthomedevice:200", "temp_sensors": [], "dw_sensors": [], "meta": {}
      }
    },
    {"key": "bthome", "status": {}, "config": {}},
    {
      "key": "bthomedevice:200",
      "status": {
        "id": 200, "rssi": -59, "battery": 100, "packet_id": 141,
        "last_updated_ts": 1729073263, "paired": true, "rpc": true, "rsv": 7
      },
      "config": {"id": 200, "addr": "00:00:00:00:00:00", "name": "BLU TRV", "key": null, "meta": null},
      "attrs": {"flags": 17, "model_id": 8}
    },
    {
      "key": "bthomesensor:200",
      "status": {"id": 200, "value": 100, "last_updated_ts": 1729073263},
      "config": {"id": 200, "addr": "00:00:00:00:00:00", "name": null, "obj_id": 1, "idx": 0, "meta": null}
    },
    {
      "key": "bthomesensor:202",
      "status": {"id": 202, "value": 4.0, "last_updated_ts": 1729073263},
      "config": {"id": 202, "addr": "00:00:00:00:00:00", "name": null, "obj_id": 69, "idx": 0, "meta": null}
    },
    {
      "key": "bthomesensor:203",
      "status": {"id": 203, "value": 22.9, "last_updated_ts": 1729073263},
      "config": {"id": 203, "addr": "00:00:00:00:00:00", "name": null, "obj_id": 69, "idx": 1, "meta": null}
    }
  ],
  "cfg_rev": 63, "offset": 0, "total": 14
}
```

Key shape points:

- One physical BLU device fans out into **multiple** `key`-prefixed components sharing the same
  numeric id suffix (`200` here): `blutrv:200` (the TRV-specific control surface — valve position,
  target temp), `bthomedevice:200` (the generic BLE/BTHome peer — battery, RSSI, pairing state),
  and one `bthomesensor:200..N` per individual BTHome data point the device broadcasts.
- `bthomesensor:N.config.obj_id`/`.idx` identify *which* BTHome data point this sensor component
  represents (`obj_id` is the BTHome object-ID from the spec — e.g. battery-percentage vs
  temperature vs humidity; `idx` disambiguates when a device broadcasts the same `obj_id` more
  than once, e.g. TRV's two temperature-family sensors `202`/`203` above both use `obj_id":69`
  but different `idx`). `ShellyBluApi`'s object-ID decoding keys off exactly this pair.
- `bthomesensor:N.status` carries only `value`/`last_updated_ts` — no unit or type info; the unit
  is implied by `obj_id` and must be looked up, not read off the payload.
- `packet_id` is the BTHome packet counter used for the packet-ID dedup pattern (`api-blu.md` →
  BLU Packet ID (PID) Deduplication) — a duplicate `packet_id` on a re-poll means no new data
  arrived, not that the sensor value truly repeated.
- `addr` is always zeroed here (anonymized) but in a real capture is the BLE peer MAC — `blutrv`,
  `bthomedevice`, and every `bthomesensor` for the same physical device share the same `addr`,
  which is how `ShellyThingTable` correlates them to one openHAB Thing.

## Data Quality Summary

No BLU-specific data-quality caveats beyond the general Gen2+ battery-device schema-drift note in
[`gen2.md`](gen2.md) — BLU/BTHome devices are inherently battery/sleepy devices, so the same
"missing optional field between firmware versions" caution applies.
