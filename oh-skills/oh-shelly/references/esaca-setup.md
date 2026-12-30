<!-- KEYWORDS: ESACA, sandbox, shelly-api-docs MCP, mcp.shelly.link, shelly.cloud, kb.shelly.cloud, LAN rule, CoIoT, CoAP 5683, mDNS 5353, device access, community.openhab.org, topic 56862, myfiles jar publish -->

# ESACA Sandbox Setup — Shelly Binding

Generic sandbox setup (paths, Maven, GitHub, `gh`, redaction, MCP pitfalls) → `oh-generic/references/esaca-setup.md`.
This file only lists what the Shelly binding needs on top.
Verified on 2026-12-30.

## Paths

| Item            | Sandbox                                                                                       |
|-----------------|-----------------------------------------------------------------------------------------------|
| Bundle          | `/home/esaca/workspace/oh/git/openhab-addons/bundles/org.openhab.binding.shelly`              |
| Build           | `./mvnw ... -pl :org.openhab.binding.shelly` from the repo root                               |
| Test-build JARs | `/home/esaca/workspace/myfiles/shelly/`, then `cd /home/esaca/workspace/myfiles && ./push.sh` |

## Egress Rules

| Rule                          | Purpose                                                |
|-------------------------------|--------------------------------------------------------|
| `https *.shelly.cloud`        | API docs, Shelly KB (`kb.shelly.cloud`), Shelly cloud  |
| `https *.mcp.shelly.link`     | `shelly-api-docs` MCP server; the rule must allow POST |
| `https community.openhab.org` | posting to the Shelly forum thread (optional)          |

## Shelly API Docs MCP

Registered only for the sandbox project `/home/esaca/workspace/oh` (project-local, on purpose not user-wide):

```bash
claude mcp add --transport http shelly-api-docs https://shelly-api-docs.mcp.shelly.link/mcp
```

The server needs no authentication and has no OAuth endpoints.
Tools: `search_docs`, `search_changelog`, `get_document`, `get_api_method`, `get_script_api`, `list_devices`, `list_methods`, `get_example`.
If the session only offers `mcp__shelly-api-docs__authenticate`, do not start the OAuth flow: remove the `shelly-api-docs` key from `~/.claude/mcp-needs-auth-cache.json` and reconnect via `/mcp`.
Health check without Claude Code: POST a JSON-RPC `initialize` with `curl`; it answers 200 with `serverInfo.name = shelly-api-docs`.

## Community Forum

community.openhab.org is authenticated through the proxy as the user: `POST /posts.json {"topic_id":56862,"raw":...}` posts directly, no API key header needed (2026-12-12).
Topic 56862 is the public "Shelly Binding" thread; topic 169418 ("RE: Shelly Binding") is a private message with scheuerer, and posting there by mistake hid the camera posts from the community.
Before posting, check that `GET /t/<id>.json` returns `archetype: regular`, not `private_message`.

## Real Devices

Still open as of 2026-12-30: LAN devices are blocked (`http://192.168.1.1` → "blocked by egress").

- Gen2+ RPC over HTTP and WebSocket (port 80) needs an access rule for the device IPs or subnet.
- Gen1 CoIoT (UDP 5683) and mDNS discovery (UDP 5353) probably cannot pass the proxy, so test on the Mac.
- Device callbacks into openHAB (Gen2 outbound WebSocket, Gen1 action URLs) cannot reach a binding running in the sandbox.
