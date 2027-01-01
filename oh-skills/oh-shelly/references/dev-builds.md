<!-- KEYWORDS: DEV build, regular build, legacy build, 5.4.0, 5.3.x, 5.3.1, 5.2.x, 5.2.6, 4.3.12, older runtime, Jakarta revert, Jetty 12, 77daae3b6a, patch_status.py, oldtags.sh, convert_v5_v4.sh, ohc.version, bnd.importpackage, Gson range, class major version 61, PR test jar for older OH, Shelly legacy patches -->

# DEV Builds — Shelly Specifics

Generic multi-line recipe (lines, `-Dohc.version`, Gson import range, worktree, `package` vs `install`, verify, 4.3 Java 17) → `oh-generic/references/dev-builds.md`.
This file holds only the Shelly naming and legacy patches. Legacy builds (5.3.1, 5.2.x, 5.1, 4.x) are made only on request, the default is the 5.4.0 jar (user 2027-01-01).

## Variants and naming

| Build             | Source                                | Jar in `~/Dev/myfiles/shelly/`                                   | README                    |
|-------------------|---------------------------------------|------------------------------------------------------------------|---------------------------|
| Regular DEV build | `main` fast-forwarded to `origin/main` | `org.openhab.binding.shelly-<ver>-SNAPSHOT.jar`                  | `README.md`               |
| PR / branch build | the branch tip                         | `org.openhab.binding.shelly-<ver>-SNAPSHOT-<buildname>.jar`      | `README-<buildname>.md`   |

Shelly entries for `bnd.importpackage`: `org.eclipse.jetty.websocket.server` (plus the generic Gson range).
`<buildname>` comes from the branch name (e.g. `fixalarm`), never from a commit hash.
Legacy extra steps: 5.2.x and 4.3.x need the patches below; 5.3.x none while main has no 5.4-only core API in the binding.
Publish with `cd ~/Dev/myfiles && ./push.sh`, running `git rm --cached` first on any file you deleted.

## 5.2.x (5.2.6)

In the worktree from `oh-generic/references/dev-builds.md §Shared Setup`:

1. **Revert the Jakarta EE 10 / Jetty 12 migration** (77daae3b6a, #20800), bundle part only:
   ```bash
   git diff 77daae3b6a 77daae3b6a^ -- bundles/org.openhab.binding.shelly > $SP/jk.patch
   git apply -3 $SP/jk.patch
   ```
   It touches pom.xml, ShellyApiResult, ShellyHttpClient, the event servlets/sockets, the Manager pages and 3 tests. On a branch that edited the same lines, resolve the `-3` conflicts by keeping the branch logic with the javax/Jetty 9 types.
   Branch code written against the Jetty 12 client after the migration isn't covered by the revert and fails with a missing `org.eclipse.jetty.client.ContentResponse`/`Request` (seen on `shelly_camera_pr2`, `Shelly2ApiRpc`, 2026-12-29). Switch those imports to `org.eclipse.jetty.client.api.*` and replace `request.headers(h -> h.add(name, value))` with `request.header(name, value)`.
   Save a branch's resolved legacy diff as `$SP/leg526.patch` and reuse it for its next legacy build instead of resolving the conflicts again.
   Since the Manager auth fix: keep the `org.openhab.core.io.rest.auth` dependency in pom.xml (drop only the Jetty ee10 one), keep `followRedirects(false)` in `ShellyManagerPage` with the Jetty 9 `request.header(...)`, and switch `ShellyManagerAuth` plus `ShellyManagerServletTest` from `jakarta.servlet`/`jakarta.ws` to `javax.*`. `ShellyManagerOtaPageTest` uses the Jetty 12 client API, so build with `-Dmaven.test.skip=true` instead of `-DskipTests`.
   Camera part 3: in `ShellyCameraStreamServlet` also switch `org.osgi.service.servlet.whiteboard.propertytypes` to `org.osgi.service.http.whiteboard.propertytypes`. Afterwards check that the DS descriptor in the jar still has the pattern `/shelly/camera/*`.
2. **Patch the 2-argument `updateStatus` overrides** (since #21904, 4783cad9cc). Core 5.2.x and 4.3 lack them:
   ```bash
   python3 ~/.claude/skills/oh-shelly/scripts/patch_status.py $SP/wt
   ```
   The script drops both `@Override`s in `ShellyBaseHandler` and calls the 3-argument `super.updateStatus`. The status variant passes detail `NONE`. The detail variant maps `CONFIGURATION_PENDING` (the only detail the binding passes) to `ONLINE` and everything else to `OFFLINE`, as core 5.3 does.
3. **Restore the old channel tag syntax** (#22152, 6ad0e03713). Core before 5.3.0.M6 only knows `<tag>` inside `<tags>`; with `<point>`/`<property>` the thing XML fails with `CannotResolveClassException: point`, and the affected thing types never load, so many Things stay missing:
   ```bash
   ~/.claude/skills/oh-shelly/scripts/oldtags.sh $SP/wt
   ```
   Check that the jar's `OH-INF/thing/*.xml` has no `<point>`/`<property>` left.
4. **Build:**
   ```bash
   mvn clean package -pl :org.openhab.binding.shelly -Dmaven.test.skip=true -Dspotless.check.skip=true \
     -Dohc.version=5.2.6-SNAPSHOT '-Dbnd.importpackage=org.eclipse.jetty.websocket.server,com.google.gson.*;version="[2.13,3)"'
   ```
   The final `karaf-maven-plugin` verify step fails as expected (generic note).
5. **Verify `Import-Package`**: `org.eclipse.jetty.client.api;version="[9.4,10)"`, `javax.servlet`, and Gson `[2.13,3)` must be present, and no `jakarta.` may appear (`oh-generic/references/dev-builds.md §Verify (every jar)`).

## 4.3.x (4.3.12)

OH 4 lacks the Jakarta migration, the Lighting model and the 2-argument `updateStatus`, and runs on Java 17.

1. **Jakarta revert** as in 5.2.x step 1, then **commit it as a temp commit**, because the following `git revert`s need a clean tree:
   ```bash
   git add -A && git -c user.name=x -c user.email=x@x commit -q --no-verify -m tmp-jakarta
   ```
2. **Revert 116073f180.** It stops on `Shelly2RpcSocketDisposeTest` (deleted since), so `git rm` that file and continue.
3. **Revert 444fa2e782 (Lighting Convention).** rerere resolves the known conflicts but leaves them unmerged, so `git add` and continue. On a branch that rewrote the light DTOs (e.g. refnullable), the remaining hunks are import-only: keep the HEAD side. A whitespace-only README table conflict keeps HEAD too, since it has the newer channels.
4. **`patch_status.py`** as in 5.2.x step 2.
5. **`Shelly2ApiClient`**: replace the explicit `CHANNEL_INPUT` / `SHELLYDT_PLUSDIMMER0110VG3/G4` static imports with the `ShellyBindingConstants.*` and `ShellyDevices.*` wildcards.
6. **`ShellyBaseHandler`**: the revert drops the `stateDescriptionProvider` field, so remove the `Channel ch = thing.getChannel(channelId); if (ch != null) { stateDescriptionProvider.notifyStateDescriptionUpdated(ch); }` block in `updateStateOptions`. The provider still serves the options, and UIs see them on reload.
7. **Copy and convert:** replace `src` and README in `~/Dev/openhab-4/git/openhab-addons/bundles/org.openhab.binding.shelly` (branch `4.3.x`) with the worktree's, then run `bash ~/Dev/myfiles/shelly/convert_v5_v4.sh` there. The script fixes the copyright year and Californium 2 imports, drops `semantic-equipment-tag`, copies the 4.x `Shelly1CoapServer.java` and runs spotless.
8. **Branch-specific leftovers:** delete test files whose classes the reverts removed. On refnullable, that is `src/test/.../handler/ShellyLightModelToGen2RpcContractTest.java`, a modify/delete leftover that otherwise causes about 94 test-compile errors.
9. **Build:**
   ```bash
   JAVA_HOME=/opt/homebrew/opt/openjdk@17 mvn clean package -pl :org.openhab.binding.shelly -Pj17 -Dohc.version=4.3.11 -DskipTests
   ```
   Skip tests because `ShellyMDNSDiscoveryParticipantTest` needs static mocks that 4.3's Mockito lacks; test compilation must still pass.
10. **Check** the class major version (generic recipe).

The user's `myfiles/cp4.sh` copies straight from the working tree, which no longer compiles on 4.3, so use the worktree recipe instead.

## Cleanup

After `git worktree remove`, restore the 4.x tree with `git checkout -- . && git clean -fd` in `~/Dev/openhab-4/...` if needed.

## CodeRabbit CLI review (before the Claude review)

`coderabbit review --agent --deep --committed --base-commit <sha> -c AGENTS.md`, run from the branch worktree. Three reviews per hour are included, never use `--use-credits`. No config file in the repo (it would end up in the PR). Verify every finding against the code.
