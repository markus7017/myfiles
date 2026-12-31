# External Data, I/O and Caches

<!-- KEYWORDS: external API, malformed response, missing field, unknown enum value, charset, try-with-resources, InputStream, cache, ExpiringCache, failure caching, sentinel, URL encoding, untrusted input, timeout, secrets in logs, properties, toString, TLS verification, acknowledgement -->

## Reading Device and Cloud Data

- Missing or unknown values stay unknown: don't map them to `0`, `OFF` or the first enum constant.
- A field absent from one partial response does not prove that the device lacks the capability; don't remove channels because of it.
- Decide by error code, exception type or JSON field, never by matching message text.
- Keep supported older firmware and protocol variants working when a new one is added; switch on the reported capability, not on an assumed version.
- Acknowledge a message that would otherwise be redelivered only after it was processed or stored.
- Verify protocol assumptions against vendor documentation or a captured sample and name the source; don't implement from memory.
- State the charset for every byte/String conversion; use try-with-resources for streams, sockets and responses.
- Every request has a timeout.

## Caches

- Don't cache a failed or empty result as if it were data; keep the last good value or nothing.
- The key contains every input that changes the result (account, region, language).
- Invalidate on login, config change and reconnect.

## Secrets and Untrusted Input

- No credentials, tokens or keys in logs (`trace` included), exceptions, Thing properties, discovery results or `toString()`.
- Values from the network that end up in a URL, path, header or HTML are encoded or checked first; mDNS and UPnP data count as untrusted.
- No trust-all TLS by default. If a device needs it, limit it to that device and document it.
