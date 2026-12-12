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

3. **Load** the profile file and `openhab-base.md` + `binding-ci-checks.md` + `mechanical-checks.md`.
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
| `openhab-base.md` | Core OH binding review rules (applies to all profiles) |
| `binding-ci-checks.md` | CI/build quality checks |
| `mechanical-checks.md` | Runnable check battery — commands, not judgement calls |
| `binding-small.md` | Small PR review profile |
| `binding-standard.md` | Standard PR review profile |
| `binding-large.md` | Large PR review profile (phased) |
| `binding-premerge.md` | Pre-merge gate checklist |
| `self-review.md` | Reviewing your own PR — author-bias countermeasures |
| `binding-interactive-merge.md` | Step-by-step interactive fix workflow |
| `review_results.md` | Output template — used for large reviews or when a file is requested; otherwise report the same content to the console |
