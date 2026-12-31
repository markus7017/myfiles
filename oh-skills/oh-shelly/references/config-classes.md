# Config Classes — Two-Layer Split

<!-- KEYWORDS: ShellyBindingConfiguration, ShellyBindingRuntimeConfig, ShellyThingConfiguration, ShellyApiConfiguration, setHttpPort, getHttpPort, fromProperties, localIP, autoCoIoT, updateFromThingConfig, defaultUserId, defaultPassword, NetworkAddressService, config split -->

## The Four Classes

```
ShellyBindingConfiguration   ← POJO; raw OSGi props; never shared across threads
  + NetworkAddressService
  ↓
ShellyBindingRuntimeConfig   ← mutable, synchronized; IP resolved; HTTP port set; shared by factory and handlers
  + ShellyThingConfiguration  ← POJO; per-thing settings from OH UI
  ↓
ShellyApiConfiguration       ← mutable, synchronized; per thing; only object the API layer sees
```

### `ShellyBindingConfiguration` (POJO)

- **Location:** `internal/config/ShellyBindingConfiguration.java`
- **Role:** Mirrors OSGi config PID `binding.shelly`. Mutable; populated by `fromProperties()`. Never shared.
- **Fields:** `defaultUserId` (default `"admin"`), `defaultPassword` (default `"admin"`), `localIP` (empty = auto), `autoCoIoT` (default `true`)
- **Key API:** `fromProperties(@Nullable Map<String, Object>)`, `fromProperties(@Nullable Dictionary<String, Object>)`
- **Does NOT have:** IP resolution, HTTP port, `getHttpPort()`

### `ShellyBindingRuntimeConfig` (synchronized runtime)

- **Location:** `internal/config/ShellyBindingRuntimeConfig.java`
- **Role:** Runtime values from `ShellyBindingConfiguration` + `NetworkAddressService`, updated in place so handlers see changes. Held in `ShellyHandlerFactory`, `ShellyBaseHandler` and the mDNS participant.
- **Construction:** `new ShellyBindingRuntimeConfig(ShellyBindingConfiguration config, int httpPort, NetworkAddressService nas)`
  - If `config.getLocalIP()` is non-blank → uses it directly (admin override)
  - Otherwise → calls `nas.getPrimaryIpv4HostAddress()`; link-local `169.254.x.x` → empty string
- **Key API:** `update(config, nas)` returns `true` if a value changed; `setHttpPort(int)`; `getHttpPort()` returns `DEFAULT_LOCAL_PORT` when internal value is `-1`
- **Stored as:** `private final ShellyBindingRuntimeConfig bindingConfig` in factory and handler

### `ShellyThingConfiguration` (POJO)

- **Location:** `internal/config/ShellyThingConfiguration.java`
- **Role:** Per-thing settings from `thing-types.xml` `<config-description>`. Populated by OH framework via `getConfigAs()`.
- **Key fields:** `deviceIp`, `deviceAddress` (BLU MAC), `userId`, `password`, `updateInterval`, event flags (`eventsButton`, `eventsSwitch`, `eventsCoIoT`, …), `enableBluGateway`, `enableRangeExtender`
- **Rule:** Always read via `getConfigAs(ShellyThingConfiguration.class)`. Never read by string key.

### `ShellyApiConfiguration` (synchronized, per thing)

- **Location:** `internal/config/ShellyApiConfiguration.java`
- **Role:** Per-thing configuration passed to the API layer. Only config object `Shelly1HttpApi` / `Shelly2ApiRpc` ever sees.
- **Construction (thing handler):** `new ShellyApiConfiguration(ShellyThingConfiguration, ShellyBindingRuntimeConfig, String realm, boolean gen2)`
- **Construction (discovery):** `new ShellyApiConfiguration(ShellyBindingRuntimeConfig, String realm, String deviceIp)`
- **Credential merge:** `thingConfig.userId/.password` non-blank → wins; else `bindingConfig.defaultUserId/Password`
- **Default Gen2 credentials:** `admin` / `admin` (`SHELLY2_DEFAULT_USERID` / `SHELLY2_DEFAULT_PASSWORD`)
- **Refresh:** `updateFromThingConfig(thingConfig, bindingConfig, gen2)` takes over changed credentials, address and event flags without rebuilding the handler or API client. On the framework thread use the constructor with `resolveHostname=false`; `resolveIp()` resolves later on the scheduler.
- **Key getters:** `getDeviceApiUrl()`, `getEventCallbackUrl()`, `getWebSocketCallback()`, `getEnableCoIOT()`, `getRealm()`, `getUserId()`, `getBearer()`, `getBdAddr()` (BLU MAC, normalized), `getDeviceSocketAddress()`, `getDeviceHostAddress()`
- **Setters:** `setRealm(String)`, `setEnableCoIOT(boolean)`, `setCredentials(String userId, String password)`

## Construction Flows

**Factory `@Activate`:**
```java
bindingConfig = new ShellyBindingRuntimeConfig(rawConfig, httpPort, networkAddressService);
```

**mDNS Discovery `@Activate` / `@Modified`:**
```java
bindingConfig = new ShellyBindingRuntimeConfig(rawConfig, -1, networkAddressService);   // @Activate
bindingConfig.update(rawConfig, networkAddressService);                                 // @Modified
```

`networkAddressService` is stored as a final field because `@Modified` needs it for the update.

## Thread Safety

- `ShellyBindingConfiguration` — never shared; immediately converted to runtime config
- `ShellyBindingRuntimeConfig` — mutable, all access synchronized; safe to read from scheduler threads
- `ShellyApiConfiguration` — mutable, all access synchronized

## Test Coverage

| Test class | Covers |
|---|---|
| `ShellyBindingConfigurationTest` | POJO defaults, `fromProperties(Map)`, `fromProperties(Dict)`, `ShellyBindingRuntimeConfig` IP resolution, link-local filtering |
| `ShellyApiConfigurationTest` | Credential merging, URL construction, event flags, BLU address normalization, mutable fields |
| `ShellyThingConfigurationTest` | Default values, field access |
