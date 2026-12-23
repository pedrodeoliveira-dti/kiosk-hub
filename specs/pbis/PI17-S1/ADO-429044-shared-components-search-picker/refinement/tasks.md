# Tasks: ADO-429044 CheckPoint App - Shared Components: Search Picker

**Approval Status**: Approved
**Approved By**: pedrodeoliveira-dti
**Approved At**: 2026-12-17
**Approval Notes**: 2026-12-17 — Revised with the plan during `/speckit-implement shared+android`: styling moves from the Odyssey layer to the kiosk UI kit (T006, T015, T017, T018, T020, T029, T030, T031, T033); T001–T005 and T007 were done and tested before the revision and are unaffected. Revision approved in chat ("approve the plan and tasks, continue from T006"). First approval, superseded: approved in chat ("approve tasks.md") after the `/speckit-analyze` fixes H1, F1, J1, J2, E1 and B1 were applied; LOW findings F2 (plan gate 6 wording) and F3 (T015 before the platform token tasks) left as they are. Test ids override design.md §8: the modal root is `sessionLocation.picker.modal`, the field keeps `sessionLocation.picker`. 2026-12-17 — converge android: Convergence 1 added, 6 tasks at 96e7a641 (approved in chat). 2026-12-17 — converge android: converged at 96e7a641. 2026-12-17 — addition android: T048 keep the selection in view when the keyboard shrinks the picker (approved in chat). 2026-12-17 — landscape only (ADR-0002 Accepted, user in chat): iOS T036, T038, T039 drop portrait; spec SC-001 and Tablet & Kiosk Behaviour amended. Android T024, T026, T027 were done with portrait and stay as done. 2026-12-17 — implement shared+ios: shared T001–T016 already done; base check failed only because `origin/native` gained one CI-only commit (dd70de02) after the branch was cut from 54e00f7b, and the user chose to continue on the current base; the staged `.vms-proxy/cookie.txt` is not this work's and stays out of every commit. 2026-12-17 — converge ios: Convergence 2 added, 5 tasks at 4b6476b0 (approved in chat). 2026-12-17 — converge ios: converged at 5cc6e5e8. 2026-12-18 — addition ios: T054, T055 from smoke B1 and A4 (approved in chat). 2026-12-18 — T054 widened, kept in T054 by the user: the focus write-back guard (fixes the search coming back on reopen, FR-007, at 5cc6e5e8 on iPadOS 27.2) and a new search result starting at the top (fixes an empty list after typing with the list scrolled). 2026-12-18 — converge ios: Convergence 3 added, 1 task at 26b52bfe (approved in chat). 2026-12-18 — converge ios: converged at 42ac9b8d. 2026-12-18 — addition ios: T057–T060 from `/speckit-finish app` Stages 2–4 (row label inset, Close slot, 44 pt hit areas, repo and hub docs), approved in chat ("pode corrigir todos os gates"); spec Parity Notes amended for ADR-0003. Android findings go to a separate android session (§11). Spec Tablet & Kiosk Behaviour "Visitor data" reworded to what the code does (query kept, `@Redacted`, until the next open). 2026-12-18 — converge shared: converged at 42ac9b8d (last shared change 00f70a1a; T001–T016 checked against FR-004, FR-005, FR-007, FR-010, FR-011, FR-014, redaction and telemetry). 2026-12-18 — ADR-0003 Accepted by the user in chat. 2026-12-18 — converge ios: converged at b4fcba86 (T057–T060 checked against design.md §2 Row and Search row and tablet guidelines §3; no other iOS change since 42ac9b8d). 2026-12-18 — addition ios: T061 from the design-sensor re-run (search row 44 → 40), under the same chat approval; checked against design.md §2 Search row on the device. 2026-12-18 — `project.pbxproj` restored from `origin/native` by the user (6aab75fa); the branch no longer changes it. 2026-12-18 — addition android: Addition 2, T062–T067 (approved in chat; renumbered from T049–T054, which the ios lane already used). 2026-12-18 — addition android: Addition 3, T068–T069, Figma search and ✓ glyphs at 16 dp by reusing `ic_oq_state_search` and `ic_check_small` (approved in chat, option 2). 2026-12-18 — addition android: Addition 4, T070 (empty previous result → top), from finish Stage 2 🔴1 (approved in chat).

**Plan**: [plan.md](plan.md) (revised and approved 2026-12-17) · **Design**: [design.md](design.md) · **Lanes**: shared, android, ios · **Branch**: `feature/ADO-429044-shared-components-search-picker`

Paths: `shared/…` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `sharedTest/…` = `shared/src/commonTest/kotlin/com/isn/vms/kiosk/`, `composeApp/…` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`. "Before" snippets were read on the work item branch (= `origin/native` @ `54e00f7b`).

## Skills & Gates

| Skill | Lane | Use for | Tasks |
|---|---|---|---|
| `generate-previews` (repo) | android, ios | tablet previews, landscape + portrait, per component and screen | T024, T036 |
| `pre-flight-check` (repo) | shared, android, ios | lane validation (its steps for the lane) | T016, T028, T040 |
| `design-sensor` (hub agent) | android, ios | diff against design.md baselines | T025, T037 |

- **Test policy**: tests before the code they cover (kmp profile); Compose and SwiftUI views are proved by previews and tablet screenshots; Swift tests only where Swift logic or tags change.
- **Builds and tests are run by**: the agent, on every lane — shared: `./gradlew :shared:allTests`, `./gradlew ktlintCheck detekt --continue`, `./gradlew :composeApp:assembleInternalDebug`, `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64`; android: `./gradlew :composeApp:testInternalDebugUnitTest :composeApp:assembleInternalDebug`, `./gradlew ktlintCheck detekt --continue`; ios: framework link, the iOS app build as `pre-flight-check` step 5 writes it, `cd iosApp && swiftlint lint`. Coverage: `./gradlew :composeApp:koverVerifyMain :shared:koverVerifyMain --continue`.
- **Shared UI components rule** (`AGENTS.md` Code Quality): `SearchableListSheet` has no consumer outside previews today (research §Current state); the PR names that, re-renders its previews, and compares them with `origin/native`.

## Format

`- [ ] T### [lane] [P?] [US#?] Description — exact path`

User stories (spec): **US1** find and pick a location by typing (P1) · **US2** Search Picker behaviour any screen relies on (P1) · **US3** search modal with the on-screen keyboard (P2).

## Lane: shared

### Foundations

- [X] T001 [shared] [P] Test first: fold rule — every folded letter and its capital, non-Latin text only lower-cased (research R2; data-model.md Matching rule) — `sharedTest/…/ui/components/SearchPickerFoldTest.kt`
  ```kotlin
  @Test fun foldsLatinDiacritics() = assertEquals("montreal", SearchPickerFold.fold("Montréal"))
  @Test fun foldsLigatures() = assertEquals("aeoess", SearchPickerFold.fold("ÆŒß"))
  ```
- [X] T002 [shared] [P] Test first: matching rule — every row of data-model.md's matching table, blank and whitespace-only text, several matches keep input order; a 120-row list returns its matches in input order (FR-004, FR-005, FR-006, SC-004, SC-005; data-model.md `PickRow.label`) — `sharedTest/…/ui/components/SearchPickerMatchTest.kt`
  ```kotlin
  @Test fun phraseFromAWordStart() {
      assertTrue(SearchPickerMatch.matches("North Gate", "north g"))
      assertFalse(SearchPickerMatch.matches("North Gate", "gate north"))
      assertFalse(SearchPickerMatch.matches("North Gate", "orth"))
  }
  ```
- [X] T003 [shared] `SearchPickerFold`: lowercase + fixed Latin-1 / Latin Extended-A table (research R2) — `shared/…/ui/components/SearchPickerFold.kt`
  ```kotlin
  object SearchPickerFold {
      fun fold(text: String): String = buildString { text.lowercase().forEach { append(TABLE[it] ?: it) } }
  }
  ```
- [X] T004 [shared] `SearchPickerMatch`: trim + collapse spaces, word starts after a non-letter-or-digit, phrase-from-word-start, `visible(rows, query)` keeps order (research R2; contracts/search-picker.md §1) — `shared/…/ui/components/SearchPickerMatch.kt`
  ```kotlin
  object SearchPickerMatch {
      fun matches(label: String, query: String): Boolean
      fun visible(rows: List<PickRow>, query: String): List<PickRow> // blank query -> rows, order kept
  }
  ```
- [X] T005 [shared] `PickRow` gains an optional second line (data-model.md `PickRow.secondLine`, `PickRow.isSelected`; contracts §2) — `shared/…/ui/components/PickRow.kt`
  ```kotlin
  // before
  data class PickRow(val id: String, val label: String, val isSelected: Boolean)
  // after
  data class PickRow(val id: String, val label: String, val isSelected: Boolean, val secondLine: String? = null)
  ```
- [X] T006 [shared] Kiosk kit additions the design binds and the kit lacks (design.md §2–§3, revised; research R7): colours `iconsActionPrimary` (✓) and `iconsActionSecondary` (search, clear and chevron icons) in a new `// Icons` group; text styles `inputsOptionLabel` 14/20 Regular (row label) and `bodyBaseSemibold` 14/22 SemiBold (empty state). Everything else is already in the kit: `buttonText`, `bodyBase`, `textBasePrimary`, `textBaseSecondary`, `textButtonPrimary`, `bordersDefault`, `bordersSubtle`, `surfacePrimary`, `surfaceSecondary`, `scrim` (kept — the kit's shared scrim, not Figma's `#00000040`) — `shared/…/ui/design/KioskColors.kt`, `shared/…/ui/design/KioskTypeScale.kt`
  ```kotlin
  // KioskColors — after the Feedback group
  // Icons
  val iconsActionPrimary: ColorToken = CoreColors.blue60
  val iconsActionSecondary: ColorToken = CoreColors.neutral100

  // KioskTypeScale — after inputsHint
  /** `Inputs/Option Label` 14/20: an option in a pick list. */
  val inputsOptionLabel = KioskTextSpec(14f, 20f, REGULAR)

  /** `Body/Base - Semibold` 14/22: emphasised body copy, the pick list's empty state. */
  val bodyBaseSemibold = KioskTextSpec(14f, 22f, SEMI_BOLD)
  ```
- [X] T007 [shared] Test tags for the new elements. The field keeps `PICKER` (`sessionLocation.picker`, its id today); the modal root gets the new `PICKER_MODAL`, so the two never share an id (design.md §8; research R6) — `shared/…/session/location/SessionLocationTestTags.kt`
  ```kotlin
  // before
  const val PICKER: String = "sessionLocation.picker"
  …
  const val FILTER: String = "sessionLocation.filter"
  // after
  const val PICKER: String = "sessionLocation.picker"            // the field (trigger)
  const val PICKER_MODAL: String = "sessionLocation.picker.modal" // the modal root
  …
  const val FILTER: String = "sessionLocation.filter"
  const val FILTER_CLEAR: String = "sessionLocation.filter.clear"
  fun optionSelected(index: Int): String = "sessionLocation.option$index.selected"
  ```

### User Story 1 — Find and pick a location by typing (P1) 🎯 MVP

**Goal**: Location select filters by word prefix, accent-insensitive, in server order · **Independent test**: `SessionLocationFilterTest` green; on MOCK "gate" lists only North Gate.

- [X] T008 [shared] [US1] Test first: replace the "contains" cases with word-prefix cases; `oneCharacter_alreadyFilters` uses "r" (Refinery), not "f". No non-blank query starts a word in both "North Gate" and "Refinery Main Entrance", so add a third fixture after them, `eastGate` ("East Gate"); `keepsTheServersOrder` types "gate" and expects North Gate before East Gate (server order, not alphabetical) (FR-004, FR-006, FR-013; data-model.md Matching rule) — `sharedTest/…/session/location/SessionLocationFilterTest.kt`
  ```kotlin
  // before
  private val all = listOf(northGate, refinery)
  fun matchesAnywhereInTheName_ignoringCase() { assertEquals(listOf(refinery), SessionLocationFilter.apply(all, "MAIN")) … "gate" }
  fun keepsTheServersOrder() { assertEquals(all, SessionLocationFilter.apply(all, "e")) }
  // after
  private val eastGate = SessionLocationOption(id = "3", name = "East Gate", utcOffsetMinutes = -300)
  private val all = listOf(northGate, refinery, eastGate)
  fun matchesTheStartOfAnyWord_ignoringCase() { … "MAIN" → refinery, "north g" → northGate, "ate" → empty }
  fun keepsTheServersOrder() { assertEquals(listOf(northGate, eastGate), SessionLocationFilter.apply(all, "gate")) }
  ```
  Existing cases with `all` (`blankQuery_listsEveryLocation`) take the third fixture unchanged.
- [X] T009 [shared] [US1] `SessionLocationFilter` delegates to `SearchPickerMatch` on the location name; KDoc updated (FR-013) — `shared/…/session/location/SessionLocationFilter.kt`
  ```kotlin
  // before
  return locations.filter { it.name.contains(term, ignoreCase = true) }
  // after
  return locations.filter { SearchPickerMatch.matches(it.name, query) }
  ```

### User Story 2 — Search Picker behaviour (P1)

**Goal**: typing never changes the selection; every open starts with an empty search · **Independent test**: `SessionLocationViewModelTest` green.

- [X] T010 [shared] [US2] Test first: `queryChanged_hidingTheSelection_dropsIt` → `…_keepsIt`; new `pickerOpened_resetsTheQuery` and `pickerOpened_keepsTheSelection`; `locationTapped_hiddenByTheFilter_isIgnored` kept (FR-007, FR-010; data-model.md SessionLocation transitions) — `sharedTest/…/session/location/SessionLocationViewModelTest.kt`
  ```kotlin
  // before
  vm.dispatch(Action.QueryChanged("Refinery")); assertNull(vm.state.value.selectedId)
  // after
  vm.dispatch(Action.QueryChanged("Refinery")); assertEquals(NORTH_GATE_ID, vm.state.value.selectedId)
  ```
- [X] T011 [shared] [US2] New action `PickerOpened`; `QueryChanged` KDoc no longer says the selection is dropped (contracts §5) — `shared/…/session/location/SessionLocationAction.kt`
  ```kotlin
  // before
  /** Text typed into the dropdown's filter. A selection the new filter hides is dropped. */
  // after
  /** Text typed into the picker's search. Never changes the selection. */
  …
  /** The location field tapped: the picker opens with an empty search. */
  @Serializable
  data object PickerOpened : SessionLocationAction
  ```
- [X] T012 [shared] [US2] ViewModel: `PickerOpened` is a breadcrumb and resets `query`; `onQueryChanged` keeps `selectedId` (research R3; data-model.md transitions) — `shared/…/session/location/SessionLocationViewModel.kt`
  ```kotlin
  // before
  val next = state.copy(query = query)
  if (next.visibleLocations.any { it.id == state.selectedId }) next else next.copy(selectedId = null)
  // after
  state.copy(query = query)
  …
  Action.PickerOpened -> updateState { it.copy(query = "") }   // telemetry: Breadcrumb
  ```
- [X] T013 [shared] [US2] Agent bridge contract: `SessionLocationViewModel` is already listed (`AgentContracts.kt:93`); confirm its contract tests pass with the new action, edit only if they enumerate actions — `shared/src/commonTest/kotlin/com/isn/vms/kiosk/devtools/agentbridge/AgentContracts.kt`

### Closing

- [X] T014 [shared] Redaction unchanged: `SessionLocationRedactionTest` still masks `query`; no new logged field (quality gate 9; quickstart Evidence Matrix #14) — `sharedTest/…/session/location/SessionLocationRedactionTest.kt`
- [X] T015 [shared] Repo docs: `.claude/architecture.md:31` pick sheet description (centred modal on the kiosk kit, matching rule in the ViewModel, second line). The kit token docs are T029 — `.claude/architecture.md`
- [X] T016 [shared] Lane validation — `./gradlew :shared:allTests` · `./gradlew ktlintCheck detekt --continue` · `./gradlew :composeApp:assembleInternalDebug` · `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64` · `./gradlew :shared:koverVerifyMain`

**Checkpoint**: shared builds for Android and links for iOS; `android` and `ios` can start in parallel sessions.

## Lane: android

### Foundations

- [X] T017 [android] [P] Mirror the T006 kit additions in Compose (design.md §2–§3) — `composeApp/…/kit/core/theme/KioskColorScheme.kt`, `composeApp/…/kit/core/theme/KioskTypography.kt`
  ```kotlin
  val iconsActionPrimary: Color = KioskColors.iconsActionPrimary.toComposeColor()
  val iconsActionSecondary: Color = KioskColors.iconsActionSecondary.toComposeColor()
  …
  val inputsOptionLabel: TextStyle = KioskTypeScale.inputsOptionLabel.toTextStyle()
  val bodyBaseSemibold: TextStyle = KioskTypeScale.bodyBaseSemibold.toTextStyle()
  ```

### User Story 2 — Search Picker component (P1)

- [X] T018 [android] [US2] `SearchableListSheet` becomes Figma's centred modal: `LeaveFieldBeforeShowing()` then `Dialog(usePlatformDefaultWidth = false)` + `.reportVisitorActivity()`; styled with `KioskTheme` instead of `IsnTheme` / `SemanticColors` / `OdysseyFont` (search text `typography.bodyBase`, placeholder `colors.textBaseSecondary`, Close `typography.buttonText` + `colors.textButtonPrimary`, rows `typography.inputsOptionLabel`, ✓ `colors.iconsActionPrimary`, icons `colors.iconsActionSecondary`, empty text `typography.bodyBaseSemibold`); width 596, max 620, padding 16, gap 8; modal radius 6 and search-field radius 24 as named constants with a one-line comment (the kit's `modal` is 8); scrim `KioskTheme.colors.scrim`; search row (field radius 24 + Close `closeLabel`), list rows 48 with ✓ 16 and optional second line, no dividers; empty state icon 24 + text; the component shows the rows it is given and never filters them; modal root tagged `<prefix>.picker.modal` (design.md §1–§5, §8; research R4) — `composeApp/…/components/SearchableListSheet.kt`
  ```kotlin
  // before
  val sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = false)
  if (showSearch) ExpandWhileKeyboardOpen(sheetState)
  ModalBottomSheet(onDismissRequest = onDismiss, sheetState = sheetState, …)
  // after
  LeaveFieldBeforeShowing()
  Dialog(onDismissRequest = onDismiss, properties = DialogProperties(usePlatformDefaultWidth = false)) {
      Column(Modifier.reportVisitorActivity().width(596.dp).heightIn(max = 620.dp).imePadding() …)
  }
  ```
- [X] T019 [android] [US2] Focus, scroll, ✕ and Return: `FocusRequester` on show; `listState.scrollToItem(selectedIndex)` on show; ✕ calls `onQueryChange("")` and re-requests focus, with `contentDescription = stringResource(R.string.clear_search)` (generic key, `strings.xml:135`; research R6) and tag `<prefix>.filter.clear`; `ImeAction.Search` → `keyboardController?.hide()` (FR-007, FR-008, FR-015; research R5) — `composeApp/…/components/SearchableListSheet.kt`
  ```kotlin
  LaunchedEffect(Unit) { focusRequester.requestFocus(); rows.indexOfFirst { it.isSelected }.takeIf { it >= 0 }?.let { listState.scrollToItem(it) } }
  keyboardActions = KeyboardActions(onSearch = { keyboardController?.hide() })
  ```
- [X] T020 [android] [US2] New trigger field on `KioskTheme`: 40 tall, radius 2 (named constant), border `colors.bordersDefault`, value `typography.bodyBase` + `colors.textBasePrimary` or placeholder `colors.textPlaceholder`, chevron `colors.iconsActionSecondary` (design.md §1, §4; contracts §4) — `composeApp/…/components/SearchPickerField.kt`
  ```kotlin
  @Composable fun SearchPickerField(selectedLabel: String?, placeholder: String, enabled: Boolean, onTap: () -> Unit, testTag: String, modifier: Modifier = Modifier)
  ```

### User Story 1 — Location select uses the Search Picker (P1)

- [X] T021 [android] [US1] Wire Location select: `SearchPickerField` tagged `SessionLocationTestTags.PICKER`; field tap sends `PickerOpened` and opens; rows = `state.visibleLocations` (already filtered by T009) mapped to `PickRow(id, name, isSelected = id == state.selectedId)`, no second filter in the UI; row tap sends `LocationTapped` and closes; Close / Back / outside tap close only; copy from `strings_session_location.xml` (design.md §7–§8; FR-010, FR-011, FR-013) — `composeApp/…/session/location/SessionLocationScreen.kt` (and the page that hosts the field)
  ```kotlin
  // before
  if (isPickerOpen) { SessionLocationPickerSheet(state = state, onAction = onAction) { isPickerOpen = false } }
  // after
  if (isPickerOpen) {
      SearchableListSheet(title = …picker_placeholder, query = state.query, rows = …, onRowTapped = { onAction(LocationTapped(it)); isPickerOpen = false },
          onDismiss = { isPickerOpen = false }, closeLabel = …picker_close, searchPlaceholder = …filter_placeholder,
          emptyText = …no_matches, tagOrigin = "sessionLocation", …)
  }
  ```
- [X] T022 [android] [US1] Remove the screen-specific picker files the component replaces, and the string only `SessionLocationFilterClearButton.kt` uses, `session_location_filter_clear` (iOS has no matching key; `kiosk-translation`) — `composeApp/…/session/location/components/SessionLocationPickerField.kt`, `SessionLocationPickerSheet.kt`, `SessionLocationPickerSheetHeader.kt`, `SessionLocationFilterField.kt`, `SessionLocationFilterClearButton.kt`, `SessionLocationPickerRow.kt`, `SessionLocationNoMatchesNote.kt`; `composeApp/src/main/res/values/strings_session_location.xml` (key removed)
- [X] T023 [android] Kit gate test: drop `SessionLocationPickerSheet.kt` (removed) and `SearchableListSheet.kt` (no longer a `ModalBottomSheet`) from `unwatchedSheets`; test stays green — `composeApp/src/test/kotlin/com/isn/vms/kiosk/ui/kit/keyboard/KioskKitDialogsTest.kt`
  ```kotlin
  // before
  private val unwatchedSheets = setOf("SessionLocationPickerSheet.kt", "SessionSsoPickerSheet.kt", "SearchableListSheet.kt")
  // after
  private val unwatchedSheets = setOf("SessionSsoPickerSheet.kt")
  ```

### Closing (UI lane)

- [X] T024 [android] Previews at tablet size, landscape + portrait (`generate-previews`): `SearchableListSheet` (idle, filtered, no match, selected, with second line, 120 rows with the selection near the end — SC-005), `SearchPickerField` (placeholder, value, disabled), Location select with the picker open — `composeApp/…/components/`, `composeApp/…/session/location/`
- [X] T025 [android] design-sensor against design.md baselines, Android frames 02–06 and crops 29:32202, 29:32076 (Android advisory on a 16:10 tablet; baselines are 1× — scale before diffing)
- [X] T026 [android] Screenshots of Location select with the picker in frames 01–06 states on the reference Android tablet, landscape + portrait, same MOCK data as the iPad
- [X] T027 [android] Keyboard check in both orientations: field, Close and list above the keyboard, list scrolls, grows back on hide, Search key hides only (FR-012, FR-015). Idle timer: N/A (Location select is not watched)
- [X] T028 [android] Lane validation — `./gradlew :composeApp:testInternalDebugUnitTest :composeApp:assembleInternalDebug` · `./gradlew ktlintCheck detekt --continue` · `./gradlew :composeApp:koverVerifyMain`
- [X] T029 [android] Repo docs owned by this session: `acceptance/location.feature` "Find a location by typing" → word-prefix (spec US1 New 3); `native-ux.md` §1 exception for the Search Picker (ADR-0003, no hub reference in the repo text); `design-notes.md` §1 kit additions from T006 (two icon colours in the token table, `Inputs/Option Label` and `Body/Base - Semibold` in the type table) and the scrim gap (Figma `Surface/modal-scrim` `#00000040` vs the kit's shared scrim) in §4 Questions for design; `design-system.md` §7 registry rows for `SearchableListSheet` and `SearchPickerField` — `docs/plans/kiosk-native-rewrite/acceptance/location.feature`, `docs/plans/kiosk-native-rewrite/native-ux.md`, `docs/plans/kiosk-native-rewrite/design-notes.md`, `docs/design-system.md`

## Lane: ios

### Foundations

- [X] T030 [ios] [P] Mirror the T006 kit additions in Swift: same names, values and order as the Kotlin kit. The two colours have no identical `SemanticColors` source with the same role, so they follow the file's literal pattern (`Color(kioskHex:)` with its reason, as `textBaseSecondary`) (design.md §2–§3) — `iosApp/iosApp/DesignSystem/Core/Theme/KioskColors.swift`, `iosApp/iosApp/DesignSystem/Core/Theme/KioskTypeScale.swift`
  ```swift
  // MARK: Icons
  let iconsActionPrimary = Color(kioskHex: 0x2355E7)
  let iconsActionSecondary = Color(kioskHex: 0x0B1118)
  …
  let inputsOptionLabel = KioskTextSpec(size: 14, lineHeight: 20, weight: KioskTextSpec.regular)
  let bodyBaseSemibold = KioskTextSpec(size: 14, lineHeight: 22, weight: KioskTextSpec.semiBold)
  ```

### User Story 2 — Search Picker component (P1)

- [X] T031 [ios] [US2] `SearchableListSheet.swift`: styled with the kit (`KioskColors.shared`, `KioskTypeScale.shared`) instead of `SemanticColors`, with the same text and colour roles as Android T018; search-field radius 24 as a named constant; drop the `NavigationStack` bar; in-content search row (field radius 24 + Close `closeLabel`), list rows 48 with ✓ 16, second line, dividers `bordersSubtle`; empty state icon 24 + text; shows the rows it is given and never filters them; root identifier `\(identifierPrefix).picker.modal`; radius 24 via the presenting sheet; doc comment says present with `.sheet` + `.presentationSizing(.form)` (design.md §1–§5, §8; research R4) — `iosApp/iosApp/Shared/Views/SearchableListSheet.swift`
  ```swift
  // before
  /// Present inside a `.sheet` with `presentationDetents([.medium, .large])`. …
  var body: some View { NavigationStack { VStack(alignment: .leading, spacing: 12) { … } .toolbar { … SheetCloseButton … } } }
  // after
  /// Present with `.sheet` + `.presentationSizing(.form)`. …
  var body: some View { VStack(spacing: 8) { searchRow; content }.padding(16).background(KioskColors.shared.surfacePrimary) }
  ```
- [X] T032 [ios] [US2] Focus, scroll, ✕ and Return: `@FocusState` set on appear; `ScrollViewReader.scrollTo(selectedId)` on appear; ✕ clears and keeps focus, keeping its label `.General.clearSearch` (already at `SearchableListSheet.swift:96`; research R6) and identifier `\(identifierPrefix).filter.clear`; `.submitLabel(.search)` + `.onSubmit { focused = false }` (FR-007, FR-008, FR-015; research R5) — `iosApp/iosApp/Shared/Views/SearchableListSheet.swift`
  ```swift
  @FocusState private var searchFocused: Bool
  .onAppear { searchFocused = true; proxy.scrollTo(rows.first(where: \.isSelected)?.id) }
  ```
- [X] T033 [ios] [US2] New trigger field on the kit, same roles as Android T020 (design.md §1, §4; contracts §4) — `iosApp/iosApp/Shared/Views/SearchPickerField.swift`
  ```swift
  struct SearchPickerField: View { let selectedLabel: String?; let placeholder: LocalizedStringResource; let isEnabled: Bool; let onTap: () -> Void; let identifier: String }
  ```

### User Story 1 — Location select uses the Search Picker (P1)

- [X] T034 [ios] [US1] Wire Location select: `.sheet` + `.presentationSizing(.form)`; `SearchPickerField` identified `sessionLocation.picker`; field tap sends `PickerOpened`; rows = `state.visibleLocations` (filtered in shared by T009) mapped to `PickRow`, no filtering in Swift; row tap sends `LocationTapped` and dismisses; swipe-down = Close; apply `sessionLocation.filter` and the new tags (design.md §7–§8; FR-010, FR-011, FR-013, FR-014) — `iosApp/iosApp/Screens/Session/Location/SessionLocationView.swift` (and `SessionLocationForm` where the field sits)
  ```swift
  // before
  .sheet(isPresented: $isPickerPresented) {
      SessionLocationPickerSheet(state: state, onAction: onAction) { isPickerPresented = false }
  }
  // after
  .sheet(isPresented: $isPickerPresented) {
      SearchableListSheet(title: .SessionLocation.pickerPlaceholder, query: state.query, rows: …, …, closeLabel: .SessionLocation.pickerClose,
                          searchPlaceholder: .SessionLocation.filterPrompt, emptyText: .SessionLocation.noMatches, identifierPrefix: "sessionLocation")
          .presentationSizing(.form)
  }
  ```
- [X] T035 [ios] [US1] Remove the replaced files and update the tag test (`SessionLocationPickerSheet.closeTag` no longer exists; assert `FILTER`, `FILTER_CLEAR`, `optionSelected`) — `iosApp/iosApp/Screens/Session/Location/Views/SessionLocationPickerSheet.swift`, `SessionLocationPickerRow.swift`, `SessionLocationField.swift` (removed); `iosApp/iosAppTests/Screens/Session/Location/SessionLocationViewTests.swift` (modified)
  ```swift
  // before
  #expect(SessionLocationPickerSheet.closeTag == "sessionLocation.picker.close")
  // after
  #expect(tags.PICKER_CLOSE == "sessionLocation.picker.close")
  #expect(tags.FILTER_CLEAR == "sessionLocation.filter.clear")
  ```

### Closing (UI lane)

- [X] T036 [ios] Previews at tablet size (`#Preview(traits: .landscapeLeft)`) via `generate-previews`: `SearchableListSheet` states (as T024, including 120 rows with the selection near the end — SC-005), `SearchPickerField` states, Location select with the picker open — `iosApp/iosApp/Shared/Views/`, `iosApp/iosApp/Screens/Session/Location/`
- [X] T037 [ios] → `/speckit-smoke-tests ios` · design-sensor against design.md baselines, iPad frames 02–06 and crops 29:31137, 29:31007 (iPad ≥ 98 %; baselines 1× — scale before diffing) **Done (2026-12-18):** re-run after T057–T059 (smoke-tests.md "Design conformance — 2026-12-18 (re-run after T057–T059)"): the field target passes (98.57 %); the modal boxes 98.64 % / 99.11 %; the full frames stay below 98 % from the ADR-0003 presentation (Accepted 2026-12-18) and live data. The one remaining in-picker layout gap, search row 44 vs 40, was closed by T061 (measured on the device, not re-diffed). Glyph sizes (search 12 vs 16, ✕ 16 vs 12, empty icon 18 vs 24) wait for the icon set (design.md §5 pending): a PR design-system deviation.
- [X] T038 [ios] → `/speckit-smoke-tests ios` · Screenshots of the same states on the reference iPad simulator, in landscape, same MOCK data as the Android tablet — **Done (2026-12-18):** SNAP-01–09 in `smoke-tests-screenshots/`; SNAP-07 on STG data, not the Android 120-row mock (user choice)
- [X] T039 [ios] → `/speckit-smoke-tests ios` · Keyboard check in landscape (FR-012, FR-015), plus hardware-keyboard Return if a device is available (quickstart #15). Idle timer: N/A — **Failed (2026-12-18):** B1 (selection under the on-screen keyboard on reopen) and A4 (✕ with the keyboard hidden only refocuses); see `smoke-tests.md` § Lane ios. **Passed (2026-12-18)** after T054, T055 on iPadOS 27.2 (§ Re-run after T054, T055)
- [X] T040 [ios] Lane validation — `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64` · iOS app build as `pre-flight-check` step 5 · `cd iosApp && swiftlint lint` **Partial (2026-12-17):** framework link ✅, iOS app build ✅, `SessionLocationViewTests` 14/14 ✅ on iPad (A16) simulator; SwiftLint **not run** (not installed on this machine) — tick once `swiftlint lint` passes. **Done (2026-12-18):** `cd iosApp && swiftlint lint` (SwiftLint 0.65.1) at `42ac9b8d`, exit 0: 0 errors, 2 warnings, both in files this branch does not touch (`IsnLoadingSpinner.swift:28` legacy_swiftui_aspect_ratio, `JailbreakDetector.swift:76` line_length); none in the 10 Swift files the branch changed.

Manual tablet-smoke rows of quickstart.md's Evidence Matrix (#3–#13, #15) are recorded by `/speckit-smoke-tests <lane>` in `smoke-tests.md`; the automated rows are T001, T002, T008, T010 (#1, #2) and T014 (#14).

## Hub updates

- [X] T041 [HUB] **Deferred (2026-12-17, user):** run after `/speckit-smoke-tests ios`. After the last lane: `docs/product/features/location-and-home.md` — matching rule (word prefix, accents), selection kept while typing, empty search on open, centred modal, sha refreshed; add the four drift rows from research.md to `docs/engineering/sources-of-truth.md` → Known drift only with the user's OK — `docs/product/features/location-and-home.md`, `docs/engineering/sources-of-truth.md`
  **Done (2026-12-18):** `location-and-home.md` updated from the branch @ `26b52bfe` (marked as not on `native` until the PR merges): Search Picker journey (empty focused search on open, ✓ scrolled into view, word-prefix match ignoring case and accents, ✕, Return, Close), selection kept while filtering, layout (Android centred modal, iPad `.form` sheet, ADR-0003, keyboard), clear control on the general "Clear search" label, picker test ids and new tests. The four drift rows from research.md are resolved by this update, so none was added to `sources-of-truth.md`. The translation workbook `docs/translations/location-and-home.xlsx` still lists the removed `filter_clear` and `pickerLabel` (regenerate with `kiosk-translation`).

## Dependencies & execution order

- shared T001–T016 first (tests T001, T002, T008, T010 before T003–T004, T009, T011–T012). Then android and ios in parallel sessions on the same branch.
- android: T017 → T018 → T019 → T020 → T021 → T022 → T023 → closing T024–T029.
- ios: T030 → T031 → T032 → T033 → T034 → T035 → closing T036–T040.
- T041 after both UI lanes.
- Outside this work: design confirmation of word-prefix matching and the empty-state text size (plan External Dependencies; no work item); check ADO-429009 and ADO-429026 branches before T018/T031 for keyboard or dialog helpers.

## Parallel opportunities

- T001 ∥ T002; T017 (android) ∥ T030 (ios) once T006 is done.
- android (session A, with shared) and ios (session B) in parallel after T016.

## Implementation strategy

- **MVP**: US1 + US2 on shared and one platform (android in this session): Location select uses the Search Picker with the new matching, selection and focus rules.
- **Incremental**: ios in a parallel session; US3 keyboard checks close each UI lane; repo docs T015, T029; hub update T041 last.

## Convergence 1 — android (2026-12-17)

From `/speckit-converge android` at `96e7a641`. HIGH first, then MEDIUM, then LOW.

- [X] T042 [android] [US2] Reopen after a search scrolls to the selection (partial, FR-007, US2/AC7). Reproduce first on the tablet: type "hou", pick a row far down the list, reopen. The scroll target is computed once, from the rows of the picker's first frame, which may still be the filtered list because `PickerOpened` reaches the screen through the collected state a moment after the picker opens. If it reproduces, compute the target from the rows once the reset list has arrived; if it does not, record that and close the task — `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/components/SearchableListSheet.kt` **Closed, not reproduced (2026-12-17):** a temporary log on the emulator (MOCK, "Ref" → pick → reopen) showed the scroll target computed from the reset list, `rows=2 query='' selected=1`; no code change, log removed.
  ```kotlin
  // today: `state` is the first composition's
  LaunchedEffect(Unit) { … val selected = state.rows.indexOfFirst { it.isSelected }; if (selected >= 0) listState.scrollToItem(selected) }
  ```
- [X] T043 [android] [US2] Keep the ✓ test id reachable (partial, design.md §8, T018): the ✓ `Icon`'s tag merges into the `selectable` row and Compose drops a child's `TestTag` on merge (`SemanticsProperties.TestTag` keeps the parent's), so `<prefix>.option<i>.selected` is absent from the accessibility tree. Give the ✓ its own semantics node; confirm with a `uiautomator dump` of the open picker that `sessionLocation.option<i>.selected` appears — `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/components/SearchableListSheet.kt` **Closed, premise disproved (2026-12-17):** a `uiautomator dump` of the open picker lists `sessionLocation.option1.selected`; the id is reachable, no code change.
  ```kotlin
  // PickerOptionRow — today
  modifier = Modifier.size(KioskTheme.dimens.fieldIconSize).testTag("$tag.selected")
  ```
- [X] T044 [android] [US2] Group the rows for accessibility (partial; the replaced location sheet used `selectableGroup()`): mark the list container as a selectable group so TalkBack reads the rows as one radio group — `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/components/SearchableListSheet.kt` (`PickerRowList`) **Closed, no effect (2026-12-17):** Compose 1.10.4 `CollectionInfo.android.kt` lets a lazy list's own `CollectionInfo` win and skips `selectableGroup` for lazy collections (`isLazyCollection`), so the old sheet's `selectableGroup()` changed nothing TalkBack reads; no code change.
- [X] T045 [android] [US2] Return focus to the trigger on close (missing, design.md §6 annotation): move focus back to `SearchPickerField` when the picker closes, or, if not wanted, take it out of design.md through `/speckit-plan` — `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/session/location/SessionLocationScreen.kt`, `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/components/SearchPickerField.kt` **Closed, deferred (2026-12-17, user's choice):** reproduced with a hardware keyboard (Escape → focus on `sessionLocation.menu`). A screen-level `FocusRequester` did give the field focus back, but the shell's `SessionShellClearFocusOnKeyboardHide` (app shell, 416008) clears focus whenever the keyboard hides, and closing the picker hides the search keyboard. Code reverted. For the PR and design: returning focus to the trigger needs a change in the shell rule. Touch is unaffected (the field never takes focus).
- [X] T046 [android] Modal elevation (partial, design.md §2 "platform default dialog elevation, listed as a deviation"): give the modal a default dialog elevation, or record "no modal shadow" under the PR's Design-system deviations — `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/components/SearchableListSheet.kt` (`SearchPickerModal`) **Closed, no code change (2026-12-17, user's choice):** list "no modal shadow" under the PR's Design-system deviations (the kit has no modal shadow; Material 3 dialogs draw none).
- [X] T047 [android] Review the removal of the public `SheetHeader` from `SearchableListSheet.kt` (unrequested; it had no users): justify it in the PR description or restore it — `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/components/SearchableListSheet.kt` **Closed, no code change (2026-12-17, user's choice):** the PR description explains `SheetHeader` was removed because nothing used it.

## Addition 1 — android (2026-12-17)

Source: `/speckit-smoke-tests android`, B1 landscape (120 locations, Site 117 picked: the picker opens with the
keyboard up and the ✓ row below the fold).

- [X] T048 [android] [US2] Keep the selection in view when the keyboard shrinks the picker (FR-007, US2-AS1):
  after the first scroll to the selected row on show, scroll to it again whenever the list's viewport height
  changes and the row is not fully visible, until the user types or drags the list. Put the visibility check in
  an `internal` pure function with a `kotlin.test` unit test (composeApp has no Compose UI test library; adding
  one is a dependency change). Prove on the emulator: B1 landscape fails at 96e7a641 (recorded), passes after
  the fix; mid-list pick and portrait unchanged —
  `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/components/SearchableListSheet.kt` (`SearchPickerModal`),
  `composeApp/src/test/kotlin/com/isn/vms/kiosk/ui/components/SearchPickerSelectionVisibilityTest.kt` (new)
  Impact: SearchableListSheet consumers: Location select only (no other caller on this branch); no API change.
  **Done (2026-12-17):** `keepRowInView` re-scrolls on viewport-height changes until the query changes or a drag starts; `isRowFullyVisible` + 5 tests (composeApp 379 run, 0 failed). Emulator, 120 locations: landscape reopen with the keyboard up shows Site 113–118 with ✓ on 117 (was 110–114, ✓ hidden); keyboard hide keeps it in view; a drag stops the follow; Site 60 opens at the top; portrait unchanged.

## Convergence 2 — ios (2026-12-17)

From `/speckit-converge ios` at `4b6476b0`. CRITICAL first, then MEDIUM, then LOW.

- [X] T049 [ios] [US2] Close tap target ≥ 44 pt (contradicts, profile gate 15 / tablet guidelines §3): the Close text button is 40 pt tall (`.frame(height: KioskTheme.dimens.fieldHeight)`); the replaced sheet used a system toolbar button. Give it a 44 pt minimum tap height (the search row grows to 44; the search field stays 40), the 44 as a named constant with a one-line comment (iPad minimum touch target) — `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`searchRow`) **Done (2026-12-17):** Close `.frame(minHeight: minimumTapTarget)` (44, named); on the iPad (A16) simulator `sessionLocation.picker.close` measures 52.5 × 44 pt.
  ```swift
  // today
  Text(closeLabel) … .padding(.horizontal, KioskTheme.spacing.xs).frame(height: KioskTheme.dimens.fieldHeight)
  ```
  Impact: SearchableListSheet consumers: Location select only; no API change.
- [X] T050 [ios] [US2] ✓ test id reachable (partial, design.md §8, T031). Reproduce first: open the picker with a selection on the iPad simulator and dump the accessibility tree (XCUITest `app.debugDescription` or Accessibility Inspector); look for `sessionLocation.option<i>.selected`. If absent (SwiftUI merges a `Button` label into one element), expose the ✓ as its own element without breaking the row tap (e.g. an overlay outside the label with `allowsHitTesting(false)`), keeping VoiceOver's reading of the row unchanged; if present, record it and close the task — `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`optionRow`) **Closed, premise disproved (2026-12-17):** an AXe `describe-ui` dump of the open picker on the iPad (A16) simulator lists `sessionLocation.option0.selected` (Image, child of the row button); no code change.
  ```swift
  // today: inside the Button label
  KioskFieldIcon(image: Image(.icCheck), color: KioskTheme.colors.iconsActionPrimary)
      .accessibilityIdentifier("\(tag).selected")
  ```
- [X] T051 [ios] [US2] Reopen scrolls to the selection after a search hid it (partial, FR-007, US2/AC7). Reproduce first on the iPad simulator (MOCK, enough locations to scroll): pick a location, reopen, type until it is filtered out, Close, reopen. The scroll target is computed once in `onAppear` from the first frame's rows, which may still be the filtered list because `PickerOpened` reaches SwiftUI after the sheet is presented. If it reproduces, scroll once the reset (empty-query) rows arrive; if not, record it and close the task — `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`rowList`) **Done (2026-12-17):** reproduced on the iPad (A16) simulator with a 120-location scratchpad mock (port 3003): pick "Site 117" by typing "117", reopen → list at Site 1–13, ✓ hidden (`finding-t051-…-reopen-at-top-landscape.png`; the row tap keeps the query, so the first frame has one row). Fix: `followsSelection` re-scrolls to the selection when the rows change, until the user types, clears or drags (`onScrollPhaseChange`). After: reopen shows Site 110–119 with ✓ on 117; search "5" (117 hidden) → Close → field keeps Site 117 → reopen shows Site 115–119 with ✓ (`fix-t051-…-reopen-scrolled-landscape.png`); typing after open does not jump. App reset to the default mock, port 3003 stopped.
  ```swift
  // today
  .onAppear { if let selected = rows.first(where: \.isSelected) { proxy.scrollTo(selected.id, anchor: .center) } }
  ```
- [X] T052 [ios] Clear ✕ tint (contradicts, design.md §5: `Icons/action-secondary`): `KioskFieldClearButton` tints with `textBasePrimary`, same value `#0B1118`. Either list it under the PR's Design-system deviations (no code change) or tint the picker's ✕ with `iconsActionSecondary` without changing the kit button for its other users — `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`searchField`) **Closed, no code change (2026-12-17, user's choice):** list "clear ✕ tinted `textBasePrimary` (kit `KioskFieldClearButton`), same `#0B1118` as `Icons/action-secondary`" under the PR's Design-system deviations.
- [X] T053 [ios] Review unrequested surface: `SearchPickerField.accessibilityName` (not in contracts §4; keeps VoiceOver's "Location" from `pickerLabel`), `SearchableListSheet.focusOnAppear` (previews only) and the renamed paging ids (`<prefix>Loading`/`Retry` → `.loading`/`.retry`, no consumers): justify them in the PR description or remove them — `iosApp/iosApp/Shared/Views/SearchPickerField.swift`, `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` **Done (2026-12-17, user chose "remove what we can"):** `SearchPickerField.accessibilityName` removed (VoiceOver reads the placeholder, value = the chosen label, as Android); the now-unused iOS key `SessionLocation.pickerLabel` removed from `SessionLocation.xcstrings` (Android never had it); `focusOnAppear` removed. Paging ids `.loading`/`.retry` kept (match Android): justify in the PR. Hub doc `docs/product/features/location-and-home.md` still names `pickerLabel`: T041.

## Addition 2 — ios (2026-12-18)

Source: `/speckit-smoke-tests ios`, B1 (46 STG locations, "WackOT" picked: reopening with the on-screen
keyboard up leaves the ✓ row under the keyboard) and A4 (✕ after Search hid the keyboard only refocuses).

- [X] T054 [ios] [US2] Keep the selection in view when the keyboard shrinks the picker (FR-007, US2-AS1;
  mirrors Android T048): scroll to the selected row again whenever the list's height changes, while
  `followsSelection` holds (until the user types, clears or drags). Prove on the simulator: B1 fails at
  5cc6e5e8 (recorded), passes after the fix; a mid-list pick and A9 unchanged —
  `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`rowList`)
  Impact: SearchableListSheet consumers: Location select only; no API change.
  **Done (2026-12-18):** B1 passes on iPadOS 27.2 (120-location mock: "Site 117" and "Site 60" ✓ in view with the keyboard up, every reopen); a mid-list pick and A9 unchanged. Different from the plan above, from a log of the real order of events: the list re-scrolls only when it shrinks (on 27.2 the keyboard is an inset and the list grows under it, so re-centring hid rows near the end); a write that doesn't change the text is no longer taken as typing (the focus write-back had turned the follow off before the keyboard shrank the list, and on reopen it restored the old search: FR-007 failed at `5cc6e5e8` on 27.2); a new search result starts at the top (an old offset left the list empty). `SessionLocationViewTests` 14/14. See `smoke-tests.md` § Re-run after T054, T055
- [X] T055 [ios] [US2] ✕ clears on the first tap when the field isn't focused (FR-008, US2-AS4): move the
  focus to after `query` comes back empty (`onChange(of: query)` with a pending flag), so the field doesn't
  write back the old text when it gains focus. Prove: A4 with the keyboard hidden fails at 5cc6e5e8
  (recorded), passes after the fix; ✕ with the keyboard up unchanged —
  `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`searchField`)
  Impact: same file and consumer; no API change.
  **Done (2026-12-18):** A4 fails at `5cc6e5e8` on iPadOS 27.2 and passes with the fix (first ✕ clears with the keyboard hidden); ✕ with the keyboard up and deleting every letter unchanged. See `smoke-tests.md` § Re-run after T054, T055

## Convergence 3 — ios (2026-12-18)

- [X] T056 [ios] [US2] A new search result starts at the top, a page append doesn't (T054, the sheet's paging
  contract) (contradicts): in `rowList`, scroll to the first row only when the new ids don't start with the old
  ones, so a server-paged consumer that loads the next page while the user is scrolled down keeps its place —
  `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`rowList`, `.onChange(of: rows.map(\.id))`)
  Impact: SearchableListSheet consumers: Location select only (no paging today); no API change.
  **Done (2026-12-18):** on the iPad (A16), iPadOS 27.2, 120-location mock: a new result still starts at the top ("3" after reopening at "Site 117" → "Site 3" first; ✕ → "Site 1"; "5" after a drag to "Site 67" → "Site 5"); B1 unchanged ("Site 117" ✓ at y 221). The append path has no consumer to drive (nothing pages today): covered by reading the code only. `SessionLocationViewTests` 14/14 on iPad Pro 11-inch (M5).

## Addition 3 — ios (2026-12-18)

From `/speckit-finish app` (Stage 2 code review, Stage 3 tablet & parity, Stage 4 QA). Scope re-checked against ADO-429044 rev 25: the Figma design reference is in the Acceptance Criteria, and the touch-target minimum is `docs/engineering/tablet-guidelines.md` §3.

- [X] T057 [ios] [US2] Row label inset (contradicts, design.md §2 Row: "label in an 8-padded box"): the label box pads 8 on every side, not only vertically, so the label starts 40 from the modal edge (16 + 16 + 8) — `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`optionRow`)
  Impact: SearchableListSheet consumers: Location select only; layout only, no API change.
  **Done (2026-12-18):** on the iPad (A16), iPadOS 27.2: label at 40 pt from the modal edge (`fix-t057-ios-picker-row-inset-close-61-keyboard-up-landscape.png`).
- [X] T058 [ios] [US2] Close slot width (contradicts, design.md §2 Search row: Close 61 × 40): `minWidth` 61 on the Close button — `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`searchRow`)
  Impact: SearchableListSheet consumers: Location select only; layout only.
  **Done (2026-12-18):** `sessionLocation.picker.close` 61 × 44 (AXe tree).
- [X] T059 [ios] [US1, US2] Touch targets ≥ 44 pt (tablet guidelines §3): the Search Picker field and the in-field ✕ keep their 40 pt Figma boxes and take a 44 pt hit area (padding, `contentShape`, negative padding; no layout change) — `iosApp/iosApp/Shared/Views/SearchPickerField.swift`, `iosApp/iosApp/DesignSystem/Core/Controls/KioskFieldClearButton.swift`
  Impact: `KioskFieldClearButton` (kit) consumers: `KioskTextField`, `KioskSearchField`, `SearchableListSheet`, `ContractorLookupTextField`, `ContractorScanManualField`, `ContractorGateTextField`, `RegisterInfoTextField`, `RegisterHostSearchField`. Hit area only; the laid-out size and the glyph position are unchanged.
  **Done (2026-12-18):** field reports 44 pt (y 297–341) and a tap at y 298, outside the 40 pt box, opens the picker; ✕ reports 44 × 44 and a tap 1 pt above its 40 pt box clears "ref" with the keyboard kept. Non-picker consumer: Register · visitor info, field layout unchanged.
- [X] T060 [ios] Repo docs (finish Stage 2/4): `docs/design-system.md` registry rows joined to the table and the iOS `SearchPickerField` path filled in; `docs/plans/kiosk-native-rewrite/acceptance/location.feature` gains the spec's New 1 "Location selection uses the Search Picker" and New 2 "No location matches the typed text". Hub: spec Parity Notes (ADR-0003 presentation), `quickstart.md` landscape only (ADR-0002).
  **Done (2026-12-18).**
- [X] T061 [ios] [US2] Search row height (contradicts, design.md §2 Search row 40; design-sensor re-run measured 44 because the Close frame was 44 tall): Close lays out at the 40 pt field height and keeps a 44 pt hit area (padding, `contentShape`, negative padding, as T059) — `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` (`searchRow`)
  Impact: SearchableListSheet consumers: Location select only; layout only.
  **Done (2026-12-18):** Close laid out y 96–136 (hit 94–138), list top 64 from the modal edge as Figma; a tap at y 95 closes the picker; `SessionLocationViewTests` 14/14.

## Addition 2 — android (2026-12-18)

Source: iOS parity on this branch and design-sensor differences 1–2 (T025). Reproduced at 42ac9b8d on the emulator
(landscape, 120 locations) unless noted.

- [X] T062 [android] [US2] ✕ shows the keyboard as well as focusing the field (FR-008, ADO S4): ✕ after the Search key
  left focus on the field with the keyboard hidden — `SearchableListSheet.kt` (`PickerSearchField`)
- [X] T063 [android] [US2] Scroll rules keyed on the current rows (FR-005, FR-007): the list follows the selection
  until the user edits the query or drags; when the rows change while following, it scrolls to the selection;
  otherwise a new result set scrolls to the top, and a page appended to the same result keeps its place (typing "11"
  after scrolling to Site 110–120 showed Site 114–119). Replaces `LaunchedEffect(Unit)` (late rows: not reproduced,
  T042). Pure rule `pickerScrollTarget` + `kotlin.test` — `SearchableListSheet.kt`,
  `SearchPickerScrollTargetTest.kt` (new)
- [X] T064 [android] [US2] Row label box 8 dp on every side (label 40 dp from the modal edge; was 32) and Close at
  least 61 dp wide (was 52.5) (design.md §1) — `SearchableListSheet.kt` (`PickerOptionRow`, `PickerTextAction`)
- [X] T065 [android] [US2] Accessibility label on the search `BasicTextField` from the placeholder (was empty) —
  `SearchableListSheet.kt` (`PickerSearchField`)
- [X] T066 [android] `KioskKitDialogsTest` also checks `ui/components`; `ArchiveEntryGate.kt` and
  `IllustratedDialog.kt` (no callers) are exempt by name — `KioskKitDialogsTest.kt`
- [X] T067 [android] Drop the provenance comment — `SearchPickerSelectionVisibilityTest.kt:25`
  Impact: SearchableListSheet consumers: Location select only; no API change.
  **Done (2026-12-18):** checks at the working tree on 42ac9b8d: ktlint and detekt pass, composeApp 386 tests run,
  0 failed (7 new in `SearchPickerScrollTargetTest`), `assembleInternalDebug` passes. `KioskKitDialogsTest` failed
  first with `SearchableListSheet.kt` required, then passed once `ui/components` was included. Emulator (landscape, 120
  locations): ✕ after the Search key brings the keyboard back (`mInputShown=true`); typing "11" after scrolling now
  opens on Site 11; the label sits 40 dp from the modal edge and Close is 61 dp wide; the search field carries
  "Filter locations" (Compose puts it on the field's child node).

## Addition 3 — android (2026-12-18)

From T025 difference 3: the search and ✓ glyphs draw at about 11 dp (Material vectors with a 24 viewport drawn at
16 dp) instead of Figma's 16 dp. Reuse drawables that already hold the Figma shapes; no new resource.

- [X] T068 [android] [US2] Search icon `ic_oq_state_search` (the Figma magnifier, fills its viewport) at 16 dp in the
  search row and 24 dp in the empty state; ✓ `ic_check_small` (the Figma check, 16×11) at 16 dp (design.md §1, §5) —
  `SearchableListSheet.kt` (`PickerSearchField`, `PickerOptionRow`, `PickerEmptyState`)
  Impact: SearchableListSheet consumers: Location select only; kit `ic_search` and `ic_check` untouched.
  **Done (2026-12-18):** checks at the working tree on c8d424f4: ktlint and detekt pass, composeApp 386 tests run, 0
  failed, `assembleInternalDebug` passes. Emulator (landscape, 2 px per dp), glyph bounds measured on the screenshot:
  search row 16×16 dp, ✓ 16×11 dp, empty state 24×24 dp (were about 11 dp in the T025 run). Screenshots
  `fix-a3-android-picker-icons-selected.png`, `fix-a3-android-picker-icons-empty.png`.
- [X] T069 [android] Re-run design-sensor for difference 3 (crops 29:32202, 29:32076); close T025 if it passes
  **Done (2026-12-18):** design-sensor at 7187407e: search 16×16, ✓ 16×11, empty state 24×24 dp, as Figma; modal box
  29:32202 99.38 %, 29:32076 99.10 %; no regression in the modal (smoke-tests.md "Design conformance — android —
  2026-12-18 (re-run after T068, 7187407e)"). Difference 3 closed, so T025 is closed. Left: the ✕ glyph is 16 dp vs
  Figma 12 on both platforms (PR deviation).

## Addition 4 — android (2026-12-18)

From `/speckit-finish app` Stage 2 🔴1 (reproduced at 7187407e: drag to Site 69, type "x", tap ✕ → the list stays at
Site 69).

- [X] T070 [android] [US2] A result after an empty result is a new result and scrolls to item 0 (was: `subList(0, 0) ==
  []` made it look like an appended page) — `SearchableListSheet.kt` (`pickerScrollTarget`),
  `SearchPickerScrollTargetTest.kt` (new case, red first)
  Impact: SearchableListSheet consumers: Location select only; first load `[]` → first page scrolls to 0 (no-op).
  **Done (2026-12-18):** `the_full_list_after_no_matches_goes_to_the_top` failed first (8 run, 1 failed), then
  passed; ktlint and detekt pass, composeApp 387 tests run, 0 failed, `assembleInternalDebug` passes. Emulator (120
  locations): drag to Site 70, type "x", tap ✕ → the list starts at Site 1. Screenshot
  `fix-a4-android-clear-after-nomatch-top-landscape.png`.
