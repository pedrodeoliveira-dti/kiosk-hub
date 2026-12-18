# Design — ADO-429044 CheckPoint App - Shared Components: Search Picker
**Figma**: [CheckPoint App, page V1](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-29975) (file `8cgZA3fPtQo9b2EsF10fMx`) · **Captured**: 2026-12-17 · **Status**: Complete

## Extraction Scope
Extracted fully: Search Picker field (closed, with selection), search modal (idle, focused with text, ✓ selected row, no-match empty state, layout with keyboard) on iPad and Android · Modified (delta): "Please Select a Location": location field becomes the picker trigger, Set Location disabled → enabled · Excluded: header, clock, page title, Set Location button styling (unchanged) · Source: Design Scope block (spec.md)

The Figma flow is two rows of six frames, one row per platform. Frame names are Portuguese: 01 Inicial (initial), 02 Lista aberta (list open), 03 Busca com resultado (search with a result), 04 Sem resultados (no results), 05 Seleção preservada (selection kept on reopen), 06 Localização definida (location set). Designer annotations are in Portuguese; they are translated where quoted below.

## Screenshots

Baselines are at the frame's natural size (1194 × 834 px, 1×): the Figma screenshot service did not scale above the node size when asked for 2388 px. The design-sensor must scale captures to 1194 px wide (or the baseline up ×2) before diffing.

| Node | Frame | Section | Baseline | Figma |
|---|---|---|---|---|
| 26:27717 | iOS · 01 Inicial | Full Frame | ![](screenshots/26-27717-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=26-27717) |
| 29:29975 | iOS · 02 Lista aberta | Full Frame | ![](screenshots/29-29975-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-29975) |
| 29:30640 | iOS · 03 Busca com resultado | Full Frame (keyboard) | ![](screenshots/29-30640-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-30640) |
| 29:30940 | iOS · 04 Sem resultados | Full Frame (keyboard) | ![](screenshots/29-30940-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-30940) |
| 29:31063 | iOS · 05 Seleção preservada | Full Frame | ![](screenshots/29-31063-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-31063) |
| 29:31385 | iOS · 06 Localização definida | Full Frame | ![](screenshots/29-31385-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-31385) |
| 26:27720 | Android · 01 Inicial | Full Frame | ![](screenshots/26-27720-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=26-27720) |
| 29:31436 | Android · 02 Lista aberta | Full Frame | ![](screenshots/29-31436-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-31436) |
| 29:31732 | Android · 03 Busca com resultado | Full Frame (keyboard) | ![](screenshots/29-31732-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-31732) |
| 29:32009 | Android · 04 Sem resultados | Full Frame (keyboard) | ![](screenshots/29-32009-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-32009) |
| 29:32132 | Android · 05 Seleção preservada | Full Frame | ![](screenshots/29-32132-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-32132) |
| 29:32431 | Android · 06 Localização definida | Full Frame | ![](screenshots/29-32431-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-32431) |
| 29:31394 | iOS · 06 | Action target: field with selection | ![](screenshots/29-31394-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-31394) |
| 29:31137 | iOS · 05 | Data surface: modal, ✓ on Houston | ![](screenshots/29-31137-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-31137) |
| 29:31007 | iOS · 04 | Informational group: modal, no-match state | ![](screenshots/29-31007-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-31007) |
| 29:32202 | Android · 05 | Data surface: modal, ✓ on Houston | ![](screenshots/29-32202-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-32202) |
| 29:32076 | Android · 04 | Informational group: modal, no-match state | ![](screenshots/29-32076-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-32076) |

The two 01 frames are pixel-identical, as are the two 06 frames: the screen is the same before and after the modal. Section crops include the modal's drop shadow, so they are larger than the node box. The field crop is 1.4 KB (flat 648 × 40 image).

## 1. Layout & spacing

| Container | iPad | Android | Notes |
|---|---|---|---|
| Location field (trigger) | 648 × 40, centred under the title, title→field gap 32 | same | Unchanged position from today's dropdown; annotation: "Replaces only the Location dropdown with a searchable-modal trigger. Do not open the old dropdown." |
| Backdrop | full screen 1194 × 834, `Surface/modal-scrim` | same | Annotation: "keep the background unavailable until it closes" |
| Modal, keyboard hidden (02, 05) | 500 × 620, centred (x 347, y 107) | 596 × 620, centred (x 299, y 107) | Annotation: "Dimensions are an adaptation to the existing screen, not a device measurement." |
| Modal, keyboard shown (03, 04) | 500 × 340 at y 32; keyboard reference 432 tall | 596 × 360 at y 48; keyboard reference 350 tall | Modal moves up and shrinks so search, Close and results stay above the keyboard (FR-012) |
| Modal padding / gap | 16 all sides / 8 between search row and list | same | `Number 5` = 16, `Number 3` = 8 |
| Search row | search field (fills) + 8 + Close (61 × 40) | same | |
| Search field | height 40, radius 24, padding x 12, gap 8; 16 icon prefix; clear (16 icon in a 24 button) when text | same | |
| List | fills remaining height, scrolls on its own | same | Annotation: "list scrolls on its own when it exceeds the available height" |
| Row | height 48, padding x 16; label in an 8-padded box; ✓ 16 × 16 trailing, gap 8 | same | |
| Row divider | 1 px `Borders/subtle` after every row | none | Platform composition difference (see §10) |
| Empty state | centred in the list area: search icon 24, gap 16, text | same | |

**Portrait** (derived — no portrait frames; `docs/engineering/tablet-guidelines.md` §3, ADR-0002): the modal keeps its width (500 / 596) centred; its height follows the available height minus the keyboard. With the portrait keyboard (shorter, wider) more of the list stays visible. Never full-screen on iPad (tablet guidelines: sheets use detents, not full-screen covers).

## 2. Colours & tokens

Revised 2026-12-17 (plan revision): kiosk screens style through the **kiosk UI kit** (`KioskTheme`; shared `ui/design/KioskColors.kt`, documented in the repo's `docs/plans/kiosk-native-rewrite/design-notes.md` §1), not the Odyssey `SemanticColors` layer. Code names below are kit names (Android `KioskTheme.colors.<name>`, iOS `KioskColors.shared.<name>`).

| Figma variable | Value | Used for | Kit token |
|---|---|---|---|
| `Surface/primary` | #ffffff | modal fill | `surfacePrimary` |
| `Surface/secondary` | #f5f5f5 | search field fill | `surfaceSecondary` |
| `Surface/modal-scrim` | #00000040 | backdrop | `scrim` (kit's shared modal scrim, kept by decision; it is darker than Figma — Design-system deviation in the PR, question for design) |
| `Surface/button-primary-bold` | #2355e7 | Close text | `textButtonPrimary` (same value; a text colour picked by role) |
| `Text/base-primary` | #0b1118 | typed text, row labels, empty text, field value | `textBasePrimary` |
| `Text/base-secondary` | #48505b | search placeholder | `textBaseSecondary` (the kit already uses the kiosk file's #48505B) |
| `Borders/subtle` | #e2e3e4 | row divider (iPad) | `bordersSubtle` |
| `Borders/default` | #cacbce | field border | `bordersDefault` |
| `Icons/action-primary` | #2355e7 | ✓ selected | `iconsActionPrimary` — **kit addition** |
| `Icons/action-secondary` | #0b1118 | search icon, clear icon, field chevron | `iconsActionSecondary` — **kit addition** |
| `Modal` effect | 5 drop shadows #0B1118 at 0–5 % | modal elevation | 🟡 no kit modal shadow; platform default dialog/sheet elevation, listed as a deviation |

Radius: the kit's `KioskRadii.modal` is 8 and `control` 4. The picker's own values are named constants next to their use: modal **24** on iPad, **6** on Android (annotations: "more rounded corners, per the iOS reference" / "discreet corners, per the Android reference"); search field 24; field 2. Close button 4 = `KioskRadii.control`.

## 3. Typography

Kit names (Android `KioskTheme.typography.<name>`, iOS `KioskTypeScale.shared.<name>`). The kiosk file's Body/Base is 14/22, which the kit already encodes; the 16/22 in `docs/design-system.md` is ISN.Mobile's Odyssey layer and does not apply here.

| Role | Figma style | Size / line | Kit style |
|---|---|---|---|
| Search placeholder and typed text | Body/Base - Regular | 14 / 22, Regular | `bodyBase` |
| Close | OpenSans/Buttons/Button Text | 14 / 22, SemiBold | `buttonText` |
| Row label | Inputs/Option Label | 14 / 20, Regular | `inputsOptionLabel` — **kit addition** |
| Empty-state text | Body/Base - Semibold | 14 / 22, SemiBold | `bodyBaseSemibold` — **kit addition** |
| Field value | Body/Base - Regular | 14 / 22 | `bodyBase` |

No second-line style is drawn (locations have none). 🔵 inferred for the optional second line: `bodyBase` in `textBaseSecondary` under the label; design must confirm before another screen uses it.

## 4. Component states

| Component | State | Frame | What shows |
|---|---|---|---|
| Field | placeholder | 01 | "Select a Visitor Location" (today's copy; Figma 01 field crop not captured) + chevron |
| Field | with selection | 06 | "Houston" + chevron |
| Search field | idle (empty, unfocused look) | 02, 05 | search icon + "Filter locations" in `Text/base-secondary` |
| Search field | focused with text | 03, 04 | search icon + typed text + clear ✕ |
| List | full | 02 | all rows, no ✓ (nothing selected yet) |
| List | filtered | 03 | "Hou" → Houston only |
| List | empty (no match) | 04 | search icon 24 + "No locations match your filter." |
| Row | selected | 05 | ✓ trailing, label width reduced by the icon |
| Close | enabled | all | blue text, no fill |
| Set Location | disabled → enabled | 01–04 → 05–06 | unchanged component |

Not drawn: loading list, pressed row, row with a second line, a long label wrapping. Long labels wrap (`word-break: break-word` on the label) 🔵 inferred from the reference code.

## 5. Icons & assets

| Icon | Size | Tint | Asset |
|---|---|---|---|
| Search (field prefix) | 16 | `Icons/action-secondary` | 🟡 pending — map to the kit's existing search icon (used by visitor and check-out search) |
| Clear ✕ (in field) | 16 in a 24 button | `Icons/action-secondary` | 🟡 pending — reuse the existing clear icon (`session_location_filter_clear` button today) |
| Selected ✓ | 16 | `Icons/action-primary` | 🟡 pending — reuse a kit check icon if present; otherwise new vector |
| Empty-state search | 24 | `Icons/action-secondary` | same glyph as the prefix, 24 |
| Field chevron (`angle-down`, Font Awesome 6) | 16 | `Text/base-primary` | existing dropdown chevron |

The Figma asset URLs expire after 7 days; nothing is downloaded here (the implementation lanes reuse repo assets).

## 6. Fields

| Field | Label | Placeholder | Keyboard | Return | Validation |
|---|---|---|---|---|---|
| Search (in modal) | none (iPad: accessibility label) | screen-provided ("Filter locations") | text; action key shows Search (Android frame 03) | hides the keyboard, keeps the modal open, selects nothing (spec FR-015) | none |
| Location field (trigger) | none visible (iPad `pickerLabel` "Location" for accessibility) | "Select a Visitor Location" | — (tap opens the modal) | — | — |

Annotations: "on open, move focus to the search field, restore the selected location, keep the background unavailable until it closes"; "focus trapped in the dialog; return focus to the trigger on close".

## 7. Strings

All location copy exists on both platforms (`origin/native`); no new location string.

| Visible text | Android key (`strings_session_location.xml`) | iOS key (`SessionLocation.xcstrings`) | Status |
|---|---|---|---|
| Please Select a Location | `session_location_title` | `title` | existing |
| Select a Visitor Location | `session_location_picker_placeholder` | `pickerPlaceholder` | existing |
| Filter locations | `session_location_filter_placeholder` | `filterPrompt` | existing |
| No locations match your filter. | `session_location_no_matches` | `noMatches` | existing |
| Close | `session_location_picker_close` | `pickerClose` | existing (screen-level; the plan decides whether Close becomes a component string) |
| Clear filter (✕ accessibility) | `session_location_filter_clear` | — (iPad uses the system clear control today) | existing, Android only |

If Close and the clear label move into the shared component, they get component-level keys (`kit_search_picker_close` / `KitSearchPicker.close` style, per the plan) and the screen keys are removed in the same change (`kiosk-translation`).

## 8. Test ids

Existing ids on `SessionLocationTestTags` (`shared/.../session/location/SessionLocationTestTags.kt`) stay valid for the location screen: `sessionLocation.picker`, `sessionLocation.picker.close`, `sessionLocation.filter`, `sessionLocation.noMatches`, `sessionLocation.option<index>`, `sessionLocation.setLocation`.

Proposed for the generic component (prefix supplied by the consuming screen, so the location screen keeps its ids):

| Element | Id |
|---|---|
| Field (trigger) | `<prefix>.field` 🟡 pending — today the location field id is `sessionLocation.picker`; the plan decides whether the trigger and the modal get separate ids |
| Modal root | `<prefix>.picker` |
| Search field | `<prefix>.filter` |
| Clear ✕ | `<prefix>.filter.clear` (new) |
| Close | `<prefix>.picker.close` |
| Row | `<prefix>.option<index>` |
| Selected ✓ | `<prefix>.option<index>.selected` (new) |
| Empty state | `<prefix>.noMatches` |

New ids checked for uniqueness on `origin/native`: none of `filter.clear`, `.selected` exists under `sessionLocation`.

## 9. Navigation & capture

| Frame | How to reach it (internal build, MOCK) |
|---|---|
| 01 Inicial | Signed in, no location: `isnkiosk://open?target=locationSelect` (Android) / `SIMCTL_CHILD_KIOSK_OPEN_TARGET=locationSelect` (iPad) |
| 02 Lista aberta | 01 + tap the location field; hide the keyboard (Return) for the keyboard-hidden layout |
| 03 Busca com resultado | 02 + type a prefix of one mock location (Figma uses "Hou" with Dallas Headquarters / Houston / Austion; MOCK names differ: North Gate, Refinery Main Entrance — diff layout, not text) |
| 04 Sem resultados | 02 + type "xyz" |
| 05 Seleção preservada | pick a location, reopen the field, hide the keyboard |
| 06 Localização definida | pick a location, modal closed |

Figma list labels (Dallas Headquarters, Houston, Austion) are placeholder data, not MOCK data: the design-sensor compares layout, and a text mismatch on rows is expected.

## 10. Implementation notes

- **Presentation conflicts with the repo's native-ux rule.** Figma draws a **centred modal dialog** over a scrim on **both** platforms. The repo's `native-ux.md` §1 maps "picking from a list" to a Sheet: `ModalBottomSheet` on Android, `.sheet` with detents on iPad. An iPad `.sheet` in regular width renders as a centred form sheet, close to the Figma composition; an Android `ModalBottomSheet` is bottom-anchored and does not match. 🟡 pending — decided in `plan.md` (research R-decision).
- **Matching rule drift.** The search annotation proposes "filter by part of the name, case-insensitive" (substring). The work item (Rev 17, later than the design notes) and the spec (FR-004) require accent-insensitive word-prefix matching. Follow the spec; the annotation's examples ("Hou" → Houston, "xyz" → none) hold under both rules. Tell design.
- **Close annotation** confirms FR-011: "does not change the location already chosen and discards only the filter. The clear control removes the search text without closing the modal."
- **Platform differences drawn by design**: corner radius (24 iPad / 6 Android), row dividers (iPad only), modal width (500 / 596). Treat them as accepted platform conventions (spec Parity Notes).
- Keep Figma's inter-section spacing (16 padding, 8 gaps, 48 rows); prefer `Dimens` names for radius and spacing literals.
- 🟡 pending items above: scrim token, modal shadow, `Inputs/Option Label` text style, empty-state text size, icons.
