# Dependency Method Signatures

<!-- KEYWORDS: ShellyUtils, ShellyChannelDefinitions, ShellyComponents, Shelly2ApiClient, ITEMT_DISTANCE, ITEMT_PRESSURE, ShellyStatusLight, ShellyStatusLightChannel -->

Verified signatures for Shelly-internal classes. Use these instead of reading from `~/.m2/` or
re-reading full source files.

> **openHAB core `Units`/`QuantityType`/`MetricPrefix` signatures** are canonical in
> [`oh-generic/references/method-signatures.md`](../../../oh-generic/references/method-signatures.md).

If a method you need is missing, ask the user to add it here before proceeding.

---

## Shelly ITEMT constants (`ShellyChannelDefinitions`)
```java
ITEMT_DISTANCE  = "Number:Length"    // Length — used for both distance (m) and precipitation (mm)
ITEMT_PRESSURE  = "Number:Pressure"  // hPa — atmospheric pressure
// ITEMT_INTENSITY removed (was unused; UV index uses ITEMT_NUMBER)
```

All three power units (`WATT`, `VAR`, `VOLT_AMPERE`) belong to the `Number:Power` item dimension and are compatible with `toQuantityType(double, int, Unit)`.

---

## `ShellyUtils` (internal)

```java
// Null-safe accessors for boxed DTO fields
static double  getDouble(@Nullable Double v)
static boolean getBool(@Nullable Boolean v)
static int     getInteger(@Nullable Integer v)
static long    getLong(@Nullable Long v)
static String  getString(@Nullable String v)

// State constructors
static QuantityType<?> toQuantityType(double value, int digits, Unit<?> unit)
static QuantityType<?> toQuantityType(@Nullable Integer value, Unit<?> unit)
static OnOffType  getOnOff(@Nullable Boolean v)
static OpenClosedType getOpenClosed(boolean open)
static StringType getStringType(@Nullable String v)
static DecimalType getDecimal(@Nullable Double v)
static DateTimeType getTimestamp()
static DateTimeType getTimestamp(String timezone, long timestamp)
```

---

## `ShellyChannelDefinitions` (internal)

```java
// Master channel lookup + dynamic creation helpers
static Map<String, Channel> createDeviceChannels(Thing, ShellyDeviceProfile, ShellySettingsStatus)
static Map<String, Channel> createEMeterChannels(Thing, ShellyDeviceProfile, ShellySettingsEMeter, String group)
static Map<String, Channel> createEMNCurrentChannels(Thing, ShellyEMNCurrentSettings, ShellyEMNCurrentStatus)
static Map<String, Channel> createMeterChannels(Thing, ShellyDeviceProfile, ShellySettingsMeter, String group)
static Map<String, Channel> createSensorChannels(Thing, ShellyDeviceProfile, ShellyStatusSensor)
static Map<String, Channel> createRelayChannels(Thing, ShellyDeviceProfile, ShellySettingsRelay, int idx)

// Low-level helpers (used inside createXxx methods)
// Standard form — uses channel type from the channel definition
static void addChannel(Thing, Map<String,Channel>, boolean condition, String group, String channelId)
// Override form — replaces the channel type UID (e.g. "whiteTempDuo" instead of "whiteTemp")
// typeIdOverride applies the same system: / binding: prefix logic as the default typeId
static void addChannel(Thing, Map<String,Channel>, boolean condition, String group, String channelId,
                       @Nullable String typeIdOverride)
```

---

## `ShellyStatusLight` vs `ShellyStatusLightChannel` (critical distinction)

`ShellyStatusLight` is the **container** returned by `getLightStatus()`:
```java
public class ShellyStatusLight {
    public Boolean ison;                             // container-level on/off
    public ArrayList<ShellyStatusLightChannel> lights; // one entry per channel
}
```

`ShellyStatusLightChannel` is the **per-channel object** iterated by `ShellyLightHandler.updateLightStatus()`:
```java
public class ShellyStatusLightChannel {
    public Boolean ison;       // ← handler reads THIS — must be populated
    public Integer brightness;
    public Integer red, green, blue, white, gain;
    public Integer temp;       // color temperature in K
    public Integer effect;
    public Boolean overpower;
}
```

**Rule:** `buildSingleLightStatus(channel, ison)` must set **both** `channel.ison = ison` AND `status.ison = ison`. The handler iterates `status.lights` and reads `light.ison` from the channel — it never reads `status.ison`.

---

## `ShellyComponents` (internal)

```java
// Public entry points called from handlers
static boolean updateDeviceStatus(ShellyThingInterface, ShellySettingsStatus)
static boolean updateMeters(ShellyThingInterface, ShellySettingsStatus)
static boolean updateRelay(ShellyBaseHandler, ShellySettingsStatus, int id)
static boolean updateRoller(ShellyBaseHandler, ShellyRollerStatus, int id)
static boolean updateSensors(ShellyThingInterface, ShellySettingsStatus)
static boolean updateRGBW(ShellyThingInterface, ShellySettingsStatus)
static boolean updateDimmers(ShellyThingInterface, ShellySettingsStatus)
static boolean updateTempChannel(ShellyThingInterface, String group, String channel, double temp, String units)
```

---

## `Shelly2ApiClient` — addon bridge (internal)

```java
// Maps Gen2 RPC response fields onto Gen1-compatible ShellySettingsStatus addon fields.
// Called from fillDeviceStatus() for every status poll or WS push.
protected void updateAddonStatus(ShellySettingsStatus status,
                                 @Nullable Shelly2DeviceStatusResult ds)

// Maps a single temperature:1xx slot onto a ShellyShortTemp (null if ds == null).
private @Nullable ShellyShortTemp updateExtTempSensor(@Nullable Shelly2DeviceStatusTempId value)

// Maps input:1xx onto extDigitalInput or extAnalogInput depending on which field is non-null:
//   is.state != null  → digital  → status.extDigitalInput
//   is.percent != null → analog  → status.extAnalogInput
private boolean addInputStatus(int id, ShellySettingsStatus status,
                               @Nullable Shelly2InputStatus is, boolean updateChannels)
```

`updateDeviceStatusTotals` is **private** — only called internally by `updateMeters`. Its signature:

```java
private static void updateDeviceStatusTotals(
    ShellyThingInterface thingHandler,
    ShellySettingsStatus status,
    double accumulatedWatts,
    double accumulatedTotal,
    double accumulatedReturned,
    double accumulatedApparent)
```
