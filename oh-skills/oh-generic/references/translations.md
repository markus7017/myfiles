# i18n / Translations — Crowdin Workflow

<!-- KEYWORDS: Crowdin, translations, i18n, EN DE, untranslated strings, crowdin.com, properties file -->

## Ground Rule

**Never edit `*_de.properties` (or any non-EN language file) directly.** All EN→DE (and other
locale) translations are managed through Crowdin. Local edits create merge conflicts when Crowdin
syncs back.

The EN source file (e.g. `<binding-id>.properties`) is the only file edited locally. It is the
source of truth for all strings.

---

## Crowdin Project

| Item | Value |
|---|---|
| Project | `openhab-addons` |
| Editor URL | `https://crowdin.com/editor/openhab-addons/<file-id>/en-de` |
| Login | GitHub account (same as for openhab-addons PRs) |
| Source file | `<binding-id>.properties` |
| Target | `<binding-id>_de.properties` |
| Filter | `?view=comfortable&filter=basic&value=0` (shows untranslated strings) |

The `<file-id>` in the URL is Crowdin's internal ID for that binding's properties file — look it
up once per binding and record it in the binding-specific skill.

---

## Local File Locations

```
src/main/resources/OH-INF/i18n/<binding-id>.properties       # EN source — edit here
src/main/resources/OH-INF/i18n/<binding-id>_de.properties    # DE output — never edit
```

---

## Checking for Missing Translations

To find keys in the EN file that have no DE translation:

```bash
# From binding root
comm -23 \
  <(grep -o '^[^=]*' src/main/resources/OH-INF/i18n/<binding-id>.properties | sort) \
  <(grep -o '^[^=]*' src/main/resources/OH-INF/i18n/<binding-id>_de.properties | sort)
```

This prints every key present in EN but absent from DE.

Alternatively, ask Claude to run the check and generate a review table (see workflow below).

---

## Translation Review Workflow

When adding new EN strings (new device, new channel, new config param), use this workflow to get
DE proposals reviewed before applying to Crowdin:

### Step 1 — Identify missing keys

Claude reads both files, diffs the key sets, and produces a review table:

| Key | EN string | Proposed DE |
|---|---|---|
| `thing-type.<binding-id>.example.label` | Example Device | Beispielgerät |
| `channel-type.<binding-id>.flood.label` | Flood detected | Überschwemmung erkannt |

### Step 2 — Review and edit

The user reviews the table, corrects any proposed DE strings, and confirms.

### Step 3 — Apply on Crowdin

Claude cannot auto-submit translations to Crowdin (no API token configured). The user applies the
approved DE strings manually:

1. Open the project's Crowdin editor URL.
2. Log in with GitHub.
3. Search for each key (use the search bar, filter "Untranslated").
4. Paste the approved DE string and save.

### Notes on DE translation style

- Device/product names stay in English (e.g. "Shelly Plus 1PM" — not translated).
- Channel labels: brief, noun-form preferred ("Flut erkannt", not "Flut wurde erkannt").
- Config descriptions: full sentences, end without period.
- Units and technical terms: use the same convention as existing DE strings in the file.

---

## Crowdin API (future)

If an API token is configured, translations could be applied programmatically via:

```
POST https://api.crowdin.com/api/v2/projects/{projectId}/translations
Authorization: Bearer {token}
```

The numeric project ID for `openhab-addons` would need to be looked up once via:

```bash
curl -H "Authorization: Bearer $CROWDIN_TOKEN" \
  "https://api.crowdin.com/api/v2/projects?identifier=openhab-addons" | jq '.data[0].data.id'
```

Store the token in the environment as `CROWDIN_TOKEN` if this workflow is set up.
