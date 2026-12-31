# New Binding (or Large Feature)

<!-- KEYWORDS: new binding, large feature, concept, approval before code, create_openhab_binding_skeleton.sh, skeleton, discovery mechanism decision, thing model, representation property, evidence checklist, questions to the user -->

Load with it: `topics/lifecycle.md`, `topics/channels.md`, `topics/null-safety.md`; `topics/external-data.md` for the protocol part.

## 1. Research

Answer from sources first: vendor documentation, captured samples, existing implementations, comparable bindings in the repo, open issues and PRs for the same device.
Then ask the user only what remains open: at most 5 questions, each with a recommendation.

## 2. Concept and Approval

Write one page and get the user's approval **before** writing code:

- supported devices, and what is deliberately left out
- connection: local or cloud, push or polling, authentication
- **discovery mechanism**: mDNS/UPnP, cloud account that lists devices, local scan, or none, with the reason. It decides whether a bridge/account level exists.
- thing model: bridge hierarchy, thing type ids, representation property, config parameters. Adding a bridge level later is a breaking change.
- channels with item type, unit and read/write
- PR split if more than about 1500 lines are expected (`git-history.md §Large Contributions`)
- what can be tested on real devices, and by whom

A later deviation from the concept goes back to the user.

## 3. Build

1. Run `create_openhab_binding_skeleton.sh <IdInCamelCase> "<Author Name>" <github-user>` from `bundles/`; check what it generated, including its version against `main` and the registration (`topics/build.md §Dependencies and Registration`).
2. Handlers work from `getConfigAs()` alone, so `.things` files work; discovery is an extra on top.
3. Build in the order connection → bridge → one thing type end to end → further types, each step building and tested (`git-history.md §Buildable Commit Series`).

## 4. Evidence Checklist

Go through it before the PR. Give the proof for each point (test, command output, file and line) or write "not checked"; a tick alone doesn't count.

1. Full build passes; no new compiler or static-analysis findings.
2. Things work through discovery and through a `.things` file.
3. A discovered Thing that already exists does not show up again in the Inbox.
4. Wrong credentials or host: `CONFIGURATION_ERROR` with a translated text, no retry loop.
5. Connection lost: `COMMUNICATION_ERROR`, children `BRIDGE_OFFLINE`, automatic recovery.
6. `dispose()` during a running request leaves no job, listener or connection.
7. Second `initialize()` and config change create no duplicates.
8. Missing, unknown and malformed fields don't break the update and don't write placeholder values.
9. `REFRESH` and all command types of each channel are handled.
10. Measured values have units; labels follow `review/openhab-base.md §9`.
11. No secrets in logs, properties or discovery results.
12. README: sections of the openHAB template, capitalized headings, every thing type, parameter and channel, plus a full example.
13. EN `.properties` regenerated; no other language touched.
14. Real-device test: which devices, and which were not available.
