<!-- KEYWORDS: thread safety, race, volatile, synchronized, ConcurrentHashMap, channelLock, scheduledUpdates, refreshSettings, editThing, updateThing, deadlock, lock order -->
# Thread-Safety Audit

Standing aspect of every full PR review.
Scope it to the code the PR touches plus the state that code shares; don't turn a bug-fix PR into a binding-wide concurrency rewrite.

## Threads that meet in a Shelly handler

| Thread                        | Enters via                                                     |
| ----------------------------- | -------------------------------------------------------------- |
| Command (framework)           | `handleCommand`, `requestUpdates`, `getProfile(true)`          |
| Status poll (scheduler)       | `refreshStatus`, `updateMeters`, `updateThingChannels`         |
| WebSocket / CoIoT / BLU event | `onNotifyStatus`, `onNotifyEvent`, Gen1 CoIoT updates          |
| Init / dispose                | `initializeThing`, `dispose`, profile re-init after reconnect  |

Any field written on one of these threads and read or written on another is in scope.

## Checklist

1. **Compound ops on plain fields.**
   `x++`, `x--`, `flag |= y`, check-then-act (`if (n > 0) n--`) are not atomic even with `volatile`.
   Put the read-modify-write into one small `synchronized` helper and mark the field `volatile` for lock-free readers.
   Example: `consumeScheduledUpdate()`/`requestUpdates()` around `scheduledUpdates`, `consumeRefreshSettings()` around `refreshSettings`.
2. **Read-then-clear flags.**
   A `finally { flag = false; }` after a long operation drops a request set by another thread in between.
   Snapshot and clear atomically before the work starts.
3. **Non-concurrent collections.**
   `HashMap`/`TreeMap` shared between command and status threads → `ConcurrentHashMap`; replace get-then-put with `putIfAbsent`/`computeIfAbsent`.
   Keep `TreeMap` only where ordering matters and access is single-threaded.
4. **Thing channel read-modify-write.**
   `getThing().getChannels()` → `editThing()` → `updateThing()` from two threads loses one side's channels.
   Guard add/remove/replace with the handler's `channelLock`, never with `this`.
5. **Lock order.**
   Framework `BaseThingHandler.updateThing`/`updateStatus` lock the handler (`this`), so the only allowed order is `channelLock` → `this`.
   Never call channel add/remove/replace while holding `this`; never do network I/O while holding any handler lock.
6. **Don't break existing synchronization.**
   Before changing a field's type or removing `synchronized`, grep every access (`synchronized (this)` in `restartWatchdog`, `ShellyThingTable` methods, `apiConfig` lock).
   Prefer adding a narrow lock over widening an existing one.
7. **Profile swaps.**
   `profile` is `volatile` and replaced wholesale on re-init; read it once into a local when a method uses it several times so it can't change mid-method.
   Mutating fields of the current profile from the status thread is an accepted pre-existing pattern (meters, relays); don't flag it unless the PR adds a new cross-thread writer.

8. **Guard validity ends at the lock boundary.**
   A check done under a lock (e.g. `isStaleSession`) doesn't protect a callback or side effect that runs after the lock is released, because a reconnect can install a new session in between and the callback then tears down the new one.
   For every guarded block, follow what happens *after* the `synchronized` exits; carry the identity (session/socket/generation) into the downstream call and re-validate it atomically where the state transition happens.
   Found by lsiepel on PR #20386 (2026-10-13): `Shelly2RpcSocket.onError/onClose` → `Shelly2ApiRpc.onError` → `setThingOfflineAndDisconnect`.
9. **Lifecycle flags must be rechecked after acquiring a lock.**
   Monitor acquisition is not interruptible, so a thread already blocked on a lock when `dispose()` runs still enters the critical section afterwards.
   Recheck `stopping` (or the equivalent) *inside* the lock before any I/O or re-initialization; checking only before the `synchronized` isn't enough.
   Found by lsiepel on PR #20386 (2026-10-13): `ShellyBaseHandler.initializeThing` waiting on `initLock` during dispose.
10. **Prove a new lock/guard with an interleaving test.**
    When a PR adds a lock or guard, ask "which thread can be waiting here, and what changed by the time it gets in?" and back the answer with a test that pauses one thread (latch) while the other runs dispose/reconnect.
    A green suite without such a test says nothing about the race.

## Reporting

Report each race as: shared state, the two threads, the interleaving that loses or corrupts data, and the minimal fix.
Severity: lost command/update or corrupted Thing → MAJOR; transient wrong value fixed by the next poll → MINOR.

## mDNS Discovery Thread as Handler Caller (2026-10-31, PR #21960)

Add the mDNS discovery thread to the caller list when a change calls handler methods from `createResult`. Core also calls `createResult` from `scan()` (Inbox scan, start of background discovery), so treat a call as "the device was listed", not as proof that it just woke up. A lock in the participant does not serialize with handler threads, because the status job and `setThingOfflineAndDisconnect` never take it; review the handler-side window instead. `refreshStatus()` consumes one `scheduledUpdates` in its `finally` even when no poll ran, so a request arriving during the skip branch or an in-flight poll is lost for an initialized sleeping Thing (the skip branch ignores a pending `refreshSettings`).
