# Data model — ADO-429044 Search Picker

No persisted data and no backend data change. Everything below lives in memory while a screen is shown.

## PickRow (shared, modified)

| Field | Type | Rule |
|---|---|---|
| `id` | String | unique within one list; the selection key |
| `label` | String | shown and searched (FR-004); `@Redacted` by the consumer when it can hold PII |
| `secondLine` | String? | **new**; shown under the label, not searched (spec FR-003: matching is on the label) |
| `isSelected` | Boolean | at most one `true` per list (FR-002) |

## Search Picker configuration (per consuming screen)

Not an object of its own: the parameters a screen passes to the field and the modal (contracts/search-picker.md).

| Item | Location select value |
|---|---|
| Field placeholder | "Select a Visitor Location" (`session_location_picker_placeholder` / `pickerPlaceholder`) |
| Search placeholder | "Filter locations" (`session_location_filter_placeholder` / `filterPrompt`) |
| Empty-state text | "No locations match your filter." (`session_location_no_matches` / `noMatches`) |
| Close label | "Close" (`session_location_picker_close` / `pickerClose`) |
| Items | `SessionLocationOption` list in server order → `PickRow(id, name, secondLine = null, isSelected)` |
| Test id prefix | `sessionLocation` |

## Matching rule (shared, new)

Input: items in order, typed text. Output: the matching items in the same order.

1. Typed text trimmed, inner space runs collapsed; blank → all items.
2. Fold label and text: lowercase, Latin diacritics → base letters (research R2).
3. Word starts: index 0 and each index after a character that is not a letter or digit.
4. Match: the folded label from some word start begins with the folded text.

| Label | Typed | Match |
|---|---|---|
| North Gate | `gate` | yes |
| North Gate | `north g` | yes |
| North Gate | `NORTH  gate ` | yes (case, extra spaces) |
| North Gate | `orth` | no |
| North Gate | `gate north` | no |
| Refinery Main Entrance | `main ent` | yes |
| Montréal Plant | `montreal` | yes (accent folded) |
| Montreal Plant | `montréal` | yes (accent folded both ways) |
| St. John's Yard | `john` | yes (word start after `.` and space) |
| St. John's Yard | `s yard` | yes (word start after the apostrophe: `s yard`) |

## SessionLocation state transitions (modified)

| Event | `query` | `selectedId` | Notes |
|---|---|---|---|
| `PickerOpened` (**new**) | → `""` | unchanged | FR-007 |
| `QueryChanged(text)` | → text | **unchanged** (was: cleared when filtered out, `SessionLocationViewModel.kt:87`) | FR-010 |
| `LocationTapped(id)` visible | unchanged | → id | modal closes (UI) |
| `LocationTapped(id)` not visible | unchanged | unchanged | ignored, as today |
| Close / Back / dismiss | unchanged | unchanged | next open resets the query |
| Refresh succeeds, selected id gone | unchanged | → null | unchanged rule |
| Refresh fails | unchanged | unchanged | unchanged rule |
| `SetLocationTapped` success | — | — | pops to Home; screen state discarded |

`query` stays `@Redacted`; `QueryChanged` stays `ActionTelemetry.None`; `PickerOpened` is a breadcrumb with no parameters.
