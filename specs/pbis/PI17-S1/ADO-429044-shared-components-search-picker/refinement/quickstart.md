# Quickstart — verify ADO-429044 Search Picker

## Prerequisites (kmp profile `## Smoke-test recipes`)

- Kiosk Mockoon running: from the Mockoon repo, `npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002`.
- A tablet AVD and an iPad simulator (`create-emulator`); Android `internalDebug`, iOS `Debug`, both on MOCK.
- Reach Location select: sign in on MOCK, or `isnkiosk://open?target=locationSelect` (Android) / `SIMCTL_CHILD_KIOSK_OPEN_TARGET=locationSelect` (iPad).
- MOCK locations: North Gate, Refinery Main Entrance (`docs/product/features/location-and-home.md` → Backend calls). Accent and multi-word cases beyond these are proven by unit tests, not on device (no lever adds locations; no Mockoon change in scope).

## Commands (the agent runs them, from `VMS.Kiosk.Mobile/`)

| Lane | Commands |
|---|---|
| shared | `./gradlew :shared:allTests` · `./gradlew ktlintCheck detekt --continue` · `./gradlew :composeApp:assembleInternalDebug` · `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64` |
| android | `./gradlew :composeApp:testInternalDebugUnitTest :composeApp:assembleInternalDebug` · `./gradlew ktlintCheck detekt --continue` |
| ios | `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64` · iOS app build as the repo's `pre-flight-check` step 5 writes it (from `iosApp/`) · `cd iosApp && swiftlint lint` |
| all | coverage `./gradlew :composeApp:koverVerifyMain :shared:koverVerifyMain --continue`; repo `pre-flight-check` before `/speckit-finish` |

## Targeted checks

| Check | Maps to |
|---|---|
| `SearchPickerMatchTest`: every row of data-model.md's matching table, blank and whitespace-only text, order kept with several matches | FR-004, FR-005, FR-006, SC-004 |
| `SearchPickerFoldTest`: each folded letter and its capital; non-Latin text unchanged except case | FR-004 |
| `SessionLocationFilterTest` updated: "contains" test replaced by word-prefix cases; `keepsTheServersOrder` kept | FR-013 |
| `SessionLocationViewModelTest`: `queryChanged_hidingTheSelection_dropsIt` replaced by `…_keepsIt`; new `pickerOpened_resetsTheQuery`; `locationTapped_hiddenByTheFilter_isIgnored` kept | FR-007, FR-010 |
| `KioskKitDialogsTest` still passes with `SessionLocationPickerSheet.kt` removed from `unwatchedSheets` and `SearchableListSheet` no longer a `ModalBottomSheet` | kit rules |
| iPad `SessionLocationViewTests.idsMatchTheSharedTestTags` covers `FILTER`, `FILTER_CLEAR` | R6 |

## Evidence Matrix

High-risk trigger: shared infrastructure, design kit (`quality-gates` → High-risk flows). Both tablets means an Android tablet and an iPad, each in landscape (ADR-0002: landscape only), same step and MOCK data, real taps (`adb shell input tap` / XCUITest or a person).

| # | Acceptance scenario / risk | Lane | Evidence type | How to run | Pass signal | Who runs |
|---|---|---|---|---|---|---|
| 1 | Matching rule (FR-004/005/006, SC-003/004) | shared | automated test | `:shared:allTests` | `SearchPickerMatchTest`, `SearchPickerFoldTest` green | agent |
| 2 | Selection kept while typing; query reset on open (FR-007, FR-010) | shared | automated test | `:shared:allTests` | `SessionLocationViewModelTest` green | agent |
| 3 | Scenario 1 — open: modal, focus, keyboard, full list, ✓ on selection, scrolled into view | android, ios | tablet smoke | Location select → tap field (with a location already picked) | as described, both tablets, both orientations | agent |
| 4 | Scenario 2 — type "gate"/"north g": list narrows each keystroke, ✕ appears | android, ios | tablet smoke | type in the search field | only North Gate listed | agent |
| 5 | Scenario 3 — no match: "xyz" → "No locations match your filter." | android, ios | tablet smoke + design-sensor | type "xyz" | empty state as design.md frame 04 | agent |
| 6 | Scenario 4 — ✕ and delete-all restore the list, focus and keyboard stay | android, ios | tablet smoke | type, tap ✕; type, delete all | full list, keyboard still up | agent |
| 7 | Scenario 5 — pick closes the modal, field shows it, Set Location enabled | android, ios | tablet smoke + design-sensor | tap a row | frame 06 | agent |
| 8 | Scenario 6 — Close / Android Back / outside tap / iPad swipe-down keep the selection, also when it was filtered out | android, ios | tablet smoke | pick North Gate, reopen, type "ref", close each way | field still North Gate | agent |
| 9 | Scenario 7 — reopen: empty search, ✓ visible | android, ios | tablet smoke + design-sensor | reopen after a pick, hide keyboard | frame 05 | agent |
| 10 | Scenario 8 — keyboard: field, Close and list above it; list scrolls; grows back when hidden | android, ios | tablet smoke + design-sensor | open, keyboard up (frame 03), Return (FR-015) | nothing hidden behind the keyboard, landscape | agent |
| 11 | Scenario 9 — location copy ("Filter locations", "No locations match your filter.") | android, ios | tablet smoke | as #4, #5 | exact copy | agent |
| 12 | Return hides the keyboard, selects nothing (FR-015) | android, ios | tablet smoke | type, press Return / Search | keyboard down, modal open, selection unchanged | agent |
| 13 | Rest of Location select unchanged (Set Location, refresh, empty account, load failure) | android, ios | Mockoon-backed check | levers `+mock-nolocations`, `+mock-server-error` (`acceptance/location.feature`) | same as today | agent |
| 14 | No typed text or location name in logs/analytics | shared | automated test + review | `SessionLocationRedactionTest`; `/speckit-finish` security lens | `query` redacted, no new event params | agent |
| 15 | Hardware keyboard on iPad keeps focus order | ios | not automatable | person with a keyboard attached to a physical iPad | Return hides nothing else; Tab does not leave the modal | user (optional) |

## Design-sensor targets

From design.md: iPad and Android frames 02, 03, 04, 05, 06 (full frames) and the modal crops. Rows use MOCK names, not Figma's placeholder names: expect text-only differences in list rows.
