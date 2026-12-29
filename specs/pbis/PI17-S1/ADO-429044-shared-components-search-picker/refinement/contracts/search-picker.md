# Interfaces — ADO-429044 Search Picker

No BFF endpoint, Mockoon route, lever, `NavTarget`/`NavCommand` or deep link changes. The interfaces below are in-app only.

## 1. Shared matching rule (new, `shared` commonMain)

```text
SearchPickerMatch.visible(rows: List<PickRow>, query: String): List<PickRow>   // order kept; blank → rows
SearchPickerMatch.matches(label: String, query: String): Boolean
SearchPickerFold.fold(text: String): String                                    // lowercase + Latin diacritics
```

`internal` to `shared`: a screen filters in its ViewModel, and both UIs only render the rows they get, so Android and iPad list the same items (FR-014). Never re-implemented in Swift or Compose. Names are proposals; the implementer may adjust them to the repo's naming, keeping one declaration per file (quality gate 5).

## 2. `PickRow` (shared, modified — additive)

`PickRow(id, label, isSelected)` → `PickRow(id, label, isSelected, secondLine: String? = null)`. Default keeps every existing constructor call valid (there are none outside previews today).

## 3. `SearchableListSheet` (Android `ui/components`, iOS `Shared/Views`, modified)

Kept parameters: `title`, `query`, `rows`, `onQueryChange`, `onRowTapped`, `onDismiss`, `searchPlaceholder`, `emptyText`, `tagOrigin` / `identifierPrefix`, `onClose`, paging parameters (unused by the picker; kept for the remote-list consumers `architecture.md` names).

| Change | Android | iOS |
|---|---|---|
| Presentation | `Dialog` (centred, 596 wide, max 620 tall) instead of `ModalBottomSheet` | caller presents with `.sheet` + `.presentationSizing(.form)`; doc comment updated (was "add presentationDetents") |
| Close label | new `closeLabel` parameter (caller copy) | same |
| Focus on open, keyboard up | yes | yes (`@FocusState`) |
| Scroll to the selected row on open | yes | yes (`ScrollViewReader`) |
| ✕ clears and keeps focus | yes | yes |
| Return / Search key | hides the keyboard only | same |
| Second line | rendered when `secondLine != null` | same |
| Row ✓ | `Icons/action-primary`, 16 | same |
| Empty state | search icon 24 + text (design.md §4) | same (replaces `ContentUnavailableView` look with the Figma one) |
| Test ids | `<prefix>.picker`, `.picker.close`, `.filter`, `.filter.clear`, `.option<i>`, `.option<i>.selected`, `.noMatches` | same, via `accessibilityIdentifier` |
| Kit rules | `LeaveFieldBeforeShowing()` before the `Dialog`, `.reportVisitorActivity()` on it | — |

`title` is not drawn by the Figma composition (search row only). It stays as the accessibility title of the dialog / sheet.

## 4. `SearchPickerField` (new; Android `ui/components`, iOS `Shared/Views`)

```text
SearchPickerField(selectedLabel: String?, placeholder: String, enabled: Boolean, onTap: () -> Unit, testTag: String)
```

Outlined 40-tall field, value or placeholder, chevron (design.md §1, §4). Replaces `SessionLocationPickerField.kt` / `SessionLocationField.swift`.

## 5. Location select (shared MVI, modified)

| Kind | Before | After |
|---|---|---|
| Action | `QueryChanged(@Redacted query)`, `LocationTapped(id)`, … | + `PickerOpened` (breadcrumb, no params) |
| Reducer | `QueryChanged` drops a filtered-out selection (`SessionLocationViewModel.kt:87`) | `QueryChanged` never touches `selectedId`; `PickerOpened` sets `query = ""` |
| State | `visibleLocations` via `SessionLocationFilter` (contains) | via `SearchPickerMatch` (phrase from a word start, folded) |
| `SessionLocationTestTags` | `PICKER`, `PICKER_CLOSE`, `FILTER`, `NO_MATCHES`, `option(i)`, … | + `FILTER_CLEAR`, `optionSelected(i)` |

`AgentContracts.kt` entry for `SessionLocationViewModel` is updated with the new action (quality gate 6).
