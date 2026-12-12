# i18n / Translations — Crowdin Workflow (Shelly)

<!-- KEYWORDS: Crowdin, translations, shelly.properties, shelly_de.properties, i18n, EN DE, untranslated strings, crowdin.com -->

> **Generic Crowdin workflow** (ground rule, review workflow, missing-key check, DE style notes,
> future API) is canonical in [`oh-generic/references/translations.md`](../../../oh-generic/references/translations.md).
> This file has only the Shelly-specific project parameters.

## Shelly Project Parameters

| Item | Value |
|---|---|
| Editor URL | https://crowdin.com/editor/openhab-addons/1200/en-de |
| Source file | `shelly.properties` |
| Target | `shelly_de.properties` |
| File locations | `src/main/resources/OH-INF/i18n/shelly.properties` (edit), `shelly_de.properties` (never edit) |

The file ID `1200` in the URL is the Crowdin internal ID for the Shelly binding's properties file.

## Non-XML-Derived Keys

`message.manager.*` keys (Shelly Manager action/status messages) are referenced by Java via
dynamically constructed key names (see `ShellyManagerActionPage`, `ShellyManagerPage`) and have no
XML `<label>`/`<description>` source. Edit these directly in `shelly.properties` — running
`i18n:generate-default-translations` neither generates nor touches their values (only reorders
their position in the file). Everything else in the file (`channel-type.*`, `thing-type.*`,
`channel-group-type.*`, config parameter labels/descriptions) is XML-derived: edit the XML, then
regenerate.

## Missing-Translation Check

```bash
# From binding root
comm -23 \
  <(grep -o '^[^=]*' src/main/resources/OH-INF/i18n/shelly.properties | sort) \
  <(grep -o '^[^=]*' src/main/resources/OH-INF/i18n/shelly_de.properties | sort)
```
