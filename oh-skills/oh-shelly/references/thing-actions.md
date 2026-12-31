# Shelly Thing Actions — Proposal

<!-- KEYWORDS: Thing Actions, ThingActions, @RuleAction, @ThingActionsScope, getActions("shelly"), rebootDevice, checkForUpdate, updateFirmware, KVS actions, listMedia, listRadioFavorites, Media.List, Media.Radio.ListFavourites, Wall Display actions, camera actions, playSound, Storage.List -->

Status: **proposal, nothing implemented** (2026-01-01). The binding has no `@RuleAction` yet.
Scope `shelly` via `ShellyActions implements ThingActions`, registered through `getServices()`; actions call `ShellyApiInterface` so Gen1 and Gen2+ share them. On an unsuitable device return `false` / empty list and log a warning, never throw.

## Decided scope (user, 2026-01-01)

Removed: `factoryReset`, all device-configuration actions except KVS, script actions, `calibrate`, `formatCard`, `ejectCard`, `sendIRKey`. Nolu actions belong to the Nolu issue (#23163), camera actions to camera part 4 (#23155).

| Group | Action | RPC | Existing API method | Prio |
|---|---|---|---|---|
| Device | `rebootDevice()` | `Shelly.Reboot` | `deviceReboot()` | high |
| Device | `checkForUpdate()` | `Shelly.CheckForUpdate` | `checkForUpdate()` | high |
| Device | `updateFirmware(stage)` | `Shelly.Update` | `firmwareUpdate(uri)` | high |
| Device | `getDeviceInfo()` | `Shelly.GetDeviceInfo` | partly | medium |
| Device | `resetEnergyCounters(channel)` | `<Switch/EM/PM1>.ResetCounters` | `resetMeterTotal(id)` | medium |
| Device | `getDebugLog()` | `/debug/log` | `getDebugLog()` | low |
| KVS (Gen2+) | `getKvs(key)`, `setKvs(key, value)`, `deleteKvs(key)`, `listKvs()` | `KVS.Get/Set/Delete/List` | internal only (BLU script) | medium |
| Device specific | `muteSmokeAlarm()` (Plus Smoke, Flood) | `Smoke.Mute` | `muteSmokeAlarm(id)` | medium |
| Device specific | `startBoost(minutes)`, `setProfile(id)` (TRV) | valve/thermostat | `startValveBoost()`, `setValveProfile()` | medium |
| Device specific | `sendLoRaData(data)` (LoRa add-on) | `LoRa.SendBytes` | `loraSendData()` | low |
| Wall Display | `listMedia()` → id, title, type (audio only) | `Media.List` (`result.list`, item fields `id`, `title`, `artist`, `album`, `filename`, `type`, `duration`, `size`) | none | medium |
| Wall Display | `listRadioFavorites()` → id, name, country | `Media.Radio.ListFavourites` (`result.list`: `id`, `name`, `icon`, `country_code`) | none | medium |
| Wall Display | `playMedia(id)`, `playRadioFavorite(id)` | `Media.MediaPlayer.Play {id}`, `Media.Radio.PlayFavourite {id}` | channels `media#playMediaId`, `media#playRadioFavId` | low |
| Wall Display | `stopMedia()` | `Media.MediaPlayer.Stop` | none | low |

Wall Display RPC names are confirmed by `aioshelly` (`rpc_device/device.py`, 2026-12-28) and the Home Assistant media player; the Shelly API docs (MCP) have no Wall Display page.
The channels `playMediaId` / `playRadioFavId` need IDs the user can't know, so the list actions are the reason for Wall Display actions.
Camera actions (`playSound`, `listSounds`, `uploadSound`, `deleteSound`, `listMedia`, `deleteMedia`, `startRecording`, `stopRecording`) are part of camera part 4, see `devices/camera.md`; the camera `listMedia` uses `Storage.List`, so the name collides with the Wall Display one — decide on a shared signature or prefixes.
