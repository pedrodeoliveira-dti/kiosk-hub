# Research — ADO-429044 Search Picker

Paths are relative to `VMS.Kiosk.Mobile`; `shared/…` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `composeApp/…` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`.

## Current state (verified in code, 2026-12-17)

Read on `origin/native` @ `54e00f7b` (the work item branch has the same HEAD, no changes), by the `current-state-analyzer` agent plus direct reads.

### shared
- The query lives in the ViewModel: `SessionLocationState.query` (`@Redacted`, `shared/…/session/location/SessionLocationState.kt:17`); `visibleLocations` is computed through `SessionLocationFilter.apply` (`:21`); `hasNoMatches` = `locations.isNotEmpty() && visibleLocations.isEmpty()` (`:29`).
- Matching: `SessionLocationFilter.kt:10-12` trims, returns all for blank, else `name.contains(term, ignoreCase = true)`.
- **Typing that hides the selection clears it**: `SessionLocationViewModel.kt:87` (`if (next.visibleLocations.any { it.id == state.selectedId }) next else next.copy(selectedId = null)`). Tapping a hidden row is ignored (`:93`).
- **The query is never reset** on open or close: `QueryChanged` is sent only from the sheets (Android `SessionLocationPickerSheet.kt:64`, iOS `SessionLocationPickerSheet.swift:45`), so the typed text survives a reopen — contradicts FR-007.
- Order: none applied; server order kept (`SessionLocationViewModel.kt:69`, `LocationsApiServiceImpl.kt:22-27`, test `SessionLocationFilterTest.kt:41 keepsTheServersOrder`).
- Telemetry: `QueryChanged` is `ActionTelemetry.None` (`SessionLocationViewModel.kt:45`); location names `@Redacted` (`SessionLocationOption.kt:21`).
- No accent folding or word-prefix helper anywhere in `shared/src` (only `normalizeName`/`normalizeEmail` trims, `register/info/RegisterInfoRules.kt:50,53`). No `java.text.Normalizer` in commonMain, no Swift `folding(options:)`.
- `PickRow(id, label, isSelected)` (`shared/…/ui/components/PickRow.kt:3`): no second line.

### android
- Field: read-only `OutlinedTextField` + chevron, tap layer tagged `PICKER` (`composeApp/…/session/location/components/SessionLocationPickerField.kt:46-80`); open state `rememberSaveable isPickerOpen` (`SessionLocationScreen.kt:60`, sheet at `:94-96`).
- Sheet: `ModalBottomSheet(onDismissRequest = onClose, skipPartiallyExpanded = true)` (`SessionLocationPickerSheet.kt:39-42`); header with title + Close `TextButton` (`SessionLocationPickerSheetHeader.kt:25,32-34`); filter `OutlinedTextField` with ✕ only while text (`SessionLocationFilterField.kt:50-54`), `ImeAction.Done` → `clearFocus()` (`:56-57`); `LazyColumn` (`SessionLocationPickerSheet.kt:69-73`); ✓ as `ListItem.trailingContent` (`SessionLocationPickerRow.kt:33-43`); no-match note replaces the list (`SessionLocationNoMatchesNote.kt:20-27`); pick → `LocationTapped` then `onClose()` (`:79-82`).
- Missing: focus on open, scroll-to-selection, `imePadding`, `LeaveFieldBeforeShowing`, `reportVisitorActivity`.

### ios
- Field: `KioskFieldChrome` + `Button` + chevron (`iosApp/iosApp/Screens/Session/Location/Views/SessionLocationField.swift:13-26`); `.sheet(isPresented:)` without detents or `interactiveDismissDisabled` (`SessionLocationView.swift:40-42`).
- Sheet: `NavigationStack` + `List` + `.searchable(…, .navigationBarDrawer(displayMode: .always), prompt: filterPrompt)` (`SessionLocationPickerSheet.swift:14-29`); Close as `.cancellationAction` (`:32-37`); empty state `ContentUnavailableView` with a search icon (`:24,49-58`); ✓ `Image.checkmark` (`SessionLocationPickerRow.swift:17-21`).
- Missing: focus on open (`@FocusState`/`searchFocused`), `onSubmit(of: .search)`, scroll-to-selection. iPad does not apply `sessionLocation.filter` (Android does, `SessionLocationFilterField.kt:39`).
- Deployment target iOS 18 (`IPHONEOS_DEPLOYMENT_TARGET = 18` / `18.2`): `.presentationSizing(.form)` is available.

### Generic `SearchableListSheet` (both platforms)
- Android `composeApp/…/components/SearchableListSheet.kt:83-103`: `title, query, rows: List<PickRow>, onQueryChange, onRowTapped, onDismiss, searchPlaceholder, emptyText, tagOrigin` + paging (`showSearch, isLoading, isAppending, canLoadMore, onLoadMore, failureText, retryText, onRetry`) + optional `onClose`. iOS `iosApp/iosApp/Shared/Views/SearchableListSheet.swift:16-34`, same with `identifierPrefix`; doc asks the caller for `presentationDetents([.medium, .large])` (`:4`).
- Caller filters rows; ✕ only while text (`:319-325`, iOS `:94-100`); ✓ when `isSelected` (`:347-354`); `emptyText` replaces the list (`:128`, iOS `:48-51`).
- **No real call site** on either platform (comments `FormComponents.kt:294`, `FormFields.swift:277`; exemption `KioskKitDialogsTest.kt:27-31` "a sheet only its preview draws"). `.claude/architecture.md:31` names it, with `PickRow`, as the form pick sheet, all copy and tag prefixes from the caller.

### Repo rules that bind it
- UI kit and shared components are a seam owned by tasks T5/T7 (`AGENTS.md:32-39`); changing `ui/components/` / `Shared/Views/` means checking every consumer (`AGENTS.md:397-403`). `docs/design-system.md:208-213`: extend what exists, no parallel component.
- `KioskKitDialogsTest.kt:41-63`: a `ui/kit` file opening a window calls `LeaveFieldBeforeShowing()` before it and `.reportVisitorActivity()`; every screen `ModalBottomSheet` reports visitor activity unless listed in `unwatchedSheets` (`SessionLocationPickerSheet.kt`, `SessionSsoPickerSheet.kt`, `SearchableListSheet.kt`).
- `native-ux.md:16`: list picking is a Sheet (`ModalBottomSheet` / `.sheet` with detents). `native-ux.md:60`: Return moves to the next field.
- Tokens on `origin/native`: `inputsOptionLabel`, `bodyBaseRegular`, `bodyBaseSemibold`, `bordersSubtle` exist; no scrim token, no `iconsAction*` tokens, no `Buttons/Button Text` style.

### Drift against `docs/product/features/location-and-home.md`
| Doc says | Code says |
|---|---|
| `@ origin/native (b3b9fcaa)` | `54e00f7b`; the cited facts still hold |
| "typing again that hides the selection clears it" (no citation) | `SessionLocationViewModel.kt:87` |
| nothing on focus, reopen, Return | query kept across reopen; no focus on open; no scroll-to-selection; Android Done hides the keyboard; iPad no detents |
| Android vs iPad lists strings only | iPad does not apply the `FILTER` tag; empty-state visuals differ (text vs icon + text) |

Reported, not applied (add to `docs/engineering/sources-of-truth.md` → Known drift only with the user's OK; the feature doc is refreshed by `refresh-hub-docs` after the change ships).

## R1 — Build on `SearchableListSheet` + `PickRow`, not a new kit component (FR-001, FR-003)

- **Decision**: Extend the existing generic `SearchableListSheet` (Android `ui/components`, iOS `Shared/Views`) and `PickRow` (shared). Add a generic trigger field next to it. Location select becomes its first consumer; its screen-specific picker files are removed.
- **Rationale**: `.claude/architecture.md:31` names it as the form pick sheet; `design-system.md` forbids a parallel component; it has no consumer, so nothing else breaks.
- **Alternatives considered**: a new `ui/kit` component next to `KioskDropdown` (parallel to an existing component; `KioskDropdown` has no search and differs per platform); generalising the location sheet in place (screen folder, not reusable).
- **Source**: user, 2026-12-17 (seam confirmation); `.claude/architecture.md:31`; `docs/design-system.md:208-213`.

## R2 — One matching rule in `shared`, used by both UIs (FR-004, FR-005, FR-006, FR-014, SC-003, SC-004)

- **Decision**: A pure rule in `shared` commonMain:
  1. **Fold** text: lowercase plus a fixed table that maps Latin letters with diacritics (Latin-1 Supplement and Latin Extended-A: á à â ã ä å → a, ç → c, é è ê ë → e, í ì î ï → i, ñ → n, ó ò ô õ ö ø → o, ú ù û ü → u, ý ÿ → y, æ → ae, œ → oe, ß → ss, plus their capitals) to their base letter.
  2. **Trim** the typed text and collapse runs of spaces to one space; blank → every item.
  3. **Word starts** in the folded label are index 0 and every position after a character that is not a letter or digit.
  4. An item matches when the folded label, read from any word start, begins with the folded typed text ("phrase from a word start", spec FR-004).
  5. Matches keep the input order; nothing sorts.
  `SessionLocationFilter` delegates to it; `SearchableListSheet` callers on both platforms use it (iOS through SKIE).
- **Rationale**: one implementation is the only way to guarantee FR-014 (same items, same order on both tablets). commonMain has no `Normalizer`; a fixed table is deterministic and unit-testable.
- **Alternatives considered**: platform folding (`java.text.Normalizer` on Android, `String.folding(options: .diacriticInsensitive)` on iOS): different Unicode tables per OS version, parity not guaranteed. Regex `\b` word boundaries: Kotlin/Native and JVM differ on Unicode.
- **Limit**: scripts outside Latin are matched case-insensitively but not accent-folded. Location zones are US, Canada and Mexico (`shared/…/session/home/SessionHomeZone.kt:25-58`), so Latin covers the known data. Carried to Risks.
- **Source**: spec FR-004 (Clarification 2026-12-17), research §Current state.

## R3 — Selection and query lifecycle on Location select (FR-007, FR-010, FR-011)

- **Decision**:
  - Remove the "typing that hides the selection clears it" rule (`SessionLocationViewModel.kt:87`); typing never changes `selectedId`.
  - Add `SessionLocationAction.PickerOpened`: resets `query` to empty. The UI sends it when the field is tapped. Close, Back and dismiss send nothing beyond closing (the next open resets).
  - Keep "tapping a hidden row is ignored" (`:93`).
  - The refresh rules stay (a refresh drops a selection no longer listed; a failed refresh keeps list and selection).
- **Rationale**: spec Scenario 6 (Close keeps the selection even if filtered out) and Scenario 7 (empty search on reopen). Resetting on open, not on close, also covers a dismiss the UI cannot intercept.
- **Alternatives considered**: query held in the view (loses `@Redacted` State and the agent bridge view of it); reset on close (missed when the OS dismisses).
- **Telemetry**: `PickerOpened` is a tap → breadcrumb, no parameters (no PII). `QueryChanged` stays `None`.
- **Source**: spec FR-007, FR-010, FR-011; `SessionLocationViewModel.kt:45,87,93`.

## R4 — Presentation: Figma's centred modal on both platforms (FR-001, FR-011, FR-012)

- **Decision**:
  - **Android**: a Compose `Dialog` (`usePlatformDefaultWidth = false`, dismiss on back press and outside tap → Close), content width 596, max height 620, centred; with the keyboard shown the dialog sits at the top and shrinks to the space above the keyboard (Figma 03/04: y 48, height 360). `LeaveFieldBeforeShowing()` before it and `.reportVisitorActivity()` on it, so a future watched screen can use it (`KioskKitDialogsTest` rules).
  - **iPad**: `.sheet` with `.presentationSizing(.form)` (iOS 18), the form width matching Figma's 500; swipe-down dismiss stays enabled (= Close).
  - `native-ux.md` §1 gets an exception line for the Search Picker in the same PR.
- **Rationale**: matches the design baselines and the designer's annotations ("focus trapped in the dialog", "keep the background unavailable"); the iPad form sheet is already a centred modal.
- **Alternatives considered**: keep `ModalBottomSheet` on Android per `native-ux.md` §1 (fails the Android design-sensor diff; rejected by the user).
- **Source**: user, 2026-12-17; design.md §1, §10; `native-ux.md:16`.
- **ADR**: this changes a presentation pattern later pickers will follow; an ADR is proposed in the plan report (not written without the user's OK).

## R5 — Focus, keyboard, scroll and Return (FR-007, FR-008, FR-012, FR-015)

- **Decision**:
  - **Android**: `FocusRequester` requested when the dialog shows (keyboard opens); `LazyListState.scrollToItem(selectedIndex)` on open; ✕ clears through `onQueryChange("")` and re-requests focus; `ImeAction.Search` → `keyboardController.hide()` (focus stays in the field, modal stays open); `imePadding` on the dialog content so the list stays above the keyboard and grows back.
  - **iPad**: replace `.searchable` in the sheet with an in-content search field drawn as in Figma (`@FocusState`, `.submitLabel(.search)`, `.onSubmit` hides the keyboard by resigning focus); focus set on appear; `ScrollViewReader.scrollTo(selectedId)` on appear; ✕ clears and keeps focus.
- **Rationale**: the current pickers do none of these (research §Current state); Figma draws the search field in the modal body, not in a navigation bar.
- **Alternatives considered**: keep `.searchable` on iPad (cannot match the design or control focus reliably).
- **Source**: spec FR-007/008/012/015; design.md §6; Clarification 2026-12-17.

## R6 — Copy, strings and test ids (FR-013)

- **Decision**: No new location strings; all copy comes from the caller (existing keys, design.md §7). The ✕ accessibility label uses the generic keys that already exist (Android `clear_search`, iOS `.General.clearSearch`). Test ids: the component takes a prefix; Location select passes `sessionLocation` and keeps its existing ids (`picker`, `picker.close`, `filter`, `noMatches`, `option<i>`); add `filter.clear` and `option<i>.selected` to `SessionLocationTestTags`. iPad applies `sessionLocation.filter` (today it doesn't).
- **Rationale**: architecture.md:31 (copy and tags from the caller); quality gate 11.
- **Source**: research §Current state; design.md §7–§8.

## R7 — Tokens and text styles (design.md §2–§3) — revised 2026-12-17

- **Decision**: Style the picker with the **kiosk UI kit** (`KioskTheme`: shared `ui/design/KioskColors.kt`, `KioskTypeScale.kt`, `KioskRadii.kt`; Android `ui/kit/core/theme/`; iOS `DesignSystem/Core/Theme/`), like every kiosk screen and the location components the picker replaces. Reuse `bodyBase`, `buttonText`, `textBasePrimary`, `textBaseSecondary`, `textPlaceholder`, `textButtonPrimary`, `bordersDefault`, `bordersSubtle`, `surfacePrimary`, `surfaceSecondary` and the kit's shared `scrim`. Add to the kit, on shared, Android and iOS, documented in `design-notes.md` §1: `iconsActionPrimary`, `iconsActionSecondary`, `inputsOptionLabel` (14/20 Regular), `bodyBaseSemibold` (14/22 SemiBold). Picker radii (24 iPad / 6 Android modal, 24 search field, 2 field) are named constants next to their use; the modal shadow is the platform default.
- **Rationale**: the kit already encodes the kiosk file's values (Body/Base 14/22, Button Text 14/22, Text/base-secondary #48505B), where the Odyssey layer differs (16/22, #656C76). `SearchableListSheet` has no consumer outside previews, so moving it to the kit restyles nothing else. Keeping the kit scrim keeps every kiosk modal dimming the same; the difference from Figma's `Surface/modal-scrim` goes to design.
- **Superseded first decision**: add four Odyssey tokens (`SemanticColors` / `DesignTypeScale`) per `docs/design-system.md`. Dropped during implementation: the Odyssey library could not confirm them, and the kiosk screens do not use that layer.
- **Source**: design.md §2–§3; `shared/…/ui/design/` and `composeApp/…/session/location/components/` imports on `origin/native`; `design-notes.md` §1; user decision 2026-12-17.

## R8 — No feature flag, no contract change

- **Decision**: No flag. The change is local UI and matching on data the app already has; nothing is sent to the BFF; a regression is reverted in code.
- **Alternatives considered**: a kill switch keeping the old location picker (doubles the UI to maintain and test for a non-safety screen).
- **Source**: spec Scope (mockoon: no), kmp profile `## Feature flags`.
