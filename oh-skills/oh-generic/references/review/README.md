# openHAB Binding Code Review — System Overview

## How to Start a Review

When the user says "review PR", "review branch", "code review", or similar:

1. **Detect PR size** — run `git diff <base>...HEAD --stat` (or against `upstream/main`).
2. **Select profile** based on size:

| Size | Criteria | Profile |
| ---- | -------- | ------- |
| Small | < 200 lines changed OR 1–4 files | `binding-small.md` |
| Standard | 200–800 lines OR 5–20 files | `binding-standard.md` |
| Large | > 800 lines OR > 20 files OR > 2 modules | `binding-large.md` |
| Pre-merge | User explicitly asks for pre-merge gate | `binding-premerge.md` |

**Reviewing your own branch before pushing, or before replying "changes applied" to a review round?**
Load `self-review.md` in addition to the size profile — author bias makes a different set of defects
invisible, and the size profiles don't account for it.

**Reviewing someone else's PR, or re-reviewing it?** Load `foreign.md` in addition to the size profile.

3. **Load** the profile file and `openhab-base.md` + `binding-ci-checks.md` + `mechanical-checks.md`.
   Add `patterns-state.md` (§14–§23) and/or `patterns-model.md` (§24–§32) when the diff touches event/poll paths, commands, units or requests (state) or registration, identity, decoding, derived state or null fallbacks (model); Standard and Large reviews load both.
4. **Run review** per the profile's angles.
5. **Report results** as a console summary (severity table + one block per finding, same content as the template in this directory) unless the user asked for a file, or the profile is Large — those default to writing `review_results.md` since the finding count and phase structure don't fit comfortably in one message.
6. **Enter interactive fix loop** via `binding-interactive-merge.md`, tracking finding status in-memory when no file was written.

---

## Severity Model

Every finding is tagged with one severity:

| Severity | Meaning | Must fix before merge? |
| -------- | ------- | ---------------------- |
| **BLOCKER** | Crash, data loss, security, broken channel, NPE on a reachable path | Yes |
| **MAJOR** | Logic error, wrong unit, missing null guard on common path, breaking change undocumented | Yes |
| **MINOR** | Correctness risk under unusual input, missing test for a fixed bug, stale comment | Strongly recommended |
| **NIT** | Style, name, trivial cleanup, no behavior impact | Optional |

**Interactive fix workflow:** always fix BLOCKERs and MAJORs interactively before moving to MINORs/NITs.
Present one finding at a time; wait for user confirmation before applying the fix.

---

## Files in This Directory

| File | Purpose |
| ---- | ------- |
| `README.md` | This file — entry point and dispatch |
| `openhab-base.md` | Core OH binding review rules §1–§13 (applies to all profiles) |
| `patterns-state.md` | Defect patterns §14–§23: push/poll/event paths, command×mode, overrides, units, requests, shared flags, automated-finding verification, event routing |
| `patterns-model.md` | Defect patterns §24–§32: variant registration, index mapping, capability lifecycle, vendor contract, decoding, derived-state ordering, acks, resets, null fallbacks |
| `binding-ci-checks.md` | CI/build quality checks |
| `mechanical-checks.md` | Runnable check battery — commands, not judgement calls |
| `binding-small.md` | Small PR review profile |
| `binding-standard.md` | Standard PR review profile |
| `binding-large.md` | Large PR review profile (phased) |
| `binding-premerge.md` | Pre-merge gate checklist |
| `self-review.md` | Reviewing your own PR — author-bias countermeasures |
| `foreign.md` | Reviewing and re-reviewing other people's PRs, comment and verdict rules |
| `binding-interactive-merge.md` | Step-by-step interactive fix workflow |
| `review_results.md` | Output template — used for large reviews or when a file is requested; otherwise report the same content to the console |

---

## Rule Index (§ → file)

| § | Topic | File |
| - | ----- | ---- |
| 1–7 | OSGi lifecycle, channel model, null safety, thread safety, network resilience, breaking-change detection, i18n | `openhab-base.md` |
| 8–9 | Channel creation audit, label/description quality | `openhab-base.md` |
| 10–13 | Markdown formatting, hardening requests, comment style, pre-push self-review (9 items) | `openhab-base.md` |
| 14 | Push-path partial payload (one-field `NotifyStatus`) | `patterns-state.md` |
| 15–17 | Sibling-path parity, command × mode matrix, override completeness | `patterns-state.md` |
| 18–19 | Numeric unit trace, outgoing request validity | `patterns-state.md` |
| 20 | Shared-flag regression / behaviour-change gate | `patterns-state.md` |
| 21 | Automated-finding verification (CONFIRMED vs PLAUSIBLE, reviewer history, SHA anchors) | `patterns-state.md` |
| 22–23 | Event vs poll cache coherence, component-addressed event routing | `patterns-state.md` |
| 24–25 | Variant registration matrix, list index vs component id | `patterns-model.md` |
| 26–27 | Capability lifecycle (stale dynamic channels), vendor doc vs captured sample | `patterns-model.md` |
| 28–29 | Deserialization/decoding contract, derived-state publication ordering | `patterns-model.md` |
| 30–32 | Command acknowledgement, resets vs Item state, nullable-conversion fallbacks | `patterns-model.md` |

Other review aids: `mechanical-checks.md` (runnable greps, §13 nullable defaults), `self-review.md` §7–§9 (resolved-thread verification, rebase noise), `binding-standard.md` Angle G (test fixture audit), `binding-large.md` Phase 2 (ultra review rounds).
