# Spike 430275 — Android: "Is This You?" native vs custom component

| | |
|---|---|
| Work items | Spike 430275 · Task 430276 (Research) · parent Feature 429008 "CheckPoint App – UI/UX Improvements" |
| Lane | `android` (iOS not in scope) |
| Figma | header `15730:32487` inside frame `15730:32435` (ISN Contractor › "Visitor Type", component "Modal (Detachable)" `15730:32486`); scenario board "Is This You - Modal Scenarios" `16920:17019` |
| Code read at | `origin/native` `1cccf1dc`; Material 3 `androidx.compose.material3:material3-android:1.5.0-alpha08`, Compose UI `ui-android:1.11.2` (sources from the Gradle cache) |
| Proof of concept | `VMS.Kiosk.Mobile` branch `spike/430275-is-this-you-native-dialog`, commit `a91a0ccc` (local, not pushed) |
| Evidence | `screenshots/` — Android emulator 1920×1200 at 240 dpi (1280×800 dp), MOCK on Mockoon `:3002` |

## Question

Can the "Is This You?" experience in Figma (a centred modal: header with title and close glyph, body with message and
person card(s), footer with Cancel and a primary button) be built on Android with **standard Android components**
while staying consistent with the rest of the app, or does it need a **custom component**?

## Answer

**Native is enough.** Compose's platform `Dialog` (`androidx.compose.ui.window.Dialog`) with
`DialogProperties(usePlatformDefaultWidth = false)` gives the window, the dim, the system Back, the tap-outside rule
and TalkBack's pane; the card inside is a layout of existing kit parts (`KioskModalTitle`, `PersonCard`,
`CandidateTile`, `KioskButton`, `HorizontalDivider`). No custom window, overlay, gesture or focus code is needed. The
PoC reproduces the frame on the emulator in both orientations, with every flow that opens it still working.

What does **not** reach the design off the shelf:

- **Material 3 `AlertDialog`** (today's `KioskModal`): width clamped to 280–560 dp and fixed slots with 24 dp padding
  on every side, so no 700 dp card and no full-bleed header and footer bands.
- **Material 3 `ModalBottomSheet`** (today's "Is This You?"): a different pattern — bottom-anchored, drag handle, top
  corners only, swipe and scrim dismiss.

**Recommendation:** one kiosk modal, not two. Rebuild `KioskModal` on `Dialog` with the "Modal (Detachable)" layout
(the PoC's `KioskDetachableModal` is that body), then move all five "Is This You?" variants onto it and delete the
two sheet wrappers. This changes a documented rule (`native-ux.md` §1 assigns "Is This You?" to a sheet), so it waits
on Open Question 1.

## What exists today (Android)

| "Is This You?" variant | Composable | Container |
|---|---|---|
| Contractor gate: one profile (`IsThisYou`) | `ContractorGateIdentitySheet` | `ContractorGateSheet` → `ModalBottomSheet` |
| Contractor gate: several profiles (`ProfileConfirmation`) | `ContractorGateIdentitySheet` | same |
| ISN-ID lookup: several matches | `ContractorLookupMatchesSheet` → `ContractorGateIdentitySheet` | same |
| Register: ISN contractor match / scheduled visit / existing record | `RegisterInfoModals.kt`, `ScheduledVisitMatchSheet`, `ProfileMatchSheet` | `RegisterInfoMatchSheet` → `ModalBottomSheet` |

- `ContractorGateSheet` and `RegisterInfoMatchSheet` have the same code (only their KDoc and previews differ): two
  copies of one `ModalBottomSheet` wrapper.
- `KioskModal` (kit, `AlertDialog`) serves the confirmation dialogs: **30 call sites in 29 files**.
- The shared tokens `modalWidth` (608) and `modalHeaderHeight` (64) exist but nothing on Android uses them;
  `KioskModal` could not honour 608 anyway (560 cap).
- `native-ux.md` §1: "Picking from a list, a lookup result, 'Is This You?' → **Sheet**: `ModalBottomSheet` /
  `.sheet` with detents." Figma (web parity) shows a centred modal.

Before (current sheet): `screenshots/before-single-landscape.png`, `before-profiles-landscape.png`,
`before-profiles-portrait.png`.

## Options evaluated

Limits below come from the library sources named above, not from documentation.

| # | Option | Kind | Reaches the frame? | Why |
|---|---|---|---|---|
| 1 | `ModalBottomSheet` (today) | Native (M3, experimental API) | No | Anchored to the bottom edge with a drag handle and top-only corners; `sheetMaxWidth` defaults to 640 dp (`BottomSheetDefaults.SheetMaxWidth`, adjustable); swipe and scrim always dismiss. No header/footer bands. |
| 2 | `AlertDialog` (`KioskModal`) | Native (M3) | No | `sizeIn(minWidth = 280.dp, maxWidth = 560.dp)`; `AlertDialogContent` pads the whole column 24 dp, so dividers cannot run edge to edge; buttons live in an internal flow row. |
| 3 | `BasicAlertDialog` | Native (M3, experimental API) | Likely, with an explicit `width` (read from source, not run) | Arbitrary content; the 280–560 `sizeIn` comes after the caller's modifier, so an explicit width should win. Adds only a generic "Dialog" pane title over option 4. |
| 4 | **`Dialog` + `usePlatformDefaultWidth = false` + kit layout** | **Native (Compose UI, stable)** | **Yes (PoC)** | The window becomes `MATCH_PARENT` wide; `DialogLayout` measures the content `AT_MOST` and centres it; a tap counts as "outside" by the content's bounds (`isInsideContent`), so `dismissOnClickOutside` still works on a full-width window. |
| 5 | Custom in-window overlay (`Box` + scrim in the screen's composition) | Custom | Visually yes | Would have to rebuild Back (`BackHandler`), modality for TalkBack (the screen behind stays reachable), focus containment, IME handling and stacking over real dialogs. Its only gain — no second window — is already handled by the kit's rules (below). Not recommended. |

## Proof of concept (option 4)

Branch `spike/430275-is-this-you-native-dialog` (from `origin/native`):

- `ui/kit/components/feedback/KioskDetachableModal.kt` (new): `Dialog` + header band (`KioskModalTitle`), hairline,
  scrolling body (`weight(1f, fill = false)` + `verticalScroll`), hairline, footer row. Calls
  `LeaveFieldBeforeShowing()`, `reportVisitorActivity()`, re-sets `testTagsAsResourceId`, takes `dismissOnScrimTap`
  (default false, like `KioskModal`). Previews: landscape, and a portrait one with a body long enough to scroll.
- `ContractorGateIdentitySheet` now uses it at 700 dp with the gate's close label; primary button `ActionBar` variant.
- `ContractorGateSheet.kt` deleted (no caller left). Register keeps its sheets, so one build shows both patterns.
- `KioskSizes` exposes the existing `modalWidth`, `modalHeaderHeight`, `modalBodyPadding` tokens; `KioskModalTitle`
  takes a `modifier`.
- `KioskKitDialogsTest` sentinels updated (it now also asserts the new modal is covered by the window rules).

### Verified on the emulator

| Check | Result | Evidence |
|---|---|---|
| One profile (`ISN-00000002`), landscape | Centred, 700 dp, header/body/footer bands | `after-single-landscape-touch.png` |
| Several profiles (`ISN-00000009`): real tap picks a card, "Yes, Continue" enables | Pass | `after-profiles-picked-landscape.png` |
| Portrait (800 dp wide) | Pass; selection survives rotation (state in the ViewModel) | `after-profiles-portrait.png` |
| Lookup with two matches (`lastName: Twin`), modal over the lookup | Pass; confirm disabled until a pick | `after-lookup-twins-landscape.png` |
| Font scale 2.0 + display size 320 dpi | Body `scrollable=true`, header and footer stay fixed; swipe scrolls | `after-profiles-overflow-*.png` |
| "Yes, Continue" | `ConfirmTapped` → opening visit → QuickCheck, `popUpTo = Home` | bridge events |
| Close glyph (lookup) | `MatchDismissed`, stays on the lookup | bridge events |
| System Back (gate) | `DialogCancelled` → back to the scan step | bridge events |
| Tap on the dim | Does not dismiss (`dismissOnScrimTap = false`) | gate state unchanged |
| Tap inside the card | Does not dismiss; reaches the inactivity watcher (`UserActivity`) | bridge events |
| QA ids inside the dialog window | `contractorGate.identitySheet{,.title,.close,.body,.message,.hint,.cancel,.confirm,.profileN…}` exposed as `resource-id` | `uiautomator dump` |

A grey circle on the close glyph appears only when the emulator is driven without a touch (keyboard focus
indication; the sheet's drag handle shows the same box in `before-profiles-*.png`); the first real tap removes it.

### Gates run on the PoC

`./gradlew :composeApp:assembleInternalDebug :composeApp:ktlintCheck :composeApp:detekt` and
`:composeApp:testInternalDebugUnitTest` (all tests) — all pass. Not run: iOS (out of scope), `:shared` tests (no
shared change), lockfiles (no dependency change), Android Studio preview render.

## Gaps between the PoC and the frame (design system, not the container)

| Item | Figma `15730:32486` | Kit today | Note |
|---|---|---|---|
| Modal width | 700 | `modalWidth` 608 (design-notes, frame `2763:14554`) | PoC passes 700 at the call site |
| Corner radius | 6 | `modal` 8 | |
| Border / dividers | `#E5E6E8` ("accent-2", legacy style) | `bordersSubtle` `#E2E3E4` | |
| Title | 20/32 SemiBold | `h3` 20/28 | |
| Close glyph colour | `#1A1B1B` | `textBaseSecondary` | |
| Primary button | "Size=Large, Type=Primary": 64 high, 16 SemiBold, 24 side padding | no match: `Large` 64 high / 24 text / 207 min; `ActionBar` 72 high / 16 text; `Small` 40 / 14 | PoC uses `ActionBar` |
| Cancel | 14 SemiBold | `Text` variant 16 (`h4`) | |
| Secondary "Not Me" / "No, Continue as New Visitor" (scenario board) | outlined, small | `OutlinedWide` only (496); Register draws it as `Text` today | kit gap |
| Loading on the primary button (scenario board) | spinner in the button | `KioskButton` has no loading state | kit gap |
| Shadow | 5-layer "select-menu" effect | only `cardMedium` | not drawn; barely visible over the dim |
| Dim | `_Scrim Setup` | `Dialog` uses the window dim; sheets use `colors.scrim` (neutral100 @ 50%) | can be aligned through the dialog window's `setDimAmount` if design wants one value |
| Person card | ISN ID with an id-badge icon on the right | `PersonCard` lists it under the name | content, not container |

The scenario board's API-error banner fits as body content (`FeedbackBanner`), and its "more than 2 results" scroll
note is covered by the PoC.

## Risks of the native `Dialog` route

- **Its own window.** It must re-set `testTagsAsResourceId`, report touches to the inactivity watcher and drop the
  focused field before showing. `KioskKitDialogsTest` already enforces the last two for every kit window; the PoC
  passes it.
- **CompositionLocals cross into the window** (for example `LocalKioskChromeSlot`): open it from screen content,
  never from an action-bar slot, or its buttons follow that slot's placement rule.
- **Keyboard.** The PoC keeps `decorFitsSystemWindows = true`; a modal with text fields (the gate's contact form, if
  it ever moves into one) should use `false` plus `imePadding()`, as the `DialogProperties` docs advise. Not tested.
- **Motion.** The platform dialog fades; the sheet slid up. No motion spec in the frame.

## Open Questions

1. **Pattern.** `native-ux.md` §1 (repo, source of truth for native UX) says "Is This You?" is a sheet; Figma shows a
   centred modal. Which one does the native app follow? If the modal: `native-ux.md` §1 and the iOS lane change too.
   — owner: design + tech lead.
2. **Width.** 700 (these frames) or the kit's 608? — owner: design.
3. **Tap on the dim.** Dismiss (today's sheet) or not (today's `KioskModal`, the PoC)? — owner: design/PO.
4. **Footer primary button.** Add the 64 / 16 SemiBold variant to the kit, or use an existing one? — owner: design.
5. **iOS parity.** The iPad gate uses a plain `.sheet` (no detents or sizing). Its rendering on iPad was not checked
   in this spike. — owner: iOS lane.

## Suggested follow-up (after the Open Questions)

1. Rebuild `KioskModal` on `Dialog` with the header/body/footer bands and the width token; check its 30 call sites
   with before/after captures (`docs/design-system.md` §5, §7).
2. Move the five "Is This You?" variants onto it; delete `ContractorGateSheet` and `RegisterInfoMatchSheet`.
3. Add the missing kit pieces (footer primary size, small outlined secondary, button loading state).
4. Update `native-ux.md` §1, the design-system registry, and the iOS counterpart.
