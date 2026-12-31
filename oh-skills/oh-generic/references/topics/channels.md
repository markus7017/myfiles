# Channels, Commands, Metadata, i18n

<!-- KEYWORDS: updateChannel, updateState, Dimmer, PercentType, OnOffType, IncreaseDecreaseType, RefreshType, DateTimeType, QuantityType, HSBType, PointType, i18n, Crowdin, generate-default-translations, @text, withLabel, semantic tags, Point, Property, config-description, min, max, step, ConfigStatusProvider, brand spelling -->

## Channel Updates

- All channel state writes must route through the binding's cache/dedup abstraction (e.g. `updateChannel(group, channel, state)`).
- **Never call `updateState()` directly** — the cache layer deduplicates unchanged values and prevents redundant event bus traffic.
- Never publish `0` (or any placeholder value) when the source field is `null` — only update a channel when the value is actually present. Writing a fake zero overwrites persisted state with garbage.

## Command Handling

- A channel bound to a `Dimmer` item must handle all three command types: `PercentType`, `OnOffType` (full scale / off) and `IncreaseDecreaseType` (read the current value, then step).
  Checking only `instanceof PercentType` silently drops the other two, with no state change and no log line.
  If percent-only is intentional, log and document it.
- Converting a percent value to a coarse device scale (e.g. 0–10): use `Math.round(percent / 10.0)`, never integer division, which truncates 1–9 % to 0 and makes the UI snap down after every command.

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

## i18n

- **Never edit `*_de.properties`** (or any non-EN language file). Translations go through Crowdin; local edits create merge conflicts.
- Only the English file (e.g. `binding.properties`) is edited directly.
- Always add `label` and `description` keys for every new channel, group, and thing type.
- **XML `<label>` and `<description>` must use inline text** — NOT `@text/...` references. openHAB convention (confirmed PR #19893): provide text directly in XML; i18n keys are generated from it, not the other way around.
- Existing i18n keys in the `.properties` file may still exist for locale overrides but XML must not depend on them.
- After changing a `<label>`/`<description>` in XML, run `mvn i18n:generate-default-translations -pl :org.openhab.binding.<binding>` to regenerate the EN `.properties` entries — never hand-edit `.properties` for a change that originates in XML. Edit all the XML first, run the goal once as the final step, then diff the `.properties` file to confirm the two ended up consistent.
- Not every `.properties` key is XML-derived — a binding may reference some keys directly from Java (e.g. dynamically constructed action/message keys with no `<label>`/`<description>` counterpart). Those are edited directly in `.properties`, never through XML; grep the key's Java usage if unsure whether it's generated.
- **The regeneration goal rewrites and re-sorts the entire `.properties` file (2026-09).** A run can surface unrelated, pre-existing drift between XML and `.properties` that has nothing to do with the current change (an earlier XML edit was never regenerated). That's expected tool behavior, not something the current edit caused — sanity-check by sorting old and new versions of the file and diffing them (`sort file.old > /tmp/a; sort file.new > /tmp/b; diff /tmp/a /tmp/b`) to confirm the changes are text-sync/reordering only, not content loss, before accepting a large diff.

## Dynamic Channel Labels

Set channel labels at runtime to `<Name>: <Function>` (e.g. "Kitchen: Smoke Alarm") via `editThing().withChannels(ChannelBuilder.create(channel).withLabel(...))`, so "Add Equipment to Model" proposes unique item names (`Kitchen_Smoke_Alarm`).
Cache the XML base label per ChannelUID before the first relabel; never derive it from the current label, or prefixes stack after renames.
Multi-instance logical units get numbered groups and labels ("Input 1" → `Input_1`).
XML labels stay generic (they are the i18n/Crowdin base).

## Channel Semantic Tags

openHAB channel tags fall into two roles:

- **Point tags** (how the channel is used): `Measurement`, `Control`, `Status`, `Alarm`, `Switch`, `Setpoint`, `Forecast`
- **Property tags** (what it measures): `Temperature`, `Humidity`, `CO2`, `Pressure`, `Wind`, `Rain`, `Light`, `Energy`, `Power`, `Voltage`, `Current`, `Frequency`, `Noise`, `Smoke`, `Vibration`, `Water`

Only tags from this vocabulary have semantic model meaning. Custom strings are silently accepted but ignored. Spotless does NOT validate or strip invalid tags.

**Config-description XSD: `min`/`max`/`step` are attributes, not elements (2026-08-26):** write `<parameter name="x" type="integer" min="0" max="100" step="1">`. `<min>0</min>` as a child element fails the SAT XSD check ("Invalid content was found starting with element min") — the child-element sequence only allows context/required/default/options/limitToOptions/filter/advanced/verify/multipleLimit/unitLabel after label/description. Also note Spotless re-wraps long `<description>` text nodes at ~120 cols; wrapped descriptions in OH-INF XML are tool-imposed, not a finding.

## Naming Consistency

Official brand spelling (`X-Sense`, `Shelly`) in all UI-facing text: XML labels/descriptions, i18n, README, discovery labels, vendor property.
Lowercase binding id (`xsense`) at code level: packages, thing type UIDs, file names, config PIDs; CamelCase class prefixes (`XSense*`).
Never mix the levels.

## Config Status (legacy SPI — verify still applicable before using)

`ConfigStatusProvider` (via `ConfigStatusThingHandler`/`ConfigStatusBridgeHandler`, override
`getConfigStatus()` → `Collection<ConfigStatusMessage>`, i18n keys
`config-status.[information|warning|error|pending].<suffix>`) lets a handler surface config
validation errors to the UI. This appears to be an older/optional 2.x-era pattern — check whether
current-generation bindings (Shelly, X-Sense) actually use it before treating it as a required
pattern; plain Thing status + validation inside `initialize()` is the pattern actually observed in
this codebase so far.

## Configuration and Discovery Metadata

- Config parameters: set `unit` (with `unitLabel` if needed), `min`/`max`, `required`, `default` and `context` (`network-address`, `password`, …); keep the Java default identical to the XML default.
- Read the config once in `initialize()` and keep the object; don't call `getConfigAs()` per poll or command.
- Discovery: `withRepresentationProperty()` names a stable, unique property or config parameter that manually created Things have too, otherwise the Inbox shows duplicates. Never use the IP address when a serial number or MAC exists.
- `RefreshType.REFRESH` is handled explicitly and never sent to the device as a command.
