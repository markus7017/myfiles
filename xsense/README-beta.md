# X-Sense Binding

This binding integrates [X-Sense](https://www.x-sense.com) home safety devices into openHAB: smoke detectors, carbon monoxide (CO) detectors, heat alarms, water leak sensors, thermo-hygrometers and security accessories (alarm listeners, driveway and mailbox alarms, door/window and motion sensors, strobe lights and keypads).
Sensors are connected through the X-Sense SBS50 Base Station, which links the battery powered sensors via a proprietary RF protocol and connects to the network via 2.4 GHz Wi-Fi.
The binding can also arm and disarm the base station and mute alarms.

## Scope and Cloud Usage

The binding polls the X-Sense cloud over HTTPS, using the credentials of your X-Sense account, for the device inventory: homes, base stations and sensors with their names, models, rooms and the online state of the base stations.
With every poll it also reads the state that each base station reports for its sensors: smoke/CO/heat/water alarm, CO level, door/motion state, battery and signal strength.
Temperature and humidity and the states of the alarm listeners, driveway and mailbox alarms, strobe lights and keypads are not supported yet.

**Alarms are polled, not pushed.**
An alarm is visible in openHAB only after the next poll, by default after up to 5 minutes, and only while the internet connection and the X-Sense cloud are available.
Use the binding for additional notifications and automations, never as a replacement for the acoustic alarm of the detectors or the notifications of the X-Sense app.
A lower `refreshInterval` (at least 30 seconds) shortens the delay.
The local MQTT output of the SBS50 base station is not used yet; a future version may combine it with the cloud.

Things are organized as `account` → `home` → `station` → sensor, with any number of each.

## Getting Started

1. In the X-Sense app, make sure the base station is running the latest firmware.
1. Create a second X-Sense account for openHAB in the X-Sense app and share your home with it.
   This is required: one account cannot stay signed in to the app and the binding at the same time.
1. In openHAB, add an `account` bridge thing with that account's email and password.
1. Once the `account` bridge is online, your home appears in the inbox — add it.
1. Adding the `home` thing surfaces its base stations together with their smoke/water sensors — add the `station` first, then the sensors.

## Binding Configuration

The binding configuration (Settings → Add-on Settings → X-Sense Binding) provides defaults for all accounts:

| Name            | Type    | Description                                                           | Default |
|-----------------|---------|-----------------------------------------------------------------------|---------|
| refreshInterval | integer | Default interval in seconds for polling the device inventory (min 30) | 300     |

Account things inherit this value unless they configure their own interval.

## Supported Things

| Thing Type UID     | Type   | Description                                        |
|--------------------|--------|----------------------------------------------------|
| xsense:account     | Bridge | Represents your X-Sense account (cloud connection) |
| xsense:home        | Bridge | A home (house) registered in the account           |
| xsense:station     | Bridge | X-Sense SBS50 Base Station                         |
| xsense:smoke       | Thing  | Smoke detector (e.g. XS01-M, XS0B-MR, XS0D-MR)     |
| xsense:co          | Thing  | Carbon monoxide detector (e.g. XC01-M)             |
| xsense:smokeco     | Thing  | Combined smoke/CO detector (e.g. SC07-MR, XP0A-MR) |
| xsense:heat        | Thing  | Heat detector (e.g. XH02-M)                        |
| xsense:water       | Thing  | Water leak detector (e.g. SWS51, SWS54)            |
| xsense:thermohygro | Thing  | Thermo-hygrometer (e.g. STH51, STH0A, STH0B)       |
| xsense:listener    | Thing  | Alarm listener (SAL51, SAL100)                     |
| xsense:driveway    | Thing  | Driveway alarm (SDA51)                             |
| xsense:mailbox     | Thing  | Mailbox alarm (SMA51, SMA11)                       |
| xsense:door        | Thing  | Door/window sensor (SDS0A, SES01)                  |
| xsense:motion      | Thing  | Motion sensor (SMS0A)                              |
| xsense:strobe      | Thing  | Strobe light (SSL51)                               |
| xsense:keypad      | Thing  | Security keypad (SKP0A)                            |

## Discovery

Discovery imports the account tree level by level, starting automatically as soon as the `account` bridge goes online (or manually via a scan).
First the homes appear in the inbox; once a `home` has been added, its base stations and sensors follow.
Add a `station` before its sensors, since it is their bridge.
Unsupported device models are logged on debug level, please report them so support can be added.

## Thing Configuration

| Thing            | Name            | Type    | Description                                                   | Default         | Required | Advanced |
|------------------|-----------------|---------|---------------------------------------------------------------|-----------------|----------|----------|
| `account`        | email           | text    | Email address of your X-Sense account                         | N/A             | yes      | no       |
| `account`        | password        | text    | Password of your X-Sense account                              | N/A             | yes      | no       |
| `account`        | refreshInterval | integer | Interval in seconds for polling the device inventory (min 30) | binding default | no       | yes      |
| `home`           | houseId         | text    | Identifier of the home in the X-Sense cloud                   | N/A             | yes      | no       |
| `station`        | stationSn       | text    | Serial number of the base station                             | N/A             | yes      | no       |
| all sensors      | deviceSn        | text    | Serial number of the sensor                                   | N/A             | yes      | no       |

### Full Example (`.things` file)

Things can be created through auto-discovery (see above) or manually via a `.things` file.
The `deviceSn`/`stationSn`/`houseId` values are taken from the X-Sense app or from a discovered thing's properties.

```java
Bridge xsense:account:myaccount "My X-Sense Account" [ email="user@example.com", password="secret" ] {
    Bridge home h1a2b3 "My Home" [ houseId="h1a2b3" ] {
        Bridge station sbs50 "Hallway Base Station" [ stationSn="SBS50-1234" ] {
            Thing smoke kitchen "Kitchen Smoke Detector" [ deviceSn="DEV567" ]
            Thing thermohygro living "Living Room Sensor" [ deviceSn="DEV890" ]
            Thing door frontdoor "Front Door Sensor" [ deviceSn="DEV123" ]
            Thing keypad entry "Entry Keypad" [ deviceSn="DEV456" ]
        }
    }
}
```

## Channels

All things except the `account` bridge provide the following channel:

| Channel     | Type   | Read/Write | Description                                                                                  | Advanced |
|-------------|--------|------------|----------------------------------------------------------------------------------------------|----------|
| `info#path` | String | R          | JSON describing the position of the thing in the account → home → station → sensor hierarchy | yes      |

Example value of a sensor's `info#path` channel:

```json
{"account":"a03c377df2","home":{"id":"h1","name":"Home"},"station":{"sn":"SN1","name":"Hall"},"device":{"sn":"D1","name":"Kitchen"}}
```

The `account` value is the id of the `account` thing, not the email address.
The thing status reflects the inventory: a home, base station or sensor that is removed in the X-Sense app goes `OFFLINE (GONE)`, and a base station that lost its cloud connection goes `OFFLINE (COMMUNICATION_ERROR)`.

These channels depend on the thing type, where "sensors with states" are `smoke`, `co`, `smokeco`, `heat`, `water`, `door` and `motion`:

| Channel             | Thing Types           | Type                 | Read/Write | Description                                                              |
|---------------------|-----------------------|----------------------|------------|--------------------------------------------------------------------------|
| `device#battery`    | sensors with states   | Number               | R          | Battery level in percent (the sensors report four steps: 0, 33, 67, 100) |
| `device#lowBattery` | sensors with states   | Switch               | R          | `ON` if the battery is low                                               |
| `device#signal`     | sensors with states   | Number               | R          | RF signal strength between sensor and base station (0-3)                 |
| `alarm#smoke`       | `smoke`               | Switch               | R          | `ON` during a smoke alarm                                                |
| `alarm#co`          | `co`                  | Switch               | R          | `ON` during a carbon monoxide alarm                                      |
| `alarm#alarm`       | `smokeco`             | Switch               | R          | `ON` during a smoke or CO alarm, the station does not report which one   |
| `alarm#coPpm`       | `co`, `smokeco`       | Number:Dimensionless | R          | Carbon monoxide concentration in ppm                                     |
| `alarm#heat`        | `heat`                | Switch               | R          | `ON` during a heat alarm                                                 |
| `alarm#water`       | `water`               | Switch               | R          | `ON` while a water leak is detected                                      |
| `sensor#contact`    | `door`                | Contact              | R          | `OPEN` if the door or window is open                                     |
| `sensor#motion`     | `motion`              | Switch               | R          | `ON` while motion is detected                                            |
| `security#safeMode` | `station`             | String               | R/W        | Security mode, see [Arming and Disarming](#arming-and-disarming)         |
| `control#mute`      | sensors with an alarm | Switch               | W          | Mutes an active alarm, see [Muting Alarms](#muting-alarms)               |
| `control#muteAll`   | `home`                | Switch               | W          | Mutes the active alarms of all sensors in the home                       |

### Sensor States

If there is no current report for a sensor, its `device`, `alarm` and `sensor` channels are `UNDEF` instead of keeping an outdated value.
Rules should therefore handle `UNDEF`, and it is recommended to monitor the thing status as well:

| Thing Status                    | Meaning                                                                   |
|---------------------------------|---------------------------------------------------------------------------|
| `ONLINE`                        | The base station reports the state of the sensor                          |
| `UNKNOWN`                       | The base station is online, but the state of the sensor could not be read |
| `OFFLINE` (COMMUNICATION_ERROR) | The base station reports that the sensor is not connected                 |
| `OFFLINE` (BRIDGE_OFFLINE)      | The base station or the cloud connection is offline                       |
| `OFFLINE` (GONE)                | The sensor has been removed in the X-Sense app                            |

Example items:

```java
Switch               Kitchen_Smoke   "Smoke Alarm Kitchen"     { channel="xsense:smoke:myaccount:h1a2b3:sbs50:kitchen:alarm#smoke" }
Number               Kitchen_Battery "Battery Kitchen [%d %%]" { channel="xsense:smoke:myaccount:h1a2b3:sbs50:kitchen:device#battery" }
Number:Dimensionless Garage_CO       "CO Garage [%.0f ppm]"    { channel="xsense:co:myaccount:h1a2b3:sbs50:garage:alarm#coPpm", unit="ppm" }
```

### Arming and Disarming

Send one of these modes (case-insensitive) to the channel `security#safeMode` of the `station` thing:

| Mode     | Meaning                                                   |
|----------|-----------------------------------------------------------|
| Disarmed | Security sensors do not trigger the alarm                 |
| Home     | Perimeter protection (e.g. door/window sensors) is active |
| Away     | Full protection including motion sensors is active        |

The channel shows the new mode once the cloud confirms it, the binding polls right after sending the command.
If the command fails, a warning is logged and the previous mode remains.
Arming and muting are still experimental, please report failures.

```java
String Station_SafeMode "Security Mode" { channel="xsense:station:myaccount:h1a2b3:sbs50:security#safeMode" }
```

```javascript
items.getItem("Station_SafeMode").sendCommand("Away");
```

### Muting Alarms

Send `ON` to `control#mute` to mute the active alarm of a `smoke`, `co`, `smokeco`, `heat`, `water`, `listener`, `driveway` or `mailbox` thing, or to `control#muteAll` of the `home` thing to mute all of them.
The cloud does not report whether an alarm is muted, so both channels return to `OFF` immediately.
If the command fails, a warning is logged.

```java
Switch Home_MuteAll "Mute All Alarms" { channel="xsense:home:myaccount:h1a2b3:control#muteAll" }
```

## X-Sense Manager

The binding provides a built-in status page at `http://<openhab-ip>:8080/xsense/manager` (also available via HTTPS on port 8443).
Sign in with an openHAB administrator account to open it.
It shows the full account → home → station → device tree with thing status, core configuration (credentials masked) and the unique id of every entity.
Per account the page offers two actions: **Rescan** (refresh inventory and discovery results) and **Reconnect** (force a new cloud login).
