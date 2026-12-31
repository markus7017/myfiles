# Community Message Workflow

<!-- KEYWORDS: community message, forum post, DEV build, openhab.org, create community message -->

**Trigger:** user says `create community message`

1. Branch `shelly_X` → build name `X` (strip `shelly_` prefix)
2. OH version from `pom.xml` without `-SNAPSHOT` (e.g. `5.4.0`)
3. JAR URL: `https://github.com/markus7017/myfiles/blob/master/shelly/org.openhab.binding.shelly-{OH_VERSION}-SNAPSHOT-{X}.jar`
4. Verify file exists at `https://github.com/markus7017/myfiles/tree/master/shelly` before posting
5. Show the draft; after the user's OK post it with `~/.claude/scripts/discourse_post.py reply 56862 <file> --send` (public "Shelly Binding" thread; 169418 is not public, never post there)

**Post format** (bold section captions, one blank line after each section):

```
A new DEV build (_{X}_) is available. <one sentence describing main change>

Download: [org.openhab.binding.shelly-{OH_VERSION}-SNAPSHOT-{X}.jar]({JAR_URL}?raw=true)

**Bug fixes**
* <bullet per fix, user-facing language>

**Features**  ← omit if none
* <bullet>

**Breaking changes — action required**  ← omit if none
<summary>. Details: [Issue #NNNN](<url>)

**How to Test**
Refer to the [README](https://github.com/markus7017/myfiles/blob/master/shelly/README-{X}.md) for install instructions.

* [ ] <acceptance criterion — device model + expected behaviour>

Please share your test result by device model.

**Related**
* PR: <title linked>
* <#NNNN linked> — <issue title>

<varied closing — never repeat: "Happy testing ;-)" / "Enjoy testing ;-)" / "Thanks for your support! :pray:" / "Have fun :-)" / "Looking forward to your feedback! :slightly_smiling_face:">
```

Rules: JAR link uses `?raw=true`; no firmware version ask; no "copy to addons folder".

**Mechanics (confirmed 2026-08):** `myfiles` is already cloned locally at `/Users/mmichels/Dev/myfiles`
with admin push access — build the binding (`mvn clean install -pl :org.openhab.binding.shelly`, JAR
lands in `target/org.openhab.binding.shelly-{OH_VERSION}-SNAPSHOT.jar`), `cp` it to
`myfiles/shelly/` under the `-{X}.jar` build-name pattern above, then run `./push.sh` in the `myfiles` repo. Same JAR-link pattern and README can be
reused directly in an issue comment when Discussions isn't usable (see `pr-templates.md` §GitHub
Discussions).
