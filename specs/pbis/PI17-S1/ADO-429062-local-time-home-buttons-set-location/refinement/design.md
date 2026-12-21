# Design — ADO-429062 Show the location's local time, fix the Home buttons layout and simplify Set Location

**Figma**: CheckPoint App (`8cgZA3fPtQo9b2EsF10fMx`), section *Start Point* [`1:19109`](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19109&m=dev) · **Captured**: 2026-12-18 · **Status**: Complete

Source file per the spec's Clarification of 2026-12-17: the CheckPoint App file, not the Kiosk 2.0 file (`liRwdTApoJtMs0x2gyh7cx`) that `docs/product/design-reference.md` names. Canvas 1194 × 834 pt, landscape only.

## Extraction Scope

Extracted fully: nothing new (every element is `modified`).
Modified (delta): Home clock, welcome block, the four action buttons; Location select clock and Set Location (placement, disabled and enabled states). The Select and its option list were captured only to place Set Location.
Excluded: top bar (menu, "English ▾", ISN mark), the Select component itself, sign-out menu. Out of scope per the spec.
Source: the spec's Design Scope blocks (Home, Location select).

## Screenshots

Baselines are **1×** (1194 × 834). The Figma MCP returned the node's natural size even when asked for `maxDimension` 2388. `pixel_diff.py` resizes the device capture to the baseline, so they work as they are; re-capture at 2× only if a diff is too coarse.

| Node | Frame | Section | Baseline | Figma |
|---|---|---|---|---|
| 1:19148 | Home (*Visitor Home Screen*) | Full Frame | ![](screenshots/1-19148-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19148&m=dev) |
| 1:19151 | Home | Informational group — clock (time over date) | ![](screenshots/1-19151-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19151&m=dev) |
| 1:19155 | Home | Informational group — welcome block (no account name) | ![](screenshots/1-19155-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19155&m=dev) |
| 1:19158 | Home | Action target — four-button column | ![](screenshots/1-19158-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19158&m=dev) |
| 1:19111 | Location select, nothing picked | Full Frame | ![](screenshots/1-19111-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19111&m=dev) |
| 1:19120 | Location select, nothing picked | Action target — Set Location disabled, bottom right | ![](screenshots/1-19120-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19120&m=dev) |
| 1:19123 | Location select, list open | Full Frame (data surface: option list) | ![](screenshots/1-19123-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19123&m=dev) |
| 1:19136 | Location select, location picked | Full Frame | ![](screenshots/1-19136-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19136&m=dev) |
| 1:19145 | Location select, location picked | Action target — Set Location enabled, bottom right | ![](screenshots/1-19145-figma.png) | [open](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19145&m=dev) |

The full frames contain sample data ("9:18 AM", "Tuesday, April 19", "McKinney Enterprises' Dallas Headquarters", "Dallas Headquarters"). A device capture shows the real time and mock names, so full-frame diffs are advisory. The section crops of the button column (`1:19158`) and of Set Location (`1:19120`, `1:19145`) are the reliable targets.

## 1. Layout & spacing

**Both screens.** Navbar 1194 × 78 (unchanged). Content frame 1193 × 754 starting at y 80, padding 48 on every side.

**Home (`1:19150`)**, top-anchored vertical stack:
- Clock block `1:19151`: 366 wide, at the top left. Time 40 tall, date 32 tall, no gap.
- Gap 45 (Figma auto-layout gap).
- Centre group `1:19154`: full width, items centred, gap 48 between the welcome block and the button column.
  - Welcome block `1:19155`: full width, text centred, gap 24 between "Welcome to" and the location name. No third line (the account name is gone).
  - Button column `1:19158`: **500 wide**, gap **32**, four buttons of 500 × 64, radius 4, inner padding 12 horizontal / 9 vertical, label centred.
- `1:19163` (empty 352-tall frame) is a Figma spacer; it has no counterpart in code.

**Location select (`1:19138`)**: vertical `justify-between` with three children.
- Clock block at the top left (same as Home).
- Form `1:19142` vertically centred between the clock and the button row: title, then gap 32, then the Select (648 wide, 40 tall). The option list (`1:19132`) drops 2 below the Select, 648 wide.
- Button row `1:19145`: full width, **trailing** (`justify-end`), at the **bottom** of the content. Set Location is 64 tall, padding 32 / 16; the kit's `Large` minimum of 207 matches its width in Figma.

**Orientation: landscape only.** The app is never used in portrait (user, 2026-12-21; spec Clarification), so no portrait layout is derived and there is no portrait baseline. Landscape windows still differ from the 1194 × 834 canvas (Android tablets are often 16:10, and iPad sizes vary):
- Home keeps the same order and gaps. The button column is centred and at most 500 wide; extra height goes below it.
- Location select keeps the clock at the top left, the form centred and Set Location at the bottom right of the window. The Select keeps its 648 cap.

## 2. Colours & tokens

Classified per the repo's `docs/design-system.md` §5. Token names are the code names; `KioskTheme.colors` is the kit's own palette (`shared/.../ui/design/KioskColors.kt`).

| Element | Figma binds | Raw | Token | Note |
|---|---|---|---|---|
| Page | `Surface/primary` | #ffffff | `surfacePrimary` | |
| Clock time and date | `Text/base-secondary` | #48505b | `textBaseSecondary` | |
| "Welcome to", location name | **raw** `text-black` | #000000 | `textBasePrimary` | **Flag**: raw hex; uses the role token. Same as today |
| New Visitor, Prescheduled fill | **raw** | #2355e7 | `surfaceButtonPrimaryBold` | **Flag**: unbound hex equal to the token |
| New Visitor, Prescheduled label | **raw** | #f8faff / #fdfeff | `textButtonContrast` | **Flag**: near-white raw values; uses the role token |
| Prescheduled border | `Borders/button-primary` | #2355e7 | none | Same colour as the fill, invisible. Not drawn |
| ISN Contractor fill | `Surface/button-secondary-bold` | #48505b | `surfaceButtonSecondaryBold` | Exists in `SemanticColors` (neutral70) on all three sides; **not yet in `KioskColors`**, so the kit must expose it |
| ISN Contractor label | **raw** | #f8faff | `textButtonContrast` | **Flag** |
| ISN Contractor border | **raw** 1 px | #fbfcff | none | **Flag**: a near-white edge on a dark fill; not drawn. 🟡 pending design confirmation |
| Check Out fill | `Surface/button` | #ffffff | `surfacePrimary` | **Flag**: `Surface/button` is not in `SemanticColors`; the kit's `OutlinedWide` already uses `surfacePrimary` |
| Check Out border | `Borders/button-primary` | #2355e7 | `bordersButtonPrimary` (**new**) | Not in `SemanticColors`. The kit draws today's outline with `textButtonPrimary`, a text token used as a stroke. §5 says to add the missing semantic token, after confirming it in the Odyssey library |
| Check Out label | `Text/button-primary` | #2355e7 | `textButtonPrimary` | |
| Set Location enabled | `Surface/button-primary-bold`, `Text/button-contrast` | #2355e7 / #ffffff | `surfaceButtonPrimaryBold`, `textButtonContrast` | Kit `Large`, unchanged |
| Set Location disabled | `Surface/button-primary-bold-disabled`, `Text/button-bold-disabled` | #aec1f7 / #f5f5f5 | `surfaceButtonPrimaryBoldDisabled`, `textButtonBoldDisabled` | Kit `Large` disabled, unchanged |
| Navbar border | `Borders/subtle` | #e2e3e4 | `bordersSubtle` | Unchanged |

## 3. Typography

| Role | Figma style | Size / line / weight | Code | Colour |
|---|---|---|---|---|
| Clock time | Headers (Standard)/H1 - Page Title | 32 / 40 SemiBold | `KioskTheme.type.h1` / `OdysseyFont.headersH1` | `textBaseSecondary` |
| Clock date | Headers (Standard)/H2 - Page Subtitle | 24 / 32 SemiBold | `h2` / `headersH2` | `textBaseSecondary` |
| "Welcome to" | H2 | 24 / 32 SemiBold | `h2` | `textBasePrimary` |
| Location name | H1 | 32 / 40 SemiBold | `h1` | `textBasePrimary` |
| Home button label | (button atom) | 24 / 32 SemiBold | `KioskTheme.type.buttonLarge` (24 / 32) | per §2 |
| "Please Select a Location" | H1 | 32 / 40 SemiBold | `h1` | `textBasePrimary` (raw black, flag as above) |
| Set Location label | H2 | 24 / 32 SemiBold | `buttonLarge` | per §2 |

## 4. Component states

| Component | States in Figma | Code |
|---|---|---|
| Home buttons (4) | Enabled only | **Kit change.** `KioskButton` has no dark-grey filled look and no 64-tall outline with 24-pt text (`Large` is blue only; `OutlinedWide` is 496 × 68 with 16-pt text). Decided 2026-12-18: extend the kit on both platforms (plan → android / ios lanes). Pressed state follows the kit's ripple and highlight; disabled is not reachable on Home |
| Set Location | Disabled (`1:19121`), enabled (`1:19146`) | Kit `Large`, unchanged; no loading state any more (Set Location no longer waits on the network) |
| Select | Closed empty, open with list, closed with value | Unchanged |

## 5. Icons & assets

None. The Home buttons have **no icons**: the tile icons (`ic_person`, `ic_assigned`, `ic_scan` on Android; `.icPerson`, `.icHistory`, `.icScan` on iPad) leave Home. Delete an asset only after checking it has no other user. The ISN mark and the menu glyph in the navbar are unchanged.

## 6. Fields

No change. The location filter field keeps its behaviour.

## 7. Strings

No new strings. Labels already exist with the Figma copy on both platforms.

| Element | Android key (`strings_session_home.xml` / `strings_session_location.xml`) | iOS key (`SessionHome` / `SessionLocation`) | Status |
|---|---|---|---|
| "Welcome to" | existing | existing | unchanged |
| "New Visitor", "Prescheduled or Returning Visitor", "ISN Contractor", "Check Out" | `session_home_new_visitor`, `…_returning_visitor`, `…_isn_contractor`, `…_check_out` | existing tile keys | unchanged |
| "Set Location" | existing | existing | unchanged |
| Zone label "%1$s · %2$s" | `session_home_time_with_zone` | `SessionHome.clockTime` | **removed** (FR-004) |
| Clock patterns "h:mm a", "EEEE, MMMM d" | `session_location_clock_time_pattern`, `…_date_pattern` (`translatable="false"`) | — | **removed**: the clock text moves to `shared` (plan R5) |
| "The location could not be set. Please try again." / "Try again" | `session_location_set_failed`, `session_location_try_again` | `setLocationFailed`, `tryAgain` | **removed** if nothing else uses them (Set Location makes no request) |
| "Invalid location" | `session_location_invalid` | `invalidLocation` | unchanged: the restart re-check still shows it |

The translation workbook `docs/translations/location-and-home.xlsx` (hub) is regenerated after the change (`kiosk-translation`).

## 8. Test ids

Existing ids stay; no new element needs one.

| Element | Id | Status |
|---|---|---|
| Home buttons | `sessionHome.newVisitor`, `sessionHome.returningVisitor`, `sessionHome.isnContractor`, `sessionHome.checkOut` (`SessionHomeTestTags.tile()`) | unchanged, now on the column buttons |
| Clock | `SessionHomeTestTags.TIME`, `DATE`; `SessionLocationTestTags.CLOCK`, `DATE` | unchanged |
| Welcome | `WELCOME`, `LOCATION_NAME` | unchanged |
| Account name | `SessionHomeTestTags.COMPANY_NAME` | **removed** |
| Set Location | `SessionLocationTestTags.SET_LOCATION` | unchanged |
| iPad toolbar Set Location | `SessionLocationTestTags.SET_LOCATION_TOOLBAR` (`sessionLocation.setLocation.toolbar`) | **removed** (FR-006) |

## 9. Navigation & capture

Mockoon kiosk environment on port 3002 from the work item branch (`quickstart.md`). Device time zone noted for every capture.

| Frame | How to reach it |
|---|---|
| `1:19111` Location select, nothing picked | Sign in on MOCK with no saved location (fresh install or after Sign Out): the Main flow lands on Location select |
| `1:19123` list open | Same, then tap the Select |
| `1:19136` / `1:19145` location picked | Same, then pick "North Gate" |
| `1:19148` Home | Pick a location and tap Set Location. Deep link `isnkiosk://open?target=<home target>&location=northGate` (internal builds; 🔵 target name to read from DevOptions → Open screen) is faster but uses `FakeKioskSession`, whose zones don't change with this work item |
| `1:19158` button column | Home, crop the column |

## 10. Implementation notes

- Prefer kit components and tokens to raw values: every **Flag** in §2 goes under *Design-system deviations* in the PR.
- Keep Figma's top-down spacing on Home exactly (clock, 45, welcome, 48, buttons). 45 has no spacing token, so the kit gets a `KioskDimens` entry for it, read by both platforms (user, 2026-12-21); 48 is `KioskSpacing.xxxl`. Today's iPad uses flexible spacers and Android a 40 gap, and they differ from each other (`SessionHomeView.swift:17-25`, `SessionHomeScreen.kt:46-57`).
- Set Location moves to the **bottom right of the screen** on both platforms. Today Android draws it at the trailing edge right under the picker (`SessionLocationScreen.kt:145-152`), and so does the iPad form (`SessionLocationForm.swift:46-52`), which has a second one in the navigation bar.
- The 500 width is a Figma measurement with no `KioskDimens` entry: add one in the kit (`shared/.../ui/design/KioskDimens.kt`). 32 is `KioskSpacing.xl`.
- 🟡 The Location select navbar in Figma has no menu glyph while Home has one. The app keeps Sign Out on both screens; out of scope.
