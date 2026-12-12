# Security Review

<!-- KEYWORDS: security review, vulnerability, CVE, SH-01, Shelly Manager authentication, CSRF, XSS, SSRF, whiteboard servlet, implicitUserRole, SECURITY.md, Jetty 9.4 -->

Full report: `~/Dev/openhab-5.3/security-review-shelly.md` (2026-10-30, static review, outside git). It holds each finding's file:line detail, the CVE table and an eight-PR plan with linked findings. Read it before working on any SH finding instead of re-deriving it.

## Disclosure

Keep binding findings out of public issues. The user decided on 2026-10-30 to report only what belongs to openHAB core, which is [openhab-core#5932](https://github.com/openhab/openhab-core/issues/5932): whiteboard servlets outside API security, and Jetty 9.4 end-of-life. Most High findings are unpatched and reachable anonymously, so a public description would hand out the attack. Don't describe the attack in PR bodies either; describe the user-visible change.

Before filing any vulnerability publicly elsewhere, check the project's security policy. openHAB's asks for private reports to security@openhab.org, and private vulnerability reporting is enabled on both repos.

## Where the weak spot is

Outbound protocol code held up: digest has no downgrade, parsers are bounds-checked, secrets are masked. Unauthenticated inbound input is the weak area: Shelly Manager servlet, Gen1 event and CoIoT receivers, mDNS.

`ShellyManagerServlet` is anonymous because `AuthFilter` only sees JAX-RS resources, and `AuthenticationHandler` only runs through `OpenHABHttpContext`, which it doesn't select. `implicitUserRole` doesn't help.

## Rules for new code

These follow from the findings, so apply them on any branch touching the area:

- **Treat mDNS as a hint.** Anyone on the LAN can announce a name. Confirm device identity (device ID or MAC) at the new address before moving a thing, because moving it sends its credentials there (SH-05, blocks the `shelly_dyniprestart` PR).
- **Don't add state changes on GET in the Manager.** A web page in the admin's browser could trigger them (SH-01).
- **Escape device strings in Manager output.** Device names are attacker-controllable (SH-07, SH-08).
- **Never fetch a caller-supplied URL** without an allow-list, and validate and request with the same parsed URI (SH-03, CVE-2025-11143).

## PR order

SH-05 is fixed on `shelly_dyniprestart` (2026-10-30): MAC check at the new address before a move. It stops stale announcements and naive spoofing, not a device faking its MAC, because `/shelly` is unauthenticated. Next SH-02, SH-03 and SH-04 as a small PR, then Manager authentication with SH-01 and SH-17, then escaping. The report has the rest. SH-21 needs a thread dump first.
