# Finish: ADO-429044 CheckPoint App - Shared Components: Search Picker

## Verdict — VMS.Kiosk.Mobile
**Verdict**: Ready for PR. Everything that blocked earlier runs is resolved:
- The last 🔴 (after "No matches", the next result kept the old scroll position) is fixed by T070 (54ebb1bf). Its unit test went red first, and the fix was checked on the emulator.
- Stage 0 and Stage 1 pass at 54ebb1bf.
- Every task is done.
- Every acceptance scenario has landscape evidence on both tablets.

The 🟡 items are optional; the PR lists the deviations.

**Date**: 2026-12-18 · **Branch**: feature/ADO-429044-shared-components-search-picker · **Head**: 54ebb1bf · **Lanes**: shared, android, ios (+ repo docs)
**Scope**: full. Stages 2–4 reviewed the delta `6ea0426a..7187407e` (android only: c8d424f4, 7187407e) with the review agents. The last delta `7187407e..54ebb1bf` (one line + one test, T070) was reviewed inline by this run, at the user's request for speed. The rest of
the branch was reviewed at 42ac9b8d and 6ea0426a; `git diff 6ea0426a..HEAD -- shared iosApp` is empty.
**Converge**:
- shared: 2026-12-18, converged at 42ac9b8d.
- android: converged at 96e7a641; not re-run after T048 and T062–T068 (🟡, see Stage 2).
- ios: 2026-12-18, converged at b4fcba86, plus T061 checked on the device.

**Previous verdicts**:
- 2026-12-18 at 7187407e: Not Ready. Reason: after "No matches", the next result kept the old scroll position (reproduced).
- 2026-12-18 at 42ac9b8d: Not Ready. Reasons: `project.pbxproj`, Android parity, in-picker layout, T025/T037 open, evidence gaps.
- 2026-12-18 at 6ea0426a: Not Ready. Reasons: android ✕ keyboard, new result not at the top, row inset and Close, T025 open, Android A4 with the keyboard hidden not run.

**PR**: —

## Stage 0 — Work item alignment
**ADO Rev**: 25 (changed 2026-12-17T17:46:38Z; re-read 2026-12-18 at 54ebb1bf, no newer revision, still one comment) · **pbi.md snapshot**: rev 23 · **Drift**: none that changes a requirement.
- rev 24: Effort and StoryPoints 8 → 5.
- rev 25: BacklogPriority changed.
- The one comment is a copy note.

🟢 PASS.

| Work item requirement | Source | spec.md | Status |
|---|---|---|---|
| Field + search modal (search field, Close, list, empty state) | Description 1 | FR-001, FR-002 | covered |
| Single selection | Description 2 | FR-010 | covered |
| Local list filtered on the device | Description 3 | FR-003 | covered |
| Per-screen copy, items (id, label, second line), selected id, empty text | Description 4 | FR-001, FR-006 | covered |
| Case- and accent-insensitive word-prefix matching | Description 5 | FR-004 | covered |
| Order kept | Description 6 | FR-014 | covered |
| ✓ on the selection, scrolled into view on open | Description 7 | FR-007 | covered |
| Clearing keeps focus and keyboard | Description 8 | FR-008 | covered |
| S1 Open the picker | AC | FR-007, US2-AS1 | covered |
| S2 Filter as you type | AC | FR-004, FR-005, FR-008 | covered |
| S3 No results | AC | FR-009 | covered |
| S4 Clear the search | AC | FR-008 | covered |
| S5 Pick an item | AC | FR-010 | covered |
| S6 Close without changing | AC | FR-011 | covered |
| S7 Reopen the picker | AC | FR-007, US2-AS7 | covered |
| S8 Keyboard with the search modal | AC | FR-012, US3 | covered |
| S9 Location selection uses the Search Picker | AC | FR-013, US1 | covered |

**Linked test cases.** SC-002 maps the 9 linked Test Cases (all in state Design, child task 429043 "QA Test") one to one:

| Test case | Scenario |
|---|---|
| 433811 | S1 |
| 433812 | S2 |
| 433813 | S3 |
| 433950 | S4 |
| 433951 | S5 |
| 433952 | S6 |
| 433953 | S7 |
| 433954 | S8 |
| 433956 | S9 |

## VMS.Kiosk.Mobile — review
- Diff `origin/native...HEAD`: 22 commits, 51 files.
- `origin/native` is one CI-only commit ahead (dd70de02, accepted earlier).
- No hub reference and no `SMOKE-TEST-SETUP` leftover in the diff.
- The working tree is clean.

### Stage 1 — Mechanical
Run at 54ebb1bf, from the repo root.

| Check | Command | Result |
|---|---|---|
| Lockfile drift | `./gradlew :composeApp:dependencies :shared:dependencies :dependencies --write-locks` + `./gradlew -p buildSrc dependencies --write-locks` + `git diff --exit-code` on the lockfiles | Passed (no drift) |
| ktlint + detekt | `./gradlew ktlintCheck detekt --continue` | Passed |
| Android build | `./gradlew :composeApp:assembleInternalDebug` | Passed |
| iOS framework link | `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64` | Passed |
| shared tests | `:shared:testAndroidHostTest :shared:iosSimulatorArm64Test` | Passed: UP-TO-DATE at 54ebb1bf (`shared/` unchanged); the same inputs ran at 7187407e with `--rerun`: 3052 run, 0 failed, 7 skipped (host), iOS simulator tests passed |
| composeApp tests | `./gradlew :composeApp:testInternalDebugUnitTest --rerun` | Passed: 387 run, 0 failed |
| Coverage gate | `./gradlew :composeApp:koverVerifyMain :shared:koverVerifyMain --continue` | Passed |
| iOS app build | `xcodebuild -scheme iosApp -configuration Debug -sdk iphonesimulator …` | Passed at 6ea0426a; carried forward because `iosApp/` and `shared/` are unchanged since then |
| SwiftLint | `cd iosApp && swiftlint lint` | Passed at 6ea0426a (2 warnings in untouched files); carried forward, same reason |
| iOS screen tests | `xcodebuild test … -only-testing:iosAppTests/SessionLocationViewTests` | Passed at 6ea0426a (14/14); carried forward, same reason |

#### Key output
- Every Gradle step exited 0, and the working tree was clean afterwards.
- The first test run came back `UP-TO-DATE`, so it was repeated with `--rerun` on each test task to get the counts above.

### Stage 2 — Code review
Three passes on the delta `6ea0426a..7187407e`:
- the `code-reviewer` agent;
- the built-in `code-review` skill at medium;
- this run's device check.

**🔴 Must Fix**
- None. The 🔴 from the 7187407e run is resolved:
  - **The bug:** a result after "No matches" kept the old scroll position. It was reproduced at 7187407e (`finding-android-clear-after-nomatch-*`).
  - **The fix, T070 (54ebb1bf):** `pickerScrollTarget` treats an empty previous result as a new result (`SearchableListSheet.kt:300`, `previousIds.isNotEmpty() && …`).
  - **Test:** `the_full_list_after_no_matches_goes_to_the_top` failed on the old code (8 run, 1 failed), then passed.
  - **Emulator, 120 locations:** dragged to Site 70, typed "x", tapped ✕; the list starts at Site 1 (`fix-a4-android-clear-after-nomatch-top-landscape.png`).
  - **First load:** `[]` → first page scrolls to 0, which changes nothing. With a followed selection, the first rule still wins.

**🟡 Should Fix**
1. **Following can survive a scroll that is not a drag.** The list follows the selection until a `DragInteraction` (`:264-268`). A TalkBack or keyboard scroll leaves following on, so a page append jumps back to the selection. This is predicted, not run, and is low impact on a kiosk.
2. **The id-prefix rule is a heuristic.** Backspacing to a broader query whose matches happen to start with the narrower ones keeps the position (`:300`). Keying "new result" on a query change would be exact. iOS T056 uses the same rule; change both platforms if it changes.
3. **Nothing says why the picker uses `ic_oq_state_search`.** The kit's `ic_search` is a 24-viewport Material glyph. A one-line comment at `:372` and `:540` would stop someone from "fixing" it back to `ic_search` or deleting the asset as OQ leftover.
4. **The placeholder may be read twice by TalkBack.** The visible placeholder `Text` and the field's new `contentDescription` carry the same string (`:378-384`, `:397`). This is predicted. Possible fix: `clearAndSetSemantics {}` on the placeholder.
5. **`KioskKitDialogsTest` nits.** The `uncalledDialogs` exemption (`:19`) relies on someone remembering it. The KDoc line at `:10` is 145 characters long.
6. **Android convergence was not re-run** after T048 and T062–T068. Its last run was at 96e7a641. The three review passes above cover the delta.
7. **Commit scope** (carried forward): c8d424f4 and 7187407e say `feat(shared)` for composeApp-only changes. Fixing it is optional history cleanup before the push.

**🟢 Looks Good**
- **Carried-forward items are resolved:**
  - `KioskKitDialogsTest` guards `ui/components` again; it went red first.
  - The search field has an accessibility label.
  - The scroll effect is keyed on the rows.
  - The provenance comment is gone.
- **No races found** in the scroll wiring. `following` is written before `onQueryChange`, the restart cancels `keepRowInView`, and the first load with `previousIds == null` is handled.
- **Icons:**
  - `ic_oq_state_search` has no other consumer.
  - `ic_check_small` is already the kit's ✓ and is unchanged.
  - The kit's `ic_search` and `ic_check` are untouched.
- **Repo standards:** tokens are used throughout. 61 is the Figma value, and 24 is the Figma empty-state glyph. No telemetry, string or contract change.

| Quality gate | Status | Evidence |
|---|---|---|
| Folder scheme / one declaration per file | PASS | delta adds one test file, no type |
| One UI component per file + previews | PASS | earlier runs; delta adds no component |
| Comments only for non-obvious constraints | PASS with note | 🟡3 |
| `@Redacted` / telemetry / analytics limits | PASS | unchanged; the new `contentDescription` is static copy |
| Generated services / flags / lockfiles | PASS | none changed; no lockfile drift |
| Strings per screen, same keys | PASS | no string change |
| Design-system tokens and docs | PASS with deviations | section B |
| Touch targets | PASS (iPad), 🟡 (Android, Stage 3) | |
| No `project.pbxproj` / CI / signing change | PASS | the three-dot diff is empty for them |

**Shared components and their consumers**:
- `SearchableListSheet` and `SearchPickerField`: Location select on each platform (`SessionLocationScreen.kt:169`).
- `InfiniteScrollList`: Location select and `ArchiveList`, additive.
- `KioskFieldClearButton` (iOS kit): hit area only. Its consumers are unchanged since 6ea0426a.

### Stage 3 — Tablet & parity
**Resolved since 6ea0426a** (code and device evidence):
- **✕ with the keyboard hidden brings the keyboard back:** re-run A4, `mInputShown=true`.
- **A new result starts at the top:** re-run B4. The exception is the empty-result path in Stage 2 🔴1.
- **Layout:** the row label is 40 from the modal edge, and Close is 61 wide.

**🔴 Must Fix**: none.

**🟡 Should Fix**
- **Android touch targets.** ✕ and Close are 40 dp boxes and rely on Compose's minimum-touch-target expansion. Nobody has tapped outside the boxes, while the iPad has that proof (T059).
- **iPad glyphs.** iOS already has the Figma magnifier as `icOqStateSearch`, so the iPad search glyph (12 / 18 pt now) could match Android's 16 / 24 with a two-line change in an ios session. The ✓ has no iOS counterpart yet.
- **Android screenshots.** SNAP-02 to SNAP-05 and SNAP-07 were taken at c8d424f4, before T068, and show the old glyph sizes. The `fix-a3` captures cover the selected and no-match states at HEAD.
- **Repo docs.** `native-ux.md:71` still mentions portrait. That predates this branch and is the same on `origin/native`.
- **Preview canvas.** `SearchableListSheet.kt:627-628` has a portrait preview and the iPad canvas. It predates the delta; the hub asks for a 1280×800 dp landscape preview.

**Design conformance**:

| Platform | Run | Result |
|---|---|---|
| Android | 2026-12-18, re-run after T068 at 7187407e (T069) | Modal box 29:32202 99.38 %, 29:32076 99.10 %. Glyphs: search 16, ✓ 16×11, empty 24, as Figma. Search pill 495 × 40, Close 61, list at 64, rows 48. Full frames are advisory (scrim deviation, live data, keyboard height). **Difference 3 closed; T025 closed.** |
| iPad | 2026-12-18, re-run after T057–T059 (+ T061 on the device) | Field 98.57 %. Modal boxes 98.64 / 99.11 %. Full frames 88.9–95.8 % (ADR-0003, live data). |

The ✕ glyph is 16 instead of Figma's 12 on both platforms. It is a recorded deviation.

### Stage 4 — QA and spec
| Scenario / SC / Evidence row | Lane | Evidence | Status |
|---|---|---|---|
| FR-004/005/006/014, SC-003/004: matching | shared | `SearchPickerMatchTest`, `SearchPickerFoldTest`, `SessionLocationFilterTest` | ✅ |
| FR-007/010: selection kept while typing, query reset on open | shared | `SessionLocationViewModelTest` | ✅ |
| S1 / FR-007: open, focus, keyboard, ✓ in view | android, ios | Android A1, A6, B1 re-run; iPad `fix-b1-ios-*`, `fix-fr007-ios-*` | ✅ |
| S2: filter per keystroke | android, ios | A2 on both | ✅ |
| S3 / FR-009: no match | android, ios | A3; `fix-a3-android-picker-icons-empty.png`; iPad snap04 | ✅ |
| S4 / FR-008: ✕ with the keyboard up | android, ios | A4 on both | ✅ |
| S4 / FR-008: ✕ with the keyboard hidden | android, ios | Android re-run A4 (`mInputShown=true`); `fix-a4-ios-…` | ✅ |
| S4: the full list after ✕ starts at the top when the previous search had no matches | android | `fix-a4-android-clear-after-nomatch-top-landscape.png` (T070); unit test | ✅ |
| S5 / FR-010: pick | android, ios | A7, snap06 on both | ✅ |
| S6 / FR-011: Close, Back or swipe, tap outside | android, ios | Android re-run (Close, Back), outside at 96e7a641; iPad at b4fcba86 | ✅ |
| S7: reopen, empty search, ✓ | android, ios | Android A9 + `fix-a3-android-picker-icons-selected.png`; iPad `fix-fr007-ios-…` | ✅ |
| S8 / FR-012 / US3: keyboard | android, ios | A6, B3 on both | ✅ |
| FR-015: Return hides only | android, ios | A5 on both | ✅ |
| S9 / FR-013 / US1: Location select uses the picker, copy | android, ios | snap01–06 on both, fix-a3 | ✅ |
| SC-005: 100+ locations | android, ios | B1, B2 on both; Android B4 | ✅ |
| Reused "Set Location is disabled until a location is chosen" | android, ios | snap01 on both | ✅ |
| Reused "Choose a location and open the home screen" (North Gate) | android, ios | A10 on both | ✅ |
| Reused "Choose a location and open the home screen" (Refinery Main Entrance) | android, ios | `fix-refinery-android-{picked,home}-landscape.png` (7187407e, picked through the picker); `fix-refinery-ios-…` | ✅ |
| Reused STG example "Mobe AI Day" | android, ios | — | ⚠️ MOCK only (accepted earlier) |
| Reused "No locations configured" / "Locations fail to load" | android, ios | A11, snap08/09 on both | ✅ |
| SC-001: 9 ACs × 2 tablets, landscape | android, ios | above | ✅ |
| SC-002: 9 linked Test Cases | QA | Stage 0 mapping | ⚠️ run by QA on the PR build |
| Touch targets | ios / android | T059, T061 / code only | ✅ / 🟡 |
| EM-15: physical iPad with a hardware keyboard | ios | — | ⚠️ manual follow-up |

**Tests:**
- `SearchPickerScrollTargetTest` covers the pure rule in 8 cases, including the empty-previous case (T070). The wiring is proven by smoke B1, B4 and A1.
- `KioskKitDialogsTest` guards the picker again.

**Security & privacy:** these hold after the delta.
- The typed text is `@Redacted`.
- `QueryChanged` is classified `None`.
- The new `contentDescription` is the static "Filter locations" copy.
- The query is emptied on every open.
- The delta adds no logging.

**Spec drift:** none in the code. Still open:
- `design.md` §6 "focus returns on close" is deferred (T045).
- The translation workbook is regenerated after the merge.

```
[x] scope  [x] ACs  [x] tasks  [x] evidence (landscape, both platforms)  [x] observability  [x] repo docs  [x] risks
```
- **scope**: matches the work item; the delta is android only.
- **ACs**: all 9 ADO scenarios are observed on both tablets in landscape.
- **tasks**: every task of every lane is done, including T025, T068, T069 and T070.
- **evidence**: complete in landscape on both tablets. The Android SNAP-03 and SNAP-07 captures predate the T068 glyphs (🟡).
- **observability**: no change needed.
- **repo docs**: no change needed by the delta.
- **risks**: recorded below. The 🟡s above are optional follow-ups.

### Risk acceptances and overrides
- `origin/native` is one CI-only commit ahead (dd70de02): accepted earlier by the user.
- Smoke Batch B on iPad used STG data through the dev proxy, read-only: approved for Batch B only.
- ADR-0003 was accepted by the user on 2026-12-18. The modal size difference from Figma is a recorded platform deviation.
- The ✕ glyph (both platforms) and the iPad search and empty-state glyph sizes are PR deviations.

### A. Out-of-code changes
- [ ] After the merge: regenerate `docs/translations/location-and-home.xlsx` (hub) with `strings_tables.py`. It reads `origin/native` and still lists `filter_clear` and `pickerLabel`.
- [ ] QA: run Test Cases 433811, 433812, 433813, 433950–433954 and 433956 on the PR build (child task 429043).

No feature flag, Mockoon route or lever, Remote Config key or contract changed.

### B. Pull request description
**Title**: `feat(shared): add Search Picker component and use it for location select`

```md
## Work Item

AB#429044

## Description

- Adds a shared Search Picker: a field (`SearchPickerField`) that opens a centred, searchable list modal (`SearchableListSheet`) on Android tablets and iPad.
- Search ignores case and accents and matches the start of any word (shared `SearchPickerMatch`); rows can show a second line.
- The selected row stays selected while filtering and is scrolled into view when the picker reopens, also with the keyboard up; a new search result starts at the top.
- Location select now uses the picker; the old filter field and its `filter_clear`/`pickerLabel` strings are removed.
- `SessionLocation` gains `PickerOpened`, which clears the previous search on every open.
- New kit tokens on both platforms (`iconsActionPrimary`, `iconsActionSecondary`, `bodyBaseSemibold`, `inputsOptionLabel`); on iPad the in-field ✕ now has a 44 pt tap area.

## Links

* Work item: https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429044
* Figma: https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-29975

## Pre-flight Results

| Gate | Result |
|---|---|
| Lockfile drift | Passed |
| ktlint + detekt | Passed |
| Android build (`assembleInternalDebug`) | Passed |
| iOS framework link | Passed |
| iOS app build | Passed |
| SwiftLint | Passed (2 warnings in untouched files) |
| `:shared:allTests` | Passed |
| `:composeApp:testInternalDebugUnitTest` | Passed (387) |
| Kover gate | Passed |
| `SessionLocationViewTests` (iOS) | Passed (14/14) |

## Testing Steps

Kiosk Mockoon on port 3002, landscape, Android tablet and iPad.

**Location select**
1. Open Location select: the field shows "Select a Visitor Location".
2. Tap the field: the picker opens centred, search focused, keyboard up, ✓ on the current location.
3. Type "gate", "GATE" or an accented form: only locations with a word starting with it are listed; "xyz" shows "No locations match your filter.".
4. Tap ✕ (also after hiding the keyboard with Search): the full list returns from the top, focus and keyboard stay.
5. Pick a location: the picker closes and the field shows it. Close, swipe down / Back and a tap outside keep the old pick.
6. Reopen: the search is empty and the picked row is marked and visible.

**Many locations** (a mock with ~120 locations)
7. Pick one near the end and reopen: it is visible above the keyboard.
8. Scroll, then type: the matches start at the top; the last row can be scrolled above the keyboard.
9. Scroll, type something with no match, then ✕: the full list starts at the top.

**Empty and failure**
10. `+mock-nolocations` / `+mock-server-error`: the empty message / the load-failed banner, as before.

## Shared Components

- `SearchableListSheet` (Android `ui/components/`, iOS `Shared/Views/`): Location select.
- `SearchPickerField`: Location select.
- `InfiniteScrollList`: Location select, `ArchiveList` (additive: optional `listState`).
- `KioskFieldClearButton` (iOS kit): tap area grows to 44 pt, layout unchanged. Used by `KioskTextField`, `KioskSearchField`, the Contractor Lookup/Scan/Gate fields and the Register Info/Host fields (Register Info checked).

## Screenshots and Recordings

| Screen / state | Android | iPad |
|---|---|---|
| Location select, placeholder | | |
| Picker open | | |
| Search filtering | | |
| No match | | |
| Reopened with selection | | |
| Location picked | | |
| Many locations, selection visible with keyboard | | |
| No locations | | |
| Load failed | | |

## Design-system deviations

- `29:29975` modal binds 500 wide → Android dialog 596 dp, iPad `.form` sheet ~580 pt, because the picker is a centred modal sized by each platform.
- `29:29975` backdrop binds `Surface/modal-scrim` and a modal shadow → a fixed scrim and the platform dialog shadow, because the kit has no scrim or shadow token.
- `29:29975` modal and field radii (24 iPad / 6 Android / field 2) → named constants, because no radius token has those values.
- `29:29975` ✕ glyph binds 12 → the kit clear glyph at 16 on both platforms, because it is the shared kit control.
- `29:29975` search glyph binds 16 (empty state 24) → Android draws Figma's glyph at 16 / 24 dp; iPad draws the kit glyph at 12 / 18 pt, because the iPad keeps the kit icon until the icon set lands.
- `29:29975` ✕ binds `Icons/action-secondary` → iPad kit ✕ tinted `textBasePrimary` (same #0B1118), because it is the shared kit control.
- Row dividers on iPad only and the second-line text style → platform composition, as Figma draws them.

## Checklist

* [ ] Work item linked
* [ ] Unit tests have been added/modified
* [ ] Test coverage is above 85%
* [ ] Manual NowSecure sandbox scan successful
* [ ] New high-frequency Actions (e.g. per-keystroke text bindings) are classified `ActionTelemetry.None` in the ViewModel's `telemetry()` override — the default `Breadcrumb` floods the ~64-entry Crashlytics window
```

**Checklist support** (not part of the PR text):
- **Work item linked:** yes (`AB#429044`).
- **Unit tests added:** yes (`SearchPickerMatchTest`, `SearchPickerFoldTest`, `SearchPickerSelectionVisibilityTest`, `SearchPickerScrollTargetTest`, `SessionLocationFilterTest`, `SessionLocationViewModelTest`, `SessionLocationViewTests`).
- **Coverage:** the Kover gate passes at the pinned levels. That does not prove 85 %.
- **NowSecure:** not run.
- **Telemetry:** `QueryChanged` is classified `None`.


**Screenshot map** (`smoke-tests-screenshots/`):

| Row | Android | iPad |
|---|---|---|
| Placeholder | snap01-android-locationselect-initial-landscape.png | snap01-ipad-location-select-placeholder.png |
| Picker open | fix-a3-android-picker-icons-selected.png | fix-t061-ios-picker-search-row-40-landscape.png |
| Search filtering | snap03-android-picker-search-gate-landscape.png (pre-T068 glyphs; re-take) | snap03-ipad-picker-search-gate-keyboard.png |
| No match | fix-a3-android-picker-icons-empty.png | snap04-ipad-picker-no-match-keyboard.png |
| Reopened with selection | fix-a3-android-picker-icons-selected.png | fix-fr007-ios-reopen-search-empty-selection-kept-landscape.png |
| Location picked | fix-refinery-android-picked-landscape.png | snap06-ipad-location-select-picked.png |
| Many locations, keyboard up | fix-b1-android-picker-120-site117-visible-keyboard-landscape.png (pre-T068 glyphs; re-take) | fix-b1-ios-120-site117-reopened-keyboard-up-landscape.png |
| No locations | snap08-android-locationselect-nolocations-landscape.png | snap08-ipad-location-select-no-locations.png |
| Load failed | snap09-android-locationselect-loadfailed-landscape.png | snap09-ipad-location-select-load-failed.png |

Do not attach the `*-portrait.png` Android files (ADR-0002), `snap07-ipad-picker-stg-wackot-…` (STG data) or the `finding-*` files.
