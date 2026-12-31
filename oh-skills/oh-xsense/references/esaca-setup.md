<!-- KEYWORDS: ESACA, sandbox, x-sense-iot.com, cognito-idp, amazonaws, mqttRegion, shadow REST, AWS IoT WSS, mqttServer, egress -->

# ESACA Sandbox Setup — X-Sense Binding

Generic sandbox setup (paths, Maven, GitHub, `gh`, redaction, MCP pitfalls) → `oh-generic/references/esaca-setup.md`.
This file only lists what the X-Sense binding needs on top.
Verified on 2026-12-30.

## Paths

| Item            | Sandbox                                                                                       |
|-----------------|-----------------------------------------------------------------------------------------------|
| Bundle          | `bundles/org.openhab.binding.xsense`, only on `xsense_beta` / `xsense-pr1`, not `main`        |
| Build           | `./mvnw ... -pl :org.openhab.binding.xsense` from the repo root                               |
| Test-build JARs | `/home/esaca/workspace/myfiles/xsense/`, then `cd /home/esaca/workspace/myfiles && ./push.sh` |

The worktrees `xsb`/`xs1` in `git worktree list` belong to Mac sessions; check the branch out in the main repo or create a fresh worktree in the session's scratchpad.

## Egress Rules

| Rule                                | Purpose                                                                        |
|-------------------------------------|--------------------------------------------------------------------------------|
| `https *.x-sense-iot.com`           | REST API `api.x-sense-iot.com/app`, shadow REST `{mqttRegion}.x-sense-iot.com` |
| `https cognito-idp.*.amazonaws.com` | Cognito SRP login                                                              |

A bare `GET https://api.x-sense-iot.com/` answers 403 and `cognito-idp` answers 400; both are the servers' own responses, not the proxy.
The X-Sense account credentials are thing configuration, not a proxy credential: no ESACA credential is needed.

## Not Covered Yet

- The live-update phase connects to `wss://{mqttServer}/mqtt` (per-house value from bizCode 102007).
  Check the real host of `mqttServer` before that work and add a rule if it is outside `*.x-sense-iot.com` (e.g. an AWS IoT `*.iot.*.amazonaws.com` endpoint).
- Local MQTT (`local-mqtt.md`) needs a LAN broker that the sandbox cannot reach: test it on the Mac.
