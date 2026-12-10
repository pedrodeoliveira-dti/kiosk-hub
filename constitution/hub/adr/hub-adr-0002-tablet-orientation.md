# ADR-0002 — Tablet orientation: landscape only vs landscape first

**Status:** Proposed
**Date:** 2026-11-26
**Owners:** native kiosk team lead + design (to accept)
**Lanes affected:** android, ios
**Also affects:** none
**Related work items:** —

## Context

The repo contradicts itself. `AGENTS.md` says landscape only (iOS `OrientationLock.mask = .landscape`,
`UIRequiresFullScreen`; Android `sensorLandscape`). `docs/plans/kiosk-native-rewrite/native-ux.md` §5 says
"landscape first, but every screen fills the display in portrait too", because iPadOS 26 and Android 16 ignore an
app's orientation lock on large screens. The iPad `Info.plist` still lists portrait orientations. Figma has only
1194 × 834 landscape frames. Kiosk tablets are usually mounted in a fixed stand, but the OS behaviour is not ours to
control.

## Options considered

| Option | Benefits | Drawbacks / risks |
|---|---|---|
| A — Landscape only, rely on the lock | matches Figma; less layout work | on iPadOS 26 / Android 16 the lock is ignored → black bars or broken layouts when the device or OS rotates / resizes |
| B — Landscape first, portrait must fill (native-ux §5) | robust to OS behaviour, Stage Manager and multi-window | portrait layouts must be derived without Figma frames; more review effort |
| C — B plus MDM/Guided Access forcing landscape on deployed devices | field devices stay landscape; app still safe | depends on device setup outside the app |

## Evidence from the code (2026-11-26)

iPad `KioskOrientation.supported(for:)` returns `.all` for the iPad idiom and only uses `OrientationLock.mask` (landscape) for other idioms (`DesignSystem/Core/Layout/KioskOrientation.swift`), so the iPad build already supports portrait and the `AGENTS.md` "landscape only" line looks stale. Android still declares `sensorLandscape` in the manifest. This favours option B.

## Decision

Pending. The hub currently applies **B** (`docs/engineering/tablet-guidelines.md`, `tablet-ux-reviewer`) because it is the safer
reading and matches the newer repo doc. Accepting this ADR means aligning `AGENTS.md` with native-ux §5 (or the
reverse) in the repo.

## Consequences

- If B: every UI PR shows portrait evidence; design should provide or approve portrait rules for complex screens.
- If A: remove portrait from Info.plist and the hub's portrait checks; accept the OS-lock risk explicitly.

## Rollout and rollback

Documentation alignment in the repo plus the hub checklist; no runtime flag.

## Open questions

- Which reading does the native team intend?
- Will deployed tablets be MDM-managed (option C)?
