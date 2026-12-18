# Plan: ADO-429044 CheckPoint App - Shared Components: Search Picker

**Approval Status**: Approved
**Approved By**: pedrodeoliveira-dti
**Approved At**: 2026-12-17
**Approval Notes**:
- 2026-12-17 — Revision approved in chat by pedrodeoliveira-dti: "approve the plan and tasks, continue from T006".
- 2026-12-17 — Revised during `/speckit-implement shared+android` (T006): the kiosk screens style through the kiosk UI kit (`KioskTheme`; `shared/…/ui/design/`, `docs/plans/kiosk-native-rewrite/design-notes.md`), not the Odyssey layer the first version used, and the kit already holds the kiosk file's `Buttons/Button Text` and `Body/Base` (14/22). The user chose "revise the plan to use the kiosk kit", keeping the kit's shared scrim. Back to Pending for re-approval. Earlier approval kept below for the record.
- 2026-12-17 — First approval (superseded by the revision above):
- 2026-12-17 — Approved in chat by pedrodeoliveira-dti: "approve the plan, skip the checklist, write the ADR". `/speckit-checklist` skipped.
- 2026-12-17 — Seam confirmation (UI kit / shared components are owned by T5/T7, `AGENTS.md:32-39`): the user chose "Extend SearchableListSheet" — build the Search Picker on the existing `SearchableListSheet` + `PickRow`, no new kit component.
- 2026-12-17 — Presentation: the user chose "Follow Figma" — centred modal on both tablets (Android `Dialog`, iPad form sheet); `native-ux.md` §1 gets a documented exception in the same PR.

**Work Item**: [ADO-429044](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429044) · **Lanes**: shared, android, ios · **Branch**: `feature/ADO-429044-shared-components-search-picker`
**Spec**: [../description/spec.md](../description/spec.md) · **Design**: [design.md](design.md) · **Date**: 2026-12-17
**Profiles**: `constitution/kmp/kmp-speckit-profile.md`

## Summary

A reusable single-select Search Picker (field + search modal) for local lists, with one matching rule in `shared` (case- and accent-insensitive, typed text matched as a phrase from the start of any word, order kept), built by extending the existing, unused `SearchableListSheet` + `PickRow` on both platforms (research R1, R2). It is presented as Figma's centred modal (Android `Dialog`, iPad form sheet; R4) with focus on open, scroll to the selection, ✕ that keeps focus and Return that only hides the keyboard (R5). "Please Select a Location" becomes its first consumer: typing no longer clears the selection and the search is empty on every open (R3). No contract, Mockoon, flag or string change.

## Technical Context

**Repos and lanes**: VMS.Kiosk.Mobile: shared, android, ios (Mockoon not in scope — spec Scope)
**Platforms**: Android tablets, iPad (landscape first, portrait fills) — kmp profile `## Lanes`, hub tablet guidelines
**Languages and frameworks**: Kotlin Multiplatform `shared` (MVI `BaseViewModel`, Koin, SKIE to Swift), Jetpack Compose (`composeApp`), SwiftUI (`iosApp`, iOS 18 deployment target) — kmp profile `## Architecture and layer order`; `IPHONEOS_DEPLOYMENT_TARGET = 18` on `origin/native`
**Packages / folders touched**: `shared/…/ui/components/`, `shared/…/session/location/`; `shared/…/ui/design/` (kiosk kit tokens); `composeApp/…/ui/components/`, `composeApp/…/ui/session/location/`, `composeApp/…/ui/kit/core/theme/`; `iosApp/iosApp/Shared/Views/`, `iosApp/iosApp/Screens/Session/Location/`, `iosApp/iosApp/DesignSystem/Core/Theme/`; repo docs (see Project Structure)
**Dependencies touched**: none
**Testing**: `kotlin.test` in `shared/src/commonTest`, `composeApp/src/test`; Swift tests in `iosApp/iosAppTests` (Swift logic changes); commands in quickstart.md; the agent runs them
**Constraints**: tablet only; no timers involved (Location select is not idle-watched); English only today; one UI lane per session; no `project.pbxproj` edits (synchronized groups — deleted and added Swift files need none)

## Rules Check

*Before design, and again after the Phase 1 design.*

| Rule | Source | Status | How this plan complies |
|---|---|---|---|
| 1 Lint (ktlint, detekt, swiftlint) | kmp gates | ✅ | run per lane (quickstart) |
| 2 `:shared:allTests`, `:composeApp:testInternalDebugUnitTest` | kmp gates | ✅ | tests first for the rule and the VM (Order) |
| 3 Coverage gate | kmp gates | ✅ | new pure rule fully unit-tested; removed files lower nothing |
| 4 Android build + iOS framework link for any `shared` change; iOS app build | kmp gates | ✅ | shared phase runs both; ios lane builds the app |
| 5 Folder scheme, one declaration per file | kmp gates | ✅ | `SearchPickerMatch`, `SearchPickerFold`, `SearchPickerField` each one file |
| 6 MVI: `@Serializable`, `AgentContracts.kt`, no `delay` | kmp gates | ✅ | `PickerOpened` is `@Serializable`; `SessionLocationViewModel` is already in `AgentContracts.kt` (confirmed, edited only if it lists actions); no timers |
| 7 Telemetry seam | kmp gates | ✅ | `PickerOpened` breadcrumb; `QueryChanged` stays `None` |
| 8 Analytics events / catalog | kmp gates | ✅ | no new analytics event |
| 9 Personal data and typed text `@Redacted` | kmp gates | ✅ | `query` stays `@Redacted`; labels redacted by consumers |
| 10 Generated services untouched | kmp gates | ✅ | no service change |
| 11 Strings parity, no concatenation | kmp gates | ✅ | no new strings; existing keys on both platforms (design.md §7) |
| 12 Tokens, no raw values; added tokens documented | kmp gates | ⚠️ justified | styled with the kiosk kit (R7, revised): existing `KioskTypeScale.buttonText` / `bodyBase`, `KioskColors`; four kit additions (`inputsOptionLabel` and `bodyBaseSemibold` text styles, `iconsActionPrimary`, `iconsActionSecondary`) on shared, Android and iOS, documented in `design-notes.md` §1 in the same PR; the kit's shared `scrim` kept (Figma's lighter `Surface/modal-scrim` listed as a deviation); picker radii are named constants (Complexity Tracking) |
| 13 Feature flag doc | kmp gates | ✅ | no flag (R8) |
| 14 No dependency / lockfile change | kmp gates | ✅ | none |
| 15 Tablet rules | kmp gates, hub §12 | ✅ | centred modal sized by window, portrait checked, targets ≥ 48dp / 44pt (rows 48) |
| 16 No secrets, `project.pbxproj`, pipelines | kmp gates | ✅ | none touched |
| Never-log list and telemetry seam | hub §7, `AGENTS.md` | ✅ | no new logging; typed text never logged |
| Contract additive vs breaking | hub §7, §9 | ✅ | no contract change |
| Security and privacy on a shared device | hub §10 | ✅ | typed text lives only while the modal is open; no visitor data on Location select |
| One UI lane per session; Swift call sites in the ios lane | hub §11 | ✅ | Order: shared+android, then ios in a parallel session; `PickRow`/`SessionLocation*` Swift call sites belong to ios |
| Timers from the session policy | hub §5, ADR-0001 | ✅ | no timer added |
| ADR-0002 (Proposed) portrait fill | `constitution/hub/adr/` | ✅ | portrait checked in every smoke row |
| Repo rule `native-ux.md` §1 (list picking = Sheet) | repo | ⚠️ justified | user chose Figma's centred modal; exception written into `native-ux.md` §1 in the same PR (Complexity Tracking) |
| Seam owned by T5/T7 (`AGENTS.md:32-39`) | kmp profile `## Architecture and layer order` | ⚠️ justified | user confirmed 2026-12-17: `SearchableListSheet` extended in place, no parallel component; four additive kit tokens (user chose the kit, 2026-12-17) |
| Product code never references the hub | hub §4 | ✅ | no hub paths or ids in code or repo docs |

**Post-design re-check**: ✅ unchanged after data-model.md and contracts/. The three ⚠️ rows are confirmed by the user or documented in the PR.

## Project Structure

### Work item artifacts

```text
specs/pbis/PI17-S1/ADO-429044-shared-components-search-picker/refinement/
├── plan.md           # this file
├── design.md         # /speckit-design, with screenshots/ (17 baselines)
├── research.md       # Phase 0 (current state + R1–R8)
├── data-model.md     # PickRow, matching table, Location select transitions
├── contracts/
│   └── search-picker.md
├── quickstart.md     # commands, targeted checks, Evidence Matrix
└── checklists/requirements.md
```

### Source files (per lane)

`shared/…` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `composeApp/…` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`.

```text
shared   shared/…/ui/components/PickRow.kt                                  # modified — + secondLine (default null)
shared   shared/…/ui/components/SearchPickerFold.kt                         # new — case + Latin diacritic fold (R2)
shared   shared/…/ui/components/SearchPickerMatch.kt                        # new — phrase-from-word-start rule, order kept (R2)
shared   shared/…/session/location/SessionLocationFilter.kt                 # modified — delegates to SearchPickerMatch
shared   shared/…/session/location/SessionLocationAction.kt                 # modified — + PickerOpened
shared   shared/…/session/location/SessionLocationViewModel.kt              # modified — drop :87 clear rule; PickerOpened resets query; telemetry
shared   shared/…/session/location/SessionLocationTestTags.kt               # modified — + PICKER_MODAL, FILTER_CLEAR, optionSelected(i)
shared   shared/…/ui/design/KioskColors.kt                                  # modified — + iconsActionPrimary, iconsActionSecondary (kit)
shared   shared/…/ui/design/KioskTypeScale.kt                               # modified — + inputsOptionLabel 14/20 Regular, bodyBaseSemibold 14/22 (kit)
shared   shared/src/commonTest/…/devtools/agentbridge/AgentContracts.kt     # confirmed; edited only if it lists actions
shared   shared/src/commonTest/…/ui/components/SearchPickerMatchTest.kt     # new
shared   shared/src/commonTest/…/ui/components/SearchPickerFoldTest.kt      # new
shared   shared/src/commonTest/…/session/location/SessionLocationFilterTest.kt     # modified — contains → word prefix
shared   shared/src/commonTest/…/session/location/SessionLocationViewModelTest.kt  # modified — selection kept, query reset

android  composeApp/…/components/SearchableListSheet.kt                     # modified — Dialog, focus, scroll, ✕, Return, second line, closeLabel
android  composeApp/…/components/SearchPickerField.kt                       # new — trigger field
android  composeApp/…/session/location/SessionLocationScreen.kt             # modified — uses SearchPickerField + SearchableListSheet; sends PickerOpened
android  composeApp/…/session/location/components/SessionLocationPickerField.kt        # removed
android  composeApp/…/session/location/components/SessionLocationPickerSheet.kt        # removed
android  composeApp/…/session/location/components/SessionLocationPickerSheetHeader.kt  # removed
android  composeApp/…/session/location/components/SessionLocationFilterField.kt        # removed
android  composeApp/…/session/location/components/SessionLocationFilterClearButton.kt  # removed
android  composeApp/…/session/location/components/SessionLocationPickerRow.kt          # removed
android  composeApp/…/session/location/components/SessionLocationNoMatchesNote.kt      # removed
android  composeApp/…/kit/core/theme/KioskColorScheme.kt                    # modified — mirror of the two kit colours
android  composeApp/…/kit/core/theme/KioskTypography.kt                     # modified — mirror of the two kit text styles
android  composeApp/src/main/res/values/strings_session_location.xml         # modified — session_location_filter_clear removed (orphaned)
android  composeApp/src/test/kotlin/com/isn/vms/kiosk/ui/kit/keyboard/KioskKitDialogsTest.kt  # modified — unwatchedSheets list

ios      iosApp/iosApp/Shared/Views/SearchableListSheet.swift               # modified — in-content search field, focus, scroll, ✕, Return, second line
ios      iosApp/iosApp/Shared/Views/SearchPickerField.swift                 # new — trigger field
ios      iosApp/iosApp/Screens/Session/Location/SessionLocationView.swift   # modified — .sheet + .presentationSizing(.form); PickerOpened
ios      iosApp/iosApp/Screens/Session/Location/Views/SessionLocationField.swift        # removed
ios      iosApp/iosApp/Screens/Session/Location/Views/SessionLocationPickerSheet.swift  # removed
ios      iosApp/iosApp/Screens/Session/Location/Views/SessionLocationPickerRow.swift    # removed
ios      iosApp/iosApp/DesignSystem/Core/Theme/KioskColors.swift            # modified — mirror of the two kit colours
ios      iosApp/iosApp/DesignSystem/Core/Theme/KioskTypeScale.swift         # modified — mirror of the two kit text styles
ios      iosApp/iosAppTests/Screens/Session/Location/SessionLocationViewTests.swift     # modified — new tags

docs     docs/plans/kiosk-native-rewrite/acceptance/location.feature        # modified — "Find a location by typing" → word prefix (spec New 3)
docs     docs/plans/kiosk-native-rewrite/native-ux.md                       # modified — §1 exception for the Search Picker
docs     docs/plans/kiosk-native-rewrite/design-notes.md                    # modified — §1 kit additions (two colours, two text styles)
docs     docs/design-system.md                                              # modified — §7 registry: SearchableListSheet, SearchPickerField
docs     .claude/architecture.md                                            # modified — :31 pick sheet description (Dialog, matching rule)
```

Paths confirmed on the branch (2026-12-17).

## Branches

| Repo | Branch | Base | Status |
|---|---|---|---|
| VMS.Kiosk.Mobile | `feature/ADO-429044-shared-components-search-picker` | `origin/native` | created by /speckit-specify |
| Mockoon | — | — | not in scope |

## Lane Plans

### shared

- **Rule** (`ui/components/`): `SearchPickerFold` and `SearchPickerMatch` per research R2 and data-model.md; pure, no platform code; `internal` — screens filter in their ViewModel, and the UIs on both platforms only render the rows they get.
- **`PickRow`**: `secondLine: String? = null`.
- **Kiosk kit tokens** (`ui/design/`): `KioskColors.iconsActionPrimary` (blue-60) and `iconsActionSecondary` (neutral-100), from `SemanticColors`/`CoreColors` like the other kit colours; `KioskTypeScale.inputsOptionLabel` 14/20 Regular and `bodyBaseSemibold` 14/22 SemiBold. Everything else the design binds already exists in the kit (design.md §2–§3).
- **Location select**: `SessionLocationFilter` delegates to the rule; `SessionLocationAction.PickerOpened` (breadcrumb); reducer drops the `:87` rule and resets `query` on `PickerOpened` (R3); `SessionLocationTestTags` + `PICKER_MODAL`, `FILTER_CLEAR`, `optionSelected(i)`.
- **Tests first**: `SearchPickerFoldTest`, `SearchPickerMatchTest` (data-model.md table), `SessionLocationFilterTest`, `SessionLocationViewModelTest` (quickstart.md Targeted checks).

### android

- `SearchableListSheet`: `Dialog(usePlatformDefaultWidth = false)` with `LeaveFieldBeforeShowing()` before it and `.reportVisitorActivity()`; width 596, max height 620, centred; `imePadding` so the search row and list stay above the keyboard; `FocusRequester` on show; `scrollToItem(selected)`; ✕ re-requests focus; `ImeAction.Search` → hide keyboard; second line; ✓ 16; empty state icon + text; test tags from `tagOrigin` (design.md §1–§8).
- `SearchPickerField` (new) replaces `SessionLocationPickerField`.
- `SessionLocationScreen` uses both; field tap sends `PickerOpened`; row tap sends `LocationTapped` and closes; Close, Back, outside tap close without an action.
- Remove the seven screen-specific picker files; update `KioskKitDialogsTest.unwatchedSheets` (drop `SessionLocationPickerSheet.kt`; `SearchableListSheet.kt` no longer opens a `ModalBottomSheet`).
- `SearchableListSheet` and `SearchPickerField` move from the Odyssey layer (`IsnTheme`, `SemanticColors`, `OdysseyFont`) to `KioskTheme` (`colors`, `typography`, `shapes`), like the location components they replace; the two kit colours and two text styles mirrored in `KioskColorScheme` / `KioskTypography`; scrim `KioskTheme.colors.scrim`. Previews with `generate-previews` (tablet landscape + portrait: idle, filtered, no match, selected, keyboard-safe layout).

### ios

- `SearchableListSheet.swift`: drop `.searchable` and the `NavigationStack` bar; in-content search row (field + Close) as Figma; `@FocusState` set on appear; `.submitLabel(.search)` + `.onSubmit` resigns focus; `ScrollViewReader` scrolls to the selection; ✕ keeps focus; second line; ✓; empty state; `accessibilityIdentifier`s from `identifierPrefix`; doc comment: present with `.sheet` + `.presentationSizing(.form)`.
- `SearchPickerField.swift` (new) replaces `SessionLocationField.swift`.
- `SessionLocationView`: `.sheet(isPresented:)` + `.presentationSizing(.form)`, swipe-down dismiss allowed (= Close); field tap sends `PickerOpened`; rows from `state.visibleLocations` (filtered in shared; no filtering in Swift).
- Remove `SessionLocationPickerSheet.swift`, `SessionLocationPickerRow.swift`, `SessionLocationField.swift` (synchronized groups: no `project.pbxproj` edit).
- `SearchableListSheet.swift` and `SearchPickerField.swift` styled with the kit (`KioskColors.shared`, `KioskTypeScale.shared`, `KioskShapes`), the two colours and two text styles mirrored in `KioskColors.swift` / `KioskTypeScale.swift` (same names, values and order as Kotlin); previews (`#Preview(traits: .landscapeLeft)` and `.portrait`); `SessionLocationViewTests` tags.

## Tablet & Kiosk

- **Orientation**: modal width fixed (500 / 596), centred; height = min(620, window height minus keyboard and margins), so portrait and landscape both fit (design.md §1, ADR-0002).
- **Keyboard**: focus on open; field, Close and list above the keyboard in both orientations; list scrolls; grows back when hidden; Return hides the keyboard (FR-012, FR-015).
- **Idle / timeout**: none on Location select (unwatched); the Android dialog still reports visitor activity so a watched screen can reuse it.
- **Visitor data**: the typed query is reset on every open and is `@Redacted`; nothing persisted.

## Contract & Mock

None. No endpoint, route or lever changes; installed builds unaffected.

## Observability

- `PickerOpened`: breadcrumb, no parameters. `QueryChanged`: `ActionTelemetry.None` (unchanged). `LocationTapped`: unchanged.
- No new analytics event; no new log line; `query` and labels never logged.

## Feature Flags

None (R8).

## Validation

- Per lane: quickstart.md Commands; the repo's `pre-flight-check` before `/speckit-finish`.
- Devices: tablet AVD + iPad simulator, MOCK; screenshots side by side, landscape and portrait, for frames 02–06.
- Design-sensor: design.md targets (Figma baselines are 1× — scale before diffing; list row text differs by design).
- High-risk proof: quickstart.md Evidence Matrix (shared infrastructure / design kit).

## Order

| Phase | Lane | What | Requirements |
|---|---|---|---|
| 1 | shared | Tests then `SearchPickerFold`, `SearchPickerMatch`, `PickRow.secondLine`; kit tokens; test tags | FR-003, FR-004, FR-005, FR-006, FR-014, SC-003, SC-004 |
| 2 | shared | Location select: filter delegation, `PickerOpened`, selection kept | FR-007, FR-010, FR-013 |
| 3 | android (session A, with shared) | Kit mirrors; `SearchableListSheet` as Dialog on `KioskTheme`; `SearchPickerField`; Location screen wiring; remove old files; kit test; previews | FR-001, FR-002, FR-007–FR-013, FR-015 |
| 4 | ios (session B, parallel, same branch) | Kit mirrors; `SearchableListSheet.swift` on the kit; `SearchPickerField.swift`; `SessionLocationView`; remove old files; tests; previews | FR-001, FR-002, FR-007–FR-013, FR-015 |
| 5 | android session (docs, after phases 3 and 4) | `location.feature`, `native-ux.md` §1, `design-notes.md` §1, `design-system.md` §7, `architecture.md` | quality gate 12, spec reuse note |
| 6 | android, ios | Smoke tests + design-sensor (`/speckit-smoke-tests <lane>`) | SC-001, SC-002, SC-003, SC-005 |

## External Dependencies

| Who | What it needs | Why | Work item |
|---|---|---|---|
| Design | Confirm word-prefix matching (annotation says "part of the name"), and that the picker may use the kit's shared scrim instead of `Surface/modal-scrim` `#00000040` | design.md §2, §10 drift | none — a comment on the Figma file or ADO-429041 Design Review |
| PO | Add the Return-key and phrase-matching decisions to the work item's acceptance criteria | spec Clarifications | `po-pbi-sync` (optional) |

## Risks

| Risk / open question | Impact | Mitigation or owner |
|---|---|---|
| Which screens adopt the Search Picker next (spec Open Question) | configuration may need more options later | PO; the component takes copy, rows and tags from the caller |
| Hub doc drift: product-overview places 429044 under Feature 429008 (actual parent 429068) | doc accuracy only | native team; `refresh-hub-docs` |
| Accent folding covers Latin only (R2) | a non-Latin location name matches by case only | acceptable for US/CA/MX data; revisit with ES/FR wave |
| Figma annotation proposes substring matching | design/QA may expect "contains" | spec FR-004 wins; told to design (External Dependencies) |
| Kit gaps (option label and semibold body styles, two icon colours) and the scrim difference | quality gate 12 work; picker dims darker than Figma | four additive kit tokens documented in `design-notes.md` §1; scrim listed under Design-system deviations in the PR |
| `SearchableListSheet` leaves the Odyssey layer for the kit | a future ISN.Mobile-style consumer would look kiosk-styled | it has no consumer outside previews (research §Current state); every kiosk screen uses the kit |
| Overlap with ADO-429009 (keyboard and scroll) and ADO-429026 (dialogs) | conflicting keyboard or dialog conventions | check both branches before Phase 3; reuse their helpers if merged first |
| Seam owned by T5/T7 | merge conflicts with kit work | small, additive API; flag in the PR description |
| ADR-0002 (Proposed) portrait | portrait rules may change | portrait evidence kept in every smoke row |
| Presentation exception to `native-ux.md` §1 | later pickers copy either pattern | [ADR-0003](../../../../../constitution/hub/adr/hub-adr-0003-search-picker-centred-modal.md) (Proposed; native team lead + design to accept) |

## Complexity Tracking

| Deviation | Why needed | Simpler alternative rejected because |
|---|---|---|
| Centred `Dialog` on Android instead of `ModalBottomSheet` (`native-ux.md` §1) | Figma draws a centred modal on both platforms; user decision 2026-12-17 | bottom sheet fails the Android design baselines |
| Picker radii differ from the kit's `KioskRadii.modal` (8): modal 24 iPad / 6 Android, search field 24; modal shadow | Figma annotations ask for platform-specific corners; the kit has no modal shadow | named constants next to their use with a one-line comment (`AGENTS.md` Numbers rule); changing `KioskRadii.modal` would restyle every kit modal |
| Extending a seam owned by T5/T7 | the component already exists there; user confirmed | a parallel component is forbidden by `docs/design-system.md` |
