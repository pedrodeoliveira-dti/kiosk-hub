# Specification: ADO-429044 CheckPoint App - Shared Components: Search Picker

**Work Item**: [ADO-429044](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429044) · Mobile Engineering PBI
**Lanes**: shared, android, ios · **Branch**: `feature/ADO-429044-shared-components-search-picker` (VMS.Kiosk.Mobile)
**Source**: [pbi.md](pbi.md) (fetched 2026-12-17)
**Created**: 2026-12-17 · **Status**: Draft

## Clarifications

### Session 2026-12-17

- Q: In the search modal, what should the keyboard's Return/Search key do? → A: Hide the keyboard; the modal stays open with the typed text and the list grows into the freed space; nothing is selected without a tap.

## Summary

Kiosk screens that ask for one choice from a long local list need one reusable control: a dropdown-style field that
opens a search modal, filters the list as the user types and returns a single selection. Today the only such list,
"Please Select a Location", has its own picker that matches text anywhere in a name and clears the selection while
typing. This work item delivers the shared Search Picker on Android tablets and iPad and moves location selection onto
it. [Source: ADO-429044 — Description, Acceptance Criteria Scenario 9] [Source: docs/product/features/location-and-home.md]

## Scope *(mandatory)*

| Lane | In scope | Impact (behaviour terms) | Source |
|---|---|---|---|
| mockoon | no | — The list is filtered on the device; the locations response and its levers stay as they are | description ("a local list filtered on the device"); user, 2026-12-17 |
| shared | yes | One matching rule (case- and accent-insensitive, word prefix, provided order kept), so both tablets list the same items for the same text; location selection follows the new rule | description; user, 2026-12-17 |
| android | yes | Search Picker field and search modal; "Please Select a Location" uses them | description, Scenario 9; no platform signal on a visible UI change → both tablets (hub constitution §12) |
| ios | yes | Same as Android, on iPad | as android |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Find and pick a location by typing (Priority: P1)

The guard setting up the kiosk opens the location field, types a few letters of any word in the location's name, and
picks it from a short list instead of scrolling through every location the account has.

**Why this priority**: Location selection is the only screen named in the work item and the gate to Home; STG
accounts have over 100 locations. [Source: ADO-429044 — Scenario 9] [Source: acceptance/location.feature — "Find a location by typing" (comment: "STG has 110 locations")]

**Independent Test**: On "Please Select a Location" (MOCK), open the field, type part of a word, pick a match, tap
"Set Location", and reach Home for that location.

**Acceptance Scenarios**:

*Reused from the repo (unchanged)*
- `acceptance/location.feature` — "Set Location is disabled until a location is chosen"
- `acceptance/location.feature` — "Choose a location and open the home screen"
- `acceptance/location.feature` — "No locations configured"
- `acceptance/location.feature` — "Locations fail to load"

*Replaced in the repo*
- `acceptance/location.feature` — "Find a location by typing" says "only locations whose names contain "<text>" are
  listed". This work item changes the rule to word prefix; the scenario must be updated to New 3 below when the
  repo's Gherkin is touched.

*New*
```gherkin
@not-verified @native-change @screen-location-select
Scenario: Location selection uses the Search Picker
  Given "Please Select a Location" is shown
  When the guard opens the location field
  Then the Search Picker opens with the search placeholder "Filter locations"

@not-verified @native-change @screen-location-select
Scenario: No location matches the typed text
  Given the location Search Picker is open
  When the guard types text that no location name matches
  Then the list is replaced by "No locations match your filter."

@not-verified @native-change @screen-location-select
Scenario Outline: Find a location by the start of any word
  Given the location Search Picker is open
  When the guard types "<text>"
  Then only locations with a word that starts with "<text>" are listed, in the order the list had

  @env-mock
  Examples:
    | text |
    | gate |
```
[Source: ADO-429044 — Scenarios 3, 9; Description "Matching", "so "gate" finds North Gate and South Gate"]

---

### User Story 2 - Search Picker behaviour any screen can rely on (Priority: P1)

Any screen that asks for one item from a local list shows a field with the current selection or a placeholder. Tapping
it opens a search modal; typing narrows the list on every keystroke; tapping an item selects it and closes the modal;
Close (or Android Back) leaves the selection as it was.

**Why this priority**: This is the component itself; Story 1 is its first consumer. [Source: ADO-429044 — Description; title "Shared Components"]

**Independent Test**: With any configured list (location select on MOCK is the first), run Scenarios 1–7 on an Android
tablet and an iPad.

**Acceptance Scenarios** (new; the repo has no generic picker scenario) [Source: ADO-429044 — Acceptance Criteria Scenarios 1–7]:

1. **Given** a screen uses the Search Picker, **When** the user taps the field, **Then** the search modal opens with
   the search field focused and the keyboard open, **And** the full list is shown with the current selection marked
   with a check (✓) and scrolled into view.
2. **Given** the search modal is open, **When** the user types in the search field, **Then** the list updates on each
   keystroke to the items with a word that starts with the typed text, **And** a ✕ appears in the search field.
3. **Given** the search modal is open, **When** no item matches the typed text, **Then** the list is replaced by the
   empty-state text set by the screen.
4. **Given** the user has typed in the search field, **When** they tap ✕ or delete all the text, **Then** the full list
   is shown again, **And** the focus and the keyboard stay in the search field.
5. **Given** the search modal shows one or more items, **When** the user taps an item, **Then** the modal closes,
   **And** the field shows the selected item, **And** the screen receives the new selection.
6. **Given** the search modal is open, **When** the user taps Close (or Android system Back), **Then** the modal
   closes, **And** the selection stays as it was — even if typing had filtered the selected item out of the list.
7. **Given** the user has picked an item before, **When** they open the picker again, **Then** the search field is
   empty, **And** the current selection is marked and visible in the list.

---

### User Story 3 - The search modal works with the on-screen keyboard (Priority: P2)

On a tablet the on-screen keyboard can cover half the screen in landscape. The search field, Close and the list stay
usable while it is up, and the list takes the space back when it goes away.

**Why this priority**: Without it the modal is unusable in landscape, but it builds on Stories 1–2. [Source: ADO-429044 — Scenario 8] [Source: docs/engineering/tablet-guidelines.md §3 Input]

**Independent Test**: Open the location Search Picker in landscape on both tablets, show and hide the
keyboard, scroll to the last item.

**Acceptance Scenarios** [Source: ADO-429044 — Scenario 8]:

1. **Given** the search modal is open, **When** the keyboard is shown, **Then** the search field, the Close button and
   the list stay fully visible above it, **And** the list scrolls to show items hidden behind the keyboard.
2. **Given** the search modal is open with the keyboard shown, **When** the keyboard is hidden, **Then** the list grows
   to use the free space.
3. **Given** the user has typed in the search field, **When** they press Return (on-screen or hardware keyboard),
   **Then** the keyboard hides, **And** the modal stays open with the typed text and the filtered list, **And** the
   selection is unchanged. [Source: Clarification 2026-12-17]

### Edge Cases

- **Selected item filtered out, then Close**: the selection is kept (Story 2, Scenario 6). Today's location picker
  clears the selection when typing hides it; that behaviour goes away. [Source: ADO-429044 — Scenario 6] [Source: docs/product/features/location-and-home.md — User journey step 3]
- **List refreshed while a selection exists**: "Please Select a Location" keeps its rule that a refresh drops a
  selection that is no longer listed and a failed refresh keeps the last list and selection. [Source: docs/product/features/location-and-home.md — User journey step 2]
- **Empty list** (account with no locations): the screen's own empty message stays ("No locations are configured for
  this account. Ask your ISNetworld administrator to add one."); the picker's empty state is only for "no match".
  [Source: acceptance/location.feature — "No locations configured"]
- **Accents both ways**: typed text with or without accents matches labels with or without them. [Source: ADO-429044 — Description "Matching"]
- **Text with spaces or several words**: matched as one phrase from the start of any word (FR-004).
- **Idle**: "Please Select a Location" is not watched by the inactivity timer, so the modal stays open there. On a
  screen the timer watches, the modal must not outlive the screen. [Source: docs/product/features/location-and-home.md — Tablet and kiosk behaviour]

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The kiosk MUST offer a Search Picker made of a dropdown-style field (current selection, or a placeholder
  when nothing is selected) and a search modal with a search field, a Close button, the list of options and an empty
  state. [Source: ADO-429044 — Description]
- **FR-002**: The Search Picker MUST allow exactly one selected item. [Source: ADO-429044 — Description]
- **FR-003**: Each screen that uses the Search Picker MUST be able to set the field placeholder, the search
  placeholder, the items (an id, a label and an optional second line each), the selected id and the empty-state text.
  [Source: ADO-429044 — Description]
- **FR-004**: Filtering MUST be case- and accent-insensitive. An item MUST match when any word in its label starts with
  the typed text. Typed text with spaces matches as one phrase from the start of any word: "north g" and "gate" find
  North Gate, "gate north" and "orth" do not. Leading and trailing spaces are ignored. [Source: ADO-429044 —
  Description "Matching"] [Source: user, 2026-12-17 — /speckit-specify clarification]
- **FR-005**: The list MUST update on every keystroke, with no minimum length and no wait after typing. [Source: ADO-429044 — Scenario 2 "updates on each keystroke"]
- **FR-006**: Matches MUST keep the order the screen provides; the picker MUST NOT re-sort them. [Source: ADO-429044 — Description "Order"]
- **FR-007**: When the modal opens, the search field MUST be empty and focused with the keyboard open, the full list
  shown, and the current selection marked with a check (✓) and scrolled into view. [Source: ADO-429044 — Scenarios 1, 7; Description "Selection"]
- **FR-008**: While the search field has text, a ✕ MUST be shown in it; tapping ✕ or deleting all the text MUST show the
  full list again and keep the focus and the keyboard in the search field. [Source: ADO-429044 — Scenarios 2, 4; Description "Clearing"]
- **FR-009**: When no item matches, the list MUST be replaced by the screen's empty-state text. [Source: ADO-429044 — Scenario 3]
- **FR-010**: Tapping an item MUST select it, close the modal, show it in the field and hand the new selection to the
  screen. Typing alone MUST NOT change the selection. [Source: ADO-429044 — Scenarios 5, 6]
- **FR-011**: Close, Android system Back, and dismissing the sheet (swipe down or a tap outside it) MUST close the
  modal and leave the selection unchanged. [Source: ADO-429044 — Scenario 6] [Source: repo native-ux.md §1 — list
  picking is a Sheet; current location sheet treats dismiss as Close]
- **FR-012**: With the keyboard shown, the search field, Close and the list MUST stay fully visible above it and the
  list MUST scroll to reach every item; when the keyboard hides, the list MUST grow into the freed space. [Source: ADO-429044 — Scenario 8]
- **FR-013**: "Please Select a Location" MUST use the Search Picker, with search placeholder "Filter locations" and
  empty state "No locations match your filter.", and the matching rule of FR-004 instead of today's "contains" rule.
  Set Location, refresh, failure and empty-account behaviour stay as they are. [Source: ADO-429044 — Scenario 9] [Source: docs/product/features/location-and-home.md]
- **FR-014**: For the same items and the same typed text, Android and iPad MUST list the same items in the same order.
  [Source: hub constitution §12; docs/engineering/tablet-guidelines.md §4]
- **FR-015**: Return in the search field (on-screen or hardware keyboard) MUST hide the keyboard and keep the modal
  open with the typed text; it MUST NOT select an item. [Source: Clarification 2026-12-17]

### Key Entities

- **Picker item**: one choice — an id, a label shown and searched, and an optional second line. [Source: ADO-429044 — Description]
- **Picker configuration**: what a screen sets — field placeholder, search placeholder, items, selected id,
  empty-state text. [Source: ADO-429044 — Description]

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 9 acceptance criteria of ADO-429044 pass on an Android tablet and an iPad, in landscape
  (18 checks). [Amended 2026-12-17: landscape only, ADR-0002 Accepted; was 36 checks with portrait]
- **SC-002**: The 9 linked Test Cases (433811, 433812, 433813, 433950, 433951, 433952, 433953, 433954, 433956) pass.
- **SC-003**: For every matching example used in testing, Android and iPad list the same items in the same order
  (0 differences).
- **SC-004**: On the location list, typing "gate" lists every location with a word that starts with "gate" and no
  other location. [Source: ADO-429044 — Description example]
- **SC-005**: A guard can find and set a location from a list of 100+ locations without scrolling through the full list.

## Figma User Flow

**Figma**: [CheckPoint App — node 29:29975](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-29975)
(file `8cgZA3fPtQo9b2EsF10fMx`, from the work item). This file is not yet recorded in
`docs/product/design-reference.md`, which covers the Kiosk 2.0 file `liRwdTApoJtMs0x2gyh7cx` that the work item linked
until Rev 15. Reference videos attached to the work item: `iosSearchModalExample.mp4`, `androidSearchModalExample.mp4`
(see [pbi.md](pbi.md#attachments)).

**Screen Flow**: "Please Select a Location" shows the location field (placeholder until a location is picked, then the
location name) above "Set Location". Tapping the field opens the search modal: a search field with the placeholder
"Filter locations" and a ✕ while it has text, a Close button, and the list of locations with a ✓ on the selected one.
With no match, the list is replaced by "No locations match your filter.". Tapping a location closes the modal and
fills the field; Close returns without change.

> **Design Scope** — Search Picker field (component)
> - Field showing selection or placeholder, with dropdown affordance (reason: new — shared component; replaces the location-only field)
>
> **Design Scope** — Search modal (component)
> - Search field with placeholder and ✕ clear (reason: new)
> - Close button (reason: new)
> - List rows: label, optional second line, ✓ on the selected row (reason: new)
> - Empty state text (reason: new)
> - Layout with the keyboard shown and hidden (reason: new)
>
> **Design Scope** — Please Select a Location
> - Location field (reason: modified — becomes the Search Picker field)
> - Location picker sheet (reason: modified — replaced by the search modal; filter becomes word prefix, typing no longer clears the selection)

## Tablet & Kiosk Behaviour *(mandatory)*

- **Orientation**: landscape only (ADR-0002, Accepted 2026-12-17). Evidence in landscape on both tablets. Android
  evidence taken in portrait before that date stays on file but is not required.
- **Keyboard**: the search field is focused with the keyboard open on every open; field, Close and list stay visible
  above the keyboard in landscape (the keyboard covers about half the screen); the list scrolls
  behind it and grows back when it hides (FR-012). Return, on the on-screen keyboard or an iPad hardware keyboard,
  hides the keyboard and selects nothing (FR-015).
- **Idle / timeout**: the picker has no timer of its own. "Please Select a Location" is not watched by the inactivity
  timer. On any later screen that is watched, the session `policy` timers apply and the modal closes with the screen,
  with no selection change. [Source: ADR-0001; docs/product/features/inactivity-timeout.md]
- **Visitor data**: none on the location screen. Typed search text stays in the screen's state (masked in logs,
  `@Redacted`) until the picker opens again, which empties it (FR-007); it is never shown after the modal closes. A
  screen that adopts the picker for visitor data must clear its query on close as well.

## Android / iPad Parity Notes

- **Must be identical**: matching results and their order (FR-014), copy ("Filter locations", "No locations match your
  filter.", Close), ✓ on the selection, scroll-to-selection on open, ✕ behaviour, focus and keyboard on open and after
  clearing, selection unchanged on Close.
- **Accepted platform-convention differences**: presentation (centred modal on both, per ADR-0003: Android a dialog
  596 dp wide over a scrim, iPad a `.form` sheet ~580 pt wide); corner radius (6 Android / 24 iPad) and row dividers
  (iPad only), as Figma draws them; the selected row's position on open (Android at the top, iPad centred; both in
  view); system Back on Android only; the iPad swipe-down dismiss, which acts as Close (FR-011); system fonts.

## Security & Privacy Considerations

- The typed search text and item labels are never written to logs or analytics. Location names are already masked in
  logs and typing sends no analytics event today; the shared component must keep that for every screen that adopts
  it, since later lists may hold people's names. [Source: docs/product/features/location-and-home.md — State table, Business rules "Location data kept"]

## Assumptions

- No backend change: the items come from data the screen already has. [Source: ADO-429044 — Description "Data source: a local list filtered on the device"]
- The web kiosk has no location filter, so there is no web rule to reuse for matching. [Source: acceptance/location.feature — "Find a location by typing" comment "The web list has no filter"]
- The search modal is presented as a sheet, and dismissing the sheet acts as Close. [Source: repo native-ux.md §1 —
  "Picking from a list … Sheet"; repo composeApp/…/session/location/components/SessionLocationPickerSheet.kt:40]
- The location field keeps today's placeholder "Select a Visitor Location". [Source: docs/product/features/location-and-home.md — User journey step 2; repo iosApp SessionLocation.xcstrings `pickerPlaceholder`]
- Locations show no second line; the optional second line exists for later screens. [Source: ADO-429044 — Scenario 9 configures only placeholder and empty state]

## Out of Scope

- Moving any screen other than "Please Select a Location" onto the Search Picker. [Source: ADO-429044 — only Scenario 9 names a screen]
- Remote searches (visitor search, check-out search, host search), which keep their 3-character minimum and wait. [Source: ADO-429044 — Description "local list"]
- Multi-select. [Source: ADO-429044 — Description "Single selection"]
- General keyboard and scroll behaviour of flow screens (ADO-429009) and dialogs (ADO-429026). [Source: pbi.md — Relations]
- The items in the work item's history before Rev 15 (footer, confirmation modal, error banner and toast, clock,
  visitor photos); they were replaced when the work item was renamed. [Source: ADO-429044 — Rev 15–17]

## Open Questions

- Which screens adopt the Search Picker next (e.g. visitor type, company), so the plan can size the configuration
  options? · **Owner**: PO
- `docs/product/product-overview.md` places ADO-429044 under Feature 429008; Azure DevOps shows parent Feature 429068
  "CheckPoint App - Functional Validation & UI/UX Improvements". Hub doc drift, to fix with `refresh-hub-docs`. · **Owner**: native team
- Modal scrim: Figma's `Surface/modal-scrim` is `#00000040` (25% black); the kiosk kit's shared modal scrim, which
  the picker uses so every kiosk modal dims the same, is darker. Is the kit scrim acceptable, or should the kit move to
  the Figma value for every modal? · **Owner**: design
