<!-- KEYWORDS: DEV build, multi-version jars, legacy build, 5.4.0, 5.3.1, 5.2.6, 4.3, ohc.version, core availability, jfrog, Gson import range, bnd.importpackage, scratch worktree, package not install, karaf verify failure, Import-Package verify, jar naming per openHAB line -->

# DEV Builds for Several openHAB Lines

Binding-agnostic recipe for test jars that run on more than one openHAB runtime line.
Binding-specific legacy patches (e.g. reverting a Jakarta migration) live in the binding skill's `dev-builds.md`.
Naming, myfiles folder and `push.sh` hand-off → §Publish Test Jars below.

## Lines

Since 2026-12-29 `main` is 5.4.0-SNAPSHOT; 5.3 lives in the upstream branch `5.3.x` (5.3.1-SNAPSHOT), 5.2 in `5.2.x` (5.2.6-SNAPSHOT).
**Default jar set: 5.4.0 only**, the regular DEV build based on `main` (user decision 2027-01-01). Jars for 5.3.1, 5.2.x, 5.1 and 4.x are built only on explicit request of a tester or the user; the recipes below stay for that case.
Posts mention once that builds for older openHAB versions are provided on request, and offer no 5.2.x, 5.1 or 4.x link.

| Line  | `<ver>` in the jar name | `-Dohc.version`                                                              |
|-------|-------------------------|------------------------------------------------------------------------------|
| 5.4   | `5.4.0`                 | none (main default)                                                          |
| 5.3.x | `5.3.1`                 | `5.3.1-SNAPSHOT`; until core publishes it (404 on jfrog, 2026-12-29) `5.3.0` |
| 5.2.x | `5.2.6`                 | `5.2.6-SNAPSHOT`                                                             |
| 4.3.x | `4.3.12`                | `4.3.11` (Java 17)                                                           |

- Label the jar in posts by the openHAB version it runs on: the `5.4.0` jar as "openHAB 5.3.x / 5.4 snapshot". A jar built on request for 5.2.x is labeled "openHAB 5.2.x" only and is never offered for 5.3 (user correction 2026-12-29).
- Maven names the artifact after the tree version (`5.4.0-SNAPSHOT` on main), so rename the jar on copy.
- Remove jars of a line nobody runs any more, and a branch's jars/README once its PR is merged or closed.
- Check core availability first: `curl -s -o /dev/null -w '%{http_code}' https://openhab.jfrog.io/openhab/libs-snapshot/org/openhab/core/bom/org.openhab.core.bom.compile/<ver>/maven-metadata.xml`.

## Shared Setup

Never patch the working checkout: Eclipse auto-build races the Maven build there, and legacy patches must not reach a commit.

```bash
SP=<scratchpad>
git worktree add --detach $SP/wt <main|branch>     # from the repo root
cd $SP/wt
```

Only jars built for 5.2.x import Gson `[2.13,3)` (core ships Gson 2.13); a binding that is built for 5.4 only (X-Sense) gets a plain build without this flag (user 2026-12-31).
Gson comes from the core BOM, so `-Dgson.version` has no effect: relax the import through `bnd.importpackage` and keep the module's own entries, because the CLI property replaces them:

```
'-Dbnd.importpackage=<module entries>,com.google.gson.*;version="[2.13,3)"'
```

- Run one build at a time: a second `mvn clean` on the same `target/` corrupts the jar of a running build.
- A new core version's BOM must be downloaded once, so run its first build without `-o`.
- Legacy builds use `package`, not `install`: an installed legacy jar replaces the 5.4.0 snapshot artifact in the local repository.
- With a Karaf 4.5 parent the final `karaf-maven-plugin` verify step of a javax/Jetty 9 build fails; that is expected, the jar in `target/` is complete.
- Put build loops into a script file under `$SP` and run that; the Mac shell is bash 3.2, which rejects complex `$(...)` constructs.

## 5.3.x

Build the branch tip as-is with `-Dohc.version` from the table and without the Gson flag, so the core `Import-Package` ranges start at 5.3.
When a 5.4-only core API appears (check `git log origin/5.3.x..origin/main -- bundles/<bundle>` and compile errors), patch it in the worktree and record the step in the binding's `dev-builds.md`.
Bugfixes for 5.3.x are cherry-picked by the maintainers; mark backport candidates in the PR body (*Backport assessment*).

## 4.3.x

OH 4 runs on Java 17: build with `JAVA_HOME=<jdk17> mvn clean package -pl :<module> -Pj17 -Dohc.version=4.3.11 -DskipTests` (`4.3.0` is too old).
On the Mac use `/opt/homebrew/opt/openjdk@17`, not `/usr/libexec/java_home -v 17` (returns JDK 24).
Check the class major version is 61: `unzip -p <jar> <some>.class | head -c 8 | xxd`, byte 7 = `0x3d`.

## Verify (every jar)

```bash
unzip -p <jar> META-INF/MANIFEST.MF | tr -d '\r\n ' | grep -oE 'com.google.gson[a-z.]*;version="[^"]*"'
unzip -p <jar> META-INF/MANIFEST.MF | tr -d '\r\n ' | grep -oE '(jakarta|javax)\.servlet[^,]*|org.eclipse.jetty.client[^,]*'
```

The Gson ranges of a 5.2.x or 4.3 jar must not show `2.14`.
Jars for 5.2.x and 4.3 must show `javax.servlet` and Jetty `[9.4,10)` (if the bundle uses them); 5.4 and 5.3.x jars show `jakarta.servlet`, and the core imports of a 5.3.x jar start at `5.3`.

## Cleanup

`git worktree remove --force $SP/wt`.

## Publish Test Jars

Publish exactly the jar that passed build and review: rebase, review, build, then copy. Any later code change means a new jar, and test results count only for the build they were made with.

After a meaningful round of changes, copy the built JAR to a per-binding folder outside the repo
for manual testing on real hardware, named to distinguish builds:

```text
~/Dev/myfiles/<binding-short-name>/org.openhab.binding.<bindingId>-<ohVersion>-<buildLabel>.jar
```

**`buildLabel` comes from the branch name**, not a commit hash and not a timestamp: branches
follow the pattern `<bindingId>_<buildLabel>` (e.g. `shelly_extmeters`, `xsense_beta`), so the
label is the branch name with the `<bindingId>_` prefix stripped (`extmeters`, `beta`). Reuse the
same label across a whole branch's builds — it should read as a changelog entry per branch when
listing the directory, e.g. `org.openhab.binding.xsense-5.4.0-SNAPSHOT-beta.jar`. Only fall back to
an ad-hoc descriptive label (`initial`, `discovery2`) if the branch name doesn't follow that
pattern.

After copying the JAR, run `~/Dev/myfiles/push.sh` to commit and push the `myfiles` build-artifact
repo — this is the standard hand-off step so builds are available outside the dev machine, the
same as the existing shelly workflow. Check `git status --short` first to confirm only the
intended files are touched — `push.sh`'s `git stage *` is a shell glob and does **not** match
deleted files, so a removed file needs an explicit `git rm --cached <file>` first or the deletion
silently stays uncommitted.

**Two separate README files, do not conflate them:**

- `~/Dev/myfiles/<binding-short-name>/README-<buildLabel>.md` (HYPHEN) — a **plain snapshot copy**
  of the binding's real `README.md` at the time of that build (`cp README.md README-<buildLabel>.md`),
  co-located with the jar. It is not a changelog and gets no added content — it exists purely so an
  older build's docs stay retrievable after `README.md` is overwritten by a newer build's copy.
- `~/Dev/myfiles/<binding-short-name>/READMEbeta.md` (no hyphen) — a generic, timeless "how to
  install/update/troubleshoot a DEV build" guide, structured as: intro/disclaimer, supported
  versions & downloads table (one row per still-relevant openHAB version, pointing at the current
  jar), install/update/troubleshooting/logging/reporting sections. Keep build-specific narrative
  ("what changed in this build", issue numbers being fixed) **out** of this file — at most a short
  parenthetical next to the download link. A per-build changelog does not belong in either file;
  the commit message and the GitHub issue/PR comment are the record of what changed.

This workflow is binding-agnostic, not shelly-specific — first applied outside `shelly` on
2026-08-02 for `mqtt` (fix for #21210/#20288, branch `mqtt_fix_rollershutter_formatbeforepublish`,
buildLabel `fixrollershutter`). An initial pass got it wrong by adding a "what's in this build"
section directly into `READMEbeta.md` and skipping `README-<buildLabel>.md` entirely — corrected
by moving build-specific content out and adding the missing snapshot copy, per the rules above.
