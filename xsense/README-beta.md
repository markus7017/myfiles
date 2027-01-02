# X-Sense Binding

This binding integrates [X-Sense](https://www.x-sense.com) home safety devices into openHAB: smoke detectors, carbon monoxide (CO) detectors, heat alarms, water leak sensors, thermo-hygrometers and security accessories (alarm listeners, driveway and mailbox alarms, door/window and motion sensors, strobe lights and keypads).
Sensors are connected through the X-Sense SBS50 Base Station, which links the battery powered sensors via a proprietary RF protocol and connects to the network via 2.4 GHz Wi-Fi.
The binding can also arm and disarm the base station and mute alarms.

## Scope and Cloud Usage

The binding polls the X-Sense cloud over HTTPS, using the credentials of your X-Sense account, for the device inventory: homes, base stations and sensors with their names, models, rooms and the online state of the base stations.
With every poll it also reads the state that each base station reports for its sensors: smoke/CO/heat/water alarm, CO level, door/motion state, battery and signal strength.
Switching strobe lights is not supported yet.

**Alarms depend on the cloud.**
With [Live Updates](#live-updates), which are enabled by default, the cloud passes state changes on as they happen; without them an alarm is visible in openHAB only after the next poll, by default after up to 5 minutes.
Either way this only works while the internet connection and the X-Sense cloud are available.
Use the binding for additional notifications and automations, never as a replacement for the acoustic alarm of the detectors or the notifications of the X-Sense app.
A lower `refreshInterval` (at least 30 seconds) shortens the delay of polling.
With [Local MQTT](#local-mqtt) smoke and CO alarms are received from the base station without this delay and without the cloud.

Things are organized as `account` → `home` → `station` → sensor, with any number of each.

## Getting Started

1. In the X-Sense app, make sure the base station is running the latest firmware.
1. Create a second X-Sense account for openHAB in the X-Sense app and share your home with it.
   This is required: one account cannot stay signed in to the app and the binding at the same time.
1. In openHAB, add an `account` bridge thing with that account's email and password.
1. Once the `account` bridge is online, your home appears in the inbox — add it.
1. Adding the `home` thing surfaces its base stations together with their smoke/water sensors — add the `station` first, then the sensors.
1. Optionally set up [Local MQTT](#local-mqtt) to receive smoke and CO alarms without the cloud.

### Local MQTT

An SBS50 with firmware 1.7.1 or later can publish the states of its smoke detectors (`smoke` things) and CO detectors (`co` things) to an MQTT broker in your network.

#### MQTT Setup

1. Set up an MQTT broker in your network, e.g. Mosquitto, and create a user for the base stations and openHAB.
   For Mosquitto:

   ```text
   # /etc/mosquitto/conf.d/xsense.conf
   listener 1883
   allow_anonymous false
   password_file /etc/mosquitto/passwd
   ```

   Create the user with `mosquitto_passwd -c /etc/mosquitto/passwd xsense` and restart Mosquitto.
   An existing broker, e.g. the one of the MQTT binding, can be used as well.
   Omit `-c` then: it creates a new password file and deletes all existing users of the broker.
1. In the X-Sense app, make sure the base station runs firmware 1.7.1 or later.
1. In the X-Sense app, open the device settings of the base station and choose "Connect to Home Assistant" (German app: "Mit Home Assistant verbinden").
   Enter the broker: its IPv4 address (host names are not accepted), port 1883, account (user name) and password.
   Switch on "MQTT connection" ("MQTT-Verbindung") and press "Save" ("Speichern").
   "MQTT status" ("MQTT-Status") shows "Connected" ("Verbunden") once the base station reached the broker.
   Repeat this for every base station.
1. In openHAB, enter the same broker in the `mqtt...` parameters of the [binding configuration](#binding-configuration) (Settings → Add-on Settings → X-Sense Binding), or in `services/xsense.cfg`.
   The binding connects on its own; the MQTT binding and its things are not needed.
1. Create the `smoke` and `co` things if they do not exist yet.
   Only detectors of existing things are subscribed.

To check that the base station publishes, watch its topics, e.g. with `mosquitto_sub -h <broker> -u xsense -P <password> -v -t 'xsense/#' -t 'homeassistant/binary_sensor/#' -t 'homeassistant/sensor/#'`.
`xsense/sbs50/SBS50<station serial>/availability` must show `online`, and every detector publishes topics with `SBS50<station serial>_<detector serial>` in their name.
The base station repeats all states every 15 minutes.

Troubleshooting:

- The `account` thing shows "The local MQTT broker is not connected" while the binding can't connect: check host, port, user and password in the binding configuration.
- No `xsense/...` topics: check the broker settings in the app and that the broker accepts connections from the network of the base station.
- The topics of a detector are missing: the detector must be paired with the base station; as far as known, the base station does not publish water leak detectors.

The base station itself connects without TLS, so use a broker in a trusted network.
`mqttSecure` only applies to the connection of openHAB to the broker.
All base stations must publish to this broker, it is used for all `account` things.
The cloud account is still required, because it provides the devices.

Local values are received for all existing `smoke` and `co` things, even while the cloud is not reachable or if openHAB was started without it:

| Thing type | Channel            | Topic                                                        | Payload                                           |
|------------|--------------------|--------------------------------------------------------------|---------------------------------------------------|
| `smoke`    | `alarm#smoke`      | `homeassistant/binary_sensor/<node>/<node>_smokealarm/state` | `{"status":"Detected"}` or `{"status":"Cleared"}` |
| `co`       | `alarm#co`         | `homeassistant/binary_sensor/<node>/<node>_coalarm/state`    | `{"status":"Detected"}` or `{"status":"Cleared"}` |
| `co`       | `alarm#coPpm`      | `homeassistant/sensor/<node>/<node>_co_ppm/state`            | CO level in ppm, e.g. `0`                         |
| `smoke`    | `alarm#smokeFault` | `homeassistant/binary_sensor/<node>/<node>_smokefault/state` | `{"status":"Fault"}` or `{"status":"Normal"}`     |
| `co`       | `alarm#coFault`    | `homeassistant/binary_sensor/<node>/<node>_cofault/state`    | `{"status":"Fault"}` or `{"status":"Normal"}`     |
| both       | thing status       | `homeassistant/binary_sensor/<node>/<node>_online/state`     | `{"status":"Online"}` or `{"status":"Offline"}`   |

`<node>` is `SBS50<station serial>_<detector serial>`.
`alarm#smokeFault` and `alarm#coFault` are only available through Local MQTT (`UNDEF` or `NULL` without it).
They follow the rules of the alarm channels below: a reported fault is used immediately, "Normal" only once the base station repeated it while the detector is connected, and the value is `UNDEF` if the local value is not current.
Things created with an earlier version of the binding have to be created again to get these channels.
The `smokeco` and all other thing types only use the cloud.
Self test results are only reported through the cloud, the base station does not publish them locally.

The binding combines both sources for `alarm#smoke` and `alarm#co`:

- An alarm reported by the cloud or through MQTT switches the channel to `ON` immediately.
- While the local value is current, it decides when the alarm is over and whether the detector is connected.
- Otherwise the cloud value is used, unless it is older than the last local report.
- Without any reliable value the channel is `UNDEF`.

The local value is current while the binding is connected to the broker, the base station and the detector are connected, and the base station has repeated its report within the last 35 minutes.
The base station repeats all states every 15 minutes, counted from the moment it connected to the broker.
The broker may have stored a report from before an alarm, so after the binding connects to the broker or the base station was offline, a reported alarm is used immediately, but "no alarm" and "connected" only once the base station repeated them, which can take up to 15 minutes.
To shorten this, the binding can publish the Home Assistant birth message (`online` to `homeassistant/status`, not retained) after every connect to the broker, asking the base stations to publish all states again (`account` parameter `requestLocalReports`, off by default).
Whether the SBS50 reacts to it is not verified yet; testers are welcome to switch the parameter on and report the result.
If it does, `UNDEF` disappears with its first reports that arrive more than 3 seconds after the request, because earlier ones may still be stored ones; otherwise it behaves as described above.
Other Home Assistant integrations on the same broker may publish their states and discovery messages again as well.
A reported alarm stays `ON` if only the detector loses its connection.
`alarm#coPpm` shows the local CO level once the base station repeated it during the connection and while the detector is connected, otherwise the level of the last cloud report, or `UNDEF` if the cloud reports the detector as disconnected.

All other channels, e.g. `device#battery`, only use the cloud.
Their values are `UNDEF` as soon as the cloud can't provide them, see [Sensor States](#sensor-states), while the local channels keep their local values:

| Situation                                | `alarm#smoke`, `alarm#co`, `alarm#coPpm`                                                            | Other channels | Thing status                      |
|------------------------------------------|-----------------------------------------------------------------------------------------------------|----------------|-----------------------------------|
| Cloud and broker reachable               | combined as above                                                                                   | cloud values   | `ONLINE`                          |
| Cloud not reachable, broker reachable    | local value, `UNDEF` after 35 minutes without a report                                              | `UNDEF`¹       | `OFFLINE` (BRIDGE_OFFLINE)¹       |
| Broker connection lost                   | cloud value, `UNDEF` if the cloud is not reachable either                                           | cloud values   | unchanged, `account` shows a note |
| Broker connection restored²              | `ON` immediately, `OFF` after the next report (up to 15 minutes)³, cloud value or `UNDEF` meanwhile | cloud values   | unchanged                         |
| Base station not connected to the broker | cloud value once the base station reported `offline` or after 35 minutes, `UNDEF` without cloud     | cloud values   | unchanged                         |

¹ After the next failed poll of the cloud.
² The binding reconnects 10 seconds after the connection was lost, then every 60 seconds.
After a restart of the broker the base station reconnects as well and starts a new 15 minute interval.
³ Within seconds if the base station answers the report request, see above.

There is no separate online channel, the thing status shows whether a device is reachable:

- A `smoke` or `co` thing whose detector lost its connection to the base station is `OFFLINE` (COMMUNICATION_ERROR).
- A base station without cloud connection is `OFFLINE` (COMMUNICATION_ERROR), its sensors are `OFFLINE` (BRIDGE_OFFLINE).
  `alarm#smoke`, `alarm#co` and `alarm#coPpm` still show local values then.
- If the broker is not reachable, the `account` stays `ONLINE` with a corresponding note.

## Binding Configuration

The binding configuration (Settings → Add-on Settings → X-Sense Binding) provides defaults for all accounts:

| Name            | Type    | Description                                                                   | Default         |
|-----------------|---------|-------------------------------------------------------------------------------|-----------------|
| refreshInterval | integer | Default interval in seconds for polling the device inventory (min 30)         | 300             |
| mqttHost        | text    | Host name or IP address of the MQTT broker, enables [Local MQTT](#local-mqtt) | N/A             |
| mqttPort        | integer | Port of the MQTT broker                                                       | 1883, TLS: 8883 |
| mqttUser        | text    | User name for the MQTT broker                                                 | N/A             |
| mqttPassword    | text    | Password for the MQTT broker                                                  | N/A             |
| mqttSecure      | boolean | Connect using TLS, needs a certificate trusted by Java                        | false           |

Account things inherit the `refreshInterval` unless they configure their own.
The MQTT broker applies to all accounts, each of them uses its own connection.
Changes take effect immediately, a restart is not needed.

The parameters can also be set in a file in the `services` folder, e.g. `services/xsense.cfg`:

```text
binding.xsense:refreshInterval=300
binding.xsense:mqttHost=192.168.1.10
binding.xsense:mqttUser=openhab
binding.xsense:mqttPassword=secret
```

## Supported Things

| Thing Type UID     | Type   | Description                                                                |
|--------------------|--------|----------------------------------------------------------------------------|
| xsense:account     | Bridge | Represents your X-Sense account (cloud connection)                         |
| xsense:home        | Bridge | A home (house) registered in the account                                   |
| xsense:station     | Bridge | X-Sense SBS50 Base Station                                                 |
| xsense:smoke       | Thing  | Smoke detector (e.g. XS01-M, XS0B-MR, XS0D-MR, XS0F-PMA, SD11-MR, SD19-MN) |
| xsense:co          | Thing  | Carbon monoxide detector (e.g. XC01-M, XC0C-MR, XC0M-MR)                   |
| xsense:smokeco     | Thing  | Combined smoke/CO detector (e.g. SC07-MR, XP0A-MR, SC01-MR, XP0H-MR)       |
| xsense:heat        | Thing  | Heat detector (e.g. XH02-M)                                                |
| xsense:water       | Thing  | Water leak detector (e.g. SWS51, SWS54, SWS0A)                             |
| xsense:thermohygro | Thing  | Thermo-hygrometer (e.g. STH51, STH0A, STH0B)                               |
| xsense:listener    | Thing  | Alarm listener (SAL51, SAL100)                                             |
| xsense:driveway    | Thing  | Driveway alarm (SDA51)                                                     |
| xsense:mailbox     | Thing  | Mailbox alarm (SMA51, SMA11, SMA0A)                                        |
| xsense:door        | Thing  | Door/window sensor (SDS0A, SES01)                                          |
| xsense:motion      | Thing  | Motion sensor (SMS0A)                                                      |
| xsense:strobe      | Thing  | Strobe light (SSL51)                                                       |
| xsense:keypad      | Thing  | Security keypad (SKP0A, SKP01)                                             |

## Discovery

Discovery imports the account tree level by level, starting automatically as soon as the `account` bridge goes online (or manually via a scan).
First the homes appear in the inbox; once a `home` has been added, its base stations and sensors follow.
Add a `station` before its sensors, since it is their bridge.
Unsupported device models are logged on debug level, please report them so support can be added.

## Thing Configuration

| Thing       | Name                | Type    | Description                                                                                        | Default         | Required | Advanced |
|-------------|---------------------|---------|----------------------------------------------------------------------------------------------------|-----------------|----------|----------|
| `account`   | email               | text    | Email address of your X-Sense account                                                              | N/A             | yes      | no       |
| `account`   | password            | text    | Password of your X-Sense account                                                                   | N/A             | yes      | no       |
| `account`   | refreshInterval     | integer | Interval in seconds for polling the device inventory (min 30)                                      | binding default | no       | yes      |
| `account`   | liveUpdates         | boolean | Receive state changes as they happen, see [Live Updates](#live-updates)                            | true            | no       | no       |
| `account`   | requestLocalReports | boolean | Ask the base stations for all states after connecting to the broker, see [Local MQTT](#local-mqtt) | false           | no       | yes      |
| `home`      | houseId             | text    | Identifier of the home in the X-Sense cloud                                                        | N/A             | yes      | no       |
| `station`   | stationSn           | text    | Serial number of the base station                                                                  | N/A             | yes      | no       |
| all sensors | deviceSn            | text    | Serial number of the sensor                                                                        | N/A             | yes      | no       |

### Full Example (`.things` file)

Things can be created through auto-discovery (see above) or manually via a `.things` file.
The `deviceSn`/`stationSn`/`houseId` values are taken from the X-Sense app or from a discovered thing's properties.

```java
Bridge xsense:account:myaccount "My X-Sense Account" [ email="user@example.com", password="secret" ] {
    Bridge home h1a2b3 "My Home" [ houseId="h1a2b3" ] {
        Bridge station sbs50 "Hallway Base Station" [ stationSn="12345678" ] {
            Thing smoke kitchen "Kitchen Smoke Detector" [ deviceSn="DEV567" ]
            Thing thermohygro living "Living Room Sensor" [ deviceSn="DEV890" ]
            Thing door frontdoor "Front Door Sensor" [ deviceSn="DEV123" ]
            Thing keypad entry "Entry Keypad" [ deviceSn="DEV456" ]
        }
    }
}
```

Items for the example:

```java
Switch Kitchen_Smoke "Kitchen Smoke Alarm" { channel="xsense:smoke:myaccount:h1a2b3:sbs50:kitchen:alarm#smoke" }
Number:Dimensionless Kitchen_Battery "Kitchen Battery" { channel="xsense:smoke:myaccount:h1a2b3:sbs50:kitchen:device#battery" }
Number:Temperature Living_Temperature "Living Room Temperature" { channel="xsense:thermohygro:myaccount:h1a2b3:sbs50:living:sensor#temperature" }
String Station_SafeMode "Security Mode" { channel="xsense:station:myaccount:h1a2b3:sbs50:security#safeMode" }
Switch Home_MuteAll "Mute All Alarms" { channel="xsense:home:myaccount:h1a2b3:control#muteAll" }
```

Example rules:

```java
rule "Smoke alarm"
when
    Item Kitchen_Smoke changed to ON
then
    logWarn("xsense", "Smoke alarm in the kitchen")
    sendBroadcastNotification("Smoke alarm in the kitchen!")
end

rule "Detector state unknown"
when
    Item Kitchen_Smoke changed to UNDEF for 30 minutes
then
    sendBroadcastNotification("The kitchen smoke detector has not reported for 30 minutes")
end

rule "Arm when the last person leaves"
when
    Item Presence changed to OFF
then
    Station_SafeMode.sendCommand("Away")
end

rule "Disarm and mute when someone arrives"
when
    Item Presence changed to ON
then
    Station_SafeMode.sendCommand("Disarmed")
    Home_MuteAll.sendCommand(ON)
end
```

`Presence` is an item of your own setup, for example a group of presence sensors.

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

These channels depend on the thing type, where "sensors with states" are `smoke`, `co`, `smokeco`, `heat`, `water`, `listener`, `driveway`, `mailbox`, `door`, `motion`, `keypad` and `thermohygro`:

| Channel                  | Thing Types                 | Type                 | Read/Write | Description                                                              |
|--------------------------|-----------------------------|----------------------|------------|--------------------------------------------------------------------------|
| `device#battery`         | sensors with states         | Number               | R          | Battery level in percent (the sensors report four steps: 0, 33, 67, 100) |
| `device#lowBattery`      | sensors with states         | Switch               | R          | `ON` if the battery is low                                               |
| `device#signal`          | sensors with states         | Number               | R          | RF signal strength between sensor and base station (0-3)                 |
| `alarm#smoke`            | `smoke`                     | Switch               | R          | `ON` during a smoke alarm                                                |
| `alarm#co`               | `co`                        | Switch               | R          | `ON` during a carbon monoxide alarm                                      |
| `alarm#smokeFault`       | `smoke`                     | Switch               | R          | `ON` on a smoke sensor fault, see [Local MQTT](#local-mqtt)              |
| `alarm#coFault`          | `co`                        | Switch               | R          | `ON` on a CO sensor fault, see [Local MQTT](#local-mqtt)                 |
| `alarm#alarm`            | `smokeco`                   | Switch               | R          | `ON` during a smoke or CO alarm, the station does not report which one   |
| `alarm#alarm`            | `listener`                  | Switch               | R          | `ON` while the listener hears the alarm sound of another detector        |
| `alarm#alarm`            | `driveway`, `mailbox`       | Switch               | R          | `ON` while the driveway or mailbox alarm reports a detection             |
| `alarm#coPpm`            | `co`, `smokeco`             | Number:Dimensionless | R          | Carbon monoxide concentration in ppm                                     |
| `alarm#heat`             | `heat`                      | Switch               | R          | `ON` during a heat alarm                                                 |
| `alarm#water`            | `water`                     | Switch               | R          | `ON` while a water leak is detected                                      |
| `sensor#contact`         | `door`                      | Contact              | R          | `OPEN` if the door or window is open                                     |
| `sensor#motion`          | `motion`                    | Switch               | R          | `ON` while motion is detected                                            |
| `sensor#armed`           | `keypad`                    | Switch               | R          | `ON` if the keypad reports the security system as armed                  |
| `sensor#temperature`     | `thermohygro`               | Number:Temperature   | R          | Temperature, see [Temperature and Humidity](#temperature-and-humidity)   |
| `sensor#humidity`        | `thermohygro`               | Number:Dimensionless | R          | Relative humidity in percent                                             |
| `security#safeMode`      | `station`                   | String               | R/W        | Security mode, see [Arming and Disarming](#arming-and-disarming)         |
| `control#mute`           | sensors with an alarm       | Switch               | W          | Mutes an active alarm, see [Muting Alarms](#muting-alarms)               |
| `control#muteAll`        | `home`                      | Switch               | W          | Mutes the active alarms of all sensors in the home                       |
| `events#event`           | `home`                      | Trigger              | R          | Events of the home, see [Live Updates](#live-updates)                    |
| `control#selfTest`       | see [Self Test](#self-test) | Switch               | W          | Starts the self test of the device                                       |
| `control#selfTestResult` | see [Self Test](#self-test) | String               | R          | `PASSED` or `FAILED`, result of the last self test                       |

### Sensor States

If there is no current report for a sensor, its `device`, `alarm` and `sensor` channels are `UNDEF` instead of keeping an outdated value.
Only `alarm#smoke`, `alarm#co`, `alarm#coPpm` of `co` things and the fault channels keep showing the local value if [Local MQTT](#local-mqtt) provides one.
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

### Live Updates

With `liveUpdates` enabled, the `account` thing keeps a connection to the AWS IoT endpoint of the X-Sense cloud for every home, as the X-Sense app does.
It receives the state changes the base stations report and whether they are connected, so alarms and other states change without waiting for the next poll.
Polling continues as a fallback with the configured `refreshInterval`.
If the live connection is lost, the binding reconnects on its own and then polls once to catch up on missed changes; the thing status does not change, because polling still works.

The `events#event` trigger channel of the `home` thing passes every event the cloud sends for the home with its unchanged JSON payload.
The format of these events is not documented, so check the payloads in the event log before using them in rules:

```java
rule "X-Sense home event"
when
    Channel "xsense:home:myaccount:h1a2b3:events#event" triggered
then
    logInfo("xsense", "Event: " + receivedEvent)
end
```

Live updates have not been verified with all models yet.

### Temperature and Humidity

Thermo-hygrometers (STH51, STH0A, STH0B) only report their values while they are requested, as the X-Sense app does while it shows them.
With every poll the binding asks the base station to report them until the next poll, and reads them with the other states.
The values are therefore as old as the `refreshInterval` at most.
This has not been verified with real devices yet.

### Arming and Disarming

Send one of these modes (case-insensitive) to the channel `security#safeMode` of the `station` thing:

| Mode     | Meaning                                                   |
|----------|-----------------------------------------------------------|
| Disarmed | Security sensors do not trigger the alarm                 |
| Home     | Perimeter protection (e.g. door/window sensors) is active |
| Away     | Full protection including motion sensors is active        |

The channel shows the new mode only once the cloud confirms it, the binding polls right after sending the command.
The linked item keeps the previous mode until then, also when the command is rejected.
If the command fails, a warning is logged and the previous mode remains.
Arming and muting are still experimental, please report failures.

```java
String Station_SafeMode "Security Mode" { channel="xsense:station:myaccount:h1a2b3:sbs50:security#safeMode" }
```

```javascript
items.getItem("Station_SafeMode").sendCommand("Away");
```

### Muting Alarms

Send `ON` to `control#mute` to mute the active alarm of a `smoke`, `co`, `smokeco`, `heat`, `water`, `listener`, `driveway` or `mailbox` thing.
Send `ON` to `control#muteAll` of the `home` thing to mute the alarms of all devices in the home that can be muted, also of those without a thing.
The SWS0A water leak detector can't be muted remotely, the X-Sense app doesn't offer it either.
The cloud does not report whether an alarm is muted, so both channels return to `OFF` immediately.
If the command fails, a warning is logged.

```java
Switch Home_MuteAll "Mute All Alarms" { channel="xsense:home:myaccount:h1a2b3:control#muteAll" }
```

### Self Test

Send `ON` to `control#selfTest` to start the self test of a device, as the test button in the X-Sense app does.
The device sounds its alarm briefly, so warn the people in the house before using it in a rule.
The channel exists for `smoke`, `co`, `smokeco`, `heat`, `water`, `listener`, `keypad` and `thermohygro` things and returns to `OFF` immediately.
It is supported for all models of these thing types except the SWS54 water leak detector and the SKP01 keypad; for those a warning is logged.
The result is published to `control#selfTestResult` as `PASSED` or `FAILED`, also if the test was started with the button of the device.
It is only received with [Live Updates](#live-updates) and stays `NULL` until the first test after a restart of openHAB.
An unknown result is not published but logged at debug level, please report it.
Like muting, the self test and its result have not been verified with all models yet.

## X-Sense Manager

The binding provides a built-in status page at `http://<openhab-ip>:8080/xsense/manager` (also available via HTTPS on port 8443).
Sign in with an openHAB administrator account to open it.
It shows the full account → home → station → device tree with thing status, core configuration (credentials masked) and the unique id of every entity.
Per account the page offers two actions: **Rescan** (refresh inventory and discovery results) and **Reconnect** (force a new cloud login).
