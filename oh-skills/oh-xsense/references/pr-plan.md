# X-Sense: Sequential 4-PR Landing Plan

<!-- KEYWORDS: PR split, phased contribution, PR1, PR2, PR3, PR4, xsense-pr1, xsense-pr2, xsense-pr3, xsense-pr4, sequential PR, tracking issue, SirDocBrown, live states -->

Plan to land `xsense_beta` as 4 sequential PRs against `openhab/openhab-addons:main`.
General pattern: `oh-generic/references/git-history.md §Large Contributions — Sequential Multi-PR Split`.
Update the Status table as each PR is opened/reviewed/merged.
`xsense_beta` stays the all-in integration branch; only one `xsense-pr*` branch is open as a PR at a time.
Fork: `markus7017/openhab-addons`; upstream: `openhab/openhab-addons`. Tracking issue #21166.

## Status (2026-12-30)

| PR | Branch | Scope | Status |
|---|---|---|---|
| PR1 | `xsense-pr1` | SRP auth, REST client, account/home/station bridges, smoke + water things, discovery, README; channel `info#path` only | Open as [#23104](https://github.com/openhab/openhab-addons/pull/23104) (2026-12-29, `new binding` + `work in progress`), on 5.4 `main`, pushed; includes SirDocBrown's cloud response validation (#25) and the Inbox label fix. Test jar `myfiles/xsense/org.openhab.binding.xsense-5.4.0-SNAPSHOT-pr1.jar` (also builds on 5.3). SirDocBrown (#21166, fork with shadow-based live states) is addressed in the PR body: contributions go against `xsense-pr1` (review findings) or `xsense_beta` |
| PR2 | `xsense-pr2` | CO/smokeco/heat/thermohygro + security accessories (door, motion, strobe, keypad, listener, driveway, mailbox), state-reporting only | Not cut, waits for PR1 |
| PR3 | `xsense-pr3` | SigV4 signer + shadow requests, live sensor states (fork PR #26), arm/disarm (`security#safeMode`), mute/muteAll (`control#mute`, `control#muteAll`) | Not cut, waits for PR2 |
| PR4 | `xsense-pr4` | X-Sense Manager (jakarta servlet, same-origin POST check), DEVELOPER.md | Not cut, waits for PR3 |

`xsense_beta` = PR1 + follow-up commits on 5.4 `main`, pushed to the fork 2026-12-30.
Thing XML is split into `account.xml`/`home.xml`/`station.xml`/`sensors.xml` + `channels.xml` on both branches.
Live states came to `xsense_beta` with fork PR #26 (shadow polling); they need the SigV4 signer, so they land with PR3 or later.
GitHub squash merges set the contributor's noreply address as author: set author = sign-off before the commit goes upstream (DCO), currently needed for "Add live sensor states (#26)".
PR2-4 scope above is the intended cut; the exact boundaries must be re-derived from `git log --oneline main..xsense_beta` after the rebase.

## Mechanics (repeat per PR)

1. Cut the branch at the boundary commit (`git branch xsense-prN <sha>`), push to the fork.
2. Open the PR against `main` as "part N/4", linking #21166.
3. After merge: `git rebase --onto main <old-boundary-sha> xsense_beta`, then locate the next boundary by commit message, not by an old SHA.
4. Run full CI (`mvn clean install -pl :org.openhab.binding.xsense`) at each boundary tip after every rebase.
5. After PR4 merges, delete the `xsense-pr*` branches and backup tags (`backup/xsense_beta-pre-pr-split` at `b471f116e4`, local only).

Why these boundaries: PR1 needs auth + REST + account handler + thing types + discovery together to be functional; PR2 separates the XML/i18n-heavy thing types from the crypto/control wiring in PR3.

## PR-creation conventions (per project preference)

Assign the user, label `work in progress` + `enhancement` at creation (see
`oh-generic/references/git-workflow.md § Label Workflow` for the full label lifecycle).

## PR2 planning

User decision 2026-12-30: combining cloud and local SBS50 MQTT is part of PR2 planning (`local-mqtt.md`).
Proposed: cloud for inventory, MQTT optional for the same things; test on hardware first (offline behaviour, cloud and local in parallel).
User decision 2026-12-30: the binding opens its own MQTT connection (`MqttBrokerConnection`, as in meross, dreame, bmwcardata), no dependency on the MQTT binding.
PR2 scope is defined in openhab-addons#23135 (X-Sense Level 2 Features). Not in scope: WiFi-only devices (#23133), SBS10 (#23134), both not being implemented for now.
Collaboration: SirDocBrown opens PRs against markus7017/openhab-addons `xsense_beta`, markus7017 merges.
Broker setup by the binding (cloud write to `2nd_haparam`): potential feature only, opinions asked (convenience vs security).
A second X-Sense account is mandatory, word it that way (user, 2026-12-30).
PR1 has only the `info#path` channel, no measured values. PR2 proposal in #23135: live values for smoke/water (~1800 LoC, in beta), CO/heat (~200), SWS0A (~50).
Local-only (MQTT without cloud) looks possible but untested; no water sensors, arm/disarm or account names.
PR limit (user): below 1500 lines. Order (2026-12-30): PR2 local MQTT smoke alarm/status, PR3 cloud states + alarms incl. water, PR4 battery/signal, CO, heat, SWS0A, accessories, PR5 mute, arm/disarm, self test, temperature; later cloud push, status page.
