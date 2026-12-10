---
name: figma-flow-parity
description: Compare a Figma flow with the native kiosk app running on the Android tablet emulator and the iPad simulator, and deliver a PDF. Walks every path the Figma section draws (happy path, no results, cancel, load failure, API errors 500/409, success) on both apps through the agent bridge, screenshots each screen, simulates failures with a local fault proxy that never lets a write reach STG, then produces three stacked flowcharts (Figma, Android, iPad) with numbered difference markers, screen-by-screen pages and a table of what was tested. Use whenever someone pastes a Figma link and asks to compare it with the app, check the app against the design, find UI or functional differences between Figma and Android/iPad, take screenshots of a flow and compare them with Figma, or asks for a parity report or flowchart ("compare o figma com o app", "fluxograma figma vs android", "tira prints e compara com o figma"), even if they name only one platform. Usage: /figma-flow-parity <figma link> <feature>.
---

# figma-flow-parity

Turns "does the app match this Figma flow?" into evidence: screenshots of every path on both tablets, a numbered
list of every difference with where it comes from, and a PDF the team can read without running anything.

Usage: `/figma-flow-parity <figma link> <feature>`. `<feature>` is the hub feature name
([`docs/product/features/<feature>.md`](../../../docs/product/README.md): `check-out`, `check-in`, `register-visit`…),
which is also the screen map id in the app repo.

**Output** (a folder on the Desktop, never inside a repo):

```
~/Desktop/<feature>-figma-parity/
├── figma/      f01-<slug>.png …       one per Figma frame, plus 00-overview.png
├── android/    a01-<slug>.png …       one per captured screen
├── ios/        i01-<slug>.png …
├── run/        state.json, fault-rules.json, plan.md, relay and proxy logs
├── report.json                         the PDF's content (parity_report.py reads it)
├── report.html
└── <feature>-figma-android-ipad.pdf
```

Below, `RUN` stands for `~/Desktop/<feature>-figma-parity/run`. The scripts are this skill's own, in
[`scripts/`](scripts/) (standard library only), run from the hub root as
`python3 -I .claude/skills/figma-flow-parity/scripts/<script>`. Write the report in the language the user is talking
to you in (pt-BR in a Portuguese conversation); this file and the scripts stay in English.

## Ground rules

These exist because each one went wrong once; they are not ceremony.

- **Nothing is written to STG without the user's explicit OK.** The STG data reaches the app through the developer's
  dev proxy on 3003, and during a run the apps reach it only through the fault proxy (3004), where every write of
  the feature under test (its POST/PUT/PATCH/DELETE) has a `guard` rule, so it is blocked even when no error is
  being simulated. Real successes run on local Mockoon
  (3002). If a case can only be shown with a real write on STG, ask first and name exactly what would be written.
- **Leave other people's processes alone.** The dev proxy (3003), Mockoon (3002) and any bridge relay you did not
  start belong to the developer: never kill or restart them. Start your own on free ports and stop only those.
- **Never read `.vms-proxy/cookie.txt` or anything in `.vms-proxy/captures/`** (visitor personal data). Never put a
  real visitor's details in the report: STG test visitors and Mockoon fixtures only.
- **Figma is read-only.** No `use_figma`, no comments, no edits (the Figma MCP is used only when the user runs this
  skill: [hub constitution §8](../../../constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries)).
- **Restore what you changed, even when the run stops halfway** (step 7). Record the starting state before touching
  anything (step 0).
- **Do not invent.** A case you could not reproduce gets a placeholder that says why ("not captured: the keyboard
  cannot be opened on the simulator", "not tested: the data had only 2 visitors"). A difference you cannot explain
  is reported as unexplained, not given a rule.

## Procedure

### 0. Preflight (read-only)

1. Parse the link: `figma.com/design/<fileKey>/…?node-id=<a-b>` → `fileKey`, `nodeId = a:b`. No link: look the
   section up in the hub's [`docs/product/design-reference.md`](../../../docs/product/design-reference.md) and confirm it
   with the user.
2. Create the output folder and `run/`.
3. Devices: `adb devices` (one tablet emulator) and `xcrun simctl list devices booted` (one iPad). Check the app is
   installed: `adb shell pm path com.isn.vms.kiosk`, `xcrun simctl get_app_container <udid> com.isn.vms.kiosk`.
   No device → the `create-emulator` skill. No app → tell the user which build is missing (Android `internalDebug`,
   iOS `Debug`) and stop; do not build or install unasked. One platform missing → run the other and say so in
   the report.
4. Ports: `lsof -nP -iTCP -sTCP:LISTEN | grep -E ':30[0-9][0-9]|:87[0-9][0-9]'`. 3003 = dev proxy to STG (the
   developer's; it needs the VPN and their cookie), 3002 = Mockoon. 3003 down → run on Mockoon only and say so.
5. Save the starting state:
   `python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py save RUN/state.json`. Also note in
   `RUN/plan.md` the account and location each app is on (bridge `state` of the Home ViewModel) so step 7 can put
   them back.
6. Bridge: use the `isn-agent-bridge` MCP tools if this session has them, otherwise the repo's CLI. Both relaunch
   the app on Landing. How: `references/bridge.md`.

Run the scripts from the hub root (`.claude/skills/figma-flow-parity/scripts/…`); the repo path comes from
`workspace.config.json`.

### 1. Figma

1. `create_session` (file key + "read-only parity check"), then `get_metadata` on the section node. List every frame
   (name, id, position) and every annotation: arrow labels, sticky notes and text such as "User goes back to the
   beginning" or "the user can only search one query at a time". These are the flow's rules.
2. `get_screenshot` of the whole section (`maxDimension: 4096`) and of each frame (`maxDimension: 1600`). Each call
   returns an asset URL `https://www.figma.com/api/mcp/asset/<id>.png`: download it with `curl -sfL -o figma/fNN-<slug>.png`.
   Look at every image.
3. Draw the Figma flow as a graph in `run/plan.md`: nodes = frames, edges = the arrows and their labels, branches
   (no results, failure, error, cancel). Frames sit left to right in the order the visitor meets them; the
   section's position data gives the order when the arrows are ambiguous.

### 2. What the app is supposed to do

Read, so each difference can be classified as "follows a rule of the app" or "unexplained":

- hub [`docs/product/features/<feature>.md`](../../../docs/product/README.md) (what the native app does today, with
  sources);
- app repo `docs/plans/kiosk-native-rewrite/screen-map/screens.yaml` (the feature's entries), `native-ux.md`
  (presentation, flow container, chrome, keyboard), `design-notes.md` (tokens, frames that do not exist),
  `acceptance/<feature>.feature` when present;
- hub [`docs/product/web-kiosk-reference.md`](../../../docs/product/web-kiosk-reference.md) for how the web kiosk (what
  Figma shows) behaves.

### 3. Test plan

In `run/plan.md`, one row per Figma path plus the app-only states the screen map names (a 409, a timeout): what to
do on each platform, the data it needs, and where that data comes from: STG (through the fault proxy, 3004 → 3003),
Mockoon (3002), or an injected error. Typical set: happy path (1 and several items), search by each field, no results,
load failure + retry, cancel (confirm and keep), API error on the write (500), conflict (409), success screen and
its exit. Tell the user the plan in a few lines and go on; stop only for an STG write.

### 4. Drive the apps and capture

The apps never talk to the dev proxy directly during a run: start the fault proxy with the feature's writes in
`guard` and nothing in `fail` (`references/environment.md`), then point both apps at it, so STG data flows in and no
write flows out, whatever gets tapped:

```bash
python3 -I .claude/skills/figma-flow-parity/scripts/fault_proxy.py --rules RUN/fault-rules.json --port 3004 --upstream 127.0.0.1:3003 2> RUN/fault-proxy.log &
python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py set --port 3004      # both apps relaunch on Landing: log in again
```

Android first, then iPad, the same path in the same order, with the same file numbers when the screen is the same
(`a05-selected.png` ↔ `i05-selected.png`). For each screen: dispatch, let it settle, screenshot, **look at the
screenshot** before moving on. Recipes, the login sequence and the quirks (inactivity dialog, iPad keyboard,
debounced search) are in `references/bridge.md`.

### 5. Errors (fault proxy)

With the apps already on 3004, add a `fail` rule per case to `RUN/fault-rules.json` (the proxy re-reads it on every
request, no restart), walk to the screen, capture, and check the proxy log shows `(INJECTED)` for the call you meant
to fail. Remove the rule before a retry step. Per-case examples: `references/environment.md`. The feature's writes
stay in `guard` the whole run.

### 6. Success screens (Mockoon)

When STG lacks the data (one test visitor, no one checked in) or a success would write on STG, point the app at
Mockoon: `kiosk_mock_url.py set --port 3002` (Mockoon is local, so its writes are fine). A Mockoon location differs
from the STG one, so pick one of the mock's locations when the app asks. Note in the report which captures came
from Mockoon. A write on STG happens only after the user said yes to that exact write; then lift that one `guard`
entry for that one capture and put it back.

### 7. Restore

Always, also after an error:

1. `python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py restore RUN/state.json` (both apps
   relaunch on their original URL);
2. log in again and re-pick the original location if the app asks (it does after a Mockoon detour);
3. stop the fault proxy you started and any relay you started; check `lsof` shows 3004 free;
4. confirm with `kiosk_mock_url.py get` and say in the final message what is back where it was.

### 8. Compare and number the differences

Compare screen by screen: Figma ↔ Android, Figma ↔ iPad, Android ↔ iPad. Each difference gets a number and a kind:

| Kind | Marker | Meaning |
|---|---|---|
| `ui` | red | looks different from Figma, same behaviour |
| `functional` | orange | the app does something Figma does not, or the other way round (an extra modal, a different destination, data kept or lost) |
| `platform` | teal | iPad differs from Android |

Number `ui` and `functional` together in flow order, then the `platform` ones after them. For each, write what
Figma shows, what the app shows, and, as `rule`, the repo rule it follows (`native-ux.md §3`, `screen map check-out`)
or nothing. Put the iPad's version of a Figma difference in `ipad` ("same as Android", or how it differs, pointing to
the `platform` number). A functional table row says what was actually done on each device, not what the code says.

### 9. Build the PDF

Write `report.json` (format: `references/report-spec.md`; a complete real example: `references/example-report.json`)
and run:

```bash
python3 -I .claude/skills/figma-flow-parity/scripts/parity_report.py ~/Desktop/<feature>-figma-parity/report.json
```

It exits 1 and lists missing images; fix the paths. Then render page 1 with `pdftoppm -r 60 -f 1 -l 1 -png` and look
at it: pills over thumbnails, a lane subtitle running into the verdict box, a crowded column. Move nodes
(`col`/`row`), shorten labels and render again until page 1 reads cleanly.

### 10. Report back

In the user's language, short: where the PDF is, the functional differences (or "none"), how many UI and
iPad × Android differences, what could not be tested and why, and that the environment was restored (URLs, proxy
off). Offer the flowchart page as an image if they want to paste it somewhere.

## Limits

- The iPad simulator keyboard cannot be opened through the bridge, so keyboard-open screens on iPad are placeholders.
  On Android, `adb shell input tap` on the field opens it.
- The bridge cannot tap system alerts; on iOS the confirmation dialogs are driven through their ViewModel actions.
- The session inactivity warning appears after 90 s and the bridge does not reset it: capture each screen quickly,
  and recapture if the "Are you still there?" dialog shows up in a screenshot.
- A case that needs data neither STG nor Mockoon has (more than N items, a photo) is reported as not tested, unless
  the user agrees to add it to their local Mockoon.
