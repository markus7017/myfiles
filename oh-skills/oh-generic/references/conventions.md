# openHAB Binding — Generic Conventions

<!-- KEYWORDS: DCO, git commit -s, Signed-off-by, Co-Authored-By, @NonNullByDefault, @Nullable, updateChannel, updateState, i18n, Crowdin, PR pending label, breaking change, re-discovery, test camelCase, RuntimeException, AssertionError, assertNotNull, Spotless, markdownlint, MD012, MD056, volatile, synchronized, @Activate, @Deactivate, @Modified, compound-condition, nested @Nullable, ternary, semantic tags, code comments, comment brevity, verbose comments, Javadoc, AGENTS.md, ThingStatus, ThingStatusDetail, status transitions, COMMUNICATION_ERROR, CONFIGURATION_ERROR, BRIDGE_OFFLINE, GONE, BridgeHandler, childHandlerInitialized, childHandlerDisposed, getBridge, logging levels, log level, DateTimeType, PercentType, QuantityType, HSBType, PointType, ConfigStatusProvider -->

---

## Commits

- **DCO required:** always use `git commit -s`. The `prepare-commit-msg` hook appends `Signed-off-by:` from `git config user.name` / `user.email` automatically. The hook appends a blank line after `Signed-off-by:` — this trailing blank line is required for DCO.
- **Never add `Co-Authored-By: Claude ...`** or any AI co-author trailer, and never a "Generated with Claude Code" footer or other AI attribution — not in commits, PR bodies, issues, comments or posts (canonical: `git-workflow.md §Commit Rules`).
- After every push to a fork branch: copy the JAR from `target/` to the test environment — the build step is the last gate before the user tests on real hardware.

## Null Safety

- `@NonNullByDefault` applies package-wide via `package-info.java` in every package.
- Fields that may be null must be annotated `@Nullable`.
- DTO fields use boxed types (`Boolean`, `Double`, `Integer`) so absent JSON fields deserialize to `null` rather than a primitive default.
- Never compare boxed DTO fields directly — use the binding's null-safe accessors (e.g. `getBool()`, `getDouble()`, `getString()`, `getInteger()`) where available.
- **DTOs hold data only, never logic.** A class named `*DTO` (or otherwise clearly a data holder for a wire format) gets fields/constants only — no static helper or predicate methods. Domain logic (predicates, lookups, formatting) belongs in a plain util class instead. Decide up front whether a new small helper class is a DTO or a util; don't let one grow into the other.

## Thread Safety

- Fields written on callback threads (e.g. WebSocket) and read on the scheduler thread must be `volatile`.
- Shared state maps/collections must be accessed under `synchronized (this)`.
- Runtime config objects must be `volatile` in the handler factory to guarantee safe publication after `@Modified` callbacks.
- Hold locks as short as possible — never call outbound network/IO inside a synchronized block.

## OSGi Lifecycle

- Use `@Activate`, `@Deactivate`, `@Modified` from `org.osgi.service.component.annotations`.
- `@Activate` receives config as `Map<String, Object>` — parse immediately into a local config POJO.
- `@Deactivate` must cancel all scheduled jobs and close all network resources before returning.
- `@Modified` callbacks update runtime config in-place; downstream state depending on the config must be invalidated.
- Never start a network connection in the constructor — defer to `@Activate` or the first `initialize()` call.

## Thing Status

Valid `ThingStatus` values and the only legal transitions between them (openHAB core, confirmed
against https://www.openhab.org/docs/concepts/things.html#status-transitions):

`UNINITIALIZED → INITIALIZING → (fail: back to UNINITIALIZED | success: ONLINE/OFFLINE/UNKNOWN)`,
then from any of `ONLINE/OFFLINE/UNKNOWN` back to `UNINITIALIZED`, or to `REMOVING`/`REMOVED`.
`REMOVING`/`REMOVED` are reachable from **any** status (thing deletion can happen at any time).
A handler jumping straight to `ONLINE` without passing through `INITIALIZING`, or setting
`REMOVED` itself instead of letting the framework do it, is a correctness bug — flag in review.

`ThingStatusDetail` catalog by parent status (https://www.openhab.org/docs/concepts/things.html#status-details):

| Status | Valid details |
|---|---|
| `UNINITIALIZED` | `NONE`, `HANDLER_MISSING_ERROR`, `HANDLER_REGISTERING_ERROR`, `HANDLER_CONFIGURATION_PENDING`, `HANDLER_INITIALIZING_ERROR`, `BRIDGE_UNINITIALIZED`, `DISABLED` |
| `ONLINE` | `NONE`, `CONFIGURATION_PENDING` |
| `OFFLINE` | `NONE`, `COMMUNICATION_ERROR` (transient comms failure), `CONFIGURATION_ERROR` (bad config blocks comms), `BRIDGE_OFFLINE` (cascaded from parent bridge), `FIRMWARE_UPDATING`, `DUTY_CYCLE`, `GONE` (device permanently removed from network/bridge) |

**OH 5.4 API:** `BaseThingHandler` also offers `updateStatus(ThingStatusDetail[, description])`, which derives the status from the detail (`CONFIGURATION_PENDING` → `ONLINE`, everything else → `OFFLINE`).
Older core lines (5.2.x, 4.3) lack it; legacy jar builds patch it (see the binding's dev-build recipe).

Common review-worthy mistakes: using `COMMUNICATION_ERROR` for what's actually a bad IP/hostname/
credential (should be `CONFIGURATION_ERROR`); not propagating `BRIDGE_OFFLINE` to child things when
the parent bridge goes offline; using a generic `OFFLINE`/`NONE` where a more specific detail exists.

## Bridge Handlers

Lifecycle ordering is enforced by the framework, not something a binding needs to coordinate itself
(https://www.openhab.org/docs/developer/bindings/#bridge-handler-implementation):

- A `BridgeHandler`'s `initialize()` always runs before any child `ThingHandler.initialize()`.
- The bridge's `dispose()` always runs after all child handlers have been disposed.
- Override `childHandlerInitialized(ThingHandler, Thing)` / `childHandlerDisposed(ThingHandler, Thing)`
  to allocate/release resources shared across children (e.g. a shared connection pool keyed by child count).
- Extend `BaseBridgeHandler`; children reach shared bridge logic via `getBridge().getHandler()` and
  should delegate command execution there rather than duplicating comms logic per child handler.
- Review check: a child handler that tries to communicate before its bridge is `ONLINE`, or that
  reimplements comms logic already available on the bridge handler, is a defect.

## Logging Levels

openHAB guidelines (https://v32.openhab.org/docs/developer/guidelines.html — style/logging guidance
still current, verify version-specific claims like JDK level separately):

- `error` — only for severe, irrecoverable setup failures.
- `warn` — recoverable issues the user may need to act on.
- `info` — sparingly; startup/config-load milestones only, not routine operation.
- `debug` — troubleshooting detail.
- `trace` — verbose/large-payload dumps (e.g. full raw protocol frames).
- **Connection drops and other transient communication failures must never be logged at
  `error`/`warn` — update the Thing status instead** (`OFFLINE` + `COMMUNICATION_ERROR`, see
  §Thing Status above) and let the status itself carry the signal. Reserve `warn`/`error` logging
  for conditions the status model can't express.

## DateTimeType & Value-Type Formatting

From https://www.openhab.org/docs/concepts/items.html#datetimetype and
`#state-and-command-type-formatting` — relevant when a handler constructs these types manually
rather than parsing them via the framework's own converters:

- `DateTimeType` string parsing precedence: ISO-style patterns with a `Z`/`X`/`z` timezone suffix →
  no-timezone variants → time-only → epoch-seconds (fewer than 12 digits) → epoch-millis (12+
  digits) → date-only `yyyy-MM-dd`. Timezone literal semantics: `z` = general name (e.g. `PST`),
  `Z` = RFC 822 offset (`-0800`), `X` = ISO 8601 offset (`-08`, `-0800`, `-08:00`).
- `PercentType` is clamped to 0–100.
- `QuantityType` carries a unit and auto-converts by locale.
- `HSBType` is a comma triple `H(0-360),S(0-100),B(0-100)`.
- `PointType` is a comma triple `lat,lon,alt`.

## Config Status (legacy SPI — verify still applicable before using)

`ConfigStatusProvider` (via `ConfigStatusThingHandler`/`ConfigStatusBridgeHandler`, override
`getConfigStatus()` → `Collection<ConfigStatusMessage>`, i18n keys
`config-status.[information|warning|error|pending].<suffix>`) lets a handler surface config
validation errors to the UI. This appears to be an older/optional 2.x-era pattern — check whether
current-generation bindings (Shelly, X-Sense) actually use it before treating it as a required
pattern; plain Thing status + validation inside `initialize()` is the pattern actually observed in
this codebase so far.

## Channel Updates

- All channel state writes must route through the binding's cache/dedup abstraction (e.g. `updateChannel(group, channel, state)`).
- **Never call `updateState()` directly** — the cache layer deduplicates unchanged values and prevents redundant event bus traffic.
- Never publish `0` (or any placeholder value) when the source field is `null` — only update a channel when the value is actually present. Writing a fake zero overwrites persisted state with garbage.

## Command Handling

- A channel bound to a `Dimmer` item must handle all three command types: `PercentType`, `OnOffType` (full scale / off) and `IncreaseDecreaseType` (read the current value, then step).
  Checking only `instanceof PercentType` silently drops the other two, with no state change and no log line.
  If percent-only is intentional, log and document it.
- Converting a percent value to a coarse device scale (e.g. 0–10): use `Math.round(percent / 10.0)`, never integer division, which truncates 1–9 % to 0 and makes the UI snap down after every command.

## i18n

- **Never edit `*_de.properties`** (or any non-EN language file). Translations go through Crowdin; local edits create merge conflicts.
- Only the English file (e.g. `binding.properties`) is edited directly.
- Always add `label` and `description` keys for every new channel, group, and thing type.
- **XML `<label>` and `<description>` must use inline text** — NOT `@text/...` references. openHAB convention (confirmed PR #19893): provide text directly in XML; i18n keys are generated from it, not the other way around.
- Existing i18n keys in the `.properties` file may still exist for locale overrides but XML must not depend on them.
- After changing a `<label>`/`<description>` in XML, run `mvn i18n:generate-default-translations -pl :org.openhab.binding.<binding>` to regenerate the EN `.properties` entries — never hand-edit `.properties` for a change that originates in XML. Edit all the XML first, run the goal once as the final step, then diff the `.properties` file to confirm the two ended up consistent.
- Not every `.properties` key is XML-derived — a binding may reference some keys directly from Java (e.g. dynamically constructed action/message keys with no `<label>`/`<description>` counterpart). Those are edited directly in `.properties`, never through XML; grep the key's Java usage if unsure whether it's generated.
- **The regeneration goal rewrites and re-sorts the entire `.properties` file (2026-09).** A run can surface unrelated, pre-existing drift between XML and `.properties` that has nothing to do with the current change (an earlier XML edit was never regenerated). That's expected tool behavior, not something the current edit caused — sanity-check by sorting old and new versions of the file and diffing them (`sort file.old > /tmp/a; sort file.new > /tmp/b; diff /tmp/a /tmp/b`) to confirm the changes are text-sync/reordering only, not content loss, before accepting a large diff.

## PR Workflow

→ see [`git-workflow.md`](git-workflow.md) — issue/PR templates, labels, breaking-change format,
scope discipline, and PR body rules are canonical there. This file covers code conventions only.

## Code Comments

- **Default to no comments.** Prefer self-explanatory code (clear naming, small methods) over narrating what it does — this applies to code generated by an AI assistant as much as hand-written code, since default LLM output tends to over-comment.
- **Javadoc is mandatory regardless of brevity** — every class, interface, enum, and every constant/field/method with default, protected, or public visibility needs it, plus an `@author` tag for substantial contributors (openHAB guidelines: https://www.openhab.org/docs/developer/guidelines.html). Javadoc isn't "comments" for the rest of this rule.
- **Inline comments only where they add real non-obvious "why"** — a hidden constraint, a workaround for a specific device/firmware quirk, a subtle invariant. Never comment what the code already says (e.g. `// constructor`, restating the next line).
- **When a comment is warranted, keep it to one line.** Reviewers reject verbose comment blocks explicitly — e.g. lsiepel on PR #21287 (2026-07): "This PR again contains so many verbose comments. Code should be self explanatory or if absolutely needed, please keep the comments short and concise."
- **A comment spanning 4 or more lines uses a `/* ... */` block instead of stacked `//` lines** (user rule, 2026-09). Under 4 lines, keep using `//` per line.
- **No comments at all in unit test classes** — see Test Conventions below; this includes no class-level Javadoc/`@author`.
- Canonical sources: openHAB's own `AGENTS.md` (repo root) — "Add meaningful code comments where helpful" / "Avoid obvious comments (e.g., `// constructor`)" — and the official guidelines page above (Javadoc requirement only; it does not otherwise address inline comment style).

## Test Conventions

- **No Javadoc in unit test classes.** openHAB reviewers explicitly reject `/** ... @author ... */` at class level in test files. Correct structure: license header + package + `@NonNullByDefault` + `public class`.
- **Test method names must use camelCase only** — no underscores. Checkstyle `MethodName` rule flags underscore-separated names (SAT warning, flagged in PR review).
  - Pattern: `subjectExpectedBehavior()` — e.g. `floodDeviceProfileIsNotRelay`, `resolveNumMetersUsesRelayFallback`.
- **`RuntimeException` in tests is a PMD `AvoidThrowingRawExceptionTypes` violation.** Use `throw new AssertionError(e)` or propagate via `throws Exception`.
- **`assertNotNull` after `gson.fromJson()`:** Gson returns `@Nullable`; always add `assertNotNull(data)` before accessing any field to suppress JDT warnings on every subsequent access.
- **Mockito null warnings:** `mock()`, `eq()`, `any()`, `anyString()` produce JDT `Unsafe interpretation of method return type as @NonNull`. Suppress with `@SuppressWarnings({ "null" })` at class level.
- **`StubApiClient` / stub helpers:** if the stub just throws, do NOT add `@SuppressWarnings("unchecked")` — there is no unchecked cast and the annotation triggers a JDT warning.
- Tests that test the same class but test fundamentally different scenarios belong in separate test classes — do not combine unrelated setups into one test class to keep test output readable.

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

- **Java:** Google Java Format via Spotless. Violations fail with `[ERROR] Run 'mvn spotless:apply' to fix`.
- **Markdown:** markdownlint-cli2 (`.github/markdownlint.yaml`). Violations during `mvn test`:
  - `MD012` — multiple consecutive blank lines (most common around `---` dividers)
  - `MD056` — table row column count mismatch (must match header)
- **Spotless modifies files in-place.** After `spotless:apply`, re-read any file before editing — the Edit tool will fail if the file changed.
- **Spotless removes unused imports.** Always run after refactoring.
- `MD029` — ordered lists use `1.` for every item (style `1/1/1`), not `1. 2. 3.`
- The full build lints **every** `.md` file inside the bundle directory, including untracked drafts (e.g. a `pr_draft_*.md` note); a violation there fails the whole build.
- Use `-Dmarkdownlint.skip=true` only during development. Never for final PR commits touching `.md` files.

- **SAT result:** read the module report `bundles/<module>/target/code-analysis/report.html` and the `[WARNING] ...java` lines of the build log. The root `target/summary_report.html` merges earlier runs through `target/merge.xml` and can show findings that no longer exist (2026-12-31).

## Common Pitfalls

### JDT / Compiler

- **Compound-condition field guard:** `if (obj.field != null && obj.field.sub != null)` — JDT warns on `obj.field` accesses in the body because `field` is mutable. Fix: extract to a local before the guard:
  ```java
  T f = obj.field;
  if (f != null) {
      SubT g = f.sub;
      if (g != null) { /* use g */ }
  }
  ```
  Same in constructors: `T tmp = new T(); tmp.x = v; this.field = tmp;` — never `this.field = new T(); this.field.x = v;`.

- **Qualified nested-type `@Nullable`:** annotation goes before the last simple name:
  ```java
  public Outer.@Nullable Inner field;  // CORRECT
  public @Nullable Outer.Inner field;  // COMPILE ERROR
  ```

- **Ternary does not flow-analyze null checks:** `x != null ? x.booleanValue() : fallback` still warns. Extract to a local: `Foo local = x; boolean v = local != null ? local.booleanValue() : fallback;`

- **`@Nullable Integer` auto-unboxing in conditional:** `field != null ? field : 0` warns on the truthy branch because ECJ re-reads the field. Extract: `Integer v = field; result = v != null ? v : 0;`

- **Javadoc `{@link}` imports:** JDT fires "import never used" for imports used only in `{@link}`. This is a JDT false positive — keep the import, keep the `{@link}`. The warning is acceptable (0 errors, does not block CI).

- **Unused field vs unused assignment:** "field value is never used" fires when a field is written but never read. Common cause: constructor assigns a parameter to a field then passes the *parameter* (not the field) to a method. Fix: remove the field, pass the constructor parameter directly.

- **"Unsafe null type conversion" on a generic collection field — fix the field's element-type annotation, not the call site:** when a field is declared `@Nullable ArrayList<SomeType>` (outer nullability specified, element type left unannotated) and a value with a differently-annotated element type is assigned into it, JDT warns at the assignment. The fix belongs on the **field declaration** — annotate the element type explicitly to match how it's actually used, e.g. `@Nullable ArrayList<@NonNull SomeType> field;` — not on the local variable at each call site. Annotating a call-site local instead just shifts the warning (or, under a class-level `@NonNullByDefault`, produces a new "redundant nullness annotation" warning, since the default already makes unannotated type arguments non-null). Check sibling fields of the same shape for the established pattern before picking an annotation. Found 2026-07 in `Shelly1ApiJsonDTO.ShellySettingsGlobal.dimmers` — the sibling `ShellySettingsStatus.dimmers` field already had the correct `@Nullable ArrayList<@NonNull X>` shape, which is what fixed it.

### Java / Gson

- **`switch` block scope:** all `case` labels of one `switch` share one scope, so a local declared with a type in one `case` cannot be redeclared with a type in a sibling `case` ("variable already defined"); reuse the name bare or pick a new one.
- **Gson tree vs. streaming reader:** `fromJson(JsonElement, Class)` silently truncates a fractional number merged onto an `Integer` field, unlike `fromJson(String, Class)`; a `JsonArray` merged onto a scalar field throws `JsonSyntaxException` with either reader.
  Verify exception claims empirically instead of assuming streaming-reader behavior.

## HTTP Servlets / Manager Pages

OH 5.4 runs Jetty 12: use `jakarta.servlet.*` and `org.osgi.service.servlet.whiteboard.propertytypes.HttpWhiteboardServletName/Pattern` with `@Component(service = Servlet.class)` (5.2.x/4.3 legacy jars: `javax.servlet` + `org.osgi.service.http.whiteboard`, handled by the legacy-build revert).
The whiteboard serves HTTP and HTTPS automatically.
Separate a pure HTML renderer class (unit-testable without the framework) from the servlet (registry access + actions).
POST actions answer 303 See Other so a browser refresh doesn't replay them; reject cross-origin POSTs (compare `Origin` authority with `Host`).
Escape all untrusted content, never render passwords, mask e-mail addresses.

A servlet registered with `@HttpWhiteboardServletPattern` is anonymous unless it checks access itself: `AuthFilter` only covers REST resources, and API security settings like `implicitUserRole` don't apply. Add an access check to any servlet that changes state or returns secrets, and use POST for state changes, because a web page in the admin's browser can trigger a GET. Tracked for core in openhab-core#5932.

## Dynamic Channel Labels

Set channel labels at runtime to `<Name>: <Function>` (e.g. "Kitchen: Smoke Alarm") via `editThing().withChannels(ChannelBuilder.create(channel).withLabel(...))`, so "Add Equipment to Model" proposes unique item names (`Kitchen_Smoke_Alarm`).
Cache the XML base label per ChannelUID before the first relabel; never derive it from the current label, or prefixes stack after renames.
Multi-instance logical units get numbered groups and labels ("Input 1" → `Input_1`).
XML labels stay generic (they are the i18n/Crowdin base).

## Binding-Level Configuration

`<config-description>` in `addon.xml` + factory `configurationPid = "binding.<id>"`.
Parse the framework `Map<String,Object>` in `@Activate`/`@Modified` into a typed config held `volatile`, and hand a `Supplier<>` to handlers so later changes reach them.
Thing config overrides the binding default (unset numeric = 0 = inherit).
This map→typed parse is the only place a config mapping layer is justified; elsewhere use `getConfigAs()`.

## Naming Consistency

Official brand spelling (`X-Sense`, `Shelly`) in all UI-facing text: XML labels/descriptions, i18n, README, discovery labels, vendor property.
Lowercase binding id (`xsense`) at code level: packages, thing type UIDs, file names, config PIDs; CamelCase class prefixes (`XSense*`).
Never mix the levels.

## Channel Semantic Tags

openHAB channel tags fall into two roles:

- **Point tags** (how the channel is used): `Measurement`, `Control`, `Status`, `Alarm`, `Switch`, `Setpoint`, `Forecast`
- **Property tags** (what it measures): `Temperature`, `Humidity`, `CO2`, `Pressure`, `Wind`, `Rain`, `Light`, `Energy`, `Power`, `Voltage`, `Current`, `Frequency`, `Noise`, `Smoke`, `Vibration`, `Water`

Only tags from this vocabulary have semantic model meaning. Custom strings are silently accepted but ignored. Spotless does NOT validate or strip invalid tags.

**Config-description XSD: `min`/`max`/`step` are attributes, not elements (2026-08-26):** write `<parameter name="x" type="integer" min="0" max="100" step="1">`. `<min>0</min>` as a child element fails the SAT XSD check ("Invalid content was found starting with element min") — the child-element sequence only allows context/required/default/options/limitToOptions/filter/advanced/verify/multipleLimit/unitLabel after label/description. Also note Spotless re-wraps long `<description>` text nodes at ~120 cols; wrapped descriptions in OH-INF XML are tool-imposed, not a finding.

## ThingHandlerService Registration

- A `@Component` returned by `ThingHandler.getServices()` must be `scope = PROTOTYPE` and `service = <its own class>.class`, never `service = ThingHandlerService.class`.
- `BaseThingHandlerFactory` looks the service up by its own class. If it isn't found, core silently creates it with `new`, so no `@Reference` is injected.
- Typical symptom: discovery works, but the Inbox shows raw `@text/...` labels because the translation and locale providers are `null`. Unit tests don't notice it; check `OSGI-INF/<class>.xml` in the jar.
