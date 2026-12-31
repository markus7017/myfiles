# Lifecycle, Threads, Thing Status

<!-- KEYWORDS: initialize, dispose, @Activate, @Deactivate, @Modified, volatile, synchronized, scheduler, ScheduledFuture, ThingStatus, ThingStatusDetail, COMMUNICATION_ERROR, CONFIGURATION_ERROR, BRIDGE_OFFLINE, GONE, updateStatus, BaseBridgeHandler, childHandlerInitialized, childHandlerDisposed, getBridge, logging levels, configurationPid, addon.xml, ThingHandlerService, getServices, PROTOTYPE -->

## Thread Safety

- Fields written on callback threads (e.g. WebSocket) and read on the scheduler thread must be `volatile`.
- Shared state maps/collections must be accessed under one private lock object, never `this` (see §Stale Work, Re-Init and Shutdown).
- Runtime config objects must be `volatile` in the handler factory to guarantee safe publication after `@Modified` callbacks.
- Hold locks as short as possible — never call outbound network/IO inside a synchronized block.
- Use the handler's `scheduler`, no own threads or pools. It is shared, so no long blocking I/O or endless loops on it, nor on event callbacks.
- If a library really forces an own thread: daemon, with a name that contains the binding id, stopped in `dispose()`.
- Cancel a `Future` without asking `isCancelled()` first.
- Submitting a task does not mean it has finished: chain dependent steps explicitly.
- Keep separate states separate: session valid, connected, configured and Thing status are not one flag, otherwise recovery breaks.

## OSGi Lifecycle

- Use `@Activate`, `@Deactivate`, `@Modified` from `org.osgi.service.component.annotations`.
- `@Activate` receives config as `Map<String, Object>` — parse immediately into a local config POJO.
- `@Deactivate` must cancel all scheduled jobs and close all network resources before returning.
- `@Modified` callbacks update runtime config in-place; downstream state depending on the config must be invalidated.
- Never start a network connection in the constructor or in `@Activate`; defer it to `initialize()`, `startScan()` or a scheduled job.

## ThingHandlerService Registration

- A `@Component` returned by `ThingHandler.getServices()` must be `scope = PROTOTYPE` and `service = <its own class>.class`, never `service = ThingHandlerService.class`.
- `BaseThingHandlerFactory` looks the service up by its own class. If it isn't found, core silently creates it with `new`, so no `@Reference` is injected.
- Typical symptom: discovery works, but the Inbox shows raw `@text/...` labels because the translation and locale providers are `null`. Unit tests don't notice it; check `OSGI-INF/<class>.xml` in the jar.

## Binding-Level Configuration

`<config-description>` in `addon.xml` + factory `configurationPid = "binding.<id>"`.
Parse the framework `Map<String,Object>` in `@Activate`/`@Modified` into a typed config held `volatile`, and hand a `Supplier<>` to handlers so later changes reach them.
Thing config overrides the binding default (unset numeric = 0 = inherit).
This map→typed parse is the only place a config mapping layer is justified; elsewhere use `getConfigAs()`.

## Thing Status

Valid `ThingStatus` values and the only legal transitions between them (openHAB core, confirmed
against https://www.openhab.org/docs/concepts/things.html#status-transitions):

`UNINITIALIZED → INITIALIZING → (fail: back to UNINITIALIZED | success: ONLINE/OFFLINE/UNKNOWN)`,
then from any of `ONLINE/OFFLINE/UNKNOWN` back to `UNINITIALIZED`, or to `REMOVING`/`REMOVED`.
`REMOVING`/`REMOVED` are reachable from **any** status (thing deletion can happen at any time).
A handler jumping straight to `ONLINE` without passing through `INITIALIZING`, or setting
`REMOVED` itself instead of letting the framework do it, is a correctness bug — flag in review.

`ThingStatusDetail` catalog by parent status (https://www.openhab.org/docs/concepts/things.html#status-details):

| Status | Valid details |
|---|---|
| `UNINITIALIZED` | `NONE`, `HANDLER_MISSING_ERROR`, `HANDLER_REGISTERING_ERROR`, `HANDLER_CONFIGURATION_PENDING`, `HANDLER_INITIALIZING_ERROR`, `BRIDGE_UNINITIALIZED`, `DISABLED` |
| `ONLINE` | `NONE`, `CONFIGURATION_PENDING` |
| `OFFLINE` | `NONE`, `COMMUNICATION_ERROR` (transient comms failure), `CONFIGURATION_ERROR` (bad config blocks comms), `BRIDGE_OFFLINE` (cascaded from parent bridge), `FIRMWARE_UPDATING`, `DUTY_CYCLE`, `GONE` (device permanently removed from network/bridge) |

**OH 5.4 API:** `BaseThingHandler` also offers `updateStatus(ThingStatusDetail[, description])`, which derives the status from the detail (`CONFIGURATION_PENDING` → `ONLINE`, everything else → `OFFLINE`).
Older core lines (5.2.x, 4.3) lack it; legacy jar builds patch it (see the binding's dev-build recipe).

Common review-worthy mistakes: using `COMMUNICATION_ERROR` for what's actually a bad IP/hostname/
credential (should be `CONFIGURATION_ERROR`); not propagating `BRIDGE_OFFLINE` to child things when
the parent bridge goes offline; using a generic `OFFLINE`/`NONE` where a more specific detail exists.

## Bridge Handlers

Lifecycle ordering is enforced by the framework, not something a binding needs to coordinate itself
(https://www.openhab.org/docs/developer/bindings/#bridge-handler-implementation):

- A `BridgeHandler`'s `initialize()` always runs before any child `ThingHandler.initialize()`.
- The bridge's `dispose()` always runs after all child handlers have been disposed.
- Override `childHandlerInitialized(ThingHandler, Thing)` / `childHandlerDisposed(ThingHandler, Thing)`
  to allocate/release resources shared across children (e.g. a shared connection pool keyed by child count).
- Extend `BaseBridgeHandler`; children reach shared bridge logic via `getBridge().getHandler()` and
  should delegate command execution there rather than duplicating comms logic per child handler.
- Review check: a child handler that tries to communicate before its bridge is `ONLINE`, or that
  reimplements comms logic already available on the bridge handler, is a defect.

## Logging Levels

openHAB guidelines (https://v32.openhab.org/docs/developer/guidelines.html — style/logging guidance
still current, verify version-specific claims like JDK level separately):

- `error` — only for severe, irrecoverable setup failures.
- `warn` — recoverable issues the user may need to act on.
- `info` — sparingly; startup/config-load milestones only, not routine operation.
- `debug` — troubleshooting detail.
- `trace` — verbose/large-payload dumps (e.g. full raw protocol frames).
- Stack traces only when they point to a bug, not for expected failures.
- Always parameterized SLF4J (`logger.debug("... {}", x)`), no string concatenation.
- **Connection drops and other transient communication failures must never be logged at
  `error`/`warn` — update the Thing status instead** (`OFFLINE` + `COMMUNICATION_ERROR`, see
  §Thing Status above) and let the status itself carry the signal. Reserve `warn`/`error` logging
  for conditions the status model can't express.

## Stale Work, Re-Init and Shutdown

- **Callbacks after `dispose()`:** a request, message or job already in flight can finish later. It must not set a status, publish state or schedule itself again. Check a disposed flag or a session/generation id captured when the work started.
- **Repeated init/reconnect is normal:** `initialize()`, reconnect and `@Modified` must be idempotent: no second listener, job, subscription or channel. Cancel the old one before starting the new one.
- **Shutdown order:** stop jobs and listeners first, then close the connection they use.
- **`handleRemoval()` and `dispose()` return promptly;** no blocking network call on the framework thread.
- **Interrupts:** catch `InterruptedException` separately, call `Thread.currentThread().interrupt()` and return; no retry and no `COMMUNICATION_ERROR`. `InterruptedIOException` from a cancelled job is the same case, but a `SocketTimeoutException` is a subclass of it and a normal timeout.
- **Lock on a private object, not on `this`:** `BaseThingHandler` synchronizes on the handler instance itself, so `synchronized` handler methods share its lock. Holding it while calling the bridge, a child or the framework can deadlock.
- **`catch (RuntimeException)`:** avoid it; catch the specific type. The only accepted place is the outermost point of a recurring job whose loss would go unnoticed, with a log entry that includes the exception.

## Status Texts and Offline Handling

- Give `updateStatus()` descriptions as an i18n key (`"@text/offline.conf-error.no-host"`, arguments as `@text/key ["value"]`), defined in the EN `.properties` file.
- Don't log in addition when a Thing goes offline; the framework already reports the status change.
- Changing auth, connection or polling: test the way into the failure **and** the way back to `ONLINE`.

## Dynamic OSGi Services

- A referenced service can arrive late, disappear or be replaced. For optional/dynamic references keep bind and unbind symmetric, clear only the instance that was unbound, and read the field into a local.
- Don't rely on component or bundle start order; express it as a `@Reference`.
- Declarative Services instead of `BundleContext`, `ServiceTracker`, manual registration or static registries.
