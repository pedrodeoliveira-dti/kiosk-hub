# Spike 430058 — CheckPoint App: design system component investigation

| | |
|---|---|
| Work item | Spike 430058 · parent Feature 429008 "CheckPoint App – UI/UX Improvements" |
| Lanes | `shared`, `android`, `ios`: read only. The app branch `feature/ADO-430058-design-system-component-investigation` has no changes |
| Code read at | `origin/native` `b3b9fcaa` (2026-12-04), read on 2026-12-08 |
| Figma | Kiosk files `liRwdTApoJtMs0x2gyh7cx` and `yIcxwl162vEpf3shNxYcSg` on the *Odyssey DS 2.0* library. Read from the digests (repo `design-notes.md` §2–§4, hub `docs/product/design-reference.md`), not from a live capture |
| Empower names | MyIsn.Android `dbf22054`, MyIsn.iOS `27d87a889`, by name only (FR-013) |
| Evidence | [design-system-components.pdf](design-system-components.pdf): the kit demo and five candidate screens on the Android tablet emulator and the iPad simulator, both landscape, captured 2026-12-08 |
| Method | [plan.md](plan.md), [research.md](research.md) R1–R7. Every number is reproducible with the commands in [Appendix A](#appendix-a--how-to-recount) |

Readers: the native team, design and the PO. Row IDs (B1, T1, …) are used across the sections.

## Question

Which UI components does the CheckPoint app implement and use on the Android tablet and the iPad? Which variations
exist, which implementations do the same job twice, where do the two tablets differ, and what is missing? The answer
is the starting point for a design system. This spike does not design or build one.

## Answer

1. **There is already a kiosk component kit, and every kiosk screen uses it.** On both tablets it is the layer the
   rewrite plan calls the kit: `KioskTheme` plus about 40 components. Android uses `KioskTheme.` 946 times in 212
   files; iPad uses it 875 times in 184 files. No kiosk screen group (check-in, register, contractor, requirements,
   session, quickcheck) reads the older Odyssey `SemanticColors` directly. The Android kit has **no hand-written colour,
   size or duration**. The iPad kit has only the deliberate Swift copies of the shared colours.
2. **The token layers disagree.** Three token layers live side by side: Odyssey, Citrus and the kit. Two names carry
   different values in two layers: `textBaseSecondary` is #48505B vs #656C76, and `bodyBase` is 14 vs 16. The warning
   colours are assumptions. The repo's `docs/design-system.md` does not document the kit layer at all.
3. **Most of the inherited ISN.Mobile components are dead weight.** 34 of the 41 Android `ui/components` files and 31
   of the 43 iPad `Shared/Views` files have no live caller. Five more serve only the ISN.Mobile account-selection
   screen, which is still shown.
4. **The duplicates are in the screens, not in the kit.** The main ones:
   - three option cards per tablet where the design has one;
   - 13 near-identical "cancel this flow?" modals per tablet;
   - two picker sheets built twice;
   - three success icons;
   - four summary cards;
   - two Android top bars beside `KioskTopBar`.

   On the iPad, 8 screens assemble their text fields from kit parts instead of `KioskTextField`, which has 1 iPad
   caller against 7 on Android.
5. **Parity is good where the kit is used.** Both tablets already draw the page chrome with native components, on
   the same model:
   - Android: a Material 3 top app bar (78 high, the Figma height) holding Back and Cancel, the primary button at the
     end of the content, and a Material 3 dialog;
   - iPad: the system navigation bar with Back and Cancel as toolbar items, the primary button in the content, and
     system alerts, sheets and menus.

   Neither draws the Figma bottom action bar. Real drift:
   - the iPad step page and title live in the Register folder;
   - the iPad fields take no `required` or `enabled`;
   - the toasts use different mechanisms on each tablet;
   - the language label shows on Android's Register flow, Home and Location, but not on the iPad's;
   - the iPad PDF viewer still shows the ISN.Mobile navy bar.
6. **Departures to fix are few but systemic.**
   - Fields, small buttons and text buttons are 40 high, under the 48 dp / 44 pt floor. Figma sets that 40, so a
     design decision comes first.
   - Android kit previews are component-width only, with no tablet frame.
   - Android has no UI or screenshot test.
7. **Order.**
   1. Tokens: decide the conflicting values and document the kit layer.
   2. Base controls: fields, buttons, option card, card surface.
   3. Composite pieces: sheets, toasts, the cancel modal, top bars, summary cards.
   4. Retire the unused ISN.Mobile code.

   The first follow-up work item is the tokens plus base batch ([Standardization order](#standardization-order)).

**Direction for the follow-ups** (user decision 2026-12-08): each component is the platform's own control underneath
(Material 3 on Android; SwiftUI `Button`, `TextField`, `Toggle`, sheet, alert and toolbar on iPad), styled with the
kiosk tokens to the Kiosk 2.0 Figma. Platform conventions follow `native-ux.md`, and the API is the same on both
tablets. Empower is a reference for method and names, not for the visuals (path A).

## Code version and coverage

Every file in the in-scope folders appears in a component row, in the token layers, or as demo or preview-only (R2).
The file → row map is in [Appendix B](#appendix-b--file--row-map).

| Folder | Source files | In a component row | Token layer | Demo | Preview-only | Covered |
|---|---|---|---|---|---|---|
| `UI/kit/` | 125 | 94 | 7 | 23 | 1 | 125/125 |
| `UI/designsystem/` | 8 | 3 | 5 | 0 | 0 | 8/8 |
| `UI/components/` | 41 | 41 | 0 | 0 | 0 | 41/41 |
| `IOS/DesignSystem/` (Swift) | 130 | 89 | 13 | 27 | 1 | 130/130 |
| `IOS/Shared/Views/` | 43 | 43 | 0 | 0 | 0 | 43/43 |
| Android feature-level (R2) | 28 | 28 | 0 | 0 | 0 | 28/28 |
| iPad feature-level (R2) | 29 | 29 | 0 | 0 | 0 | 29/29 |

`UI/` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`, `IOS/` = `iosApp/iosApp/`, `SH/` =
`shared/src/commonMain/kotlin/com/isn/vms/kiosk/`.
- `IOS/DesignSystem/` also holds 8 non-Swift files: 3 string catalogs and 5 asset-catalog files.
- The feature-level files are the screen pieces that two or more screens use, or that rebuild a kit pattern. The
  feature-level search is in Appendix A.

**Status** (R3, checked by reachability from the app entry points, then by hand for the ISN.Mobile files):
- *Active*: a kiosk screen draws it.
- *Internal*: used only inside the kit.
- *Legacy*: drawn only by the ISN.Mobile account-selection screen, which `ContentScreen.kt` / `ContentView.swift`
  still show.
- *Dev only*: drawn only from developer options.
- *Unused*: no live caller.

The ISN.Mobile Landing, SSO email, SSO provider and Biometrics screens have no caller on either tablet: the sign-in
route renders the kiosk `SessionLanding` / `SessionSso` screens. Anything only those screens use is Unused.

**Origin**:
- *Kiosk design*: a kit row in `design-notes.md` §2 with its Figma node.
- *Kiosk-specific*: no Figma row.
- *ISN.Mobile*: carried over from the ISN.Mobile app.

The origin is classified from the digests, and design confirms it.

## Token layers

| Layer | Shared values | Android | iPad | Read by |
|---|---|---|---|---|
| Odyssey (ramp, semantic colours, type) | `SH/designsystem/tokens/` `ColorToken`, `CoreColors`, `SemanticColors`, `DesignTypeScale` | `UI/designsystem/tokens/` (4) + `Theme.kt` (`IsnTheme`, the Material theme) | `IOS/DesignSystem/Tokens/` (3) | ISN.Mobile components, legacy screens, scanner, alerts. Also *under* the kit: most `KioskColors` point at `SemanticColors` |
| Citrus (app-owned extras) | `SH/citrus/` `CitrusColors`, `CitrusTypeScale`, `DesignDimens` | `UI/citrus/` (3) | `IOS/Citrus/` (2) | Dialog colours, 50-high legacy buttons, scanner viewfinder, spinner sizes |
| Kiosk kit | `SH/ui/design/` `KioskColors`, `KioskTypeScale`, `KioskSpacing`, `KioskRadii`, `KioskDimens`, `KioskShadows`, `KioskTextSpec`, `KioskShadowSpec` | `UI/kit/core/theme/` (7) via `KioskTheme` | `IOS/DesignSystem/Core/Theme/` (10), **Swift copies** of the shared values ("SHARED-TOKEN SWITCH" pending) | Every kiosk screen |

**Usage** (`git grep`, comments included, `composeApp/src/main` and `iosApp/iosApp`):

| Reference | Android occurrences / files | iPad occurrences / files |
|---|---|---|
| `KioskTheme.` | 946 / 212 | 875 / 184 |
| `.kioskFont(` | — | 162 / 105 |
| `SemanticColors.` | 208 / 43 (29 files in `UI/components`) | 231 / 44 (158 in 29 `Shared/Views` files) |
| `OdysseyFont` | 78 / 33 (`OdysseyFont.`) | 7 / 5 |
| `CitrusColors.` | 6 / 2 | 0 / 0 |
| Citrus `Dimens.` | 63 / 25 | 60 / 17 |
| `CitrusFont.` | 3 / 1 | — |
| `MaterialTheme.` | 44 / 3 (DevOptions, `ContentScreen.kt`) | — |
| `Color.Black/White/Gray`, `Color.black/white/gray` | 11 / 8 | 11 / 9 |
| `.font(.system(` | — | 5 / 5 |
| `.shadow(` | — | 3 / 3 |

Files that read `SemanticColors.` outside the component folders:
- Android: `sso` 5, `nav` 2, and 1 each in `alerts`, `account`, `biometrics`, `scanner`, `ContentScreen.kt`.
- iPad: `Screens/SSO` 5, `AccountSelection` 2, and 1 each in `Landing`, `Biometrics`, `Scanner`, `Shared/Modifiers`,
  `Shared/Previews`.

None of them is in a kiosk screen-group folder. The scanner overlay is the one drawn inside a kiosk flow (K2).

**Same name, different value** (the kit wins on screen, because screens read the kit):

| Token | Kit | Odyssey | Where | Status |
|---|---|---|---|---|
| `textBaseSecondary` | `CoreColors.neutral70` #48505B | `neutral60` #656C76 | `SH/ui/design/KioskColors.kt:22`; `SH/designsystem/tokens/SemanticColors.kt:41` | Kit follows the kiosk Figma; `design-notes.md` §4 Q1 asks design |
| `bodyBase` | 14/22 | 16/22 | `KioskTypeScale.kt:37`; `DesignTypeScale.kt:28-29` | Kit follows the kiosk Figma (tablet body is smaller) |
| `feedbackWarningBold` | #B45309 (literal, "assumed") | `yellow30` #FFC01A | `KioskColors.kt:63` | `design-notes.md` §4 Q4 |
| `feedbackWarningSubtle` | #FFF7ED (literal, "assumed") | `yellow10` #FEF9E6 | `KioskColors.kt:66` | same |
| Button height / radius | Kit buttons 40, 64, 68 or 72 high, radius 4 (`control`) | Citrus `buttonHeight` 50, `cornerRadius` 8 | `KioskDimens.kt`, `KioskRadii.kt`; `DesignDimens.kt` | Two button systems (B1 vs B4) |
| Type scale additions | `cardsTitle` 20/32, `buttonText` 14/22, `buttonLarge` 24/32, `pillLabel` 12/15 | `buttonTextDefault` 16/24, `badgesChipsPillsLabel` 14/16 | `KioskTypeScale.kt`; `DesignTypeScale.kt` | Kit follows the kiosk Figma |

Other token findings:
- **Literals in the kit colour file**: #B45309, #FFF7ED, `brandIsnOrange` #FF6D42 and the two shadow colours
  (`KioskColors.kt:63,66,71` and the shadow lines). `SemanticColorsTest` guards that every `SemanticColors` token is
  a `CoreColors` reference. No test guards `KioskColors`.
- **The iPad kit copies the shared values**, and every copy matches: 47 `KioskDimens` names, 8 `KioskSpacing`
  steps and all 12 `KioskTypeScale` styles. The iPad leaves out 11 dimens and `KioskRadii.modal` (`topBar*`,
  `actionBar*`, `modal*`), because its bars and modal are system chrome.
- **Chrome tokens with no reader.** Since the Android kit moved to Material 3 chrome, 7 shared dimens are read by
  neither app: `topBarSidePadding`, `actionBarHeight`, `actionBarStartInset`, `actionBarEndInset`, `actionBarGap`,
  `modalWidth`, `modalHeaderHeight`. The Action Bar shadow (`KioskShadows.actionBar`, `shadowActionBar`) is read
  only by a preview and the kit demo.
- **Spacing already matches Empower's scale**: `KioskSpacing` is 4, 8, 12, 16, 24, 32, 40 (+48), the same steps as
  Empower's `xxSmall`…`xxLarge`.
- The repo's `docs/design-system.md` §2 lists the Odyssey and Citrus layers only. The rewrite plan
  (`docs/plans/kiosk-native-rewrite/lanes.md` seam 4) makes the kit the only visual layer.

## Component inventory

Columns:
- **Callers**: feature files outside the component folders that name the component, Android / iPad. Demos and tests
  are excluded.
- **Parity**: *Paired*, *Android only* or *iPad only*. A difference marked *convention* is one `native-ux.md` §1/§3
  or `tablet-guidelines.md` §4 allows. Anything else is *drift*.
- **Departures**: codes from [Departures](#departures) (D1 values, D2 touch target, D3 accessibility, D4 test ids,
  D5 previews, D6 tests). "none" when the row has none.

Variants and parameters are the public API.

### Buttons and actions

| ID | Component | Purpose · variants | Callers A / I | Status A / I | Origin | Parity | Empower | Departures |
|---|---|---|---|---|---|---|---|---|
| B1 | `KioskButton` | Every kiosk button. Variants `Large` 207×64, `ActionBar` 72 high, `Small` 40, `Text` (no box, min 40), `OutlinedWide` 496×68. `enabled`, `leadingIcon`. A placement rule says which variant goes where | 38 / 36 | Active / Active | Kiosk design `2290:21613`, `2761:14067` | Paired. iPad adds `fillsWidth` where Android uses a modifier (convention) | ISNButton | D2 (`Small`, `Text`), D5 (A) |
| B2 | `KioskBackButton` (A + internal `KioskBackIconButton`) | "← Back" text button with a 16 arrow; Android also has the top bar's icon back button (Material, 48) | 7 / 8 | Active / Active | Kiosk design (action bars) | Paired. Android has `enabled`, iPad does not (drift, minor) | ISNButton | D2 |
| B3 | `KioskToolbarButton` | iPad navigation-bar item (system toolbar button, Liquid Glass on iOS 26); `prominent` for a sheet's confirm. Draws Back and Cancel in `ActionBar` | — / 0 | — / Internal | Kiosk-specific | iPad only (convention: toolbar items) | none | none |
| B4 | `PrimaryButton`, `SecondaryButton`, `IsnRoundedIconButton` | ISN.Mobile buttons, 50 high, radius 8 | 5 / 5 | Legacy / Legacy | ISN.Mobile | Paired | ISNButton | D1 |
| B5 | `GlassCircleButton`, `GlassCircleIconButton` | iPad round glass icon buttons: scanner torch, navy bar back. Android's scanner draws its own `ScanOverlayButton` / `TorchToggle` in the scanner folder | — / 3 | — / Active | ISN.Mobile | iPad only in the component folder; Android copy is in the screen folder (drift) | none | D1 (fixed `.font(.system(size:))`) |

### Text input

| ID | Component | Purpose · variants | Callers A / I | Status A / I | Origin | Parity | Empower | Departures |
|---|---|---|---|---|---|---|---|---|
| T1 | `KioskTextField` | Label above, placeholder, error text, clear X, `sanitize`, keyboard and submit options. Android adds `required`, `enabled`, `isError` | 7 / 1 | Active / Active | Kiosk design `2290:21613`, `2290:22456` | Paired API, but iPad screens build their own fields (T8). iPad lacks `required` / `enabled` (drift) | none | D2 (40 high) |
| T2 | `KioskPhoneField` | Phone input | 1 / 0 | Active / Unused (demo only) | Kiosk design | iPad phone inputs are `RegisterInfoPhoneField` and `ContractorLookupPhoneRow` (drift) | none | D2 |
| T3 | `KioskSearchField` | Search input with clear and submit | 1 / 0 | Active / Internal (inside `KioskSearchList`) | Kiosk design | iPad Register host search builds its own (T8, drift) | none | D2 |
| T4 | Field parts | Android, internal: `KioskFieldFrame` (public, 2 callers), `KioskFieldBox`, `KioskInputBox`, `KioskFieldText`, `KioskFieldIcon`, `KioskFieldClear` and label / required / reveal helpers. iPad, public: `KioskFieldChrome` (8 callers), `KioskFieldInput` (5), `KioskFieldClearButton` (5), `KioskFieldEcho` (6), `KioskFieldIcon`, `KioskFieldLabel`, `KioskFieldReveal` | 2 / 9 | Active / Active | Kiosk design | Different decomposition on each tablet (drift) | none | D2 (clear X: A 32, I 40) |
| T5 | `KioskDropdown` | Labelled picker field. Android: field + bottom sheet (`KioskDropdownSheet`, `KioskDropdownOption`). iPad: system `Menu` | 3 / 3 | Active / Active | Kiosk design `2290:21613` | Paired (sheet vs menu: convention). iPad lacks `required` / `enabled` (drift) | none | D2 (field 40, A option rows min 40) |
| T6 | Keyboard and focus helpers | Behaviour, not visuals. Android `kit/keyboard/` keeps the field above the keyboard and leaves the field before a dialog opens (tested). iPad `FieldFocus` (used by Register details); `RevealHeight` (unused) | 0 / 1 | Internal / Active | Kiosk-specific | Different mechanism per platform (convention) | none | none |
| T7 | ISN.Mobile fields | `LabeledTextField`, `SelectorField`, `IsnCheckboxRow`, `FieldNoticeRow` (`FormComponents.kt`), `FieldClearControl`, `FieldKeyboardOptions`, `SearchField`, `EmailInputField` (SSO); iPad `FormFields` (`LabeledInputField`, `SelectorField`), `FieldClearControl`, `SearchField`. 50 high | 1 / 1 (dead screens only) | Unused / Unused | ISN.Mobile | Paired | none | D1, D2 (clear 32) |
| T8 | Screen fields built outside the kit field | Android: `SessionLocationFilterField` (own search look), `SessionLocationPickerField` (own picker look). iPad: `ContractorGateTextField`, `ContractorLookupTextField`, `ContractorScanManualField`, `RegisterHostSearchField`, `RegisterInfoTextField`, `RegisterInfoPhoneField`, `CustomRequirementInputField`, `SessionLocationField`, all assembled from T4 parts | 2 / 10 | Active / Active | Kiosk-specific | Drift: Android uses `KioskTextField` for the same screens | none | D2 |
| T9 | `RegisterDescriptionField` | Multi-line description with counter, on `KioskFieldFrame` / `KioskFieldChrome`. The kit has no multi-line variant | 1 / 1 | Active / Active | Kiosk-specific | Paired | none | none |
| T10 | `CompanyPicker` | Company autocomplete: field + suggestion list, drawn with its own border and background | 1 / 1 | Active / Active | Kiosk-specific | Paired | none | D1 (raw border/background) |

### Selection

| ID | Component | Purpose · variants | Callers A / I | Status A / I | Origin | Parity | Empower | Departures |
|---|---|---|---|---|---|---|---|---|
| S1 | `KioskCheckbox` | Checkbox row, at least 48 high. Android `label: String`; iPad label view (`KioskCheckboxLabel`). `enabled` | 2 / 2 | Active / Active | Kiosk-specific ("Not in Figma" box) | Paired | none | D5 (A: 5 previews, no provider) |
| S2 | `SelectionIndicator` | Radio or check glyph by `SelectionMode`, 20; part of cards and tiles | 7 / 2 | Active / Active | Kiosk design (option card radio) | Paired | none | none (it sits inside a larger tap target) |
| S3 | `OptionCard` (+ `OptionCardPill`) | Selectable card: title, description, pill, `selected`, `enabled` | 1 / 1 | Active / Active | Kiosk design `2290:21639` | Paired | ISNTile | none (A uses a preview provider) |
| S4 | `RegisterTypeOptionCard` | Visitor-type card: rebuilds the option card | 1 / 1 | Active / Active | Kiosk design `2290:21639` | Paired | ISNTile | D1 (A: own border/background) |
| S5 | `PurposeOptionCard` | Visit-purpose card: rebuilds the option card | 1 / 1 | Active / Active | Kiosk design `2290:21639` | Paired | ISNTile | D1 (A: own border/background) |
| S6 | `ContractorLookupModeToggle` | Two-way lookup-mode toggle, own drawing on both | 1 / 1 | Active / Active | Kiosk-specific | Paired | none | D3 (iPad: no selected trait set in the file) |
| S7 | ISN.Mobile selection rows | Android `PickerComponents.kt` (`SelectableCardRow`, `BackTopBar`), `ProviderRow`; iPad `SelectableCard` (`RadioDot`, `selectableCardBackground`), `CheckboxRow` | 4 / 2 | Legacy / Legacy | ISN.Mobile | Paired | none | D1, D3 (A: clickable with no role) |
| S8 | ISN.Mobile tabs and segmented control | Android `TabbedPager`, `PagerTab`; iPad `SegmentedView`, `SegmentedPage`, `SegmentedConfig` | 0 / 0 | Unused / Unused | ISN.Mobile | Paired | none | D1 |

### Cards, tiles and rows

| ID | Component | Purpose · variants | Callers A / I | Status A / I | Origin | Parity | Empower | Departures |
|---|---|---|---|---|---|---|---|---|
| C1 | `CandidateTile` | Person or result tile in lists: name, subtitle, details, status pill (label + tone), selection mode, photo, `enabled` | 6 / 6 | Active / Active | Kiosk-specific | Paired | ISNContentItem | none |
| C2 | `PersonCard` | Visitor card: name, lines, photo, Card-Medium shadow | 9 / 8 | Active / Active | Kiosk design `2761:14067` | Paired | ISNInfoBundle | none |
| C3 | `HomeTile` | Home action tile 399×165, icon + label, `enabled` | 1 / 1 | Active / Active | Kiosk design `2763:14362` | Paired | ISNTile | none |
| C4 | `RequirementRow` | Requirement card: title, description, status pill, action button (`actionEnabled`, `actionVariant`), optional `content` slot | 4 / 4 | Active / Active | Kiosk design `2761:14067` | Paired: same API, and both use the slot only for the quickcheck module card. On both, the custom requirement input (C7) is drawn outside the row | ISNContentItem | none |
| C5 | `KioskAvatar` | 48 initials / photo avatar | 0 / 0 | Internal / Internal | Kiosk design | Paired | none | none |
| C6 | `kioskCardSurface` | iPad card surface (border, radius 4, shadow) as a modifier | — / 3 | — / Active | Kiosk design | iPad only. Android draws card surfaces inline in 7 files (gap G4) | none | none |
| C7 | `CustomRequirementInputList` | Inputs of a custom requirement; used by requirements/custom, check-in requirements, quickcheck | 3 / 3 | Active / Active | Kiosk design (`design-notes.md` §3: "`RequirementRow` with an input under the title") | Paired | none | none |
| C8 | Accordion | `AccordionHeader`, `AccordionSection` | 0 / 0 | Unused / Unused | ISN.Mobile | Paired | ISNAccordion | D1, D2 (iPad header min 32) |
| C9 | `ListCard`, `SettingsRow` | ISN.Mobile list rows | 0 / 0 | Unused / Unused | ISN.Mobile | Paired | ISNContentItem | D1 |
| C10 | Recents and archive lists | Android `Archive*` (7), `Recents*` (3), `InfiniteScrollList`; iPad `Recents*` (4), `InfiniteScrollList` | 0 / 0 | Unused / Unused | ISN.Mobile | Paired (archive Android only) | ISNEmptyState (empty state only) | D1 |

### Feedback

| ID | Component | Purpose · variants | Callers A / I | Status A / I | Origin | Parity | Empower | Departures |
|---|---|---|---|---|---|---|---|---|
| F1 | `FeedbackBanner` (+ `KioskTone`) | Inline banner: message, title, tone, trailing action link. Live region (A) and announcement (I) | 28 / 30 (`KioskTone`: 41 / 15) | Active / Active | Kiosk design `2761:14067` | Paired. Android adds `actionTestTag` | ISNBanner | D1 (warning tone colours are token literals) |
| F2 | `StatusPill` | 24-high pill with tone and optional icon | 3 / 3 | Active / Active | Kiosk design `2761:14067` | Paired | ISNBadge | none |
| F3 | `FullScreenLoader` | Full-screen or overlay loading with message; live region / announcement | 14 / 17 | Active / Active | Kiosk-specific | Paired | none | none |
| F4 | `IsnLoadingSpinner` | Odyssey spinner, Citrus sizes. Used by the contractor scan camera area and the course preview | 2 / 2 | Active / Active | ISN.Mobile | Paired | none | none (reads the Citrus layer, not the kit) |
| F5 | `LoadingOverlay`, `LoadingPlaceholder` | Dim overlay with spinner; skeleton placeholder | 3 / 4 | Legacy / Legacy (placeholder Unused) | ISN.Mobile | Paired | none | D1 (black at 0.4) |
| F6 | Toasts | Android: `SessionLocationSnackbarHost` (Material snackbar, location screen); `IsnToast` / `IsnToastHost` unused. iPad: `IsnToastHost` (location screen) and `IsnSingleLineToast` through `RequirementsCourseNoticeToast` (active); `InfoToast` unused | 1 / 4 | Active / Active | ISN.Mobile + Kiosk-specific | Drift: different mechanism per tablet; no kit toast | ISNToast | D1 (A `IsnToast` 18 literals, unused; iPad shadow and opacity) |
| F7 | `InlineAlertBanner`, `OfflineBanner` | ISN.Mobile banners | 0 / 0 | Unused / Unused | ISN.Mobile | Paired | ISNBanner | D1 |

### Dialogs and sheets

| ID | Component | Purpose · variants | Callers A / I | Status A / I | Origin | Parity | Empower | Departures |
|---|---|---|---|---|---|---|---|---|
| M1 | `KioskModal` | Title, close, confirm and cancel labels, `confirmEnabled`, `dismissOnScrimTap`, content; iPad adds `confirmRole`. Android: Material 3 `AlertDialog` with `KioskModalTitle` (width clamped to 280–560 dp, so not the Figma 608; spike 430275). iPad: a system alert with actions only, or `KioskModalSheet` with content (`KioskModalPresentation`) | 28 / 26 | Active / Active | Kiosk design `2763:14554` | Paired (alert and sheet vs dialog: convention) | none | none |
| M2 | `KioskModalSheet` (+ `KioskModalSheetBinding`) | iPad sheet with a prominent toolbar confirm | — / 2 | — / Active | Kiosk-specific | iPad only. Android screens open `ModalBottomSheet` themselves (M4) | ISNBottomSheet (proposed in Empower, not built) | none |
| M3 | `KioskDialogQueue`, `KioskDialogPacing` | iPad: one dialog at a time, with a minimum gap between dialogs (tested) | — / 8 | — / Active | Kiosk-specific | iPad only | none | none |
| M4 | Screen sheets | Android: `ContractorGateSheet`, `RegisterInfoMatchSheet` (also hosts the profile and scheduled-visit match content), `SessionLocationPickerSheet`, `SessionSsoPickerSheet`, each opening its own `ModalBottomSheet`; `KioskKitDialogsTest` checks that they report visitor activity. iPad: `RegisterInfoMatchSheet`, `SessionLocationPickerSheet`, `SessionSsoPickerSheet` on `.sheet` | 6 / 5 | Active / Active | Kiosk-specific | Paired by screen; no shared sheet on Android | ISNBottomSheet (proposed) | none |
| M5 | `ContractorGateIdentitySheet` | Identity confirmation used by contractor gate and lookup. iPad on `KioskModalSheet`; Android builds its own | 2 / 2 | Active / Active | Kiosk-specific | Paired (container differs: drift) | ISNBottomSheet (proposed) | none |
| M6 | `CheckinReviewSuspendedModal` | Suspended notice, a `KioskModal`, used by check-in requirements and review | 2 / 2 | Active / Active | Kiosk-specific | Paired | none | none |
| M7 | Alert dialogs outside the kit | Android: `IsnAlertDialog` (Odyssey fonts), `AlertTypeDialog` (app-wide alert types, 639 lines), `SsoAlertDialog`, `SessionAccountsBlockerDialog` (raw Material dialog), `LeavingAppConfirmDialog` (unused). iPad: `RequirementsAcknowledgementNoticeAlert`, `QuickcheckScreenDialog`, plus system alerts in `Alerts/AlertType.swift` (outside the folders) | 6 / 2 | Active / Active | ISN.Mobile (session ended, update required: `design-notes.md` §3 default) | Android Material dialogs vs iPad system alerts (convention) | none | D1 (A: Odyssey layer) |
| M8 | ISN.Mobile dialogs and sheets | Android `IllustratedDialog`, `CameraSettingsDialog`, `DialogHeader`, `SearchableListSheet`; iPad `IllustratedDialogView`, `SheetCloseButton`, `SearchableListSheet` | 0 / 0 | Unused / Unused | ISN.Mobile | Paired | none | D1, D2 (iPad close 30) |

### Layout and chrome

| ID | Component | Purpose · variants | Callers A / I | Status A / I | Origin | Parity | Empower | Departures |
|---|---|---|---|---|---|---|---|---|
| L1 | `KioskScaffold` | Page frame: top bar, action bar, 648 content column, background, `scrollable`. Android chrome slots; iPad navigation-bar probe and orientation helper | 11 / 16 | Active / Active | Kiosk design (all frames) | Paired (system navigation bar on iPad: convention) | none | none |
| L2 | `KioskTopBar` | Android: a Material 3 `TopAppBar`, 78 high, with a bottom hairline: the back arrow and Cancel from the screen's `ActionBar`, the title (or the current step), then optional language, menu (hidden on visitor steps) and the ISN logo. **No screen passes the menu or language to it**; flows use the internal `KioskFlowTopBar` (L4). iPad: the system navigation bar with the logo as the centre item; the menu and language parameters are deprecated and ignored | 12 / 11 | Active / Active | Kiosk design `2290:21613` | Native bar on both (convention). Android's unused menu and language parameters: drift | none | D5 (A: 5 previews, no device frame) |
| L3 | `ActionBar` | A step's actions, drawn as native chrome instead of the Figma bottom bar. Android: Back becomes the top app bar's back arrow, Cancel a top-bar action, filled buttons large buttons at the end of the content. iPad: Back and Cancel as toolbar buttons in the navigation bar; the primary action stays in the content (`native-ux.md` §3) | 7 / 7 | Active / Active | Kiosk design `2761:14067` | Paired (same model on both) | none | none |
| L4 | `KioskFlowScaffold` | Multi-step flow frame: tracker, step motion, focus, loader. Android `KioskFlowTopBar` (Material 3: Back, the flow's name, Cancel, a language label), transitions; iPad navigation bar with an optional language item, edge swipe, refresh, status-bar clearance, editing state | 6 / 6 (`KioskFlowScaffold`) | Active / Active | Kiosk-specific (Figma pieces) | Paired; platform motion and gestures (convention). Register passes the language on Android only (drift) | none | none |
| L5 | Step page and title | Android kit `KioskFlowStep` (13 callers), `KioskFlowStepTitle` (17), `KioskStepTitle`, `PublishStepTitle`. iPad: no kit equivalent; Register rebuilds it as `RegisterStepPage`, `RegisterStepPrimary`, `RegisterStepTitle`, and other flows pass a title to `KioskFlowScaffold` | 19 / 9 | Active / Active (iPad feature-level) | Kiosk design | Drift: iPad step page lives in the Register folder | none | none |
| L6 | Step trackers | `KioskFlowTracker` (inside `KioskFlowScaffold`) and `StepTracker` (no caller on either tablet; replaced) | 0 / 0 | Internal / Internal (`StepTracker` Unused) | Kiosk design `2761:14067` | Paired. Android names the tap callback `onStepClick`, iPad `onStepTap`; `canTapStep`, `reduceMotion`, `reservedLabels` are Android only (drift) | none | none |
| L7 | `KioskSearchList` | Search field + results: sections, selection mode, paging, empty / loading / prompt / footer states, debounced rules. Register host picker reuses its parts directly | 7 / 10 | Active / Active | Kiosk-specific | Paired | none (ISNEmptyState for its empty state) | D5 (A: 9 previews, no provider) |
| L8 | `AgreementStep` | Terms step: title, message, checkbox label, terms | 2 / 3 | Active / Active | Kiosk-specific | Paired | none | D5 (no previews in the component file; A has a separate previews file) |
| L9 | Session top bars and sign-out menu | Android `SessionHomeTopBar` and `SessionLocationTopBar` draw their own Material 3 top bars (menu, language label, logo) beside `KioskTopBar`; `SessionSignoutMenuButton` (home, location, sign-out). iPad `SessionSignoutMenu` (system menu in the toolbar), no language label | 4 / 2 | Active / Active | Kiosk design (home / location frames) | Menu style: convention. Two near-identical Android top bars, and the language label on Android only: drift | none | none |
| L10 | `IsnLogo` | ISN.Mobile logo view | 3 / 4 | Legacy / Legacy | ISN.Mobile | Paired | none | D1 |
| L11 | Navy top bar | Android `NavyTopBar` (developer placeholder screen only), `SsoTopBar` (dead SSO screens). iPad `NavyNavigationBarModifier`, used by `PdfReviewView`, so the PDF viewer shows the ISN.Mobile navy bar | 3 / 1 | Dev only / Active | ISN.Mobile | Drift (iPad PDF viewer) | none | D1 (A) |
| L12 | `UserTopBar`, `UserTopView` | ISN.Mobile user header | 0 / 0 | Unused / Unused | ISN.Mobile | Paired | none | D1 |
| L13 | Layout helpers | Android `CustomDivider` (company picker, developer options), `FooterSurface` (unused). iPad `CustomDivider` (inside the PDF viewer), `PinnedContinueLayout` (legacy), `MeasuredHeight`, `FlowLayout` (unused) | 2 / 3 | Active / Active | ISN.Mobile | Paired | none | D1 |
| L14 | PDF viewer | Android `PdfReviewScreen` + `PdfDocumentRenderer`; iPad `PdfReviewView`. Used by the requirements acknowledgement document viewer | 1 / 1 | Active / Active | ISN.Mobile | Paired (iPad chrome: L11) | none | D1, D3 (A: double-tap zoom with no accessibility action) |
| L15 | Media and system helpers | Android `LocalFileImage`, `MarkdownText`; iPad the same plus `SafariView`, `CameraPicker`, `DeviceLocalDateTime` (unused) and `SystemGlyphs` (icon names, active) | 0 / 1 | Unused / Active (`SystemGlyphs` only) | ISN.Mobile | Paired | none | none |

### Camera

| ID | Component | Purpose · variants | Callers A / I | Status A / I | Origin | Parity | Empower | Departures |
|---|---|---|---|---|---|---|---|---|
| K1 | `ScanCameraPreview` | Live camera for the scanner and the contractor scan. The iPad photo requirement has its own `RequirementsPhotoCameraPreview` | 2 / 2 | Active / Active | Kiosk design `2290:22283`–`2290:22392` | Paired | none | D1 (A: `Color.DarkGray` placeholder) |
| K2 | `ScanFrameOverlay` | Rounded viewfinder and mask | 2 / 3 | Active / Active | Kiosk design `2290:22283` | Paired | none | D1 (Odyssey `SemanticColors` and Citrus scan dimens, black mask, not kit tokens) |

**Counterpart status (SC-002)**: 65 rows.
- Paired: 60. L5 counts as paired, although its iPad half lives in a screen folder.
- iPad only: 5 (B3, B5, C6, M2, M3).
- Android only: 0 at row level. Android-only pieces inside paired rows: the archive lists in C10, `KioskFlowTopBar` in
  L4, and the two session top bars in L9.

### Research corrections

Recount at the same commit, against [research.md](research.md):
- The iPad `RequirementRow` has the same `content` slot, `actionEnabled` and `actionVariant` as Android (rechecked 2026-12-11).
- iPad `SemanticColors.` in `Shared/Views` is **158** occurrences, not 137.
- Unused Android `ui/components` files are **34 of 41**, not about 20. The iPad figure (31 of 43, "about 30") holds.
- `KioskTopBar` does not "draw menu and language on Android only". The Android kit *can* draw them, but no screen
  passes them to it; the language label Android shows comes from the flow top bar and the Session top bars (L4, L9).
  The iPad deprecated both. On both tablets the admin menu lives in the Session screens (L9).
- `ContractorGateIdentitySheet` exists on both tablets, not only on iPad.

## Duplicate groups

Callers are feature files, Android / iPad. **Keep** names the survivor; **merge** folds the others into it; **retire**
deletes after the last caller moves.

| ID | Group | Members (callers A / I) | What differs | Recommendation |
|---|---|---|---|---|
| DG1 | Option cards | `OptionCard` 1/1 · `RegisterTypeOptionCard` 1/1 · `PurposeOptionCard` 1/1 | The design has one option card for visitor type, purpose, account and profile (`design-notes.md` §2). The two screen cards redraw border, fill and radio, and Purpose adds a pill | **Merge** into `OptionCard`. Add what Type and Purpose need (pill is already there) |
| DG2 | Buttons | `KioskButton` 38/36, `KioskBackButton` 7/8 · `PrimaryButton`/`SecondaryButton` 5/5 (legacy) · `IsnRoundedIconButton` 0 · iPad `GlassCircle*` 3 vs Android `ScanOverlayButton`/`TorchToggle` (scanner folder) | Two button systems: kit radius 4, heights 40–72; ISN.Mobile radius 8, 50 high. Scanner overlay buttons are drawn per tablet | **Keep** the kit. **Retire** the ISN.Mobile buttons with account selection. **Merge** the scanner overlay buttons into one kit icon button |
| DG3 | Text fields | `KioskTextField` 7/1 · iPad screen fields from parts (8 files) · `LabeledTextField`/`LabeledInputField`/`EmailInputField` (unused) | The iPad assembles `KioskFieldChrome` + `KioskFieldInput` + `KioskFieldClearButton` + `KioskFieldEcho` per screen | **Keep** `KioskTextField`. **Merge** the iPad screen fields into it (adding `required`/`enabled`). **Retire** the ISN.Mobile fields |
| DG4 | Search fields | `KioskSearchField` 1/0 (+ inside `KioskSearchList`) · `SessionLocationFilterField` (A) · `RegisterHostSearchField` (I) · `SearchField` (unused both) | Screen copies redraw icon and clear | **Keep** `KioskSearchField`, **merge** the copies, **retire** `SearchField` |
| DG5 | Checkboxes | `KioskCheckbox` 2/2 · `KioskSearchCheckbox` (A, inside the search list) · `IsnCheckboxRow`/`CheckboxRow` (unused) | The search-list checkbox is a second kit drawing on Android | **Keep** `KioskCheckbox`. Check whether `KioskSearchCheckbox` can reuse it. **Retire** the ISN.Mobile rows |
| DG6 | Selection indicators | `SelectionIndicator` 7/2 · `SelectableCardRow` (A legacy) · `RadioDot` + `selectableCardBackground` (I legacy) | ISN.Mobile radio and selected fill | **Keep** the kit. **Retire** with account selection |
| DG7 | Banners | `FeedbackBanner` 28/30 · `InlineAlertBanner`, `OfflineBanner` (unused) | — | **Keep**, **retire** the unused |
| DG8 | Loaders | `FullScreenLoader` 14/17 · `IsnLoadingSpinner` 2/2 · `LoadingOverlay` (legacy) · `LoadingPlaceholder` (unused) · `KioskSearchListLoading` (inside the search list) | The spinner reads Citrus sizes; the overlay dims in black at 0.4 | **Keep** `FullScreenLoader`. **Merge** `IsnLoadingSpinner` into the kit as its inline spinner. **Retire** overlay and placeholder |
| DG9 | Dialogs | `KioskModal` 28/26 · Android `IsnAlertDialog`, `AlertTypeDialog`, `SsoAlertDialog`, `SessionAccountsBlockerDialog`; iPad system alerts outside the kit · `LeavingAppConfirmDialog`, `IllustratedDialog(View)`, `CameraSettingsDialog`, `DialogHeader` (unused) | App-wide alerts keep the ISN.Mobile look by decision (`design-notes.md` §3) | **Keep** `KioskModal` (+ system alerts on iPad). **Decide** with design whether app-wide alerts move to it. **Retire** the unused |
| DG10 | Toasts | Android `SessionLocationSnackbarHost` 1 · iPad `IsnToastHost` 1 + `IsnSingleLineToast` 1 · `IsnToast`/`IsnToastHost` (A unused), `InfoToast` (I unused) | Different mechanism per tablet; no kit toast | **Merge** into one kit toast per tablet: Material `Snackbar` on Android, an overlay with announcement on iPad. **Retire** the rest |
| DG11 | Top bars | `KioskTopBar` 12/11 · `SessionHomeTopBar`, `SessionLocationTopBar` (A) · `NavyTopBar`, `SsoTopBar`, `BackTopBar` (A dev / dead / legacy) · `NavyNavigationBarModifier` (I, PDF viewer) · `UserTopBar`/`UserTopView` (unused) | Android admin screens draw their own bars; iPad PDF viewer uses the ISN.Mobile navy bar | **Keep** `KioskTopBar`, which already takes the menu and language, and use it on Home and Location (A). Move the iPad PDF viewer to it. **Retire** the rest |
| DG12 | Step trackers | `KioskFlowTracker` (internal) · `StepTracker` (no caller) | — | **Retire** `StepTracker`; align the tracker parameter names (L6) |
| DG13 | Logos | Logo inside `KioskTopBar` · `IsnLogo` (legacy) | — | **Retire** `IsnLogo` with account selection |
| DG14 | Clear buttons | `KioskFieldClear` (A, 32 tap) · `KioskFieldClearButton` (I, 40×40) · `FieldClearControl` (unused both) | Tap size differs per tablet | **Keep** the kit pair and align the size (D2). **Retire** `FieldClearControl` |
| DG15 | Picker sheets | Location and SSO provider pickers: `*PickerSheet` + `*PickerSheetHeader` + `*PickerRow` (A: 2 × 3 files; I: 2 × 2 files + `SessionSsoPickerPresentation`) · `KioskDropdownSheet` (A) · `SearchableListSheet` (unused) | Same structure built twice per tablet | **Merge** into one kit picker sheet (header + rows), on the kit sheet of G6 |
| DG16 | Step page and title | Android kit `KioskFlowStep` / `KioskFlowStepTitle` · iPad `RegisterStepPage` / `RegisterStepPrimary` / `RegisterStepTitle` | iPad copy lives in the Register folder | **Move** the iPad views into the kit with the Android names |
| DG17 | Segmented toggles | `ContractorLookupModeToggle` 1/1 · `TabbedPager`/`PagerTab`, `SegmentedView` (unused) | Own drawing on both | **Replace** with a kit segmented control on native controls: M3 segmented button, SwiftUI `Picker(.segmented)`. **Retire** the ISN.Mobile ones |

## Departures

Each departure is measured against the repo's own rules (R4): `docs/design-system.md` §3, `AGENTS.md`'s numbers and
one-component-per-file rules, kmp quality gate 15, the `generate-previews` rule, and basic accessibility. Literals
are counted outside previews.

**D1 Design values outside the kit tokens**
- Kit: Android 0 literals. iPad: only the `KioskColors` Swift copies (6 hex) and the flow motion's 0.25 s
  (`KioskFlowMotion.swift:17`, the `native-ux.md` §2 value).
- Token level: see [Token layers](#token-layers). That covers the warning tone literals (F1), `brandIsnOrange`, the
  shadow colours, and the missing `KioskColors` guard test.
- Active pieces that read the Odyssey or Citrus layers instead of the kit: K2 `ScanFrameOverlay`, F4
  `IsnLoadingSpinner`, M7 `IsnAlertDialog`/`AlertTypeDialog`, L11 navy bar, L14 PDF viewer.
- Hand-written colours in active pieces:
  - camera mask and placeholder (K1, K2: `Color.Black`, `.black`, `Color.DarkGray`);
  - `LoadingOverlay` black at 0.4 (F5, legacy);
  - iPad `IsnToast` shadow at 0.18 (F6).
- Own border and background instead of a kit surface: Android `RegisterTypeOptionCard`, `PurposeOptionCard`,
  `CheckinReviewCard`, `CheckinSuccessSummary`, `ReviewSection`, `RegisterDescriptionField`, `CompanyPicker` (G4).
- Fixed font size on iPad (Dynamic Type): `GlassCircleIconButton` (active), `SelectableCard` (legacy), `CheckboxRow`
  (unused).
- ISN.Mobile components: 15 to 33 literals per row in T7, F6 (A), F7, C10, M8. Nearly all of these rows are Unused.

**D2 Touch targets under 48 dp / 44 pt** (kmp quality gate 15, `tablet-guidelines.md`)
- `KioskButton` `Small` 40 and `Text` min 40 (B1), and `KioskBackButton` on the text variant (B2): both tablets.
- Every kit field is 40 high (`KioskDimens.fieldHeight`): `KioskTextField`, `KioskPhoneField`, `KioskSearchField`,
  `KioskDropdown` and the screen fields built on the same parts (T1–T5, T8). Android dropdown option rows are min 40.
- Field clear X: Android 32 (16 glyph + 8 each side, `KioskFieldClear.kt:23-34`), iPad 40×40.
- ISN.Mobile, unused: iPad `AccordionHeader` min 32, `SheetCloseButton` 30; Citrus `fieldClearTapTarget` 32.
- Meets the floor: `KioskCheckbox` rows (48), Material icon buttons (48), every larger button variant.
- The 40 comes from the Figma frames (`design-notes.md` §2), so reconciling it is a design decision, not a code fix.

**D3 Accessibility**
- The kit sets a role or trait, a spoken label from the strings files, and announcements on status (`FeedbackBanner`
  live region / announcement, `FullScreenLoader`). A scan for tappable pieces without a role or trait found no kit
  control. Its hits were:
  - touch-blocking overlays (`FullScreenLoader`, `LoadingOverlay`);
  - a field box whose role is passed in;
  - ISN.Mobile rows (S7, C9, C10, S8, M8), mostly unused.
- Active findings:
  - Android PDF viewer zooms by double tap only (L14);
  - iPad `ContractorLookupModeToggle` sets no selected trait in its file (S6; verify on device).
- The iPad has accessibility tests for `KioskTextField`, `KioskFlowTracker`, the search list and
  `RegisterDescriptionField`. Android has none (D6).

**D4 Test ids**
- Kit: a `testTag: String` parameter with dot-suffixed parts (for example `<tag>.clear`) in 46 Android and 40 iPad
  files. The iPad exposes it as `accessibilityIdentifier`.
- ISN.Mobile Android components use `TestTagState` (20 files). iPad `Shared/Views` uses literal identifiers (6 files).
- Two schemes coexist only where ISN.Mobile code is still live (B4, S7, L10, F5).

**D5 Previews** (`generate-previews`: a provider when there are more than two scenarios; tablet landscape and
portrait)
- Android kit previews are component-width (`widthDp` 648/680). Only these have tablet frames (1194×834 / 834×1194):
  - `KioskScaffold`, `KioskModal`, `KioskFlowScaffold`;
  - `ContractorGateIdentitySheet`, `KioskDropdownSheet` and the agreement previews;
  - the screen sheets.
- Android kit components with more than two preview scenarios and no provider: `KioskButton` (5), `KioskCheckbox`
  (5), `KioskTopBar` with its parts (5) and `KioskSearchList` (9). `OptionCard` is the one kit component with a
  provider.
- iPad kit previews use the `.landscapeLeft` trait. Portrait exists in 6 rows only: S1, C3, M1, L1, L4, M5.
- Field previews carry no orientation on either tablet.

**D6 Tests**
- Android: no Compose UI or screenshot test. No `createComposeRule`, Paparazzi or Roborazzi in `composeApp`.
- Android kit tests check logic:
  - button placement rule;
  - flow position, motion, focus and step state;
  - keyboard room;
  - search rules and debouncer;
  - selection mode;
  - step title.

  The source-scan `KioskKitDialogsTest` checks that dialogs and sheets leave the field and report visitor activity.
- iPad: logic tests plus view tests for accessibility (text field, flow tracker, search list) and layout (tracker,
  button fill width, flow scroll and refresh).

**Repo-doc drift**, for the native team. Reported, not fixed (FR-012):
- `docs/design-system.md` §2 has no kit layer.
- §3 names ISN.Mobile items that are not in this repo: `IsnSheetTitle`, `RatingFeedbackForm`, the Hazard viewer.
- §7 still marks the iPad `OptionCard` as "pending", but it exists (S3).
- `IsnLoadingSpinner.swift` cites a `HazardWorkingStateView` that does not exist.
- The iPad kit demo's layout notes (`KitDemoLayoutNotes.swift`) say the primary action is a navigation-bar item;
  `ActionBar.swift` says it never is, and the captures agree with `ActionBar`.

## Gaps

| ID | Pattern | Where it appears (screens) | Today | Recommendation |
|---|---|---|---|---|
| G1 | "Cancel this flow?" confirmation | 13 per tablet. Check-in checkout, requirements, review, search; contractor gate, lookup, scan, terms; quickcheck; register details, purpose, review, type | One file per screen wrapping `KioskModal`. Android names them `*CancelModal`/`*CancelDialog`; iPad uses `*CancelAlert`/`*CancelModal`/`*CancelDialog` | A kit cancel-confirm modal (or a cancel slot on `KioskFlowScaffold`) taking the flow's copy |
| G2 | Success icon | Check-in success, check-out success, register success (both tablets) | `CheckinSuccessIcon`, `CheckoutSuccessIcon`, `RegisterSuccessIcon` | One kit success icon with tone |
| G3 | Summary card with label / value rows | Check-in review (`CheckinReviewCard`, `CheckinReviewRow`, `CheckinReviewRowFrame`, `CheckinReviewStatusRow`), register review (`ReviewSection`, `ReviewRow`), check-in success (`CheckinSuccessSummary`, `CheckinSuccessRow`), register details (`RegisterVisitSummary`); both tablets | Four drawings of one pattern | A kit summary card + row |
| G4 | Card surface | Android: register type, purpose, check-in review, check-in success, register review, register details, register info (7 files). iPad: `kioskCardSurface` in 3, while `CheckinReviewCard`, `ReviewSection`, `CompanyPicker` still draw their own | Android has no surface modifier | An Android `kioskCardSurface`, adopted on both |
| G5 | Picker sheet (header + rows) | Session location, session SSO provider (both tablets) | Built twice per tablet (DG15) | One kit picker sheet |
| G6 | Modal sheet on Android | Register info (match, profile, scheduled visit), contractor gate (gate sheet, identity sheet), contractor lookup (matches) | Each screen opens `ModalBottomSheet`; the iPad has `KioskModalSheet` | An Android `KioskModalSheet` with the iPad API |
| G7 | Language picker in the top bar | Every visitor step: the design's shared chrome shows `English ▾` (`design-reference.md`, Shared chrome) | A label with no action. Android: Check In, Contractor and Register flows, Home and Location. iPad: Check In and Contractor flows only (empty action) | Design and PO decision, tied to the ES/FR wave. Until then, show the label on the same screens on both tablets |
| G8 | Hiring-client logo in the top bar | Every visitor step: "HC logo (left, when configured)" (`design-reference.md`) | No kit top bar takes one (no HC-logo parameter in either kit) | Add to `KioskTopBar` when the requirement is confirmed |
| G9 | Custom requirement row with an input | Requirements custom, check-in requirements, quickcheck (`design-notes.md` §3) | Both `RequirementRow`s have a `content` slot, but on both tablets `CustomRequirementInputList` is drawn outside the row | Put the inputs in the row's slot on both (C4) |
| G10 | Warning tone | Banners, pills and icons on check-in checkout, requirements and review; quickcheck; register info, purpose and success; session accounts and SSO (both tablets) | Colours assumed (#B45309 / #FFF7ED), no Figma variable | Design answers `design-notes.md` §4 Q4 |
| G11 | Pass / fail orientation result | Check-in (`design-notes.md` §3, "parity wave") | No component | Out of scope until the wave |

Accepted platform differences, *not* gaps:
- Neither tablet draws the Figma bottom action bar or the Figma modal frame (608 wide, 64 header, footer band). Both
  use native chrome: Android a Material 3 top app bar at the Figma 78 height and a Material 3 dialog (280–560 dp
  wide; M1, spike 430275); iPad the navigation bar, toolbar items and a system alert or sheet (`native-ux.md` §1/§3,
  `tablet-guidelines.md` §4).

## Standardization order

Effort, both tablets together (research R6):
- *Low*: no public API change and at most 3 call sites; or a token, preview or doc fix.
- *Medium*: an API change, 4–15 call sites, or one tablet missing the component.
- *High*: more than 15 call sites, or a design decision first.

Every entry follows the direction above: native controls with the kiosk look.

| # | Step | Component or group | What changes | Effort | Depends on |
|---|---|---|---|---|---|
| 1.1 | Tokens | `textBaseSecondary`, `bodyBase`, warning tone | One value per name for both apps; record the answer in `KioskColors` / `KioskTypeScale` | High (design decision) | Design: `design-notes.md` §4 Q1, Q4 |
| 1.2 | Tokens | Field and small-button height vs the 48/44 floor (D2) | Decide 40 vs 48/44; then `KioskDimens` `fieldHeight`, `buttonSmallHeight`, text-button and clear tap areas | High (design decision) | Design + native team |
| 1.3 | Tokens | Kit layer documentation | Add the kit layer to the repo's `docs/design-system.md` §2; fix §3 and §7 | Low | — |
| 1.4 | Tokens | `KioskColors` guard | A test like `SemanticColorsTest`: only named tokens, literals listed | Low | 1.1 |
| 1.5 | Tokens | iPad shared-token switch | Read `Shared.KioskColors` / `KioskDimens` from Swift instead of the copies | Medium | SKIE exposure of the shared objects |
| 1.6 | Tokens | Chrome tokens with no reader | Remove the 7 unused dimens and the Action Bar shadow, or mark them as Figma reference values | Low | 1.3 |
| 2.1 | Base | Text fields (DG3, DG4, T8) | iPad: 8 screen fields onto `KioskTextField` / `KioskPhoneField` / `KioskSearchField`, adding `required` and `enabled`. Android: the location filter and picker fields onto `KioskSearchField` / a picker-field variant of `KioskDropdown` | Medium | 1.2 |
| 2.2 | Base | Clear button (DG14) | Same tap size on both tablets | Low | 1.2 |
| 2.3 | Base | Option cards (DG1) | Fold `RegisterTypeOptionCard` and `PurposeOptionCard` into `OptionCard` | Medium | 2.4 |
| 2.4 | Base | Card surface (G4) | Android `kioskCardSurface`; adopt in the 7 Android and 3 iPad files | Medium | 1.1 |
| 2.5 | Base | Buttons (DG2) | `KioskBackButton` `enabled` on iPad; one kit overlay icon button for the scanner | Low | — |
| 2.6 | Base | Segmented control (DG17) | New kit component on M3 segmented button / SwiftUI segmented `Picker` | Medium | — |
| 2.7 | Base | Custom requirement inputs in `RequirementRow` (C4, G9) | Move `CustomRequirementInputList` into the row's existing slot, 3 screens per tablet | Medium | — |
| 2.8 | Base | Previews (D5) | Provider for > 2 scenarios; tablet landscape and portrait where layout depends on width | Low (per component) | — |
| 3.1 | Composite | Modal sheet + picker sheet (G5, G6, DG15) | Android `KioskModalSheet`; one kit picker sheet; move the 9 Android and 6 iPad sheet files | Medium | 2.4 |
| 3.2 | Composite | Toast (DG10) | One kit toast per tablet | Medium | — |
| 3.3 | Composite | Cancel-confirm modal (G1) | One kit modal or flow slot; 13 + 13 screen files call it | High (> 15 call sites) | — |
| 3.4 | Composite | Success icon (G2), summary card (G3) | Two kit components; 3 and 4 screens per tablet | Medium | 2.4 |
| 3.5 | Composite | Top bars (DG11) | Android Home and Location move to `KioskTopBar`, which already takes the menu and language; iPad PDF viewer leaves the navy bar; PDF viewer on kit tokens with an accessible zoom action (L14) | Medium | — |
| 3.6 | Composite | Language picker and HC logo (G7, G8) | Top bar slots once the requirement is set | High (product decision) | PO + design |
| 3.7 | Composite | Step page and title on iPad (DG16) | Move the Register step views into the kit | Medium | — |
| 3.8 | Composite | Loaders and camera (DG8, K2) | `IsnLoadingSpinner` into the kit; viewfinder and mask on kit tokens | Medium | 1.1 |
| 3.9 | Composite | App-wide alerts (DG9) | Decide whether session-ended / update-required alerts move to `KioskModal` | High (design decision) | Design |
| 4.1 | Retirement | Unused ISN.Mobile | Delete 34 Android `ui/components` + 31 iPad `Shared/Views` files, `LoadingPlaceholder`, `StepTracker` (both), the dead Landing / SSO / Biometrics screens and their pieces (`EmailInputField`, `ProviderRow`, `SsoTopBar`, `LeavingAppConfirmDialog`); with the developer placeholder screen, `NavyTopBar` (dev only) | Low | Native team confirms those screens are dead |
| 4.2 | Retirement | Legacy account selection (B4, S7, L10, F5, L13) | Retire with the ISN.Mobile account-selection screen. The kiosk `SessionAccounts` screen already uses `OptionCard` | Medium | Native team: which account screen ships |

**Follow-up work items** this order implies. These are proposals; the PO creates them, because the hub never edits
Azure DevOps.

| WI | Scope | Entries |
|---|---|---|
| **WI-1 (first)** | **Tokens and base controls**: one token layer documented and guarded; touch-target decision applied; text fields, clear button, buttons, option card and card surface standardized on both tablets on native controls | 1.1–1.6, 2.1–2.5, 2.8 for the touched components |
| WI-2 | Selection and rows: segmented control, custom requirement inputs in `RequirementRow` | 2.6, 2.7 |
| WI-3 | Sheets, toasts and dialogs | 3.1, 3.2, 3.3, 3.9 |
| WI-4 | Chrome and flow patterns | 3.4, 3.5, 3.6, 3.7, 3.8 |
| WI-5 | Remove ISN.Mobile leftovers | 4.1, 4.2 |
| Code Connect | Map the kit to the Odyssey components in Figma (`design-notes.md` Q6) once WI-1 lands | Open question below |

## Open questions

| Question | Owner |
|---|---|
| Which component layer is the design system going forward: the kit, or Odyssey + Citrus? The code answers "kit" (every kiosk screen), but the repo doc says otherwise | Native team + design |
| `textBaseSecondary` #48505B or #656C76; warning tone colours (`design-notes.md` §4 Q1, Q4) | Design |
| Fields, small and text buttons at 40 (Figma) vs the 48 dp / 44 pt floor | Design + native team |
| Do session-ended and update-required alerts keep the ISN.Mobile look (DG9)? | Design |
| Language picker and HC logo in the top bar (G7, G8) | PO + design |
| Are the ISN.Mobile Landing, SSO email/provider and Biometrics screens dead for good, and which account-selection screen ships (4.1, 4.2)? | Native team |
| Confirm the Origin column against the Odyssey library (classified from digests) | Design |
| Who records this result in the work item's Outcome field? | PO |
| Code Connect: follow-up after WI-1, or part of it? | Native team + design |

## Appendix A — how to recount

Run from the hub root. The scripts that built the per-row numbers (feature-level discovery, per-symbol callers,
reachability, literals outside previews) read blobs with `git cat-file` at `b3b9fcaa` and write nothing to the repo.
They are working files of this spike and are not stored in the hub. The `git` commands below reproduce every total
in this report.

```bash
R=VMS.Kiosk.Mobile; B=b3b9fcaa
UI=composeApp/src/main/kotlin/com/isn/vms/kiosk/ui; IOS=iosApp/iosApp

# Baseline
git -C $R log -1 --format='%h %ci' origin/native          # b3b9fcaa 2026-12-04

# Files per folder (coverage table)
for d in $UI/kit $UI/designsystem $UI/components; do git -C $R ls-tree -r --name-only $B $d | wc -l; done   # 125 8 41
git -C $R ls-tree -r --name-only $B $IOS/DesignSystem | grep -c '\.swift$'                                   # 130
git -C $R ls-tree -r --name-only $B $IOS/Shared/Views | wc -l                                                # 43

# Token-layer usage (occurrences / files)
c(){ p="$1"; shift; echo "$(git -C $R grep -oE "$p" $B -- "$@" | wc -l) / $(git -C $R grep -lE "$p" $B -- "$@" | wc -l)  $p"; }
c 'KioskTheme\.' composeApp/src/main;  c 'KioskTheme\.' $IOS            # 946/212, 875/184
c 'SemanticColors\.' composeApp/src/main; c 'SemanticColors\.' $IOS    # 208/43, 231/44
c 'SemanticColors\.' $IOS/Shared/Views                                  # 158/29
c '\.kioskFont\(' $IOS                                                  # 162/105
c 'OdysseyFont\.' composeApp/src/main; c 'OdysseyFont' $IOS            # 78/33, 7/5
c 'CitrusColors\.' composeApp/src/main; c 'CitrusColors\.' $IOS        # 6/2, 0/0
c '(^|[^.A-Za-z_])Dimens\.' composeApp/src/main; c '(^|[^.A-Za-z_])Dimens\.' $IOS   # 63/25, 60/17
c 'MaterialTheme\.' composeApp/src/main                                 # 44/3
c 'Color\.(Black|White|Gray)([^A-Za-z]|$)' composeApp/src/main          # 11/8
c 'Color\.(black|white|gray)([^A-Za-z]|$)' $IOS                         # 11/9
c '\.font\(\.system\(' $IOS; c '\.shadow\(' $IOS                         # 5/5, 3/3

# Token conflicts
git -C $R show "${B}:shared/src/commonMain/kotlin/com/isn/vms/kiosk/ui/design/KioskColors.kt" | sed -n '22p;63p;66p;71p'
git -C $R show "${B}:shared/src/commonMain/kotlin/com/isn/vms/kiosk/designsystem/tokens/SemanticColors.kt" | sed -n '41p'
git -C $R show "${B}:shared/src/commonMain/kotlin/com/isn/vms/kiosk/ui/design/KioskDimens.kt" | grep -nE 'buttonSmallHeight|fieldHeight'

# Feature callers of one component (example: KioskTextField). Exclude the component folders and demos
git -C $R grep -lE 'KioskTextField\(' $B -- composeApp/src/main $IOS \
  | grep -vE '/ui/(kit|designsystem|components)/|/DesignSystem/|/Shared/Views/|/demo/|KitDemo'   # 7 Android, 1 iPad

# Dead ISN.Mobile screens: no caller
for s in SsoEmailScreen SsoProviderPickerScreen EnableBiometricsScreen; do git -C $R grep -lE "[^A-Za-z]$s\(" $B -- composeApp/src/main | grep -v "/$s.kt"; done
for s in LandingView SsoEmailView SsoProviderPickerView EnableBiometricsView; do git -C $R grep -lE "[^A-Za-z]$s\(" $B -- $IOS | grep -v "/$s.swift"; done
git -C $R grep -nE 'AccountSelection(Screen|View)\(' $B -- $UI/ContentScreen.kt $IOS/ContentView.swift    # still live

# Cancel-confirm modals (G1)
git -C $R ls-tree -r --name-only $B composeApp/src/main | grep -cE 'Cancel(Modal|Dialog)\.kt$'             # 13
git -C $R grep -lE 'KioskModal\(' $B -- $IOS/Screens | grep -cE 'Cancel(Alert|Modal|Dialog)\.swift$'     # 13

# Test ids: kit files with a testTag parameter, demos and previews excluded
git -C $R grep -lE 'testTag: String' $B -- $UI/kit | grep -viE '/demo/|KitDemo|Preview' | wc -l             # 46
git -C $R grep -lE 'testTag: String' $B -- $IOS/DesignSystem | grep -viE '/demo/|Demo|Preview' | wc -l      # 40
git -C $R grep -lE 'TestTagState' $B -- $UI/components | wc -l                                              # 20

# Android UI tests
git -C $R grep -lE 'createComposeRule|Paparazzi|Roborazzi' $B -- composeApp | wc -l                      # 0

# Read-only proof (FR-010, FR-012)
git -C $R diff --stat origin/native...feature/ADO-430058-design-system-component-investigation   # empty
git -C $R status --porcelain --untracked-files=no                                                 # empty
```

## Appendix B — file → row map

Paths are relative to the folder named in each block. "token layer", "demo" and "preview-only" files are counted, not
catalogued (R2).

<details><summary><code>UI/kit/</code>: 125 files</summary>

| File | Row |
|---|---|
| `agreement/AgreementStep.kt` | L8 |
| `agreement/AgreementStepPreviews.kt` | preview-only |
| `agreement/AgreementTestTags.kt` | L8 |
| `components/cards/CandidateTile.kt` | C1 |
| `components/cards/HomeTile.kt` | C3 |
| `components/cards/KioskAvatar.kt` | C5 |
| `components/cards/OptionCard.kt` | S3 |
| `components/cards/OptionCardPill.kt` | S3 |
| `components/cards/PersonCard.kt` | C2 |
| `components/cards/RequirementRow.kt` | C4 |
| `components/cards/SelectionIndicator.kt` | S2 |
| `components/demo/KitDemoCards.kt` | demo |
| `components/demo/KitDemoComponentsScreen.kt` | demo |
| `components/demo/KitDemoComponentsSection.kt` | demo |
| `components/demo/KitDemoFeedback.kt` | demo |
| `components/demo/KitDemoModals.kt` | demo |
| `components/feedback/FeedbackBanner.kt` | F1 |
| `components/feedback/FullScreenLoader.kt` | F3 |
| `components/feedback/KioskModal.kt` | M1 |
| `components/feedback/KioskModalTitle.kt` | M1 |
| `components/feedback/KioskTone.kt` | F1 |
| `components/feedback/StatusPill.kt` | F2 |
| `components/feedback/StepTracker.kt` | L6 |
| `core/controls/KioskBackButton.kt` | B2 |
| `core/controls/KioskBackIconButton.kt` | B2 |
| `core/controls/KioskButton.kt` | B1 |
| `core/controls/KioskButtonPlacement.kt` | B1 |
| `core/controls/KioskButtonPlacementRule.kt` | B1 |
| `core/controls/KioskCheckbox.kt` | S1 |
| `core/controls/KioskDropdown.kt` | T5 |
| `core/controls/KioskDropdownOption.kt` | T5 |
| `core/controls/KioskDropdownSheet.kt` | T5 |
| `core/controls/KioskFieldBox.kt` | T4 |
| `core/controls/KioskFieldClear.kt` | T4 |
| `core/controls/KioskFieldFrame.kt` | T4 |
| `core/controls/KioskFieldIcon.kt` | T4 |
| `core/controls/KioskFieldLabelReadAsText.kt` | T4 |
| `core/controls/KioskFieldRequired.kt` | T4 |
| `core/controls/KioskFieldReveal.kt` | T4 |
| `core/controls/KioskFieldRevealRect.kt` | T4 |
| `core/controls/KioskFieldSpokenLabel.kt` | T4 |
| `core/controls/KioskFieldText.kt` | T4 |
| `core/controls/KioskInputBox.kt` | T4 |
| `core/controls/KioskMaterialTextButton.kt` | M1 |
| `core/controls/KioskPhoneField.kt` | T2 |
| `core/controls/KioskSearchField.kt` | T3 |
| `core/controls/KioskTextField.kt` | T1 |
| `core/controls/LocalKioskFieldLabel.kt` | T4 |
| `core/controls/LocalKioskFieldRequired.kt` | T4 |
| `core/controls/RememberRevealWhileTyping.kt` | T4 |
| `core/demo/KitDemoAgreement.kt` | demo |
| `core/demo/KitDemoButtons.kt` | demo |
| `core/demo/KitDemoColors.kt` | demo |
| `core/demo/KitDemoDropdowns.kt` | demo |
| `core/demo/KitDemoLayoutNotes.kt` | demo |
| `core/demo/KitDemoScreen.kt` | demo |
| `core/demo/KitDemoSection.kt` | demo |
| `core/demo/KitDemoTextFields.kt` | demo |
| `core/demo/KitDemoType.kt` | demo |
| `core/layout/ActionBar.kt` | L3 |
| `core/layout/KioskChromeSlot.kt` | L1 |
| `core/layout/KioskChromeSlotContent.kt` | L1 |
| `core/layout/KioskScaffold.kt` | L1 |
| `core/layout/KioskStepTitle.kt` | L5 |
| `core/layout/KioskTopBar.kt` | L2 |
| `core/layout/KioskTopBarLanguage.kt` | L2 |
| `core/layout/KioskTopBarMenu.kt` | L2 |
| `core/layout/KioskTopBarShowsMenu.kt` | L2 |
| `core/layout/LocalKioskActionBar.kt` | L1 |
| `core/layout/LocalKioskChromeSlot.kt` | L1 |
| `core/layout/LocalKioskStepTitle.kt` | L5 |
| `core/layout/NoKioskActionBar.kt` | L1 |
| `core/layout/PublishStepTitle.kt` | L5 |
| `core/theme/KioskColorScheme.kt` | token layer |
| `core/theme/KioskShadow.kt` | token layer |
| `core/theme/KioskShapes.kt` | token layer |
| `core/theme/KioskSizes.kt` | token layer |
| `core/theme/KioskSpacingScale.kt` | token layer |
| `core/theme/KioskTheme.kt` | token layer |
| `core/theme/KioskTypography.kt` | token layer |
| `flow/KioskFlowActions.kt` | L4 |
| `flow/KioskFlowCopy.kt` | L4 |
| `flow/KioskFlowFocus.kt` | L4 |
| `flow/KioskFlowLoader.kt` | L4 |
| `flow/KioskFlowMotion.kt` | L4 |
| `flow/KioskFlowPosition.kt` | L4 |
| `flow/KioskFlowScaffold.kt` | L4 |
| `flow/KioskFlowStep.kt` | L5 |
| `flow/KioskFlowStepState.kt` | L4 |
| `flow/KioskFlowStepTitle.kt` | L5 |
| `flow/KioskFlowTopBar.kt` | L4 |
| `flow/KioskFlowTracker.kt` | L6 |
| `flow/KioskFlowTransitions.kt` | L4 |
| `flow/KioskReduceMotion.kt` | L4 |
| `flow/RememberKioskFlowFocus.kt` | L4 |
| `keyboard/KioskKeyboard.kt` | T6 |
| `keyboard/KioskKeyboardRoom.kt` | T6 |
| `keyboard/LeaveFieldBeforeShowing.kt` | T6 |
| `keyboard/LocalKioskKeyboardRoom.kt` | T6 |
| `keyboard/RememberKioskKeyboard.kt` | T6 |
| `keyboard/RequestKeyboardRoom.kt` | T6 |
| `searchlist/KioskSearchCheckbox.kt` | L7 |
| `searchlist/KioskSearchDebouncer.kt` | L7 |
| `searchlist/KioskSearchList.kt` | L7 |
| `searchlist/KioskSearchListContent.kt` | L7 |
| `searchlist/KioskSearchListEmpty.kt` | L7 |
| `searchlist/KioskSearchListFooter.kt` | L7 |
| `searchlist/KioskSearchListItem.kt` | L7 |
| `searchlist/KioskSearchListLoading.kt` | L7 |
| `searchlist/KioskSearchListPrompt.kt` | L7 |
| `searchlist/KioskSearchListSectionHeader.kt` | L7 |
| `searchlist/KioskSearchListText.kt` | L7 |
| `searchlist/KioskSearchListTyping.kt` | L7 |
| `searchlist/KioskSearchRules.kt` | L7 |
| `searchlist/KioskSearchStatus.kt` | L7 |
| `searchlist/KioskSelectionMode.kt` | L7 |
| `searchlist/demo/KitDemoPage.kt` | demo |
| `searchlist/demo/KitDemoPerson.kt` | demo |
| `searchlist/demo/KitDemoSearchList.kt` | demo |
| `searchlist/demo/KitDemoSearchListModel.kt` | demo |
| `searchlist/demo/KitDemoSearchListScreen.kt` | demo |
| `searchlist/demo/KitDemoSearchListSection.kt` | demo |
| `searchlist/demo/KitDemoSearchListText.kt` | demo |
| `searchlist/demo/KitDemoSearchSource.kt` | demo |
| `searchlist/demo/KitDemoSearchTile.kt` | demo |

</details>

<details><summary><code>UI/designsystem/</code>: 8 files</summary>

| File | Row |
|---|---|
| `Theme.kt` | token layer |
| `loading/IsnLoadingSpinner.kt` | F4 |
| `loading/LoadingOverlay.kt` | F5 |
| `loading/LoadingPlaceholder.kt` | F5 |
| `tokens/ColorTokenExtensions.kt` | token layer |
| `tokens/IsnFonts.kt` | token layer |
| `tokens/OdysseyFont.kt` | token layer |
| `tokens/SemanticColors.kt` | token layer |

</details>

<details><summary><code>UI/components/</code>: 41 files</summary>

| File | Row |
|---|---|
| `ArchiveEntryGate.kt` | C10 |
| `ArchiveFetchErrorState.kt` | C10 |
| `ArchiveList.kt` | C10 |
| `ArchiveLoadingState.kt` | C10 |
| `ArchiveResultCountRow.kt` | C10 |
| `ArchiveScreenActions.kt` | C10 |
| `ArchiveScreenScaffold.kt` | C10 |
| `Buttons.kt` | B4 |
| `CameraSettingsDialog.kt` | M8 |
| `CustomDivider.kt` | L13 |
| `DialogHeader.kt` | M8 |
| `FieldClearControl.kt` | T7 |
| `FieldKeyboardOptions.kt` | T7 |
| `FooterSurface.kt` | L13 |
| `FormComponents.kt` | T7 |
| `IllustratedDialog.kt` | M8 |
| `InfiniteScrollList.kt` | C10 |
| `InlineAlertBanner.kt` | F7 |
| `IsnLogo.kt` | L10 |
| `IsnRoundedIconButton.kt` | B4 |
| `IsnToast.kt` | F6 |
| `IsnToastHost.kt` | F6 |
| `ListCard.kt` | C9 |
| `LocalFileImage.kt` | L15 |
| `MarkdownText.kt` | L15 |
| `NavyTopBar.kt` | L11 |
| `OfflineBanner.kt` | F7 |
| `PagerTab.kt` | S8 |
| `PdfDocumentRenderer.kt` | L14 |
| `PdfReviewScreen.kt` | L14 |
| `PickerComponents.kt` | S7 |
| `RecentsEmptyState.kt` | C10 |
| `RecentsFooter.kt` | C10 |
| `RecentsRow.kt` | C10 |
| `SearchField.kt` | T7 |
| `SearchableListSheet.kt` | M8 |
| `SettingsRow.kt` | C9 |
| `TabbedPager.kt` | S8 |
| `UserTopBar.kt` | L12 |
| `accordion/AccordionHeader.kt` | C8 |
| `accordion/AccordionSection.kt` | C8 |

</details>

<details><summary><code>IOS/DesignSystem/</code>: 130 files</summary>

| File | Row |
|---|---|
| `Agreement/AgreementDemo.swift` | demo |
| `Agreement/AgreementStep.swift` | L8 |
| `Agreement/AgreementTestTags.swift` | L8 |
| `Components/Cards/CandidateTile.swift` | C1 |
| `Components/Cards/HomeTile.swift` | C3 |
| `Components/Cards/KioskAvatar.swift` | C5 |
| `Components/Cards/KioskCardSurface.swift` | C6 |
| `Components/Cards/OptionCard.swift` | S3 |
| `Components/Cards/OptionCardPill.swift` | S3 |
| `Components/Cards/PersonCard.swift` | C2 |
| `Components/Cards/RequirementRow.swift` | C4 |
| `Components/Cards/SelectionIndicator.swift` | S2 |
| `Components/Demo/KitComponentsDemoView.swift` | demo |
| `Components/Demo/KitDemoCards.swift` | demo |
| `Components/Demo/KitDemoComponentsSection.swift` | demo |
| `Components/Demo/KitDemoFeedback.swift` | demo |
| `Components/Demo/KitDemoModal.swift` | demo |
| `Components/Demo/KitDemoModalOverlay.swift` | demo |
| `Components/Demo/KitDemoModals.swift` | demo |
| `Components/Feedback/FeedbackBanner.swift` | F1 |
| `Components/Feedback/FullScreenLoader.swift` | F3 |
| `Components/Feedback/KioskTone.swift` | F1 |
| `Components/Feedback/StatusPill.swift` | F2 |
| `Components/Modal/KioskDialogPacing.swift` | M3 |
| `Components/Modal/KioskDialogQueue.swift` | M3 |
| `Components/Modal/KioskModal.swift` | M1 |
| `Components/Modal/KioskModalAction.swift` | M1 |
| `Components/Modal/KioskModalPresentation.swift` | M1 |
| `Components/Modal/KioskModalSheet.swift` | M2 |
| `Components/Modal/KioskModalSheetBinding.swift` | M2 |
| `Components/Navigation/StepTracker.swift` | L6 |
| `Core/Controls/KioskBackButton.swift` | B2 |
| `Core/Controls/KioskButton.swift` | B1 |
| `Core/Controls/KioskButtonPlacementRule.swift` | B1 |
| `Core/Controls/KioskButtonRendering.swift` | B1 |
| `Core/Controls/KioskButtonStyle.swift` | B1 |
| `Core/Controls/KioskButtonVariant.swift` | B1 |
| `Core/Controls/KioskCheckbox.swift` | S1 |
| `Core/Controls/KioskCheckboxLabel.swift` | S1 |
| `Core/Controls/KioskDropdown.swift` | T5 |
| `Core/Controls/KioskDropdownSpeech.swift` | T5 |
| `Core/Controls/KioskFieldChrome.swift` | T4 |
| `Core/Controls/KioskFieldClearButton.swift` | T4 |
| `Core/Controls/KioskFieldEcho.swift` | T4 |
| `Core/Controls/KioskFieldIcon.swift` | T4 |
| `Core/Controls/KioskFieldInput.swift` | T4 |
| `Core/Controls/KioskFieldLabel.swift` | T4 |
| `Core/Controls/KioskPhoneField.swift` | T2 |
| `Core/Controls/KioskSearchField.swift` | T3 |
| `Core/Controls/KioskTextField.swift` | T1 |
| `Core/Controls/KioskToolbarButton.swift` | B3 |
| `Core/Controls/KioskToolbarButtonStyle.swift` | B3 |
| `Core/Demo/KitDemoButtons.swift` | demo |
| `Core/Demo/KitDemoColors.swift` | demo |
| `Core/Demo/KitDemoDropdown.swift` | demo |
| `Core/Demo/KitDemoLaunchScroll.swift` | demo |
| `Core/Demo/KitDemoLayoutNotes.swift` | demo |
| `Core/Demo/KitDemoSection.swift` | demo |
| `Core/Demo/KitDemoTextFields.swift` | demo |
| `Core/Demo/KitDemoType.swift` | demo |
| `Core/Demo/KitDemoView.swift` | demo |
| `Core/Layout/ActionBar.swift` | L3 |
| `Core/Layout/KioskChromePlacement.swift` | L1 |
| `Core/Layout/KioskFieldReveal.swift` | T4 |
| `Core/Layout/KioskNavigationBarProbe.swift` | L1 |
| `Core/Layout/KioskNavigationBarProbeController.swift` | L1 |
| `Core/Layout/KioskOrientation.swift` | L1 |
| `Core/Layout/KioskScaffold.swift` | L1 |
| `Core/Layout/KioskTopBar.swift` | L2 |
| `Core/Theme/KioskColors.swift` | token layer |
| `Core/Theme/KioskDimens.swift` | token layer |
| `Core/Theme/KioskRadii.swift` | token layer |
| `Core/Theme/KioskShadowSpec.swift` | token layer |
| `Core/Theme/KioskShadows.swift` | token layer |
| `Core/Theme/KioskShapes.swift` | token layer |
| `Core/Theme/KioskSpacing.swift` | token layer |
| `Core/Theme/KioskTextSpec.swift` | token layer |
| `Core/Theme/KioskTheme.swift` | token layer |
| `Core/Theme/KioskTypeScale.swift` | token layer |
| `Flow/KioskFlowBuiltContent.swift` | L4 |
| `Flow/KioskFlowConnector.swift` | L6 |
| `Flow/KioskFlowEdgeSwipe.swift` | L4 |
| `Flow/KioskFlowEditing.swift` | L4 |
| `Flow/KioskFlowEndOfContent.swift` | L4 |
| `Flow/KioskFlowLanguage.swift` | L4 |
| `Flow/KioskFlowMotion.swift` | L4 |
| `Flow/KioskFlowPosition.swift` | L4 |
| `Flow/KioskFlowPreviewDevice.swift` | preview-only |
| `Flow/KioskFlowRefresh.swift` | L4 |
| `Flow/KioskFlowRefreshHost.swift` | L4 |
| `Flow/KioskFlowRefreshKey.swift` | L4 |
| `Flow/KioskFlowRefreshable.swift` | L4 |
| `Flow/KioskFlowSample.swift` | demo |
| `Flow/KioskFlowSampleView.swift` | demo |
| `Flow/KioskFlowScaffold.swift` | L4 |
| `Flow/KioskFlowStatusBarClearance.swift` | L4 |
| `Flow/KioskFlowStepContent.swift` | L4 |
| `Flow/KioskFlowTargetKey.swift` | L4 |
| `Flow/KioskFlowTracker.swift` | L6 |
| `Flow/KioskFlowTrackerState.swift` | L6 |
| `Loading/IsnLoadingSpinner.swift` | F4 |
| `Loading/LoadingOverlay.swift` | F5 |
| `Loading/LoadingPlaceholder.swift` | F5 |
| `SearchList/Demo/KitDemoPerson.swift` | demo |
| `SearchList/Demo/KitDemoSearchList.swift` | demo |
| `SearchList/Demo/KitDemoSearchListModel.swift` | demo |
| `SearchList/Demo/KitDemoSearchListScreen.swift` | demo |
| `SearchList/Demo/KitDemoSearchListSection.swift` | demo |
| `SearchList/Demo/KitDemoSearchListText.swift` | demo |
| `SearchList/Demo/KitDemoSearchSource.swift` | demo |
| `SearchList/Demo/KitDemoSearchTile.swift` | demo |
| `SearchList/KioskSearchDebouncer.swift` | L7 |
| `SearchList/KioskSearchList.swift` | L7 |
| `SearchList/KioskSearchListContent.swift` | L7 |
| `SearchList/KioskSearchListEmpty.swift` | L7 |
| `SearchList/KioskSearchListFooter.swift` | L7 |
| `SearchList/KioskSearchListIndexedRow.swift` | L7 |
| `SearchList/KioskSearchListItem.swift` | L7 |
| `SearchList/KioskSearchListLoading.swift` | L7 |
| `SearchList/KioskSearchListPrompt.swift` | L7 |
| `SearchList/KioskSearchListRows.swift` | L7 |
| `SearchList/KioskSearchListSectionHeader.swift` | L7 |
| `SearchList/KioskSearchListSections.swift` | L7 |
| `SearchList/KioskSearchListText.swift` | L7 |
| `SearchList/KioskSearchRules.swift` | L7 |
| `SearchList/KioskSearchStatus.swift` | L7 |
| `SearchList/KioskSelectionMode.swift` | L7 |
| `Tokens/ColorToken+SwiftUI.swift` | token layer |
| `Tokens/OdysseyFont.swift` | token layer |
| `Tokens/SemanticColors.swift` | token layer |

</details>

<details><summary><code>IOS/Shared/Views/</code>: 43 files</summary>

| File | Row |
|---|---|
| `AccordionHeader.swift` | C8 |
| `AccordionSection.swift` | C8 |
| `Buttons.swift` | B4 |
| `CameraPicker.swift` | L15 |
| `CheckboxRow.swift` | S7 |
| `CustomDivider.swift` | L13 |
| `DeviceLocalDateTime.swift` | L15 |
| `FieldClearControl.swift` | T7 |
| `FieldFocus.swift` | T6 |
| `FlowLayout.swift` | L13 |
| `FormFields.swift` | T7 |
| `GlassCircleButton.swift` | B5 |
| `GlassCircleIconButton.swift` | B5 |
| `IllustratedDialogView.swift` | M8 |
| `InfiniteScrollList.swift` | C10 |
| `InfoToast.swift` | F6 |
| `InlineAlertBanner.swift` | F7 |
| `IsnLogo.swift` | L10 |
| `IsnToast/IsnToast.swift` | F6 |
| `IsnToast/IsnToastHost.swift` | F6 |
| `ListCard.swift` | C9 |
| `LocalFileImage.swift` | L15 |
| `MarkdownText.swift` | L15 |
| `MeasuredHeight.swift` | L13 |
| `OfflineBanner.swift` | F7 |
| `PdfReviewView.swift` | L14 |
| `PinnedContinueLayout.swift` | L13 |
| `RecentsDates.swift` | C10 |
| `RecentsEmptyState.swift` | C10 |
| `RecentsFooter.swift` | C10 |
| `RecentsRow.swift` | C10 |
| `RevealHeight.swift` | T6 |
| `SafariView.swift` | L15 |
| `SearchField.swift` | T7 |
| `SearchableListSheet.swift` | M8 |
| `SegmentedView/SegmentedConfig.swift` | S8 |
| `SegmentedView/SegmentedPage.swift` | S8 |
| `SegmentedView/SegmentedView.swift` | S8 |
| `SelectableCard.swift` | S7 |
| `SettingsRow.swift` | C9 |
| `SheetCloseButton.swift` | M8 |
| `SystemGlyphs.swift` | L15 |
| `UserTopView.swift` | L12 |

</details>

<details><summary><code>Android feature-level</code>: 28 files</summary>

| File | Row |
|---|---|
| `alerts/AlertTypeDialog.kt` | M7 |
| `alerts/IsnAlertDialog.kt` | M7 |
| `alerts/LeavingAppConfirmDialog.kt` | M7 |
| `ui/checkin/review/components/CheckinReviewSuspendedModal.kt` | M6 |
| `ui/contractor/gate/components/ContractorGateIdentitySheet.kt` | M5 |
| `ui/contractor/gate/components/ContractorGateSheet.kt` | M4 |
| `ui/contractor/lookup/components/ContractorLookupModeToggle.kt` | S6 |
| `ui/register/details/components/RegisterDescriptionField.kt` | T9 |
| `ui/register/info/components/CompanyPicker.kt` | T10 |
| `ui/register/info/components/RegisterInfoMatchSheet.kt` | M4 |
| `ui/register/purpose/components/PurposeOptionCard.kt` | S5 |
| `ui/register/type/components/RegisterTypeOptionCard.kt` | S4 |
| `ui/requirements/custom/components/CustomRequirementInputList.kt` | C7 |
| `ui/scanner/components/ScanCameraPreview.kt` | K1 |
| `ui/scanner/components/ScanFrameOverlay.kt` | K2 |
| `ui/session/accounts/components/SessionAccountsBlockerDialog.kt` | M7 |
| `ui/session/home/components/SessionHomeTopBar.kt` | L9 |
| `ui/session/location/components/SessionLocationFilterField.kt` | T8 |
| `ui/session/location/components/SessionLocationPickerField.kt` | T8 |
| `ui/session/location/components/SessionLocationPickerSheet.kt` | M4 |
| `ui/session/location/components/SessionLocationSnackbarHost.kt` | F6 |
| `ui/session/location/components/SessionLocationTopBar.kt` | L9 |
| `ui/session/signout/components/SessionSignoutMenuButton.kt` | L9 |
| `ui/session/sso/components/SessionSsoPickerSheet.kt` | M4 |
| `ui/sso/components/EmailInputField.kt` | T7 |
| `ui/sso/components/ProviderRow.kt` | S7 |
| `ui/sso/components/SsoAlertDialog.kt` | M7 |
| `ui/sso/components/SsoTopBar.kt` | L11 |

</details>

<details><summary><code>iPad feature-level</code>: 29 files</summary>

| File | Row |
|---|---|
| `Scanner/Views/ScanCameraPreview.swift` | K1 |
| `Scanner/Views/ScanFrameOverlay.swift` | K2 |
| `Screens/Checkin/Review/Views/CheckinReviewSuspendedModal.swift` | M6 |
| `Screens/Contractor/Gate/Views/ContractorGateIdentitySheet.swift` | M5 |
| `Screens/Contractor/Gate/Views/ContractorGateTextField.swift` | T8 |
| `Screens/Contractor/Lookup/Views/ContractorLookupModeToggle.swift` | S6 |
| `Screens/Contractor/Lookup/Views/ContractorLookupTextField.swift` | T8 |
| `Screens/Contractor/Scan/Views/ContractorScanManualField.swift` | T8 |
| `Screens/Quickcheck/Screen/Views/QuickcheckScreenDialog.swift` | M7 |
| `Screens/Register/Details/Views/RegisterDescriptionField.swift` | T9 |
| `Screens/Register/Details/Views/RegisterHostSearchField.swift` | T8 |
| `Screens/Register/Flow/Views/RegisterStepPage.swift` | L5 |
| `Screens/Register/Flow/Views/RegisterStepPrimary.swift` | L5 |
| `Screens/Register/Flow/Views/RegisterStepTitle.swift` | L5 |
| `Screens/Register/Info/Views/CompanyPicker.swift` | T10 |
| `Screens/Register/Info/Views/RegisterInfoMatchSheet.swift` | M4 |
| `Screens/Register/Info/Views/RegisterInfoPhoneField.swift` | T8 |
| `Screens/Register/Info/Views/RegisterInfoTextField.swift` | T8 |
| `Screens/Register/Purpose/PurposeOptionCard.swift` | S5 |
| `Screens/Register/Type/Views/RegisterTypeOptionCard.swift` | S4 |
| `Screens/Requirements/Acknowledgement/Views/RequirementsAcknowledgementNoticeAlert.swift` | M7 |
| `Screens/Requirements/Course/Views/RequirementsCourseNoticeToast.swift` | F6 |
| `Screens/Requirements/Custom/Views/CustomRequirementInputField.swift` | T8 |
| `Screens/Requirements/Custom/Views/CustomRequirementInputList.swift` | C7 |
| `Screens/Session/Location/Views/SessionLocationField.swift` | T8 |
| `Screens/Session/Location/Views/SessionLocationPickerSheet.swift` | M4 |
| `Screens/Session/Signout/Views/SessionSignoutMenu.swift` | L9 |
| `Screens/Session/Sso/Views/SessionSsoPickerSheet.swift` | M4 |
| `Shared/Modifiers/NavyNavigationBarModifier.swift` | L11 |

</details>

