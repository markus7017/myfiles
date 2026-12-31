<!-- KEYWORDS: ESACA, sandbox, egress, blocked by egress, access rule, 127.0.0.1:29082, /rules, /check, inject basic, allow-only, credential injection, redaction, Markus7017, gh install, GH_TOKEN placeholder, ~/.cache/gh, mvnw, maven.repo.local.tail, read-only repository, storage.googleapis.com, markdownlint npm registry, case-insensitive mount, target half-deleted, mcp-needs-auth-cache.json, MCP authenticate, myfiles skills push, CodeRabbit CLI, coderabbit auth login, DO_NOT_TRACK -->

# ESACA Sandbox Setup

Generic setup that applies to every binding.
Binding-specific hosts and MCP servers: `oh-shelly/references/esaca-setup.md`, `oh-xsense/references/esaca-setup.md`.
Verified on 2026-12-30.

## Environment

| Item           | Value                                                                                       |
|----------------|---------------------------------------------------------------------------------------------|
| OS             | Ubuntu 24.04, aarch64, no `sudo` → no `apt-get install`                                     |
| Repo           | `/home/esaca/workspace/oh/git/openhab-addons` (Mac: `~/Dev/openhab-5.4/git/openhab-addons`) |
| myfiles        | `/home/esaca/workspace/myfiles` (Mac: `~/Dev/myfiles`), pushable via the GitHub credential  |
| Skills master  | `/home/esaca/workspace/myfiles/oh-skills` (Mac: `~/Dev/myfiles/oh-skills`)                  |
| Java           | 21 (default) and 25, switch with `use-java <n>`; `esaca-tools` lists all toolchains         |
| Maven          | no `mvn` on PATH; use the repo's `./mvnw` (downloads Maven 3.10.x from Maven Central)       |
| User binaries  | `~/.local/bin` (added to PATH in `~/.bashrc`)                                               |
| Git config     | project `.git/config` and hooks are read-only, set options with `git config --global`       |
| Commit hook    | no `prepare-commit-msg` hook, so always `git commit -s` explicitly                          |
| Remotes        | `origin` fetch = `openhab/openhab-addons`, push = own fork; there is no `fork` remote       |
| Build dirs     | `target` etc. are volumes: `rm -rf target/*`, never `rm -rf target`                         |
| Stop a process | by PID only, never `pkill`/`killall` by name                                                |

Old worktrees under `/private/tmp/...` show up as `prunable`; they belong to the Mac, and `gc.worktreepruneexpire=never` protects them, so never prune them from the sandbox.
The workspace mount is case-insensitive: rebase across a case-only file rename in a worktree under the scratchpad.

## Egress Rules

The proxy is default-deny and the rules can change mid-session.
`curl -s http://127.0.0.1:29082/rules` lists the active rules; `curl -s "http://127.0.0.1:29082/check?url=<url>"` shows whether a URL is allowed and whether a credential is injected (`reason: allow-only` vs. `inject basic`).
Check the rules before planning a build/push/comment chain and ask for missing ones up front.
A "blocked by egress" response is policy: do not retry, name the host and ask the user for a rule.

| Rule                                         | Purpose                                                   |
|----------------------------------------------|-----------------------------------------------------------|
| `https repo.maven.apache.org`                | Maven Central, also the `./mvnw` Maven download           |
| `https repo1.maven.org`                      | Central as named in the poms                              |
| `https openhab.jfrog.io`                     | openHAB core snapshots and BOM                            |
| `https storage.googleapis.com`               | only online snapshot downloads; not needed offline        |
| `https github.com/**` (incl. POST)           | git fetch and push (`git-receive-pack` needs POST)        |
| `https api.github.com/**` (incl. POST/PATCH) | `gh`, REST and GraphQL; PATCH for editing PR/issue bodies |
| `https objects.githubusercontent.com`        | GitHub release downloads (older redirect target)          |
| `https release-assets.githubusercontent.com` | GitHub release downloads (current redirect target)        |
| `https registry.npmjs.org`                   | markdownlint via npx                                      |
| `https openhab.org`                          | optional: SAT XSD validation (build succeeds without it)  |

Without `repo1.maven.org`, build with `-s oh-generic/scripts/esaca-m2-settings.xml`, which mirrors Central to `repo.maven.apache.org`.

## Maven Local Repository

The Mac repository is mounted **read-only** at `/home/esaca/workspace/repository`, so it cannot be the local repository (resolver lock files fail with "Could not open file channel ... .locks").
Setup since 2026-12-30:

- `~/.m2/settings.xml` sets `<localRepository>/home/esaca/.m2/repository</localRepository>` (writable head).
- `~/.mavenrc` adds `-Dmaven.repo.local.tail=/home/esaca/workspace/repository -Dmaven.repo.local.tail.ignoreAvailability=true` to `MAVEN_ARGS`, so artifacts already on the Mac are read from there.
- `~/.mavenrc` also makes builds **offline (`-o`) by default**; `MVN_ONLINE=1 ./mvnw ...` switches to online with `-nsu` for a run that needs new artifacts from Maven Central.

Why offline: jfrog answers snapshot jar downloads with a 302 to `storage.googleapis.com`, and the `karaf-maven-plugin` feature verification resolves core bundles remotely even when they are in the tail.
Offline, the full build (SAT, 1669 tests, karaf verify) passes without `storage.googleapis.com` (verified 2026-12-30).
Limit: the core snapshot is as fresh as the Mac's local repository.
To refresh it, run on the Mac: `cd ~/Dev/openhab-5.4/git/openhab-addons && mvn -U clean install -pl :<module> -DskipTests -Dmarkdownlint.skip=true` (`-U` forces the snapshot check; the full bundle build also fetches what the karaf verification needs).
The sandbox then picks it up offline without further steps; never keep copies of `org/openhab/core` metadata in the writable head, or it stays pinned to the old timestamp.

The pom passes the Mockito agent as `${settings.localRepository}/.../mockito-core-<v>.jar`, a path the tail does not cover: copy that jar and pom from the tail into the head once per Mockito version, otherwise surefire fails with "Error opening zip file or JAR manifest missing".

If `mvn clean` fails with "Failed to delete .../target", the next `install` dies in bnd with "Classes found in the wrong directory": run `rm -rf target/*` in the bundle dir, then `install` without `clean`.

## Markdownlint

npm resolves through an unreachable company mirror by default.
Build with `-Dmarkdownlint.skip=true` and lint separately from the bundle directory:
`npx --registry=https://registry.npmjs.org --yes markdownlint-cli2 "**/*.md" "!**/target/**" "!**/node_modules/**" --config ../../.github/markdownlint.yaml`.

## GitHub Credential, Redaction and `gh`

Credentials are injected by the proxy; the real token never enters the sandbox.
Setup done on 2026-12-30:

1. On the Mac: `brew install gh`, `gh auth login` (token goes to the macOS keychain); the browser asks for the 8-character code shown in the terminal, not a 2FA code.
1. On the Mac: `gh auth token` prints the token; the user adds it in ESACA as a credential for `api.github.com` and `github.com`.
1. In the sandbox, `gh` is a user binary: release tarball + SHA256 check against `gh_<v>_checksums.txt`, `bin/gh` copied to `~/.local/bin`.
1. `export GH_TOKEN=placeholder` in `~/.bashrc`, because `gh` refuses to run without a token; the proxy replaces it in flight.
   Plain `curl` needs an `Authorization: Bearer PLACEHOLDER` header, without one the request stays anonymous (401).
1. Verify: `/check?url=https://api.github.com/user` shows `inject basic`, then `gh api user --jq .login`.

- `gh` caches GraphQL responses for 24 h in `~/.cache/gh`, including a 401 from before the credential existed: if `gh` returns 401 while `curl https://api.github.com/user` works, run `rm -rf ~/.cache/gh/*`.
- Never run `gh auth login` inside the sandbox: the token would land in `~/.config/gh` in plain text.
- The proxy redacts the lowercase owner name in responses (`***redacted***`) and in request URLs and bodies: write it as `Markus7017` (GitHub is case-insensitive), and never write a fetched PR body or file back unchanged without restoring the name first.
  Compare posted comments with the redaction normalized; send PR bodies from the local draft and diff against the live body first.
- Pushing a rebased branch to the fork needs `--force-with-lease=<branch>:<old sha>`.

## MCP Servers

Binding MCP servers are registered project-local for `/home/esaca/workspace/oh` (`claude mcp add --transport http <name> <url>` from that directory), never user-wide; sessions must start there to see them.
New servers show their tools only after a session restart, and an MCP over HTTP needs a rule that allows POST.

If the first connect at session start fails, Claude Code records the server in `~/.claude/mcp-needs-auth-cache.json` and offers only `mcp__<name>__authenticate`.
For a server without OAuth (`/.well-known/oauth-protected-resource` returns 404) that flow can never succeed: remove the server's key from that file, then reconnect via `/mcp` or restart the session.

## Skills

`~/.claude/skills/oh-generic`, `oh-shelly`, `oh-xsense` are symlinks to the master `/home/esaca/workspace/myfiles/oh-skills/<skill>` (since 2026-12-30), as on the Mac.
Always use these local skills (`oh-shelly`, ...), never the account-synced copies (`anthropic-skills:oh-shelly`, ...), which lag behind the master; the user removes the oh-* skills from the claude.ai account.
After every skill change: commit the master with a topic message (`oh-shelly: ...`) and push myfiles (`skill-optimizer.md §Persisting Changes`).

## CodeRabbit CLI

Installed 2026-12-30 in `~/.local/bin/coderabbit` (alias `cr`) from `https://cli.coderabbit.ai/install.sh`, read first, run with `CI=1 CR_CLI_SKIP_LOGIN=1` (it verifies signature and SHA256).
Rule: `https *.coderabbit.ai` (US: `cli`, `app`, `ide`); an EU account needs `**.coderabbit.ai`, because `app.eu`/`cli.eu` are two levels deep.
Free account (user decision): the proxy-injected API-key route needs an Agentic key, which requires a paid seat, so the CLI uses a browser login and its token lives in `~/.coderabbit` inside the sandbox.

Login without a TTY or localhost callback (`auth login` refuses non-interactive runs, `--agent` needs a localhost callback):

1. Start `script -qfc "coderabbit auth login --no-browser" <log>` in the background with stdin from a FIFO kept open by a `sleep` writer.
1. Give the user the `https://app.coderabbit.ai/login?...` URL from the log; they sign in, pick their personal organization, and send back the `coderabbit-cli://auth-callback?code=...&state=...` URL (one-time code, useless without the process's PKCE verifier).
1. Write that URL into the FIFO; the log ends with "Authentication successful"; check with `coderabbit auth status` and `coderabbit doctor`.

`DO_NOT_TRACK=1` (in `~/.bashrc`) stops the PostHog telemetry; never allow `us.i.posthog.com`.
Free plan: 3 CLI reviews per hour; run `cr review --agent --base main` on the branch and process findings per `review/README.md`.

Scope limit: pass `-c ~/.claude/skills/oh-generic/scripts/coderabbit-oh.yaml` (path filters for the Shelly and X-Sense bundles, excludes `.claude`/`.wolf`/`.rtk`/`CLAUDE.md`, target and non-EN i18n), and add `--dir bundles/org.openhab.binding.<id>` to restrict the diff itself. Never copy the yaml into the openhab-addons tree.

## LAN Devices

Devices on the home LAN are blocked by default; HTTP and WebSocket need a rule for the device IPs or subnet.
UDP (CoAP, mDNS) probably cannot pass the proxy at all, so test those on the Mac.

## GitHub Token Scope (2026-12-31)

The injected token pushes to the fork, but every write to `openhab/openhab-addons` (comments, PR body edits, ready for review, review requests, issues) fails with HTTP 403 "Resource not accessible by personal access token", although `permissions` reports `push: true`.
Don't retry or debug it: draft the texts into a scratchpad file and hand them to the user, or ask for a token that can write to the upstream repo (classic PAT with `public_repo`).
