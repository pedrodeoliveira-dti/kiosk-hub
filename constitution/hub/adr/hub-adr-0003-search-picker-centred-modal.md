# ADR-0003 — Search Picker: a centred modal on both tablets, not a bottom sheet

**Status:** Accepted (2026-12-18, by the user in chat during `/speckit-finish app`)
**Date:** 2026-12-17
**Owners:** native kiosk team lead + design (to accept)
**Lanes affected:** shared, android, ios
**Also affects:** none
**Related work items:** ADO-429044 (`specs/pbis/PI17-S1/ADO-429044-shared-components-search-picker/`)

## Context

ADO-429044 builds the Search Picker: one reusable single-select field plus a search modal over a local list,
first used on "Please Select a Location". Later screens are expected to adopt it (spec Open Question, owner PO).

The repo's `docs/plans/kiosk-native-rewrite/native-ux.md` §1 maps "picking from a list" to a **Sheet**:
`ModalBottomSheet` on Android, `.sheet` with detents on iPad. Today's location picker follows it on both platforms
(`SessionLocationPickerSheet.kt`, `SessionLocationPickerSheet.swift`).

The CheckPoint App Figma file (`8cgZA3fPtQo9b2EsF10fMx`, frames "iOS/Android · 01–06") draws the picker as a
**centred modal over a scrim on both platforms**: 500 × 620 on iPad (radius 24, row dividers) and 596 × 620 on Android
(radius 6, no dividers). With the keyboard up the modal moves to the top and shrinks so the search field, Close and
the list stay above it. Designer notes: focus trapped in the dialog, background unavailable until it closes, focus
returns to the field on close. An iPad `.sheet` in regular width with `.presentationSizing(.form)` (iOS 18, the app's
deployment target) already renders as such a centred form; an Android `ModalBottomSheet` does not.

The choice matters beyond one work item: every later picker copies whichever pattern the first one sets, and the
design-sensor baselines are drawn for the centred modal.

## Options considered

| Option | Benefits | Drawbacks / risks |
|---|---|---|
| A — Follow `native-ux.md` §1: bottom sheet on Android, sheet with detents on iPad | No repo rule changes; matches the platform default for pickers | Android does not match Figma; design-sensor fails on Android; design must accept a deviation on every picker |
| B — Follow Figma: centred modal on both (Android `Dialog`, iPad `.sheet` + `.presentationSizing(.form)`) | Matches the design and its baselines; same composition on both tablets; the search field and list sit higher, which suits the landscape keyboard covering half the screen | `native-ux.md` §1 needs an exception; an Android `Dialog` needs its own keyboard and visitor-activity handling (`LeaveFieldBeforeShowing`, `reportVisitorActivity`, `imePadding`) |
| C — Decide per screen | Flexibility | Two patterns for the same control; parity reviews get harder |

## Decision

Option B. The Search Picker's search modal is a centred modal on both tablets: a Compose `Dialog` on Android and an
iPad `.sheet` presented with `.presentationSizing(.form)`. Every dismiss the platform offers (Close, Android Back, a
tap outside on Android, swipe-down on iPad) closes it without changing the selection. The component lives in the
existing generic `SearchableListSheet` (Android `ui/components`, iOS `Shared/Views`) with `PickRow` and a shared
matching rule, so later pickers reuse it instead of building their own.

`native-ux.md` §1 keeps "Sheet" as the default for list picking and gains an exception for the Search Picker,
written in the repo in the ADO-429044 PR. Other sheets (`KioskDropdown`, SSO organisation picker, "Is This You?") are
unchanged by this ADR.

Decided for ADO-429044 by the user on 2026-12-17 (plan.md Approval Notes); recorded here as Proposed until the
native team lead and design accept it.

## Consequences

- Easier: one composition for the same control on both tablets; design-sensor diffs apply on Android too; later
  pickers start from a finished component.
- Harder: the Android `Dialog` must handle the keyboard itself and must report visitor activity so a screen watched
  by the inactivity timer can use it; the repo carries an exception to `native-ux.md` §1.
- Android / iPad parity: same layout, copy, focus, matching and dismiss behaviour; accepted differences are corner
  radius (24 / 6), row dividers (iPad only), modal width (500 / 596) and the dismiss gesture.
- Contract and older installed versions (BFF, Mockoon levers): none.
- Tablet / kiosk behaviour (orientation, idle, visitor data): modal width fixed and centred, height bounded by the
  window minus the keyboard, so it fits above the landscape keyboard (ADR-0002, landscape only); no timer of its own; the typed search text is reset on
  every open and never logged.

## Rollout and rollback

Ships with ADO-429044, no feature flag (local UI only). Rollback: revert the `SearchableListSheet` presentation to
`ModalBottomSheet` on Android and remove the `presentationSizing` on iPad; the matching rule and the rest of the
component are independent of the presentation.

## Open questions

- Should `KioskDropdown` (country codes) and other existing sheets move to the same centred modal for consistency?
  Owner: design.
- Accept or reject this ADR. Owner: native kiosk team lead + design.
