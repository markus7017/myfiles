# X-Sense: Sequential 4-PR Landing Plan

<!-- KEYWORDS: PR split, phased contribution, PR1, PR2, PR3, PR4, xsense-pr1, xsense-pr2, xsense-pr3, xsense-pr4, sequential PR, tracking issue, basic extended full -->

Durable record of the plan to land `xsense_beta` (12 commits, ~6600 loc) as 4 sequential PRs
against `openhab/openhab-addons:main` instead of one oversized PR. General pattern documented in
`oh-generic/references/git-workflow.md § Large Contributions — Sequential Multi-PR Split`; this
file is the X-Sense-specific instance plus a live status tracker — **update the Status table below
as each PR is opened/reviewed/merged.**

`xsense_beta` remains the all-in integration branch throughout. Only one `xsense-pr*` branch is
open as a PR at a time. Fork remote: `markus7017/openhab-addons` (origin push URL); upstream:
`openhab/openhab-addons` (origin fetch URL).

## Status

| PR | Branch | Commits | Scope | LOC | Status |
|---|---|---|---|---|---|
| PR1 | `xsense-pr1` | 1-6 | Basic: Cognito SRP auth, REST client, account bridge, home/station/basic-sensor thing types, discovery | 4176 | Branch pushed to fork (`b5d134486a`); not yet opened as a GitHub PR — user opens manually, review not yet requested |
| PR2 | `xsense-pr2` | 7 | Extended: security-accessory thing types (door/window, motion, strobe/siren, thermo-hygro, keypad) — state-reporting only, no control | 421 | Not started — waiting on PR1 merge |
| PR3 | `xsense-pr3` | 8-10 | Extended: AWS SigV4 signer + device-shadow infra, arm/disarm, mute/muteAll | 1366 | Not started — waiting on PR2 merge |
| PR4 | `xsense-pr4` | 11-12 | Full: X-Sense Manager web view, DEVELOPER.md | 655 | Not started — waiting on PR3 merge |

Backup tag `backup/xsense_beta-pre-pr-split` set at `b471f116e4` (local only, not pushed) before
`xsense-pr1` was cut.

## Commit boundaries (oldest-first SHAs as of the 2026-07-13 reorg)

1. `6a3c5f05c8` skeleton + Cognito SRP auth (727 loc)
2. `68f75f8b56` cloud API DTOs + REST client (817 loc)
3. `066d2d9a23` account bridge handler + config (694 loc)
4. `c3676e9386` hierarchy path + channel label + channel-state helpers (537 loc)
5. `02656b2b07` home/station/sensor thing types (998 loc)
6. `b5d134486a` discovery service (403 loc) — **PR1 tip**
7. `f55d355640` security-accessory thing types (421 loc) — **PR2 tip**
8. `5f72b2b171` SigV4 signer + shadow request builders (601 loc)
9. `d626274964` arm/disarm wiring (398 loc)
10. `b050aca0fb` mute/muteAll cloud control (367 loc) — **PR3 tip**
11. `210bc7601f` X-Sense Manager web view (399 loc)
12. `b471f116e4` DEVELOPER.md (256 loc) — **PR4 tip = xsense_beta tip**

Note: these SHAs only apply to PR1 (still cut directly from `xsense_beta`). PR2-4's actual branch
tips will have **new SHAs** after each `git rebase --onto main <old-boundary-sha> xsense_beta`
following a merge — locate the new tip by commit message (`git log --oneline main..xsense_beta`),
not by the SHA listed here.

Why these boundaries: "basic" (PR1) needs auth + REST client + account handler + thing types +
discovery all together to be genuinely functional — can't split further without landing something
inert. PR2 is deliberately small, separating the declarative thing-type addition (XML/i18n-heavy)
from the crypto/control wiring in PR3 (SigV4 + shadow requests). Commit 7 (security-accessory
thing types) is confirmed self-contained/state-reporting on its own; commit 8 (SigV4 + shadow
builders) is pure infrastructure with no wiring until commits 9-10 consume it.

## Mechanics (already executed for PR1; repeat per PR)

1. Cut branch at the boundary commit: `git branch xsense-prN <boundary-sha>`, push to fork.
2. Open PR against `openhab/openhab-addons:main`, noting it's part N/4 of a phased contribution,
   linking a tracking issue enumerating all 4 PRs (create the tracking issue before opening PR1
   if not already done).
3. After merge: `git rebase --onto main <old-boundary-sha> xsense_beta` — replays the remaining
   commits onto the new `main`, picking up any review-driven edits from the merged PR for free.
4. Cut the next `xsense-prN+1` branch from the rebased `xsense_beta` at the new SHA of the next
   boundary commit.
5. Full CI (`mvn clean install -pl :org.openhab.binding.xsense`) was pre-verified clean at all 4
   original boundary tips before PR1 was cut — re-verify after each rebase in case a reviewer's
   changes shifted something.
6. After PR4 merges, `xsense_beta` == `main` for the binding subtree — delete the `xsense-pr*`
   branches and the backup tag.

## PR-creation conventions (per project preference)

Assign the user, label `work in progress` + `enhancement` at creation (see
`oh-generic/references/git-workflow.md § Label Workflow` for the full label lifecycle).
