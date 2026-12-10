# Research: ADO-430058 CheckPoint App - Design System Component Investigation

Phase 0 of `/speckit-plan`. Read-only. Code read on `origin/native` @ `b3b9fcaa` (2026-12-04); the work item branch
`feature/ADO-430058-design-system-component-investigation` points at the same commit. Paths: `SH/` =
`shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `UI/` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`,
`IOS/` = `iosApp/iosApp/`.

**How facts were gathered.** Two read-only passes on 2026-12-08 (one Android, one iPad) listed every file under the
in-scope folders with `git ls-tree` / `git grep`. Facts marked **(verified)** were re-read by hand afterwards; counts
marked **(pass)** come from those passes and are recounted in the tasks before they go into the report (FR-009).

## Current state (verified in code, 2026-12-08)

### Token layers: three in the code, one in the docs

| Layer | Shared source | Android | iPad | Who reads it |
|---|---|---|---|---|
| Odyssey (ramp + semantic + type) | `SH/designsystem/tokens/{CoreColors,SemanticColors,DesignTypeScale}.kt` | `UI/designsystem/tokens/{SemanticColors,OdysseyFont}.kt` | `IOS/DesignSystem/Tokens/{SemanticColors,OdysseyFont}.swift` | ISN.Mobile carry-over screens and components |
| Citrus (app-owned) | `SH/citrus/{CitrusColors,CitrusTypeScale,DesignDimens}.kt` | `UI/citrus/` | `IOS/Citrus/` | Alerts, legacy buttons and fields, spinner sizes |
| Kiosk kit | `SH/ui/design/{KioskColors,KioskTypeScale,KioskSpacing,KioskRadii,KioskDimens,KioskShadows}.kt` | `UI/kit/core/theme/` via `KioskTheme` | `IOS/DesignSystem/Core/Theme/` via `KioskTheme` (Swift copies, "SHARED-TOKEN SWITCH" TODO) | Every kiosk screen |

- The repo's `docs/design-system.md` §2 lists only the Odyssey and Citrus layers; the kit layer has no row there.
  The rewrite plan (`docs/plans/kiosk-native-rewrite/lanes.md:53,77-94`) names the kit as the only place visual
  values live.
- Usage (pass): Android `KioskTheme.` 946 occurrences / 212 files against `SemanticColors.` 208 / 43; iPad
  `KioskTheme.` 875 / 184 against `SemanticColors.` 231 / 44 (137 of them in `IOS/Shared/Views`). No kiosk screen
  group reads `SemanticColors` directly.
- **Same name, different value (verified):**
  - `textBaseSecondary`: the kit uses `CoreColors.neutral70` #48505B (`SH/ui/design/KioskColors.kt:22`); Odyssey
    uses `neutral60` #656C76 (`SH/designsystem/tokens/SemanticColors.kt:41`, `CoreColors.kt:16-17`).
    `design-notes.md` §4 Q1 asks design which is current.
  - `bodyBase`: kit 14/22 (`SH/ui/design/KioskTypeScale.kt:37`); Odyssey `Body/Base` 16/22
    (`DesignTypeScale.kt:28-29`).
  - `feedbackWarningBold` / `feedbackWarningSubtle`: kit hex literals #B45309 / #FFF7ED (`KioskColors.kt:63,66`);
    Odyssey `yellow30` / `yellow10`.
- The kit's colour file holds literals the Odyssey layer forbids (`KioskColors.kt:63,66,71` and two shadow
  colours), and no test guards it the way `SemanticColorsTest` guards `SemanticColors`.
- Radius: kit `control` 4 against Citrus `cornerRadius` 8 (pass).

### Component families

| Family | Kit (kiosk screens) | Carry-over (ISN.Mobile) | Feature-level copies |
|---|---|---|---|
| Buttons | `KioskButton` (variants large, actionBar, small, text, outlinedWide), `KioskBackButton`; iPad `KioskToolbarButton` | `PrimaryButton`, `SecondaryButton` (50 high, radius 8) | — |
| Text input | `KioskTextField`, `KioskPhoneField`, `KioskSearchField`, `KioskDropdown`, field chrome | `LabeledTextField`/`LabeledInputField`, `SelectorField`, `SearchField`, `SearchableListSheet` | `EmailInputField` (SSO, Android) |
| Selection | `KioskCheckbox`, `SelectionIndicator`, `OptionCard`, `CandidateTile` | `SelectableCardRow` / `RadioDot` + `selectableCardBackground`, `IsnCheckboxRow` / `CheckboxRow` | `RegisterTypeOptionCard`, `PurposeOptionCard` (both platforms) |
| Cards and rows | `PersonCard`, `RequirementRow`, `HomeTile`, `KioskAvatar`; iPad `kioskCardSurface` | `listCardRow`, `SettingsRow`, `Recents*`, `Archive*` | `CustomRequirementInputList` |
| Feedback | `FeedbackBanner`, `StatusPill`, `FullScreenLoader`, `KioskTone` | `InlineAlertBanner`, `OfflineBanner`, `IsnToast`/`IsnToastHost`, `InfoToast` (iPad), `LoadingOverlay`, `LoadingPlaceholder`, `IsnLoadingSpinner` | `SessionLocationSnackbarHost` (Android) |
| Dialogs | `KioskModal` (+ iPad `KioskModalSheet`, `KioskDialogQueue`) | `IsnAlertDialog`, `IllustratedDialog(View)` | `CheckinReviewSuspendedModal`, `ContractorGateIdentitySheet` (iPad) |
| Layout and chrome | `KioskScaffold`, `KioskTopBar`, `ActionBar`, `KioskFlowScaffold`, `KioskFlowStep(Title)`, `StepTracker`, `KioskFlowTracker`, `KioskSearchList`, `AgreementStep` | `BackTopBar`, `NavyTopBar`, `UserTopBar`, `PinnedContinueScaffold`, `IsnLogo`, `CustomDivider`, `TabbedPager`, accordions | `SessionHomeTopBar`, `SessionLocationTopBar`, `SsoTopBar`, iPad `RegisterStepPage/Primary/Title` |
| Camera | — | — | `ScanCameraPreview`, `ScanFrameOverlay` (scanner, contractor scan, photo) |

- **Duplicates (verified for option cards):** each platform has three option cards: kit `OptionCard` plus
  `register/type/.../RegisterTypeOptionCard` and `register/purpose/.../PurposeOptionCard` (Android `UI/`, iPad
  `IOS/Screens/Register/`). The kit card has one feature caller (`SessionAccountRow`). The registry row in
  `docs/design-system.md` §7 still marks the iPad card "pending".
- **Unused carry-over (pass):** about 20 Android `ui/components` files and about 30 iPad `Shared/Views` views have no
  caller outside their own folder; `StepTracker` has no feature caller on either platform (superseded by
  `KioskFlowTracker`).
- **Parity gaps (pass):** `KioskTopBar` draws menu and language on Android only; `KioskModal` is a Material dialog on
  Android and a system alert or sheet on iPad; `KioskDropdown` is a bottom sheet on Android and a system menu on iPad;
  iPad `RegisterStepPage/Title` are self-described twins of Android `KioskFlowStep/Title`.
- **Touch targets (verified):** `buttonSmallHeight` and `fieldHeight` are 40 (`SH/ui/design/KioskDimens.kt:45,55`),
  below the 48dp / 44pt floor of the tablet rules (kmp quality gate 15). Text buttons and field clear buttons are
  also below it (pass).
- **Previews and tests (pass):** most kit previews are landscape only; Android has no UI or screenshot tests; iPad
  kit tests cover helpers (placement, accessibility labels, search rules), not rendering.
- **Repo doc drift (pass):** `docs/design-system.md` §3 names ISN.Mobile items absent from this repo
  (`IsnSheetTitle`, `RatingFeedbackForm`, the Hazard viewer); `IsnLoadingSpinner.swift` cites a
  `HazardWorkingStateView` that does not exist.

No hub feature doc covers UI components (`docs/product/features/` is per journey), so there is no hub-doc drift to
compare.

## R1 — The deliverable is `refinement/spike.md` (FR-012, FR-009)

**Decision**: The inventory is written to `refinement/spike.md` in this work item folder, in English, after the plan
is approved. Sections: question and answer; code version and coverage (N/N per folder); token layers; component
inventory by family (one row per component pair); duplicate groups; gaps; departures; standardization order; open
questions for design and the native team; appendix with the recount commands.
**Rationale**: Same shape as spikes 430275 and 429098 under the same Feature 429008, so the PO reads one familiar
file. The plan stays the method and the spike file stays the result.
**Alternatives considered**: putting the inventory in `research.md` (mixes method and result, and would make the plan
gate approve the result unseen); a page in the app repo (excluded by the clarification).
**Source**: Clarification 2026-12-08; `specs/pbis/PI17-S1/ADO-430275-is-this-you-native-vs-custom/refinement/spike.md`.

## R2 — What counts as a component (FR-011)

**Decision**: Every file under Android `UI/kit/`, `UI/designsystem/`, `UI/components/` and iPad
`IOS/DesignSystem/`, `IOS/Shared/Views/`, plus feature-level views that are used by two or more screens or that
re-implement a pattern one of those folders already has. Demo and preview-only files are counted separately and not
catalogued. Token objects are described as layers, not as components.
**Rationale**: Matches the clarified depth and the work item's "reusable components … duplicated implementations".
**Alternatives considered**: shared folders only (misses the option-card copies); every view (screen layout noise).
**Source**: Clarification 2026-12-08.

## R3 — Classification (FR-005, FR-013)

**Decision**: Each row carries:
- **Origin**: *Kiosk design* (a kiosk Figma frame or node backs it: `design-notes.md` §2, the §7 registry),
  *Kiosk-specific* (no frame), or *ISN.Mobile carry-over*.
- **Status**: *Active* (a kiosk screen uses it), *Internal* (used only inside the kit), *Unused* (no caller outside
  its folder).
- **Empower counterpart**: the `ISN*` component that plays the same role in MyIsn.Android / MyIsn.iOS
  (`ISNButton`, `ISNBadge`, `ISNBanner`, `ISNToast`, `ISNTile`, `ISNPanel`, `ISNAccordion`, `ISNEmptyState`,
  `ISNInfoBundle`, `ISNContentItem`, `ISNPill`; `ISNBottomSheet` is only a proposal there), or *none*. Name level
  only, read at MyIsn.Android `dbf22054` and MyIsn.iOS `27d87a889`.
**Rationale**: Origin and status decide keep or retire; the Empower column serves cross-app alignment without
changing the kiosk's visual target.
**Source**: Clarification 2026-12-08; user decision 2026-12-08 (path A).

## R4 — Parity and departures are measured against the repo's own rules (FR-003, FR-007)

**Decision**: Components are paired by role, not only by name. A difference is *convention* when `native-ux.md` §1/§3
or `tablet-guidelines.md` §4 allows it (system alert, sheet style, toolbar items), otherwise *drift*. Departures are
checked against:
- `docs/design-system.md` §3, the banned literals;
- `AGENTS.md`'s numbers rule and its one-component-per-file rule;
- kmp quality gate 15, touch targets ≥ 48dp / 44pt;
- the `generate-previews` rule, which asks for a provider when there are more than two scenarios, with tablet
  landscape and portrait;
- basic accessibility: role or trait, a spoken label from the strings files, state announced, live region for status.

**Rationale**: The repo wins over the hub (hub constitution §4); the inventory judges the code by the rules its
authors set.
**Source**: kmp profile `## Rule sources`, `## Quality gates`.

## R5 — Figma input without a new capture (FR-006)

**Decision**: Gaps against the designs come from `design-notes.md` §2 (kit components with their frames) and §3
(frames that do not exist), plus the hub's `docs/product/design-reference.md` (shared chrome and screens). No
`/speckit-design` capture: the spec's Design Scope is empty, so there is nothing to baseline.
**Rationale**: The spike describes code, not new screens; the digests already list the kiosk frames.
**Alternatives considered**: reading the Odyssey library through the Figma MCP for every component (larger; better
done by design when they confirm the classification).
**Source**: spec, Figma User Flow; `.claude/skills/speckit-design/SKILL.md` (scope-driven capture).

## R6 — Effort scale and standardization order (FR-008)

**Decision**:
- **Effort**, both platforms together:
  - *Low*: no public API change, at most 3 call sites, a token, preview or doc fix.
  - *Medium*: an API change, 4 to 15 call sites, or one platform missing the component.
  - *High*: merging duplicates across more than 15 call sites, or a design decision needed first.
- **Order**:
  1. Token layers. Reconcile the same-name / different-value tokens and document the kit layer.
  2. Base components: buttons, inputs, text styles, selection and cards.
  3. Composite components: banners, loaders, modals, top bars, trackers, flow scaffold.
  4. Retirement of unused carry-over.

  Each step names the follow-up work item it becomes.

**Rationale**: The user asked for base components first. Empower's own path is the same: land the component alone,
then migrate screen pairs, then delete legacy when the count reaches zero (empower-hub
`docs/engineering/design-system/accordion.md` §8).
**Alternatives considered**: a time estimate per component. The work item gives no unit for its Time Commitment (7),
and the team estimates in its own refinement.
**Source**: user request 2026-12-08 (Etapa 4); empower-hub precedent. The thresholds are a proposal for Gate 1.

## R7 — Reproducibility (FR-009, FR-010)

**Decision**: Every count in `spike.md` is recounted with `git -C VMS.Kiosk.Mobile ls-tree|grep … origin/native`
at `b3b9fcaa`, and the exact commands go in its appendix. The spike is done when
`git -C VMS.Kiosk.Mobile diff --stat origin/native...feature/ADO-430058-design-system-component-investigation` is
empty.
**Rationale**: A catalog is only useful if the next reader can re-run it when `native` moves.
**Source**: hub constitution §5.
