<!-- KEYWORDS: DEV build, multi-version jars, legacy build, 5.4.0, 5.3.1, 5.2.6, 4.3, ohc.version, core availability, jfrog, Gson import range, bnd.importpackage, scratch worktree, package not install, karaf verify failure, Import-Package verify, jar naming per openHAB line -->

# DEV Builds for Several openHAB Lines

Binding-agnostic recipe for test jars that run on more than one openHAB runtime line.
Binding-specific legacy patches (e.g. reverting a Jakarta migration) live in the binding skill's `dev-builds.md`.
Naming, myfiles folder and `push.sh` hand-off → `binding-lifecycle.md §6`.

## Lines

Since 2026-12-29 `main` is 5.4.0-SNAPSHOT; 5.3 lives in the upstream branch `5.3.x` (5.3.1-SNAPSHOT), 5.2 in `5.2.x` (5.2.6-SNAPSHOT).
**Default jar set: 5.4.0 + 5.2.6.** 5.3.1 and 4.x jars only on explicit request (user decision 2026-12-29).
A DEV build ships one jar per runtime line the users run, built from the same branch tip.

| Line  | `<ver>` in the jar name | `-Dohc.version`                                                              |
|-------|-------------------------|------------------------------------------------------------------------------|
| 5.4   | `5.4.0`                 | none (main default)                                                          |
| 5.3.x | `5.3.1`                 | `5.3.1-SNAPSHOT`; until core publishes it (404 on jfrog, 2026-12-29) `5.3.0` |
| 5.2.x | `5.2.6`                 | `5.2.6-SNAPSHOT`                                                             |
| 4.3.x | `4.3.12`                | `4.3.11` (Java 17)                                                           |

- Label jars in posts by the openHAB version they run on: the `5.4.0` jar as "openHAB 5.3.x / 5.4 snapshot", the `5.2.6` jar as "openHAB 5.2.x" only; never offer the 5.2.6 jar for 5.3 (user correction 2026-12-29).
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

Build the branch tip as-is with `-Dohc.version` from the table and the Gson flag, so the core `Import-Package` ranges start at 5.3.
When a 5.4-only core API appears (check `git log origin/5.3.x..origin/main -- bundles/<bundle>` and compile errors), patch it in the worktree and record the step in the binding's `dev-builds.md`.
Bugfixes for 5.3.x are cherry-picked by the maintainers; mark backport candidates in the PR body (*Backport assessment*).

## 4.3.x

OH 4 runs on Java 17: build with `JAVA_HOME=<jdk17> mvn clean install -pl :<module> -Pj17 -Dohc.version=4.3.11 -DskipTests` (`4.3.0` is too old).
On the Mac use `/opt/homebrew/opt/openjdk@17`, not `/usr/libexec/java_home -v 17` (returns JDK 24).
Check the class major version is 61: `unzip -p <jar> <some>.class | head -c 8 | xxd`, byte 7 = `0x3d`.

## Verify (every jar)

```bash
unzip -p <jar> META-INF/MANIFEST.MF | tr -d '\r\n ' | grep -oE 'com.google.gson[a-z.]*;version="[^"]*"'
unzip -p <jar> META-INF/MANIFEST.MF | tr -d '\r\n ' | grep -oE '(jakarta|javax)\.servlet[^,]*|org.eclipse.jetty.client[^,]*'
```

The Gson ranges must not show `2.14`.
Jars for 5.2.x and 4.3 must show `javax.servlet` and Jetty `[9.4,10)` (if the bundle uses them); 5.4 and 5.3.x jars show `jakarta.servlet`, and the core imports of a 5.3.x jar start at `5.3`.

## Cleanup

`git worktree remove --force $SP/wt`.
