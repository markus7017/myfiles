# Gen2+ Network Connection Audit — Internal Working Document

<!-- KEYWORDS: network connection audit, HTTP auth retry, Digest nonce, WebSocket reconnect backoff, Shelly2EventServlet, inbound WebSocket, battery device push, connection storm, ShellyThingTable IP resolution, WSS, TLS, stale-session race, enhanced_security, issue #21269 -->

**Status:** Internal only. Not committed to the openhab-addons repo, not published.
Companion public artifact: GitHub issue #21269, `[shelly] Gen 2+ Connection Management Audit`
(renamed 2026-07-28 from `[shelly] Gen2+ network connection audit`; label `discussion`).
Audit date: 2026-07-28. Auditor: Claude (session with markus7017).

**Re-verified against source 2026-09-13: no findings below have shipped yet** — spot-checked F1
(no `wss://`/`https://` anywhere), F2 (`cleanup()` still unconditionally nulls `this.session`, no
identity check), A2 (`response.nc = "00000001"` still hardcoded), D1 (`createWebSocket()` still
accepts unconditionally, no pre-handshake `ShellyThingTable` check), C2 (`sendQueue` still a plain
unbounded `ArrayList`), C3 (dead `PingTask` sync still present), G1 (no dedicated executor/
`ThreadPoolManager.getPool` for Shelly HTTP work). The whole Phase Plan below is still current and
actionable as written — this is a "time has passed" staleness check, not a "claims something already
fixed" one. **Do not confuse F2 with the unrelated dispose-race fix in PR #21641** (2026-09,
`shelly_fixdispose`): #21641 stops a *disposed* handler/socket from acting on a late callback; F2 is
about a *live* reconnect's old session racing a newly-established one — same file, different bug,
both still independently real (F2 remains unfixed after #21641 landed).

## Scope

Gen2/3/4 (RPC) network connection handling in `org.openhab.binding.shelly`:

- HTTP auth (Basic/Gen1, Digest/Gen2)
- HTTP connection handling (retry/timeout policy)
- WebSocket connection handling, outbound (binding → always-on device)
- WebSocket connection handling, inbound (battery/sleepy device → binding, via `Shelly2EventServlet`)
- Resource/connection lifecycle (client instantiation, start/stop, per-Thing vs shared state)
- BLU device "connections" (logical, not a socket) — see note below

**Note on BLU scope (added 2026-07-28, user clarification):** BLU devices never hold an open
socket to the binding at all — there's no HTTP or WebSocket connection to a BLU device in the
sense the rest of this audit uses the word. What BLU has instead is a *logical* connection state:
`ShellyThingTable` tracks whether a given BLU MAC is a known/registered Thing, and that
registration state — combined with the device's identity carried in each BTHome
advertisement/`NotifyEvent` — is what the binding uses to decide (a) whether to accept an
incoming packet at all and (b) which Thing handler to route it to. It's "connection management"
in the sense that matters for this audit (accept/reject + routing decisions gated on tracked
state) even though there's no persistent transport underneath. See E4 below.

Files read in full: `ShellyHttpClient.java` (339 lines), `Shelly2RpcSocket.java` (601 lines),
`Shelly2ApiRpc.java` (1255 lines), `Shelly2EventServlet.java` (144 lines).
Targeted reads: `ShellyHandlerFactory.java` (client lifecycle), `ShellyThingTable.java`
(IP-based resolution), `ShellyBindingConstants.java` (relevant constants).
Not read in full (lower marginal value for this scope): `Shelly2ApiClient.java` (1577 lines,
mostly DTO/status-mapping logic, not connection handling), `ShellyBaseHandler.java` dispose path.

## Findings

Severity scale: **Critical** (data loss / outage / security exposure with low bar to trigger) >
**Major** (real reliability or security gap, plausible in normal operation) > **Minor** (edge
case, degraded diagnostics, or spec deviation with limited practical impact) > **Cosmetic**
(code quality / clarity, no behavioral effect).

### Group A — HTTP Auth

**A1 — Minor. Authorization header logged at TRACE level.**
`ShellyHttpClient.java:193`: `logger.trace("{}: HTTP {} {}\n{}\n{}", ..., request.getHeaders(), data)`
logs the full request headers, including `Authorization`. For Basic auth this is a reversibly
base64-encoded `user:password`. TRACE is opt-in and off by default, but any user who enables
TRACE for troubleshooting (a realistic support scenario) incidentally captures credentials in
the log file. Fix: redact the `Authorization` header value before logging (e.g. `Digest ...` /
`Basic ***`).

**A2 — Minor. Digest `nc` (nonce count) hardcoded, nonce reused across requests.**
`ShellyHttpClient.java:255-256`: `cnonce` is randomized per call, but `nc` is always
`"00000001"`. `Shelly2ApiRpc` caches the resolved `authInfo` (nonce/realm/algorithm) as an
instance field and reuses it for every subsequent `apiRequest()` until a new 401 challenge is
seen — i.e. the same nonce is reused across many requests, always with `nc=1`. This deviates
from RFC 2617's nonce-count anti-replay contract (nc should increment per reuse of a nonce). Low
practical risk (Shelly firmware doesn't appear to enforce monotonic nc, and cnonce still varies),
but if firmware ever starts enforcing it, every second request would 401. Fix: either increment
`nc` per reuse of a cached nonce, or drop nonce caching and always complete a fresh challenge
round-trip per request (simpler, costs one extra RTT the first time only if cached).

**A3 — Major. No auth-challenge retry on the WebSocket RPC path.**
Gen2 RPC over HTTP (`apiRequest()`, `Shelly2ApiRpc.java:1133-1194`) has a working one-shot
401-challenge-then-retry: on 401 it parses `WWW-Authenticate`, populates `authInfo`, and resends
once. Gen2 RPC over WebSocket (`asyncApiRequest()` / `Shelly2RpcSocket.sendMessage()`) has **no
equivalent** — the WS message is fire-and-forget. If the device pushes an auth-required error
over the WS channel (handled in `onNotifyStatus()`, `Shelly2ApiRpc.java:461-468`: on
`error.code==401` it stores the challenge into `authInfo` for **future** calls only), the
**original** WS request that triggered it is never retried/resent. Practical exposure is likely
low today because the binding authenticates via HTTP during discovery/init before the WS channel
carries real command traffic, but it's a real gap if that ordering assumption ever breaks (e.g.
credentials rotated at runtime, or a future code path sends a WS command before first HTTP auth).
Fix: either queue-and-resend the specific failed WS request once `authInfo` is populated
(mirrors the HTTP path), or document/assert the ordering assumption explicitly.

### Group B — HTTP Connection Handling

**B1 — Major. Retry condition in `httpRequest()` (GET) is a hard-to-verify boolean expression.**
`ShellyHttpClient.java` (~127-133):
```java
if (e.isConnectionError()
        || (!e.isTimeout() && !apiResult.isHttpServerError()) && !apiResult.isNotFound()
        || profile.hasBattery || (retries == 0)) {
    throw e;
}
```
No parentheses group the mixed `||`/`&&` clearly for a reader. Traced behavior:
- Connection errors (`isConnectionError()`) never retry — throws immediately.
- The middle clause only lets a **timeout** proceed to retry (since it requires `!isTimeout()`
  to be false to skip the throw) AND additionally requires the result not be classified
  5xx-server-error or 404 — but a timeout by definition has no HTTP status, so this compound
  condition's second half is likely vacuous/dead for the timeout case and its actual effect is
  hard to state confidently without a truth table.
- `profile.hasBattery` devices **never retry**, regardless of error type — throws on first
  exception, even a plain timeout. This looks like a deliberate choice (avoid burning battery
  budget on retries) but is not documented as such anywhere near the code.
- After 3 retries (`retries == 0`) it always throws, as expected.
Fix: rewrite as named boolean locals (`isConnErr`, `isPureTimeout`, `isServerError`,
`isNotFound`, `neverRetryBattery`, `retriesExhausted`) with a comment stating intent per branch,
and add a unit test matrix covering timeout/connection-error/5xx/404 × battery/non-battery. This
is a correctness-clarity fix, not necessarily a behavior change — first step should be confirming
current behavior is actually intended before changing it.

**B2 — Minor (reframed after discussion — not a "missing retry" bug). `httpPost()` has zero
retry logic; largely intentional given command idempotency risk, but leaves outcome-ambiguity
invisible.**
`ShellyHttpClient.java:153-159`, both `httpPost()` overloads issue a single Jetty request with no
retry wrapper at all — unlike `httpRequest()` (GET). Every Gen2/3/4 RPC control call (Switch.Set,
Light.Set, Cover.GoToPosition, all config-set calls, etc.) routes through `rpcPost()` →
`httpPost(authInfo, postData)` (`Shelly2ApiRpc.java:1204-1206`).
Initial framing of this finding (blindly add retry to `httpPost()`, "highest-impact fix in the
audit") was wrong and got corrected in discussion: unlike a GET status poll, a POST command is
not safe to retry blindly. The failure mode that matters isn't "request never left the binding" —
that case *is* safe to retry — it's "request reached the device and was executed, but the
connection broke before the response reached the binding." In that case a naive retry re-sends
the same command and the device executes it a second time. For most current RPC calls this is low
risk because the binding already prefers absolute-state calls (`Switch.Set(on=true)`,
`Cover.GoToPosition(pos=N)`) over toggle/relative commands, so a duplicate execution is usually a
no-op or self-correcting — but this is incidental, not a designed-in safety property, and it would
not hold for every conceivable RPC method (anything with a pulse/toggle/relative-delta/side-effect
semantic, e.g. a script trigger). Net: **not adding blind retry here is the correct default**, not
a gap. Fix (much narrower than originally stated): (a) only retry the subset of failures that are
provably pre-send (e.g. connection-refused/DNS failure before any bytes went out) — never retry
after the request was actually written to the socket; (b) improve diagnostics/visibility instead —
when a POST's response is never received (timeout after send), surface that as a distinct
"outcome unconfirmed" condition (log + diagnostic counter) rather than an ordinary command
failure, so a user/automation author knows the state might already reflect the command and a
manual re-issue carries the double-execution risk described above. Do not conflate this with B1
(GET retry clarity) — GET is idempotent by nature and the concerns don't apply there.

**B3 — Minor. Retry/timeout instrumentation not confirmed surfaced.**
`timeoutErrors` / `timeoutsRecovered` (`AtomicInteger`, `ShellyHttpClient.java:72-73`) exist but
this audit didn't trace whether they're exposed via a diagnostic channel, log line, or REST
diagnostics endpoint, or are effectively write-only. Low priority — confirm during Phase 4
cleanup; if unused, either wire them into `ShellyThingInterface` diagnostics or remove them.

### Group C — Outbound WebSocket (binding-initiated, always-on devices)

**C1 — Withdrawn (2026-07-28, user correction). "No backoff on reconnect attempts" was
overstated; not a real finding.**
Original claim was that `reconnect()` (`Shelly2ApiRpc.java:1208-1218`) gets re-entered and fires
an unthrottled `connect()` on every `apiRequest()`/`asyncApiRequest()` call while a device is
down, risking a "connection storm" under a multi-device outage. This mischaracterized actual
runtime behavior: command calls already cap at a small number of retries (see B1/B2 context), and
absent an active command, the next reconnect opportunity is gated by the regular status-refresh
cycle (`ShellyBaseHandler`, default ~60s interval via `UPDATE_STATUS_INTERVAL_SECONDS`/
`updateInterval`), not by unthrottled per-call re-entry. There is no realistic hammering scenario
here — removed as a finding. Kept as a withdrawn entry (rather than silently deleted) so a future
pass doesn't rediscover and re-flag the same overstated concern.

**C2 — Minor. `sendQueue` is unbounded.**
`Shelly2RpcSocket.java`: `sendQueue` is a plain `ArrayList<String>`, grown by `sendMessage()`
while disconnected, cleared only on the next disconnect/error/close (by design — queue is *not*
preserved across reconnects, see class doc comment). If a device stays unreachable for an
extended period while the binding keeps attempting sends, the queue grows without bound in the
meantime. Realistic exposure is low (few, infrequent messages per device), but there's no defensive
cap. Fix: bound to N most-recent entries (or just 1 — arguably only the latest status/command
matters) when queuing while disconnected.

**C3 — Cosmetic. Dead/confusing synchronization in `PingTask`.**
`PingTask.run()` synchronizes on `this` (the `PingTask` instance, not the outer
`Shelly2RpcSocket`) around a `final Session session` field that's never mutated after
construction. The lock protects nothing (finals need no synchronization for visibility beyond
safe publication, which the constructor already provides). Not a functional bug — a fresh
`PingTask`+`Session` pair is created together each `startPing()` call, and stale tasks are
canceled via `stopPing()` before a new one starts — but it reads as copy-pasted from the outer
class's real locking pattern and invites future confusion. Fix: remove the redundant
`synchronized` block, or add a one-line comment if there's a subtlety not yet identified.

**C4 — Minor, needs verification. `connect()` holds `synchronized(this)` across `client.connect()`.**
`Shelly2RpcSocket.connect()` (~lines 142-181) wraps the entire method body, including the call
into `client.connect(this, uri, request)`, in `synchronized(this)`. This is fine *if* Jetty's
`WebSocketClient.connect()` is guaranteed non-blocking (returns a `CompletableFuture` without
performing DNS/TCP work on the calling thread) — which is the documented Jetty contract, but
worth an explicit test/comment rather than an implicit assumption, since `onConnect`/`onClose`/
`onError` all also synchronize on `this` and a blocking `connect()` call would serialize behind/
in front of those callbacks in a way that's easy to get wrong under load. Low priority given
Jetty's contract is well-established; flagged for completeness.

### Group D — Inbound WebSocket (battery/sleepy device → binding)

**D1 — Minor-to-Major, context-dependent (reframed after discussion — more hypothetical than
originally stated). No authentication or connection-rate limiting on the inbound WS endpoint.**
Downgraded from a flat "Major": the exposure genuinely depends on network trust assumptions.
The binding's baseline deployment assumption is a trusted local network (openHAB and the Shelly
devices on the same LAN/VLAN, not directly internet-reachable), and under that assumption this is
a low-practical-risk theoretical gap, not an active concern. It becomes materially relevant mainly
in two cases: (1) an atypical deployment where openHAB's HTTP(S) port is reachable from a less
trusted network segment, or (2) once F1 (TLS/WSS support) exists — because a proper long-term fix
here is naturally a byproduct of that work: client-certificate-based mutual TLS at the WebSocket
handshake would authenticate the connecting device without a separate shared-secret/token
provisioning story. So option (c) below (shared-secret/token) is likely the wrong direction to
invest in now; it may be superseded by mTLS once Phase 3 lands. The cheap options (a)/(b) below
remain worth doing regardless, since they cost little and don't presuppose TLS.
`Shelly2EventServlet` registers `SHELLY2_CALLBACK_URI = "/shelly/wsevent"`
(`ShellyBindingConstants.java:301`) as a `WebSocketServlet`. `Shelly2WebSocketCreator
.createWebSocket()` (`Shelly2EventServlet.java:135-141`) accepts and completes the WebSocket
upgrade handshake for **any** incoming connection unconditionally — there's no token, shared
secret, or allowlist check at the servlet/creator level. Rejection of unknown devices only
happens **after** the handshake completes, inside `Shelly2RpcSocket.onConnect()`, by resolving
the peer's source IP against `ShellyThingTable` and closing the socket if unknown
(`StatusCode.SHUTDOWN`). Net effect: any host that can reach openHAB's HTTP(S) port on this path
can complete a WS upgrade — consuming a thread and a connection slot on the shared
`webSocketClient` — before being rejected. No per-source-IP connection-rate limiting or global
concurrent-inbound-connection cap exists anywhere in this path. On a well-segmented trusted LAN
this is low practical risk; for any openHAB instance reachable from a broader network segment
(guest Wi-Fi, VLAN misconfig, reverse-proxied instances) or from an already-compromised LAN host,
this is an unauthenticated endpoint that can be hit repeatedly to consume server resources
(thread pool exhaustion / connection exhaustion), and — since HTTP is normally unencrypted here —
offers no confidentiality/integrity guarantee on the pushed status payload either. Scope decision (2026-07-28, user): rate limiting and any form of connection-level
protection/authentication beyond simple source-recognition are explicitly **out of scope** for
the binding. The stated deployment assumption is that devices run on a local network — possibly
also connected to the Shelly cloud — and that the network itself is protected by the
administrator using standard measures (no direct internet exposure of the devices, VLAN
segmentation, Wi-Fi client isolation, password-protected devices, etc.). The binding cannot and
should not try to compensate for a network that isn't set up that way; WSS/TLS (F1) adds a real
extra protocol-level layer (encrypted transport, optionally client-cert device auth), but rate
limiting or bespoke non-cert authentication schemes are not something the binding will implement.
Fix (single, narrow scope): reject the upgrade request outright (HTTP-level, before completing
the WebSocket handshake) for source IPs not already present in `ShellyThingTable`, instead of the
current accept-then-close-after-handshake pattern. This is a correctness/resource-hygiene
improvement (don't spend a WebSocket upgrade + thread on a source we already know we'll reject),
not a security control — cheap, self-contained, no dependency on TLS work. No rate limiter, no
token/shared-secret provisioning: both dropped from scope per the decision above.

**D2 — Minor, needs verification. Possibly conflicting idle-timeout configuration for inbound sockets.**
`Shelly2EventServlet.configure()`: `factory.getPolicy().setIdleTimeout(SHELLY_API_TIMEOUT_MS)`
= 10000ms (`ShellyBindingConstants.java:323`). But `Shelly2RpcSocket` (the same class used for
both inbound and outbound sockets) carries a class-level `@WebSocket(maxIdleTime = 7*60*1000)`
= 7 minutes annotation. Jetty's precedence between a `WebSocketServletFactory` policy default and
a per-endpoint `@WebSocket` annotation value isn't confirmed by this audit (needs either a source
check of the Jetty version in use, or an empirical test: open an inbound connection, send
nothing, measure actual disconnect time). If the annotation wins, inbound (battery-device)
sockets could sit idle for up to 7 minutes instead of the intended fast 10-second timeout,
undermining the resource-conservation intent of a short inbound timeout for what's supposed to be
a brief "connect, push NotifyFullStatus, disconnect" exchange. Fix: verify actual behavior; if
needed, explicitly set the idle timeout on the `Session` inside `onConnect()` based on the
`inbound` flag rather than relying on ambient class/factory defaults.

**D3 — Minor. Inbound errors are silently swallowed with no diagnostic trace.**
`Shelly2ApiRpc.onError()`: `if (inbound) { return; }` with a comment explaining the intentional
"ignore disconnect" design (device pushes and disconnects, this is expected). Reasonable design,
but means a genuinely malformed/truncated push (firmware bug, partial write, mid-stream drop) is
indistinguishable from the normal expected disconnect — no counter increments, no log breadcrumb
above trace level. Fix: keep the "don't offline the Thing" behavior, but still increment a
lightweight inbound-error counter for diagnostics (mirrors `incProtErrors()` used elsewhere).

### Group F — Reliable WebSocket Connection Handling: Recovery & Resource Leak Prevention

This group was added after a follow-up pass specifically targeted at connection reliability,
recovery, and resource leaks for the outbound RPC WebSocket — the user's explicit focus.

**F1 — Critical. No TLS/WSS support anywhere; hardcoded `ws://` and `http://`.**
`Shelly2RpcSocket.connect()` (`Shelly2RpcSocket.java:155`): `uri = new URI("ws://" + hostHeader +
SHELLYRPC_ENDPOINT)` — scheme is a hardcoded literal, never `wss://`. Same on the HTTP side:
`ShellyApiConfiguration.java:70`: `deviceApi = "http://" + deviceIp` (device API base URL) and
`:76`: `eventCallback = "http://" + localIp + ":" + localPort + SHELLY1_CALLBACK_URI + "/"` (the
callback URL the binding itself registers with the device via `WSSetConfig` — i.e. even the
inbound-push address the binding hands to the device is plain HTTP). No config option, no
scheme-negotiation, no fallback exists anywhere in `ShellyApiConfiguration`,
`ShellyHttpClient`, or `Shelly2RpcSocket`. Cross-reference `knowledge-fw2.md`: firmware 2.0
(stable since 2026-07-13) enforces an HTTP→HTTPS redirect once a device's `enhanced_security`
setting is enabled, and that file already tracks an open, unaddressed work item ("Test
`Shelly2ApiClient` HTTP client follows 301 when `enhanced_security` is on") — but that item was
scoped to the HTTP redirect only; this audit found the gap is broader: the WebSocket layer has
no `wss://` path at all, so even if the HTTP redirect were handled, the persistent RPC WebSocket
to an `enhanced_security`-enabled device would have no working transport. This is not a
theoretical edge case — `enhanced_security` is a real, user-facing, already-released device
setting. Devices with it enabled may reject or silently fail plain `ws://`/`http://` traffic,
which would present to users as "device won't stay connected" or "device unreachable" with no
obvious cause, and no config knob to fix it. Classify: Critical, given it's a hard compatibility
break for any device with a real, released, opt-in setting — not a corner case tied to unlikely
network conditions like most of Groups A-E. Fix: add TLS/WSS support end to end — device API base
URL scheme selection (`http://`/`https://`) driven by device capability/config, `wss://` client
support in `Shelly2RpcSocket.connect()` (Jetty's `WebSocketClient` supports TLS via an `SslContextFactory`
passed at client construction — needs wiring into `createWebSocketClient()`), certificate handling
appropriate for self-signed/device-generated certs (Shelly devices generate their own; full CA
validation is not realistic — likely needs a trust-on-first-use or "accept device cert" model,
mirroring how the Shelly app/cloud handles this), and the callback URL registered via
`WSSetConfig` needs an `https://` variant once openHAB's own HTTP service is TLS-enabled.
This is almost certainly the single largest piece of work identified in the whole audit and
should be scoped as its own phase, not folded into Phase 3.

**F2 — Major. Stale-session cleanup race: an old session's async close can null out a newly-established session.**
`Shelly2RpcSocket.cleanup()` (`:522-534`) unconditionally does `this.session = null` and clears
`sendQueue`, with **no check that the session being cleaned up is still `this.session`** (i.e.
no `if (this.session == closingSession)` guard). `cleanup()` is called from three places:
`disconnect()` (explicit, binding-initiated), `onClose()` (remote-initiated close callback), and
`onError()` (error callback). The reconnect sequence in `connect()` (`:170-180`) calls
`disconnect()` — which sets `session=null`, clears the queue, and then, **outside** the lock,
calls `session.close(StatusCode.NORMAL, "Socket closed")` on the *old* session (`:307-321`) —
before immediately proceeding (still inside the outer `synchronized(this)` from `connect()`) to
call `client.connect(this, uri, request)` to open a brand-new session. `Session.close()` in
Jetty sends a close frame and returns; it does not block until the peer acknowledges or until the
underlying `@OnWebSocketClose` callback actually fires — that callback arrives asynchronously,
on whatever thread Jetty's I/O layer schedules it on, with no ordering guarantee relative to the
new connection's own `@OnWebSocketConnect` callback. Failure sequence: (1) `connect()` is called
to reconnect an already-connected-but-going-stale socket; (2) `disconnect()` fires an async close
of the old session; (3) `client.connect()` starts a new session; (4) the **new** session's
`onConnect()` fires first (plausible — the new TCP handshake can easily complete before the old
socket's close handshake does, especially if the old connection was already degraded/slow, which
is exactly the scenario that triggered the reconnect in the first place), correctly setting
`this.session = newSession`; (5) the **old** session's close finally completes and its
`onClose()`/`onError()` callback fires *after* step 4, calling `cleanup()`, which nulls out
`this.session` — **wiping the reference to the just-established new session** — and clears
whatever `sendQueue` may have accumulated in the brief window since. Result: `isConnected()`
now incorrectly reports `false` for a socket that is actually connected and working, the next
`apiRequest()`/`asyncApiRequest()` call sees "not connected" and fires another reconnect
attempt it didn't need to, and the outer `Shelly2ApiRpc.onClose()`/`onError()` handlers may be
invoked for a connection that, from the device's perspective, never actually went down —
potentially flapping the Thing's online status. This is the concrete "improper resource
management / recovery" bug the audit was specifically asked to look for: not a leaked file
descriptor, but a leaked/corrupted *logical* connection-state reference caused by not
distinguishing "my current session closed" from "some session I used to own closed." Fix: capture
the target session by reference at the top of `onClose()`/`onError()`, and only run the
state-clearing part of `cleanup()` if `this.session == thatSession` (the queue-clearing part is
arguably fine to run unconditionally, but the session pointer must not be). This is a narrow,
self-contained fix — a session-identity check plus capturing the reference before the async close
— it does not require a connection-state machine or backoff logic (C1, which was withdrawn as a
finding); those two concerns turned out to be independent, not something that needed to be
designed together.

**F3 — Minor, informational. Ping/idle-timeout margin is sound (confirmed, not a finding).**
`PING_TASK_FREQUENCY_MIN = 2` minutes against the class-level `@WebSocket(maxIdleTime = 7*60*1000)`
= 7-minute idle timeout gives a 3x ping-per-timeout margin (matches the code's own comment, "= 3
ping before timeout"). This was introduced deliberately in #20268 ("WebSocket keep alive for
Gen2+ devices staying always connected") and is sound as designed — recorded here for
completeness since it's directly relevant to "reliable connection handling," not because it's a
problem.

### Group E — Device Resolution & Cross-Cutting Resource Management

**E1 — Minor (design constraint). Pure IP-based device resolution, inconsistent with BLU's MAC-based routing.**
Both `Shelly2RpcSocket.onConnect()` (inbound socket → Thing) and `Shelly2ApiRpc.onConnect
(InetSocketAddress, boolean)` (RPC response routing) resolve the owning Thing via
`ShellyThingTable.getThing(InetSocketAddress)` / `findThing(InetSocketAddress)`
(`ShellyThingTable.java:79-100`) — an exact string match on `"ip:port"` then `"ip"` against a
`HashMap` populated from each Thing's **configured** IP. If a device's actual IP changes (DHCP
lease change) between the binding's last-known config and a subsequent inbound push or outbound
reconnect, resolution fails (`IllegalArgumentException` / socket closed with `SHUTDOWN`). Notably,
BLU event routing (`Shelly2RpcSocket.onMessage()`'s `NotifyEvent` handling) already routes by MAC
address (`thingTable.findThing(address)`, address derived from the BLU device's MAC) rather than
IP — so the codebase has a working precedent for identity-based (not just address-based)
resolution that native Gen2+ inbound/reconnect paths don't reuse. Fix: for the inbound path at
least, prefer resolving by device ID (`src` field in the RPC payload, which carries the device's
own `shelly...-xxxxxxxxxxxx` identifier) over/as a fallback to IP match, mirroring the BLU
pattern. Lower priority than Groups C/D since this requires an actual IP change to trigger, and
most deployments use DHCP reservations for IoT devices — but it's a real edge case with no
graceful recovery today.

**E2 — Confirmed clean (no finding). Shared WebSocketClient lifecycle.**
Both `WebSocketClient` instances — `shelly2api` (binding-wide, `ShellyHandlerFactory.java:87-94`,
started at `@Activate`/stopped at `@Deactivate`) and `shelly2servlet` (inbound listener,
`Shelly2EventServlet.java:63-85`, same start/stop pattern) — are OSGi-component-scoped
singletons, not duplicated per-Thing. No leak or duplication found at this level; recorded here
so the audit shows what was checked and passed, not only problems.

**E3 — Out of scope (decision, 2026-07-28). No global cap on concurrent inbound connections.**
The shared `webSocketClient` used by `Shelly2EventServlet` doesn't appear to enforce a maximum
concurrent-session count anywhere in the reviewed code. Originally flagged alongside D1, but a
connection cap is a rate-limiting/protection mechanism of the same kind explicitly ruled out of
scope for the binding (see D1) — network-level protection against a misbehaving/hostile network
is the administrator's responsibility, not the binding's. Recorded here only so it isn't
rediscovered and re-proposed later without context.

**E4 — Informational (not a finding). BLU's "connection" is logical/state-based, not a socket.**
Added per user clarification, 2026-07-28 (see Scope note above). `ShellyThingTable` registration
(known MAC → Thing) plus the device identity embedded in each inbound BTHome
advertisement/`NotifyEvent` together form the accept/route decision for BLU traffic — there's no
persistent connection object to leak or clean up, so none of the resource-lifecycle concerns in
Groups C/D/F apply to BLU in the usual sense. Worth stating explicitly so a reader doesn't wonder
why BLU is absent from the socket-lifecycle findings above: it's absent because the mechanism is
structurally different, not because it was skipped.

### Group G — Scheduler/Threading Model (HTTP calls, polling, watchdog, and reconnect all share one pool)

Added 2026-07-28 after a user question about synchronous HTTP calls and thread blocking, extended
per a follow-up instruction to also account for the watchdog/restart-timer mechanism, not just
explicit Thing initialize/dispose.

**G1 — Major. Blocking HTTP calls run on openHAB's shared, instance-wide `scheduler` pool — the
same pool that also drives per-Thing watchdog/reconnect processing — with no isolation between
devices or bindings.**
Chain of verified facts (all confirmed in this pass, not carried over from an earlier claim):
- `ShellyHttpClient.innerRequest()` (`ShellyHttpClient.java:161-230`) issues `request.send()` —
  Jetty's **synchronous, blocking** send (no listener/`CompletableFuture` passed) — with a
  per-attempt timeout of `SHELLY_API_TIMEOUT_MS` = 10000ms (`ShellyBindingConstants.java:323`).
  `httpRequest()` (GET, status polling) retries this up to 3 times (worst case ~30s blocked);
  `httpPost()` (RPC commands) does it once (worst case ~10s blocked) — see B2.
- `ShellyBaseHandler.refreshStatus()` (`:605-656`) is the single per-Thing task that (a) polls
  status via `api.getStatus()` (which, for Gen2+, internally calls into `Shelly2ApiRpc` and can
  trigger `reconnect()`/blocking HTTP calls), (b) checks `isWatchdogExpired()` and drives the
  online/offline transition, and (c) calls `restartWatchdog()` on success. It is registered via
  `scheduler.scheduleWithFixedDelay(this::refreshStatus, 2, UPDATE_STATUS_INTERVAL_SECONDS,
  TimeUnit.SECONDS)` (`:1270`). The watchdog is not a separate timer/thread — `watchdog` is a
  plain `volatile double` timestamp field (`:132`) evaluated inline inside this same scheduled
  call. So routine polling, watchdog staleness detection, online/offline transitions, and
  reconnect triggering are all one call chain, on one scheduled task, per Thing.
- `scheduler` is not a native per-device thread, and not even a per-binding pool: it's inherited
  unchanged from openHAB core's `BaseThingHandler` (`ShellyBaseHandler` doesn't override it) —
  `protected final ScheduledExecutorService scheduler = ThreadPoolManager.getScheduledPool
  ("thingHandler")`. `ThreadPoolManager.getScheduledPool()` hands out one pool per pool *name*,
  and `"thingHandler"` is the fixed name every binding's `BaseThingHandler` subclass uses by
  default across the entire openHAB instance — confirmed by reading the openHAB core sources
  (`org.openhab.core.thing`, `BaseThingHandler.java`; `org.openhab.core`,
  `ThreadPoolManager.java`). Default size is `DEFAULT_THREAD_POOL_SIZE = 5` (configurable via
  `org.openhab.threadpool:thingHandler` if the user sets it, but 5 out of the box).
Net effect: by default there are only 5 threads, shared by *every* Thing of *every binding*
running in that openHAB instance, to service all `scheduler.schedule*` work — not just Shelly's.
A blocking `request.send()` call inside `refreshStatus()` holds one of those 5 slots for up to
~10-30s. During exactly the scenario this whole audit is framed around (a Wi-Fi outage or
router hiccup affecting several Shelly devices at once), several Things' `refreshStatus()` calls
can be blocked in HTTP I/O concurrently, each holding a shared slot — delaying status
refresh/watchdog/reconnect processing not just for other Shelly devices but potentially for
Things belonging to *other* bindings that happen to get scheduled on the same pool, if the
outage-sized batch approaches or exceeds the 5-thread default. This is a design property of how
openHAB's default handler scheduling works (not unique to Shelly), but Shelly's specific pattern —
bundling polling + watchdog + reconnect into one blocking call chain per Thing — makes the
practical exposure larger than for a binding that only polls occasionally.
**Explicitly out of scope for the fix direction (per user constraint, 2026-07-28): this is not a
case for queuing commands and replaying them later.** The failure mode here is about a blocking
*call* stalling a shared thread pool during the call itself, not about a device being unreachable
for an extended period — the fix targets thread occupancy, not delivery guarantees. Realistic fix
directions: (a) switch `request.send()` to Jetty's non-blocking async form
(`request.send(listener)` / a `CompletableFuture`-based wrapper) so the scheduler thread is
released immediately after issuing the request instead of parked for the round-trip; (b) move
blocking HTTP I/O onto a separate, Shelly-owned bounded executor (e.g. via
`ThreadPoolManager.getPool("shellyHttp")`) instead of the shared core `"thingHandler"` pool, so a
slow/unresponsive Shelly device can't starve other Things' scheduled work; (c) as a smaller
interim step, keep `refreshStatus()` on the shared pool but make it hand off the actual HTTP call
to (b) and only rejoin the shared pool once the call returns. (a) and (b) are not mutually
exclusive — (b) alone would already contain the blast radius to Shelly's own pool.
This is cross-cutting (affects the whole HTTP call pattern, GET and POST, and the watchdog/
reconnect cycle built on top of it) rather than scoped to one code path like the other findings —
flagged here for discussion on scope/sequencing rather than assigned directly into the phase plan
below.

## Already Fixed / Confirmed Solid

- **Recovery after a WebSocket error waits for the regular poll, by design (2026-10-24):** a WS error sets the thing OFFLINE and recovery happens at the next `updateInterval` poll (up to 60s).
  Don't suggest an immediate re-poll after the error (e.g. `requestUpdates(1, false)` in `Shelly2ApiRpc.thingOffline()`): the user rejected it, because with dozens of things dropping together (host sleep, network blip) it adds a burst of re-init traffic.
  When analysing mass drops, first match the timestamps against `pmset -g log` sleep/wake events; a dev Mac on Wi-Fi/battery produces clustered `1006 EofException` drops on every DarkWake.

Connection handling in this area has had real, iterative hardening already — worth stating
explicitly so the audit doesn't read as "this code has never been looked at." Git history for
`Shelly2RpcSocket.java` alone shows:

| PR | What it fixed |
|---|---|
| #20069 | "Fix Shelly2RpcSocket concurrency issues" — introduced the current `synchronized(this)` guard pattern around session/queue/handler/pingTask state, plus split the inbound servlet path out (`Shelly2EventServlet.java` didn't exist before this PR). F2 above is a gap that survived this hardening pass, not evidence the pass didn't happen. |
| #20268 | "WebSocket keep alive for Gen2+ devices staying always connected" — added the `PingTask`/idle-timeout mechanism (see F3, confirmed sound). |
| #20396 | "Improve thread safety for ShellyHttpClient and binding/thing/api configuration management" — broader thread-safety pass across the HTTP client and config layer. |
| #20463 | "Do not create WebSocket for Gen2 battery devices" — the `alwaysOn` gate that prevents battery/sleepy devices from getting a persistent outbound socket at all; this is *why* the inbound/outbound split (Group C vs Group D) exists and is correctly enforced. |
| #20886 | "Fix BLU event reception after WiFi disconnect of gateway device" — a prior real-world reconnect/recovery bug fix, same problem family as F2. |

Also confirmed clean in this pass (not just absence of evidence — actively checked):
- **E2**: both `WebSocketClient` singletons (`shelly2api`, `shelly2servlet`) are OSGi-scoped,
  started/stopped correctly at bundle activate/deactivate, not duplicated per-Thing.
- **Double-close reentrancy**: the `cleanup()`-inside-`synchronized` pattern in `onClose()`/
  `onError()` (with the comment "this also prevents another socket closed issued by
  thingOffline()->api-close()->close()") correctly prevents a *same-session* double-close
  reentrancy loop — the gap found in F2 is specifically about *cross-session* (old vs. new)
  confusion, not a regression of this already-solved problem.
- **HTTP digest auth challenge-and-retry** (`Shelly2ApiRpc.apiRequest()`, the HTTP/RPC-over-POST
  path): correctly detects a 401, parses `WWW-Authenticate`, and retries once with credentials —
  works as intended for that specific path (A3 only flags that the *WebSocket* RPC path lacks
  the equivalent).
- **BLU MAC-based event routing**: a working, already-shipped example of identity-based (not
  address-based) device resolution that E1's proposed fix for native Gen2+ resolution can
  directly model itself on — this isn't a green-field design problem.
- **PM/idle-timeout margin** (F3): deliberately tuned, not accidental.
- **`sendQueue` cannot hold a command across multiple reconnect attempts** (checked 2026-07-28 in
  response to a user question about whether a command could sit queued for minutes waiting for a
  device to come back). `Shelly2RpcSocket.connect()` unconditionally calls `disconnect()` first
  ("for safety"), and `disconnect()` unconditionally calls `cleanup()`, which clears `sendQueue` —
  meaning every new connect attempt wipes the queue *before* it starts, not just on failure. A
  message queued by `sendMessage()` while disconnected can only be delivered if the *same*
  in-flight `connect()` call that queued it succeeds, a window bounded by the connect timeout
  (seconds), never spanning multiple reconnect attempts or minutes. The "queue a command for 10
  minutes" scenario doesn't occur in current code — this is already sound as designed, not a gap.

## Phase Plan (build/implementation roadmap)

Ordered by criticality × complexity × stability impact. Each phase is scoped to be a single PR.

**Phase 1 — Quick wins (low complexity, ship first)**
- A1: redact `Authorization` header in TRACE logging.
- B2: add an "outcome unconfirmed" diagnostic (log + counter) when a POST/RPC command's response
  is never received — no retry behavior change (see finding: blind retry risks double-executing
  a command, which is a correctness regression, not an improvement).
- D2: verify actual inbound idle-timeout behavior; fix if the 7-minute annotation is winning
  over the intended 10-second policy.
- Estimated complexity: low. Estimated stability impact: moderate — mainly a diagnostics/UX
  improvement now rather than the reliability fix originally claimed for this slot.

**Phase 2 — Outbound reconnect: session-tracking fix (low-moderate complexity, real correctness bug)**
- F2: fix the stale-session cleanup race — capture the session reference at the top of
  `onClose()`/`onError()` and only clear `this.session` if it's still the session being closed
  (identity check), instead of the current unconditional null-out. This is a concrete,
  demonstrable state-tracking bug during reconnect (not a hypothetical), and its symptom —
  a healthy connection incorrectly reported as disconnected, triggering an unnecessary extra
  reconnect and potentially flapping the Thing's online status — is the main near-term reliability
  payoff in this audit.
- B1: rewrite the GET retry condition with named booleans + test matrix (unrelated to F2
  mechanically, but small and in the same general area — bundle if convenient, split out
  otherwise).
- C2: bound `sendQueue` size (small addition, same code area as F2).
- Estimated complexity: low-moderate — this is a targeted identity-check fix, not a connection-
  state-machine rewrite (the originally proposed backoff/circuit-breaker work, C1, was withdrawn
  after the user pointed out actual reconnect behavior is already throttled by the existing
  3-retry cap and the ~60s status-refresh cycle — there's no hammering scenario to design around).
  Estimated stability impact: moderate — fixes a real but narrow false-flapping bug, not the
  broader "connection storm" scenario originally claimed for this phase.

**Phase 3 — TLS/WSS support (high complexity, critical compatibility fix)**
- F1: add `wss://`/`https://` support end to end — device API base URL scheme selection,
  `SslContextFactory`-based TLS for `Shelly2RpcSocket`'s `WebSocketClient`, a workable
  certificate-trust model for device-generated (non-CA) certs, and an `https://` variant of the
  callback URL registered via `WSSetConfig` once openHAB's own HTTP service is TLS-enabled.
  Sequenced after Phase 2 mainly so the F2 session-tracking fix lands on a clean base first —
  but this is the highest-*criticality* single item in the audit (a hard compatibility break
  against a real, already-released device setting,
  `enhanced_security`), so it should not slip indefinitely behind lower-severity phases; splitting
  further (e.g. HTTP-side `https://`/redirect support shipping ahead of the WSS piece) is
  reasonable if the full scope proves too large for one PR.
- Estimated complexity: high (certificate trust model is the open design question). Estimated
  stability impact: critical but narrow — affects only devices with `enhanced_security` enabled
  today, growing over time as that setting's adoption increases.

**Phase 4 — Inbound endpoint hardening (low complexity, mostly hypothetical today)**
- D1: reject-before-handshake for unknown source IPs — a resource-hygiene fix, not a security
  control. No rate limiter, no shared-secret/token provisioning, no connection cap (E3) — all
  explicitly out of scope per the 2026-07-28 decision that network-level protection is the
  administrator's responsibility, not the binding's. If stronger inbound authentication is ever
  warranted, it should be client-certificate/mTLS validation alongside Phase 3 (F1), not a
  bespoke mechanism built here.
- E1: prefer device-ID-based resolution (from RPC payload `src`) over pure IP match for inbound
  connections, as a fallback when IP lookup fails — mirrors the existing BLU MAC-routing pattern.
- Estimated complexity: low (D1 is now a small, self-contained change with no auth/rate-limiting
  scope). Estimated stability impact: low under the default trusted-LAN deployment assumption —
  this phase is lower urgency than its position in the list might suggest and could reasonably
  move later.

**Phase 5 — Polish / diagnostics (low risk, low urgency, batch together)**
- A2: Digest `nc` correctness.
- A3: WS-path auth-challenge retry (or explicit documented ordering assumption if not fixed).
- C3: remove dead `PingTask` synchronization.
- C4: confirm/document Jetty `connect()` non-blocking assumption.
- D3: inbound error diagnostic counter.
- B3: confirm `timeoutErrors`/`timeoutsRecovered` are actually surfaced; wire up or remove.
- Estimated complexity: low each, batchable into one PR since none are interdependent.

**Not yet phased — needs scoping discussion first**
- G1: blocking HTTP calls on the shared `"thingHandler"` scheduler pool. Deliberately not
  assigned to a phase: it's cross-cutting (touches the core HTTP call pattern used by both GET
  and POST, and the watchdog/reconnect cycle built on it) rather than scoped to one code path like
  everything else above, and the right fix boundary (async send vs. a dedicated executor vs. both)
  is a design choice worth agreeing on before committing to a PR shape. Candidate for its own
  phase once scoped, likely sequenced after Phase 2 (F2) so reconnect-state tracking is already
  solid before changing how the calls that drive it are dispatched.

## Notes for the discussion-format GitHub issue

Keep the public issue high-level: name the four areas (HTTP auth, HTTP retry, outbound WS,
inbound WS) and the phase count/ordering rationale, without the specific line numbers, exact
boolean expressions, or field names above. Do not mention the TRACE-log credential detail (A1)
in explicit "credentials get logged" terms in a public issue before it's fixed — described in
general terms only ("verbose logging could include sensitive auth data") is fine; posting the
exact log statement/line before a fix ships is not. Structure per user instruction: issue must
open with "Scope and Objectives".

- **WebSocket 1006 / EofException after a Wi-Fi roam is expected (2026-10-24).** An ESP32 Shelly that roams does a full reconnect: the AP logs `UBNT_ROAM … disassoc` and the UDM logs a `DHCPDISCOVER` for that MAC in the same second. The device's IP stack restarts and drops every TCP socket, so the binding sees an `API Timeout` on in-flight requests and then 1006 when it next touches the dead socket. Recovery on the next regular poll is correct. Before you suspect the binding, correlate the offline times with AP roam and DHCP events (commands in the `mmi-home-infra` skill, `iot.md`).
