<!-- KEYWORDS: DEV build, regular build, 5.2.x build, 5.2.5, 5.2.3, 4.3.12, 4.x build, older runtime, Jakarta revert, Jetty 12, 77daae3b6a, patch_status.py, convert_v5_v4.sh, ohc.version, bnd.importpackage, Gson range, class major version 61, PR test jar for older OH -->

# DEV Builds for 5.3 / 5.2.x / 4.3

Which jars, and why: the user runs installs on OH 5.3 snapshots, 5.2.x releases and 4.3.x, so a DEV build ships one jar per runtime line. `main` targets 5.3 only, so the older jars come from a scratch worktree where the 5.3-only changes are reverted or patched. Never patch the working checkout: Eclipse auto-build races the Maven build there, and the patches must not reach a commit.

## Variants and naming

| Build             | Source                                | Jar in `~/Dev/myfiles/shelly/`                                   | README                    |
|-------------------|---------------------------------------|------------------------------------------------------------------|---------------------------|
| Regular DEV build | `main` fast-forwarded to `origin/main` | `org.openhab.binding.shelly-<ver>-SNAPSHOT.jar`                  | `README.md`               |
| PR / branch build | the branch tip                         | `org.openhab.binding.shelly-<ver>-SNAPSHOT-<buildname>.jar`      | `README-<buildname>.md`   |

`<ver>` is `5.3.0`, `5.2.5` or `4.3.12`. `<buildname>` comes from the branch name (e.g. `refnullable`), never from a commit hash. Maven always produces `target/org.openhab.binding.shelly-5.3.0-SNAPSHOT.jar` (and `4.3.x` for the 4.x tree), so rename it on copy. Then `cd ~/Dev/myfiles && ./push.sh`, running `git rm --cached` first on any file you deleted.

The recipe is the same for both variants. Only the worktree source (`main` vs. branch) and the target filename differ.

## ESACA sandbox

There is no system `mvn`; `./mvnw` downloads Maven 3.10.x and works.
Access rules needed for a full build (2026-12-12): `repo.maven.apache.org` (Maven wrapper) and `repo1.maven.org` (Central as named in the poms), `openhab.jfrog.io` (core snapshots) and `storage.googleapis.com` (jfrog redirects artifact downloads there).
Without `repo1.maven.org`, `-s ~/.claude/skills/oh-shelly/scripts/esaca-m2-settings.xml` mirrors Central to `repo.maven.apache.org`.
Markdownlint in the build still fails even with `nodejs.org` open: npm resolves `markdownlint-cli2` through the company mirror `artifacts.mgm-tp.com`, which doesn't resolve in the sandbox (2026-12-12). Build with `-Dmarkdownlint.execution.skip=true` and lint separately with the system Node from the bundle directory:
`npx --registry=https://registry.npmjs.org --yes markdownlint-cli2 "**/*.md" "!**/target/**" "!**/node_modules/**" --config ../../.github/markdownlint.yaml` (the default npm registry is an unreachable company mirror).
The SAT XSD check logs "Unable to get XSD file https://openhab.org/schemas/..." when the apex `openhab.org` has no rule; the build still succeeds, but XML is not schema-validated.
Pushing needs an access rule for `github.com` that allows POST (`git-receive-pack`); a GET-only rule fails with HTTP 403 "blocked by egress" (2026-12-12).
Editing a PR body needs PATCH on `api.github.com`; a GET/POST-only rule blocks it, while comments (POST) work. Send the body from the local draft, not from a fetched copy (redaction, see below), and diff the live body against the draft first so only the intended change goes out. `closingIssuesReferences` (GraphQL) shows a new `Closes #n` only after a few seconds (2026-12-12).
The proxy redacts the owner name in response bodies (`***redacted***`), so never write back a fetched PR body or file unchanged: restore the name first, and compare posted comments with the redaction normalized.
Publish myfiles jars from a sparse clone (`git clone --depth 1 --filter=blob:none --sparse`, `git sparse-checkout set shelly`) in the scratchpad instead of `push.sh`.
Pushing a rebased branch to the fork needs `--force-with-lease=<branch>:<old sha>`.
GitHub API writes need an `Authorization: Bearer PLACEHOLDER` header, which the proxy replaces; without a header the request stays anonymous (401).
The proxy also redacts the lowercase owner name inside request URLs and bodies, so `github.com/***redacted***/...` (git clone/push, API paths, PR `head`, links in posted text) answers 404 or arrives mangled. Write it as `Markus7017`: GitHub is case-insensitive and the proxy leaves that spelling alone (2026-12-12).
community.openhab.org is authenticated through the proxy as the user: `POST /posts.json {"topic_id":56862,"raw":...}` posts directly, no API key header needed (2026-12-12). Topic 56862 = public "Shelly Binding" thread. Topic 169418 ("RE: Shelly Binding") is a private message with scheuerer; posting there by mistake hid the camera posts from the community. Before posting, check that `GET /t/<id>.json` returns `archetype: regular`, not `private_message`.

## Shared setup

```bash
SP=<scratchpad>
git worktree add --detach $SP/wt <main|branch>     # from the repo root
cd $SP/wt
```

All jars must import Gson `[2.13,3)`, so they also run on 5.2.x, where core ships Gson 2.13. Gson comes from the core BOM, so `-Dgson.version` has no effect. Relax the import range through `bnd.importpackage` instead, and keep the module's own value in the list, because the CLI property replaces it:

```
'-Dbnd.importpackage=org.eclipse.jetty.websocket.server,com.google.gson.*;version="[2.13,3)"'
```

Run one build at a time: a second `mvn clean` on the same `target/` corrupts the jar of a build that is still running. A new core version's BOM must be downloaded once, so run the first build for that version without `-o`.

## 5.3.0

One Jetty 12 jar covers 5.3 snapshots and milestones from M6 on; the separate Jetty 9 build for M5 was dropped on 2026-12-12, after M6/M7 were released.
Build the worktree as-is, without `-Dohc.version`, with the Gson flag above. For a PR build, the normal full build in the checkout is fine.

## 5.2.x (currently 5.2.5, since 2026-12-12)

1. **Revert the Jakarta EE 10 / Jetty 12 migration** (77daae3b6a, #20800, on `main` since 2026-11-23), bundle part only:
   ```bash
   git diff 77daae3b6a 77daae3b6a^ -- bundles/org.openhab.binding.shelly > $SP/jk.patch
   git apply -3 $SP/jk.patch
   ```
   It touches pom.xml, ShellyApiResult, ShellyHttpClient, the event servlets/sockets, the Manager pages and 3 tests. On a branch that edited the same lines, resolve the `-3` conflicts by keeping the branch logic with the javax/Jetty 9 types.
   Since the Manager auth fix (2026-12): keep the `org.openhab.core.io.rest.auth` dependency in pom.xml (drop only the Jetty ee10 one), keep `followRedirects(false)` in `ShellyManagerPage` with the Jetty 9 `request.header(...)`, and switch `ShellyManagerAuth` plus `ShellyManagerServletTest` from `jakarta.servlet`/`jakarta.ws` to `javax.*`. `ShellyManagerOtaPageTest` uses the Jetty 12 client API, so build with `-Dmaven.test.skip=true` instead of `-DskipTests`.
2. **Patch the 2-argument `updateStatus` overrides** (since #21904, 4783cad9cc). Core 5.2.x and 4.3 lack them:
   ```bash
   python3 ~/.claude/skills/oh-shelly/scripts/patch_status.py $SP/wt
   ```
   The script drops both `@Override`s in `ShellyBaseHandler` and calls the 3-argument `super.updateStatus`. The status variant passes detail `NONE`. The detail variant maps `CONFIGURATION_PENDING` (the only detail the binding passes) to `ONLINE` and everything else to `OFFLINE`, as core 5.3 does.
3. **Restore the old channel tag syntax** (#22152, 6ad0e03713, 2026-11-23). Core before M6 only knows `<tag>` inside `<tags>`; with `<point>`/`<property>` the thing XML fails with `CannotResolveClassException: point`, and the affected thing types never load, so many Things stay missing (reported on M5, 2026-11-28):
   ```bash
   ~/.claude/skills/oh-shelly/scripts/oldtags.sh $SP/wt
   ```
   Check that the jar's `OH-INF/thing/*.xml` has no `<point>`/`<property>` left.
4. **Build:**
   ```bash
   mvn clean install -pl :org.openhab.binding.shelly -DskipTests -Dspotless.check.skip=true \
     -Dohc.version=5.2.5 '-Dbnd.importpackage=org.eclipse.jetty.websocket.server,com.google.gson.*;version="[2.13,3)"'
   ```
   The final `karaf-maven-plugin:4.5.0` verify step **fails, and that is expected**: the Karaf 4.5 parent can't resolve javax/Jetty 9. The jar in `target/` is already complete at that point.
5. **Verify `Import-Package`**: `org.eclipse.jetty.client.api;version="[9.4,10)"`, `javax.servlet`, and Gson `[2.13,3)` must be present, and no `jakarta.` may appear (see *Verify* below).

History: 5.2.1 additionally reverted the Lighting Convention (116073f180, 444fa2e782), because core 5.2.1 lacks the Lighting model. Core 5.2.2 and later include it, so 5.2.x needs no Lighting revert.

## 4.3.x (currently 4.3.12)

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
   JAVA_HOME=/opt/homebrew/opt/openjdk@17 mvn clean install -pl :org.openhab.binding.shelly -Pj17 -Dohc.version=4.3.11 -DskipTests
   ```
   Don't use `/usr/libexec/java_home -v 17`, which returns JDK 24 on this machine, and `-Dohc.version=4.3.0` is too old. Skip tests because `ShellyMDNSDiscoveryParticipantTest` needs static mocks that 4.3's Mockito lacks; test compilation must still pass.
10. **Check** that the class major version is 61 (`unzip -p <jar> <some>.class | head -c 8 | xxd`, byte 7 = `0x3d`).

The user's `myfiles/cp4.sh` copies straight from the 5.3 working tree, which no longer compiles on 4.3, so use the worktree recipe instead.

## Verify (every jar)

```bash
unzip -p <jar> META-INF/MANIFEST.MF | tr -d '\r\n ' | grep -oE 'com.google.gson[a-z.]*;version="[^"]*"'
unzip -p <jar> META-INF/MANIFEST.MF | tr -d '\r\n ' | grep -oE '(jakarta|javax)\.servlet[^,]*|org.eclipse.jetty.client[^,]*'
```

The Gson ranges must not show `2.14`. Jars for 5.2.x and 4.3 must show `javax.servlet` and Jetty `[9.4,10)`, and the 5.3 jar must show `jakarta.servlet`.

## Cleanup

`git worktree remove --force $SP/wt`, and afterwards restore the 4.x tree with `git checkout -- . && git clean -fd` in `~/Dev/openhab-4/...` if needed.
