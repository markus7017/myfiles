# Build, Formatting, Dependencies

<!-- KEYWORDS: mvn clean install, spotless:apply, skipChecks, markdownlint, MD012, MD029, MD056, testCompile cannot be resolved, target/code-analysis/report.html, SAT, pom.xml, feature.xml, bndrun, withResolver, NOTICE -->

## Build

### Key Commands

```bash
# Always run BEFORE build — CI enforces formatting
mvn spotless:apply -pl :<binding-module>

# Fast iteration (skip tests, checks, markdownlint)
mvn clean install -pl :<binding-module> -DskipTests -DskipChecks -Dmarkdownlint.skip=true

# Run all tests
mvn test -pl :<binding-module>

# Full CI build (required before PR)
mvn clean install -pl :<binding-module>

# Always run from repo root, not the bundle directory
```

Replace `<binding-module>` with the Maven artifact ID (e.g. `org.openhab.binding.shelly`).

**Transient test-compile flakiness:** occasionally `mvn clean install` fails `testCompile` with `<SomeExistingMainClass> cannot be resolved` for classes that are not touched by the current change and compiled successfully in the main-compile phase moments earlier — seen for varying classes across sessions (`ShellyThingInterface`, `ShellyChannelMigration`, `ShellyComponents`, `ShellyThingTable`). A second `mvn clean install` retry (no code change) has resolved it every time observed so far (2026-07). Treat one occurrence as noise and retry before investigating; only dig deeper if a second consecutive clean run reproduces the same error.

**Never trust a prior session's "compiles cleanly" claim.** A summary carried over from a compacted or earlier session, or from another agent, is a snapshot — code may have changed since, or the claim may have been based on a partial/skip-checks build. Before the first post-resume `test-compile`, clear stale class output (`rm -rf target/classes target/test-classes`, or `mvn clean`) and verify with a real build rather than propagating the claim forward.

### Formatting Rules

- **Java:** Eclipse formatter with the openHAB code style via Spotless. Violations fail with `[ERROR] Run 'mvn spotless:apply' to fix`.
- **Markdown:** markdownlint-cli2 (`.github/markdownlint.yaml`). Violations during `mvn test`:
  - `MD012` — multiple consecutive blank lines (most common around `---` dividers)
  - `MD056` — table row column count mismatch (must match header)
- **Spotless modifies files in-place.** After `spotless:apply`, re-read any file before editing — the Edit tool will fail if the file changed.
- **Spotless removes unused imports.** Always run after refactoring.
- `MD029` — ordered lists use `1.` for every item (style `1/1/1`), not `1. 2. 3.`
- The full build lints **every** `.md` file inside the bundle directory, including untracked drafts (e.g. a `pr_draft_*.md` note); a violation there fails the whole build.
- Use `-Dmarkdownlint.skip=true` only during development. Never for final PR commits touching `.md` files.
- One sentence per line and aligned table columns are not covered by the linter: `review/openhab-base.md §10`.
- POM sections stay sorted, and versions come from the parent POM unless the module really needs another one.
- Generated files: change the source and regenerate, never edit by hand.

- **SAT result:** read the module report `bundles/<module>/target/code-analysis/report.html` and the `[WARNING] ...java` lines of the build log. The root `target/summary_report.html` merges earlier runs through `target/merge.xml` and can show findings that no longer exist (2026-12-31).

## Dependencies and Registration

- Prefer JDK, openHAB core or a library already used in the repo to a new dependency.
- A new or updated dependency also affects `feature.xml`, the bundle's `NOTICE` and any `itests/*.bndrun` that contains the bundle. Resolve these with `mvn clean install -DwithResolver` for the affected itest instead of editing `-runbundles` by hand.
- A new bundle is registered in `bundles/pom.xml`, `bom/openhab-addons/pom.xml` and `CODEOWNERS`; check all three after running the skeleton script.
- `pom.xml` name: `openHAB Add-ons :: Bundles :: <Name> Binding`. Every bundle has a `NOTICE` file that lists its embedded third-party libraries.
- Outdated copyright header: `mvn -pl :<binding-module> license:format`.
