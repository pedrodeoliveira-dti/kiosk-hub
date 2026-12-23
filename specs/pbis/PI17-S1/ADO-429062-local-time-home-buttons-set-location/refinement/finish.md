# Finish: ADO-429062 Show the location's local time, fix the Home buttons layout and simplify Set Location

## Verdict — VMS.Kiosk.Mobile
**Verdict**: Not Ready for PR — Stage 1 Failed: the Android build breaks at HEAD (`SessionLocationOption` call sites in `composeApp` still pass the `id`/`name` parameters that the shared addition T119 removed; the iOS call sites have the same problem). The android and ios follow-up additions named in Addition 1 — shared were not made.
**Date**: 2026-12-23 · **Branch**: `feature/ADO-429062-local-time-home-buttons-set-location` · **Head**: `9a05aa1e` · **Lanes**: shared, android, ios (+ repo docs, `.gitignore`)
**Scope**: Stages 0–1 only; the user stopped after Stage 1 failed. Stages 2–4 Not run.
**Converge**: shared — 2026-12-22, converged at `393b0e49` (pre-rebase); code committed after it (`9a05aa1e`, Addition 1 — shared) → `/speckit-converge shared` recommended · android — 2026-12-22, converged at `4e285207` (pre-rebase) · ios — 2026-12-22, converged at `c0916dc0` (pre-rebase)
**Previous verdicts**: 2026-12-22 — Not Ready for PR (iPad contractor lookup error had no evidence; since recorded in smoke-tests.md)
**PR**: —

## Verdict — Mockoon
**Verdict**: Ready for PR
**Date**: 2026-12-23 · **Branch**: `feature/ADO-429062-local-time-home-buttons-set-location` · **Head**: `f20b211` · **Lanes**: mockoon (`docs/kiosk-levers.md`, `mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml`, `mockoon-configs/kiosk/vms-kiosk.json`, `specs/VMS-Kiosk/VmsKiosk_v1.yaml`; all inside `kioskScope`)
**Scope**: full (Stage 3 N/A: no UI lane)
**Converge**: mockoon — 2026-12-22, converged at `f20b211` (= HEAD)
**Previous verdicts**: none
**PR**: —

## Stage 0 — Work item alignment
**Re-checked 2026-12-23 (VMS.Kiosk.Mobile run)**: live rev 28, changed 2026-12-23T14:44Z by Azure Boards; Title, Description and Acceptance Criteria are identical to rev 27, 3 comments (unchanged). Rev 28 is a GitHub link sync 🟢: no requirement changed. The coverage table stands. Stage 0: Passed.

**Re-checked 2026-12-23 (Mockoon run)**: live rev 27, changed 2026-12-17T17:46Z, 3 comments: the same revision and comments as the 2026-12-22 run below. No new drift; the coverage table stands.

**ADO Rev**: 28 · **pbi.md snapshot**: 2026-12-17T14:05:00Z (rev 24) · **Drift**: rev 25 (comment, 2026-12-17 16:52Z: "ISN Contractor is always displayed") 🟢 restates the rule already in the rev 24 Description and FR-013, no new requirement; rev 26 (story points / effort) 🟢; rev 27 (backlog priority) 🟢; rev 28 (Azure Boards, 2026-12-23, link sync) 🟢. Description, Acceptance Criteria and Title are identical to the snapshot.

| Work item requirement (source wording) | Source | spec.md | Status |
|---|---|---|---|
| After Set Location, the clock shows the current time in the selected location's time zone, with daylight saving, on every screen that shows the clock | Description, Clock | FR-001, US1-AS2 | covered |
| Before a location is set, Location selection shows the device time | Description, Clock; AC 1 | FR-002, US1-AS1 | covered |
| 12-hour time with AM/PM, date as weekday, month and day | Description, Clock; AC 1, 3 | FR-003, US1-AS1/AS3 | covered |
| Same format on both platforms, whatever the device's region or 24-hour setting | Description, Clock; AC 3 | FR-003, US1-AS3, SC-002 | covered |
| No time zone label next to the time | Description, Clock; AC 4 | FR-004, US1-AS4, SC-003 | covered |
| Time zone read from the API; nothing hard-coded or guessed | Description, Clock | FR-005, FR-005a | covered |
| One Set Location button, on both platforms; the iOS navigation bar one removed | Description, Set Location; AC 7 | FR-006, US4-AS3 | covered |
| … "under the location dropdown" | Description, Set Location; AC 7 | Clarification 2026-12-17 (bottom right, Figma `1:19111`) | excluded |
| Set Location disabled until a location is picked | Description; AC 5 | FR-007, US4-AS1 | covered |
| Set Location opens Home with the list's data, no extra `GET /locations/{id}` | Description; AC 6 | FR-008, FR-008a, US4-AS2, SC-004 | covered |
| "Welcome to" and the location name only; account name removed | Description, Welcome block; AC 8 | FR-009, US2-AS1 | covered |
| Four buttons, one centred column, same width, order New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out | Description, Action buttons; AC 9 | FR-010, US2-AS2 | covered |
| Blue / blue / dark grey / outline | Description; AC 9 | FR-011, US2-AS2 | covered |
| Text only, no icons; 500 × 64, 32 apart | Description; AC 9 | FR-010, FR-012 | covered |
| ISN Contractor at every location; the setting only affects QuickCheck | Description; AC 10; comment 2026-12-17 | FR-013, US3-AS1, SC-005 | covered |
| Each button opens the same flow as today | Description; AC 11 | FR-014, US2-AS3 | covered |
| The column stays centred in landscape and portrait | Description, Action buttons | FR-015 (landscape); portrait: Clarification 2026-12-21, Out of Scope | excluded |
| Not included: language control and top bar menu | Description, Scope | Out of Scope | excluded |

No `missing` requirement. Stage 0: Passed.

## VMS.Kiosk.Mobile — review

Diff: `origin/native...HEAD` (`origin/native` = `dd70de02`, fetched 2026-12-23; the branch contains it). 27 commits, 152 files, +4676 / −1792. Since the 2026-12-22 run, one new commit: `9a05aa1e fix(shared): keep the list badging flag and derive location option id and name` (T118, T119: finish S1, S5). Working tree clean.

Gate items: open tasks are T069 and T097 (previews compiled, not rendered: accepted by the user on 2026-12-22) and T103 [HUB] (deferred until after the merge, by plan). `checklists/requirements.md` has no open item.

### Stage 1 — Mechanical

Run by the agent on 2026-12-23 at `9a05aa1e`, macOS, from the repo root, default JDK 17. Stopped at the first failure, at the user's choice.

| Check | Command | Result |
|---|---|---|
| Android build | `./gradlew :composeApp:assembleInternalDebug` | **Failed** |
| Lockfile drift, ktlintCheck + detekt, iOS framework, iOS app build, SwiftLint, `:shared:allTests`, `:composeApp:testInternalDebugUnitTest`, coverage gate | as in the pre-flight-check skill and profile | Not run (user stopped after the failure) |

#### Key output
```
e: …/composeApp/…/ui/session/location/SessionLocationScreen.kt:162:9 No parameter with name 'id' found.
e: …/composeApp/…/ui/session/location/SessionLocationScreen.kt:163:9 No parameter with name 'name' found.
e: …/composeApp/…/ui/session/location/SessionLocationScreen.kt:167:9 No parameter with name 'id' found.
e: …/composeApp/…/ui/session/location/SessionLocationScreen.kt:168:9 No parameter with name 'name' found.
e: …/composeApp/…/ui/session/location/components/SessionLocationPickerSheet.kt:94:9 No parameter with name 'id' found.
e: …/composeApp/…/ui/session/location/components/SessionLocationPickerSheet.kt:95:9 No parameter with name 'name' found.
e: …/composeApp/…/ui/session/location/components/SessionLocationPickerSheet.kt:99:9 No parameter with name 'id' found.
e: …/composeApp/…/ui/session/location/components/SessionLocationPickerSheet.kt:100:9 No parameter with name 'name' found.
FAILURE: Build failed with an exception.
BUILD FAILED in 5s
```

Cause: `9a05aa1e` changed `SessionLocationOption` to `SessionLocationOption(val location: KioskLocation)`. Call sites still using the old constructor (`grep -rn "SessionLocationOption("`):
- android main: `SessionLocationScreen.kt:161,166`, `components/SessionLocationPickerSheet.kt:93,98` (preview fixtures)
- android test: `SessionLocationLoaderTest.kt:13`, `SessionLocationControlsTest.kt:13`
- ios app: `iosApp/iosApp/Screens/Session/Location/SessionLocationPreviewStates.swift:7,15`
- ios test: `iosApp/iosAppTests/Screens/Session/Location/SessionLocationViewTests.swift:13,18`

Addition 1 — shared names exactly these sites and hands them to `/speckit-addition android` and `/speckit-addition ios`; neither has run. The Xcode build was not run here, but the Swift sites use the removed `id:`/`name:` labels, so it will fail too. Stage 1: **Failed**.

### Stage 2 — Code review
Not run (stopped after Stage 1). Open findings from the 2026-12-22 run that this run did not re-check: S2 (release dependency, accepted), S3 (`.gitignore` `/.vms-proxy/`), S4 (duplicate kit tests), S6 (`bordersButtonPrimary` unconfirmed), S7 (stale Android comments), S8 (commit shape), C1 (pre-rebase convergence shas), Q1 (`valueAllowlistRegexFlags`). S1 and S5 are addressed by `9a05aa1e` (T118, T119); re-review on the next run.

### Stage 3 — Tablet & parity
Not run. Open from 2026-12-22: T1 (iPad Home ~5 pt overflow), T2 (no Pixel Tablet capture), T3 (iOS Location select not scrollable).

### Stage 4 — QA and spec
Not run. The 2026-12-22 blocker (iPad contractor lookup error, EM-10) now has a recorded iPad run in smoke-tests.md (hub commit `65b4789`); the next run's QA stage must confirm it. T118 changes behaviour (badging fallback), so the next run should check that its evidence is the new mapper test.

```
[ ] scope  [ ] ACs  [~] tasks  [ ] evidence (landscape only, both platforms)  [ ] observability  [ ] repo docs  [x] risks
```
- tasks: T069, T097 open (accepted); T103 deferred by plan. The Android/iOS call-site fixes for T119 have no task yet.
- Other items not assessed in this run.

### Risk acceptances and overrides
- **Landscape only** (user, 2026-12-21): no portrait layout, preview or evidence. Hub §12 / ADR-0002 and repo `native-ux.md` §5 still say otherwise.
- **T069 / T097 previews compiled, not rendered** — accepted by the user, 2026-12-22.
- **iPad unhappy paths EM-15, EM-16, EM-17, empty list, EM-21** — dropped by the user, 2026-12-22. Android covers them.
- **iPad taps via AXe HID**, not XCUITest or a person — user decision, 2026-12-22.
- **SNAP-05 (Chucker)** replaced by app and Mockoon request logs.
- **EM-22 STG end to end** — not possible until the BFF sends the setup and real zones (spec Assumptions).
- **S2 release dependency** — user, 2026-12-22: merge, flag the dependency. `native` must not ship until the BFF sends each location's setup.
- **Pre-existing flaky test**: `SessionTeardownTests.aSessionEndClearsHoldsThatNeverReportBack` (not in this diff).
- **Leaked STG cookie in pre-rebase commits** — resolved (user, 2026-12-23): handled; the cookie rotates every 24 hours.
- **Stopped after Stage 1** — user, 2026-12-23.

> Sections A and B below are from the 2026-12-22 run and are not refreshed by this run. Regenerate them on the next `/speckit-finish app`.

### A. Out-of-code changes
This list is pasted into the PR or work item by hand.
- [ ] **Cross-repo: Mockoon.** The app relies on the kiosk Mockoon location list carrying each location's setup and real zones (`feature/ADO-429062-…`, 3 commits). The Mockoon PR needs its own `/speckit-finish mockoon` and must be merged and deployed from `master` for the app's mock to work. The Mockoon working tree also has an uncommitted change to `mockoon-configs/kiosk/vms-kiosk.json`.
- [ ] **External dependency: kiosk BFF / STG proxy.** `GET /locations` must return each location's full setup (visitor types with requirements, arrival instructions, contractor badging, automatic checkout) and a real IANA zone, resolved through VMS `GET /time-zones` (spec Contract Impact). This is a separate BFF work item, not yet created. Until it ships, `native` must not go to a real environment (S2).
- [ ] **Generated services catch-up.** The kiosk contract regeneration also brings new check-out, visit inactivity and contractor fields that aren't adopted yet. Behaviour is unchanged (EM-23). Follow-up: `valueAllowlistRegexFlags` (Q1).
- [ ] **Design.** Confirm `bordersButtonPrimary` (blue60) in the Odyssey library, and the ISN Contractor raw 1 px border, with design.
- [ ] **PO question.** What should contractor badging "off" still change (FR-013 vs `RegisterTypeViewModel` routing)?

### B. Pull request description

**Title**: `feat(shared): show the location's local time, a four-button Home and one-step Set Location` (91 characters)

```md
## Work Item

AB#429062

## Description

- The Home and Location select clock now shows the location's local time, with daylight saving, as one shared 12-hour text ("9:18 AM" / "Tuesday, April 19") on Android and iPad, whatever the device region, with no time zone label. An unresolvable zone falls back to the device time and logs one line (zone and location id only).
- Home is one centred 500-wide column of four text buttons: New Visitor, Prescheduled or Returning Visitor (blue), ISN Contractor (dark grey, now shown at every location) and Check Out (outline). The account name is gone from the welcome block.
- Set Location is a single button at the bottom right (the iPad navigation bar one is removed) and opens Home straight from the loaded list, with no `GET /locations/{id}`, no loader and no failure toast.
- The kit gains `LargeSecondary` / `.largeSecondary` and `OutlinedLarge` / `.outlinedLarge`; new tokens `bordersButtonPrimary`, `homeButtonColumnWidth`, `homeClockToWelcomeGap`.
- The kiosk services are regenerated from the current contract (catch-up, behaviour unchanged) and again for the location list's setup fields. `.gitignore` also ignores the local `.vms-proxy/` folder (unrelated tooling).
- **Depends on the BFF** sending each location's setup and a real zone in `GET /locations`; until then STG gets an empty setup and the device-time clock.

## Pre-flight Results
| Check | Result |
|-------|--------|
| Lockfile drift | PASS |
| ktlintCheck | PASS |
| detekt | PASS |
| Android build | PASS |
| iOS framework | PASS |
| iOS app build | PASS |
| SwiftLint | PASS |
| Unit tests | PASS |

`:composeApp:testInternalDebugUnitTest` and `koverVerifyMain` (both modules) also pass.

## Links

* Work item: https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429062
* Figma: https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19109&m=dev

## Testing Steps
Against the kiosk Mockoon (port 3002) from the matching Mockoon branch, tablet in landscape, device zone different from US Central / Pacific.
1. Location select, nothing picked: the clock shows device time as "h:mm AM/PM" over "Weekday, Month d"; a single "Set Location" bottom right, disabled.
2. Pick North Gate: the clock switches to Central time; "Set Location" enables. Tap it: Home opens at once, and the network inspector shows no `GET /locations/{id}`.
3. Home at North Gate (contractor badging off): "Welcome to" + "North Gate", no account name; four buttons in order, 500 × 64, 32 apart; ISN Contractor is present.
4. Tap each button: Register a New Visit, Check In, contractor scan (ISN ID `ISN-00000001`), Check Out.
5. Set Refinery Main Entrance: Home shows Pacific time. Set Harbor Office (zone "UTC"): Home shows device time and logs one `[Clock] Location zone unresolved` line.
6. Device locale pt-BR + 24-hour: the clock still reads "h:mm AM/PM" / "Weekday, Month d" in English on both screens.
7. Regression: `+mock-nolocations` → empty state; list 500 → "Refresh Page"; after a restart, a location whose detail is 404 → "Invalid location" toast.

## Screenshots and Recordings (when affecting UI)

| Screen | Android | iPad |
|---|---|---|
| Location select, nothing picked (landscape) | | |
| Location select, North Gate picked (landscape) | | |
| Home, North Gate (landscape) | | |
| Home, Refinery — Pacific time (landscape) | | |
| Home, pt-BR 24-hour (landscape) | | |
| Portrait | n/a — landscape only | n/a — landscape only |

## Design-system deviations (when implementing a Figma frame)
- `1:19155`, `1:19111` bind "Welcome to", the location name and "Please Select a Location" to raw `#000000` → code uses `textBasePrimary`, because raw values are not tokens
- `1:19158` binds the New Visitor / Prescheduled fill to raw `#2355e7` → code uses `surfaceButtonPrimaryBold`, the nearest token
- `1:19158` binds button labels to raw `#f8faff` / `#fdfeff` → code uses `textButtonContrast`
- `1:19158` binds the Prescheduled border `Borders/button-primary` in the fill colour → not drawn, because it is invisible
- `1:19158` binds a raw 1 px `#fbfcff` ISN Contractor border → not drawn, waiting for design confirmation
- `1:19158` binds the Check Out fill to `Surface/button` (`#ffffff`), not in `SemanticColors` → code uses `surfacePrimary`
- `1:19158` binds the Check Out border to `Borders/button-primary` → new `bordersButtonPrimary` = `CoreColors.blue60`, not yet confirmed in the Odyssey library
- `1:19158` draws no disabled state for the dark-grey fill or the 64-tall outline → code reuses `surfaceButtonPrimaryBoldDisabled`
- `1:19150` / `1:19158` 45 gap and 500 column width are measurements, not tokens → `KioskDimens.homeClockToWelcomeGap` / `homeButtonColumnWidth`

## Checklist

* [ ] Work item linked
* [ ] Unit tests have been added/modified
* [ ] Test coverage is above 85%
* [ ] Manual NowSecure sandbox scan successful
* [ ] New high-frequency Actions (e.g. per-keystroke text bindings) are classified `ActionTelemetry.None` in the ViewModel's `telemetry()` override — the default `Breadcrumb` floods the ~64-entry Crashlytics window
```

Checklist support (not part of the PR text): *Work item linked*: `AB#429062` is present. *Unit tests*: the evidence supports it (SessionClockText, SessionHomeViewModel, SessionLocationViewModel, LocationSummaryMapper, Swift Home/Location/KioskButton tests). *Coverage*: `koverVerifyMain` passes the repo's current per-module minimums; this run gives no figure for "above 85%". *NowSecure*: not run. *High-frequency Actions*: none added (n/a).

Screenshot cells → files in `smoke-tests-screenshots/`:

| Cell | Android | iPad |
|---|---|---|
| Location select, nothing picked | `snap01-android-location-nothing-picked-landscape.png` | `snap01-ipad-location-nothing-picked-landscape.png` |
| Location select, North Gate picked | `snap03-android-location-picked-landscape.png` | `snap03-ipad-location-picked-landscape.png` |
| Home, North Gate | `snap06-android-home-north-gate-landscape.png` | `snap06-ipad-home-north-gate-landscape.png` |
| Home, Refinery | `snap13-android-home-refinery-landscape.png` | `snap13-ipad-home-refinery-landscape.png` |
| Home, pt-BR 24-hour | `snap16-android-home-ptbr-24h-landscape.png` | `snap16-ipad-home-ptbr-24h-landscape.png` |

## Mockoon — review

Diff: `git -C ../empower-hub/repos/Mockoon diff origin/master...HEAD` (origin/master `222bf43`, fetched 2026-12-23; the branch contains it). Commits: `fc3feb4` feat, `374cc71` merge of `master`, `f20b211` docs. 4 files, +260 / −137. Hub boundary: no hub path, task, spec ID or `SMOKE-TEST-SETUP` in the diff (grep). Working tree: one uncommitted change, not on the branch: `vms-kiosk.json` loses its final newline (left by a CLI/smoke-test run; see 🟢 H1).

### Stage 1 — Mechanical

| Check | Command (from the Mockoon root) | Result |
|---|---|---|
| Changed env file is valid JSON (working tree and HEAD) | `python3 -m json.tool mockoon-configs/kiosk/vms-kiosk.json`; `git show HEAD:… \| python3 -m json.tool` | Passed |
| Merge | `node scripts/merge-configs.js --input ./mockoon-configs --output <scratchpad>/merged.json` | Passed: exit 0, "Merged 7 config(s), 458 routes", 0 duplicate warnings |
| UUIDs | routes + responses of `vms-kiosk.json` (python) | Passed: 35 routes, 280 responses, 0 duplicates; `8f3c4957…` once |
| Contract copy | `cmp specs/VMS-Kiosk/VmsKiosk_v1.yaml mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` | Passed: identical |
| Serve | `npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002` | Passed: "Server started on port 3002" |
| Levers (`X-ISN-Account: kAcme01Rfn=`) | `curl` per lever, below | Passed |
| Mock vs contract (EM-20) | branch contract parsed with js-yaml (scratchpad); list items vs `LocationSummary`; examples vs bodies | Passed |
| Installed build vs new mock (EM-18) | `origin/native` `dd70de02` `internalDebug` on the Android tablet emulator, against this branch's mock | Passed (Stage 4) |

#### Key output

```
GET /v1/locations                                   200  3 items: North Gate {id 12, Central Standard Time, CST, -360},
                                                         Refinery Main Entrance {id 7, Pacific Standard Time, PST, -480},
                                                         Harbor Office {id 0, UTC, UTC, 0}
GET /v1/locations  (+mock-nolocations)              200  {"message":{"locations":[]}}
GET /v1/locations  (+mock-server-error)             500  {"error":{"message":"server_error"}}
GET /v1/locations/11111111-0000-4000-8000-000000000001  200  North Gate, Central
GET /v1/locations/11111111-0000-4000-8000-000000000002  200  Refinery Main Entrance, Pacific
GET /v1/locations/11111111-0000-4000-8000-000000000003  200  Harbor Office, zone "UTC"
GET /v1/locations/11111111-0000-4000-8000-000000009999  404
list item == its detail (id, name, timeZone, visitorArrivalInstructions, visitorTypes, contractorBadging, automaticCheckout):
  North Gate equal · Refinery Main Entrance equal · Harbor Office equal; isContractorBadgingEnabled == contractorBadging.isEnabled on all three
LocationSummary required [id, name, timeZone, isContractorBadgingEnabled]; every list item: extra [] missing []
LocationsTwo example == mock list body: true · LocationHarborOffice example == mock detail body: true
```

Notes: Ruby 2.6's YAML parser (psych) rejects `VmsKiosk_v1.yaml:2456` (`(HH:mm)` in a flow mapping, `AutomaticCheckout`). The line is unchanged from `master` and js-yaml parses the file, so it is not a finding. A `jq` "Invalid escape" on the Refinery bodies came from zsh's `echo` in the check script, not from the mock: the served bytes hold `\\p{Extended_Pictographic}`, as on `master`.

### Stage 2 — Code review

Two passes: the `code-reviewer` agent (profile quality gates, contract safety) and the built-in `code-review` skill (`high`: the contract changed). Merged and deduplicated.

🔴 Must Fix — none.

🟡 Should Fix
- **M1 · `specs/VMS-Kiosk/VmsKiosk_v1.yaml:2315`** (and the copy): the `isContractorBadgingEnabled` description now says only "Kept for installed builds; the kiosk reads `contractorBadging.isEnabled`".
  - The contract does not say what a client does when the optional setup fields are missing. It also doesn't say the two badging values must agree.
  - The app falls back to `isContractorBadgingEnabled` (`LocationSummaryMapper.kt:15-16`). A missing `visitorTypes` maps to an empty list; that is the accepted STG shape (EM-19, `contracts/locations-list.md` → Consumers).
  - Both passes found this. The `code-review` skill rated it important, with "the Contractor button disappears". Checked in code: that doesn't happen. `isEnabled` falls back to the old field, and FR-013 shows ISN Contractor at every location. Graded 🟡: the gap is in the BFF team's reading of the contract, not in runtime behaviour.
  - Suggested text: "…the kiosk reads `contractorBadging.isEnabled` and falls back to this field when `contractorBadging` is absent; both must agree."
- **M2 · `mockoon-configs/kiosk/vms-kiosk.json:1024`**: the Harbor Office label "200 Harbor Office - zone the app can't resolve" breaks the convention "200 " + the contract example summary (`VmsKiosk_v1.yaml:3488`: "Harbor Office - zone \"UTC\" the app can't resolve, North Gate's setup"). Cosmetic; testers pick responses by label.
- **M3 · `docs/kiosk-levers.md:77-82`**: the examples hard-code standard time (CST −360, PST −480). The `TimeZone` schema says `utcOffsetMinutes` is the current offset with DST. That's right in December and wrong from 2027-03-14. The app ignores offset and abbreviation, so nothing visible breaks. `contracts/locations-list.md:22` records the choice, but the repo doesn't. Add one line to the levers doc so nobody "fixes" it in summer.

🟢 Looks Good
- **Additive.**
  - `LocationSummary.required` is unchanged.
  - The four new properties are optional and identical to `LocationConfiguration`'s (`:2316-2328` vs `:2349-2361`).
  - The detail schema is unchanged, and the `LocationsTwo` key is kept.
  - Installed builds ignore the new keys (`kioskJson`, `ignoreUnknownKeys = true`, `KioskApiSupport.kt:27` on `origin/native`), and EM-18 confirms it on a tablet.
- **YAML anchors.**
  - The old `&tzCst` had four users; all now point at `*tzCentral` or `*tzPacific`, and no stale alias is left.
  - The new setup anchors are character-for-character copies of the old inline detail bodies.
  - Only the zones changed in `LocationNorthGate` and `LocationRefinery`.
- **Zone data.** "Central Standard Time" and "Pacific Standard Time" are Windows ids the app maps (`SessionHomeZone.kt:27,30`). VMS ids 12 and 7 match research's STG capture; the old id 10 was Arizona. "UTC" isn't mapped, so Harbor Office does exercise the fallback.
- **Agreement.** Contract text (`:395-397`, `:432-434`), mock labels and `docs/kiosk-levers.md:77-82` agree.
- **Plan coverage.** Everything the plan promised for the lane is in the diff (T001–T009, T105–T106).
- **Out of scope, untouched.** `mockoon-configs/kiosk-qa/` still serves the light list, as recorded.
- **H1 (housekeeping).** The uncommitted final-newline removal in `vms-kiosk.json` isn't part of the branch. Restore it before the next commit: `git -C ../empower-hub/repos/Mockoon restore mockoon-configs/kiosk/vms-kiosk.json`.

Open questions (not blocking):
- "UTC" is itself a valid Windows zone id. If `SessionHomeZone` ever maps it, Harbor Office silently stops proving the fallback. A VMS display label such as "(UTC-06:00) Central Time (US & Canada)" would never resolve. R9 chose "UTC" on purpose.
- The `TimeZone` schema example (`:2287-2290`: id 10, CST, −300) predates this diff. It already has a Known drift row in `docs/engineering/sources-of-truth.md`.

| Quality gate (mockoon profile) | Status | Evidence |
|---|---|---|
| 1 Changed env file is valid JSON | PASS | Stage 1 |
| 2 `merge-configs.js` exits 0, no new duplicate | PASS | Stage 1; new UUID unique |
| 3 Kiosk env starts on 3002 | PASS | Stage 1 |
| 4 Declared shape for every lever; nothing undeclared | PASS | Stage 1 curls; list items ⊆ `LocationSummary`; `…0003` detail = `LocationHarborOffice` example |
| 5 Additive/breaking stated; copy matches | PASS | "Additive" in `contracts/locations-list.md:3` and plan; `cmp` identical. The repo text doesn't use the word: say it in the PR (section B) |
| 6 New lever documented | PASS | `docs/kiosk-levers.md:77,81-82` |
| 7 Only kiosk scope; no pipeline/Dockerfile | PASS | `git diff --name-only` = the 4 kiosk files |

Repo skills: none for Mockoon (profile). Design system: N/A.

### Stage 3 — Tablet & parity
N/A: no `android` or `ios` change in this repo.

### Stage 4 — QA and spec

Traced inline by this run (the lane's rows are mechanical; the `qa-reviewer` agent was not spawned).

| Scenario / SC / Evidence row | Lane | Evidence | Status |
|---|---|---|---|
| EM-20 mock mirrors the contract | mockoon | Stage 1 (T009 re-run 2026-12-23 at `f20b211`) | Covered |
| EM-18 installed build vs new mock | mockoon | `origin/native` `dd70de02` `internalDebug`, emulator `Kiosk_Tablet_Figma_API37` (2388×1668, landscape, API 37, zone America/Sao_Paulo), branch mock on 3002 via `adb reverse`, mock sign-in, account Acme Refining, Menu → Sign Out → sign in. `GET /v1/locations` → 200; the sheet lists North Gate, Refinery Main Entrance, Harbor Office. Picked Refinery, tapped Set Location (`adb shell input tap`). Mock log after the tap: `GET /v1/locations/11111111-0000-4000-8000-000000000002 200` (14:37:00Z), then Home for Refinery Main Entrance (old layout: "6:37 AM · PST", ISN Contractor shown) | Covered (Android; landscape). Screens kept in the run's scratchpad only |
| FR-005 (zone from the API) / FR-005a lever (Harbor Office) | mockoon | Stage 1 curls; Harbor Office used by the app smoke tests (AND-16, IOS-11) | Covered |
| FR-008a (list carries the setup) | mockoon | list item == detail for all three (Stage 1) | Covered |
| EM-15, 16, 17, empty list | mockoon-backed, app lanes | recorded in the VMS.Kiosk.Mobile review above (AND-23, AND-18/19, AND-21, AND-20) | Covered there |
| EM-22 STG end to end | — | needs the BFF | Accepted risk (spec Assumptions) |

Security & privacy: the mock holds synthetic data only (fixed ids, "Acme Refining", sample names); no secrets, tokens or real visitor data in the diff.

```
[X] scope  [X] ACs  [X] tasks  [X] evidence (N/A orientations: no UI; EM-18 on the Android tablet, landscape)  [X] observability (N/A)  [X] repo docs (docs/kiosk-levers.md)  [X] risks
```
- tasks: T001–T009, T105, T106 all `[X]`; no open mockoon task.
- repo docs: `docs/kiosk-levers.md` updated for the list and `…0003`.

### Risk acceptances and overrides
- `code-review` finding on `VmsKiosk_v1.yaml:2315` downgraded from important to 🟡 M1 after checking the app's fallback (`LocationSummaryMapper.kt:15-16`) and the accepted STG shape (EM-19). Agent's decision, on record here.
- EM-18 run on Android only; the user chose the device run (2026-12-23). iPad not run: the decode and the detail call are in `shared`, common to both platforms.

### A. Out-of-code changes
- [ ] After merge to `master`, the dev App Service redeploys. Tell the app team what changed: `GET /v1/locations` now has three items with their setup and real zones (Central id 12, Pacific id 7), and there is a new detail `…0003` Harbor Office (zone "UTC").
- [ ] Cross-repo: the VMS.Kiosk.Mobile PR (Set Location reads the setup from the list; services generated from this branch's contract) needs this change on the deployed dev mock. Until it merges, the app against the dev mock shows Home with no setup (empty visitor types). Merge this one first or together.
- [ ] `specs/VMS-Kiosk/VmsKiosk_v1.yaml` changed (additive): the real Kiosk BFF must return the setup on `GET /locations`, with `timeZone.name` as a Windows zone id (plan → External Dependencies, work item "to create").
- [ ] Hub drift that affects the PR step: `workspace.config.json` (`repos.Mockoon.git: "azure-devops"`) and the profile's Identity (`az repos pr create … --work-items`) say Azure Repos, but `origin` is `https://github.com/ISN-Software-Corp/Mockoon.git`. A Known drift row exists (T104). `/speckit-pull-request mockoon` must open the PR on GitHub, linked with `AB#429062`.

This list is pasted into the PR or the work item by hand.

### B. Pull request description

No PR template; the commit/PR convention isn't documented in the repo (profile → Open questions), so this follows `<type>: <description>` like the branch's commits.

```
Title: feat: kiosk locations list carries each location's setup, with real zones and a third location

AB#429062

## Description
- `GET /v1/locations` returns each location's kiosk setup (visitor types, contractor badging, automatic checkout,
  arrival instructions), the same as its `GET /v1/locations/{id}`, so the kiosk can set a location from the list.
- Contract change is **additive**: `LocationSummary` gains four optional properties with the `LocationConfiguration`
  schemas; required fields and the detail route are unchanged. Installed builds ignore the new keys and keep using
  the detail.
- Mock zones are real Windows ids: North Gate → Central Standard Time (VMS id 12), Refinery Main Entrance → Pacific
  Standard Time (id 7). Examples use standard time (static mock).
- New location Harbor Office `11111111-0000-4000-8000-000000000003`, zone "UTC", which the app can't resolve:
  the Home clock falls back to the device time.
- `docs/kiosk-levers.md` lists the new list content and the `…0003` lever; the contract copy in
  `mockoon-configs/kiosk/assets/` is byte-identical.

## Testing Steps
Start: `npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002`
Every call sends `-H 'X-ISN-Account: kAcme01Rfn='` (shown as `$H`).
- `curl $H localhost:3002/v1/locations` → 200, three locations, each with its setup
- `curl $H -H 'X-ISN-App-Version: 1.0.0+mock-nolocations' localhost:3002/v1/locations` → 200 empty list
- `curl $H -H 'X-ISN-App-Version: 1.0.0+mock-server-error' localhost:3002/v1/locations` → 500
- `curl $H localhost:3002/v1/locations/11111111-0000-4000-8000-00000000000{1,2,3}` → 200 North Gate (Central),
  Refinery (Pacific), Harbor Office ("UTC")
- `curl $H localhost:3002/v1/locations/11111111-0000-4000-8000-000000009999` → 404
- `node scripts/merge-configs.js --input ./mockoon-configs --output /tmp/merged.json` → exit 0
- `cmp specs/VMS-Kiosk/VmsKiosk_v1.yaml mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` → no output
- An installed (current) kiosk build against this mock still lists the locations and opens Home after Set Location.
```
