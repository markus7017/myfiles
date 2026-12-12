# Config Classes — Two-Layer Split

<!-- KEYWORDS: ShellyBindingConfiguration, ShellyBindingRuntimeConfig, ShellyThingConfiguration, ShellyApiConfiguration, withHttpPort, getHttpPort, fromProperties, localIP, autoCoIoT, defaultUserId, defaultPassword, NetworkAddressService, config split -->

## The Four Classes

```
ShellyBindingConfiguration   ← POJO; raw OSGi props; never shared across threads
  + NetworkAddressService
  ↓
ShellyBindingRuntimeConfig   ← immutable; IP resolved; HTTP port set; volatile in factory/handler
  + ShellyThingConfiguration  ← POJO; per-thing settings from OH UI
  ↓
ShellyApiConfiguration       ← immutable per-thing snapshot; only object the API layer sees
```

### `ShellyBindingConfiguration` (POJO)

- **Location:** `internal/config/ShellyBindingConfiguration.java`
- **Role:** Mirrors OSGi config PID `binding.shelly`. Mutable; populated by `fromProperties()`. Never shared.
- **Fields:** `defaultUserId` (default `"admin"`), `defaultPassword` (default `"admin"`), `localIP` (empty = auto), `autoCoIoT` (default `true`)
- **Key API:** `fromProperties(@Nullable Map<String, Object>)`, `fromProperties(@Nullable Dictionary<String, Object>)`
- **Does NOT have:** IP resolution, HTTP port, `withHttpPort()`, `getHttpPort()`

### `ShellyBindingRuntimeConfig` (immutable runtime)

- **Location:** `internal/config/ShellyBindingRuntimeConfig.java`
- **Role:** Immutable snapshot built from `ShellyBindingConfiguration` + `NetworkAddressService`. Held as `volatile` in `ShellyHandlerFactory` and `ShellyBaseHandler`.
- **Construction:** `new ShellyBindingRuntimeConfig(ShellyBindingConfiguration config, NetworkAddressService nas)`
  - If `config.getLocalIP()` is non-blank → uses it directly (admin override)
  - Otherwise → calls `nas.getPrimaryIpv4HostAddress()`; link-local `169.254.x.x` → empty string
- **Key API:** `withHttpPort(int)` returns new instance; `getHttpPort()` returns `DEFAULT_LOCAL_PORT` when internal value is `-1`
- **Stored as:** `private volatile ShellyBindingRuntimeConfig bindingConfig` in factory and handler

### `ShellyThingConfiguration` (POJO)

- **Location:** `internal/config/ShellyThingConfiguration.java`
- **Role:** Per-thing settings from `thing-types.xml` `<config-description>`. Populated by OH framework via `getConfigAs()`.
- **Key fields:** `deviceIp`, `deviceAddress` (BLU MAC), `userId`, `password`, `updateInterval`, event flags (`eventsButton`, `eventsSwitch`, `eventsCoIoT`, …), `enableBluGateway`, `enableRangeExtender`
- **Rule:** Always read via `getConfigAs(ShellyThingConfiguration.class)`. Never read by string key.

### `ShellyApiConfiguration` (immutable per-thing)

- **Location:** `internal/config/ShellyApiConfiguration.java`
- **Role:** Immutable per-thing snapshot passed to the API layer. Only config object `Shelly1HttpApi` / `Shelly2ApiRpc` ever sees.
- **Construction (thing handler):** `new ShellyApiConfiguration(ShellyThingConfiguration, ShellyBindingRuntimeConfig, String realm, boolean gen2)`
- **Construction (discovery):** `new ShellyApiConfiguration(ShellyBindingRuntimeConfig, String realm, String deviceIp)`
- **Credential merge:** `thingConfig.userId/.password` non-blank → wins; else `bindingConfig.defaultUserId/Password`
- **Default Gen2 credentials:** `admin` / `admin` (`SHELLY2_DEFAULT_USERID` / `SHELLY2_DEFAULT_PASSWORD`)
- **Mutable exceptions (atomic types):** `realm` (`AtomicReference<String>`), `enableCoIOT` (`AtomicBoolean`)
- **Key getters:** `getDeviceApiUrl()`, `getEventCallbackUrl()`, `getWebSocketCallback()`, `getEnableCoIOT()`, `getRealm()`, `getUserId()`, `getBearer()`, `getBdAddr()` (BLU MAC, normalized), `getDeviceSocketAddress()`, `getDeviceHostAddress()`
- **Setters:** `setRealm(String)`, `setEnableCoIOT(boolean)`, `setCredentials(String userId, String password)`

## Construction Flows

**Factory `@Activate`:**
```java
ShellyBindingConfiguration rawConfig = ShellyBindingConfiguration.fromProperties(configProperties);
ShellyBindingRuntimeConfig runtimeConfig = new ShellyBindingRuntimeConfig(rawConfig, networkAddressService);
if (runtimeConfig.getLocalIP().isEmpty()) { throw new ComponentException("no local IP"); }
bindingConfig = runtimeConfig.withHttpPort(httpPort);
```

**mDNS Discovery `@Activate` / `@Modified`:**
```java
ShellyBindingConfiguration rawConfig = ShellyBindingConfiguration.fromProperties(componentContext.getProperties());
bindingConfig = new ShellyBindingRuntimeConfig(rawConfig, networkAddressService);
```

`networkAddressService` is stored as a final field because `@Modified` needs it to rebuild.

## Thread Safety

- `ShellyBindingConfiguration` — never shared; immediately converted to runtime config
- `ShellyBindingRuntimeConfig` — immutable; published via `volatile` write; safe to read from scheduler threads
- `ShellyApiConfiguration` — immutable except `realm` and `enableCoIOT` which use atomic types

## Test Coverage

| Test class | Covers |
|---|---|
| `ShellyBindingConfigurationTest` | POJO defaults, `fromProperties(Map)`, `fromProperties(Dict)`, `ShellyBindingRuntimeConfig` IP resolution, link-local filtering, `withHttpPort()` |
| `ShellyApiConfigurationTest` | Credential merging, URL construction, event flags, BLU address normalization, mutable fields |
| `ShellyThingConfigurationTest` | Default values, field access |
