---
name: android-expert
description: Use when analyzing, planning, implementing or reviewing work in the android lane of VMS.Kiosk.Mobile (composeApp/, Compose on Android tablets). Routes a hub session to the repo's AGENTS.md, architecture.md, design-system.md, native-ux.md and its own skills, with tablet rules and lane validation commands. Triggers - "Android kiosk", "Compose screen", "composeApp", "android lane". Methodology only; no product code in the hub.
---

# Android Expert (android lane)

A routing layer. `VMS.Kiosk.Mobile/` holds the facts; this skill says what to read first and which repo skill does
the work. A hub session does **not** load the repo's `CLAUDE.md`, rules or hooks just by reading files under its
path, so read them explicitly. Resolve the path from `workspace.config.json`. Native code is on `origin/native`; if
the checkout is on `master`, read with `git -C <repo> show origin/native:<path>`.

## When to use

- A spec, plan, tasks or review marks the `android` lane (often together with `shared`).
- Not for iPad-only work (`ios-expert`) or Mockoon-only work.

## Read before you act

1. `AGENTS.md` — folder scheme per screen (`<group>/<screen>`), seams owned by other tasks, build commands, module
   structure (`shared/` KMP library, `composeApp/` plain Android app module compiled by AGP, no KMP plugin), MVI,
   navigation, environments.
2. `.claude/architecture.md` — the sections for what you touch (MVI and telemetry §2, networking, DI, UI and tokens,
   testing). Mirror the nearest reference implementation; a shared change is verified on **both** platforms.
3. UI work: `docs/design-system.md` (Odyssey tokens, components, Figma classification),
   `docs/plans/kiosk-native-rewrite/native-ux.md`, this hub's `docs/tablet-guidelines.md` and
   `docs/design-reference.md` (and the PBI's `design.md` if one exists).
4. Graphify: `ls <repo>/graphify-out/graph.json`; if present, `graphify query` from inside the repo first.
5. Repo skill catalog: `.claude/skills/` (re-list it; it changes).

## Where things live (origin/native)

| What | Path |
|---|---|
| Entry points | `composeApp/src/main/kotlin/com/isn/vms/kiosk/KioskApplication.kt`, `MainActivity.kt`, `ui/ContentScreen.kt` |
| Screens | `composeApp/.../ui/<group>/<screen>/` (`checkin`, `register`, `contractor`, `requirements`, `quickcheck`, `session`) |
| Kiosk UI kit (owned seam) | `composeApp/.../ui/kit/` (`agreement`, `components`, `core`, `flow`, `keyboard`, `searchlist`), tokens under `ui/designsystem/` |
| Navigation (owned seam) | `composeApp/.../ui/nav/` (`AuthNavHost.kt`, `MainNavHost.kt`, `NavInterpreter.kt`) over shared `NavTarget`/`NavCommand` |
| DevOptions (owned seam) | `composeApp/.../ui/devoptions/` |
| Strings | `composeApp/src/main/res/values/strings_<group>_<screen>.xml`, keys prefixed `<group>_<screen>_` |
| Flavors | `src/internal/` (MOCK default, DevOptions) and `src/production/` |

## Delegate to the repo skill

| Task | Repo skill |
|---|---|
| New BFF call (service, models, Mockoon route check) | `add-api-call` (run before the screen) |
| New screen (shared MVI + Compose + SwiftUI + nav + strings + analytics) | `create-feature-screen` |
| Previews | `generate-previews` (tablet size, landscape) |
| Full local gate | `pre-flight-check` |
| PR | `create-pr` (pass the base `native` explicitly; its default is `master`) |
| Insets, IME, system bars (edge-to-edge is enforced on `targetSdk` 37) | `edge-to-edge` (vendored, Google) |
| Barcode scanner / camera | `camerax` (vendored, Google) |
| Manifest, Intents, deep links | `android-intent-security` (vendored, Google); pair with the hub's `security-review` |

Vendored skills give generic guidance: repo docs and the version pins win (`AGENTS.md` § Third-party skills).

Repo agents worth reading for a review: `.claude/agents/KMP-Developer.md`, `Code-Reviewer.md`, `Security-Review.md`.

## Tablet rules for this lane

- `MainActivity` declares `sensorLandscape`, but Android 16+ ignores orientation requests at ≥ 600 dp, so the
  device rotation decides; the stand keeps it landscape. Landscape only ([ADR-0002](../../../constitution/hub/adr/hub-adr-0002-tablet-orientation.md)):
  layouts use the window size; portrait is not checked.
- Keyboard: `imePadding()` + bring-into-view on focus (native-ux §4).
- Validate on a tablet AVD only; lock rotation on an emulator with
  `adb shell settings put system accelerometer_rotation 0` and `user_rotation 0`.
- MOCK base URL on the emulator is `http://10.0.2.2:3002/v1`; a physical device needs
  `adb reverse tcp:3002 tcp:3002`.

## Validation (from the repo root)

```bash
./gradlew :composeApp:testInternalDebugUnitTest :composeApp:assembleInternalDebug
./gradlew ktlintCheck detekt --continue
./gradlew :composeApp:koverVerifyMain :shared:koverVerifyMain --continue   # coverage gate
```

## Rules for hub artifacts

- Name the lane and the package a change lands in; respect the seams other tasks own.
- Never invent tokens, components, commands or packages; unconfirmed facts are Open Questions.
- No dependency bumps or lockfile writes unless the plan says so; never touch `shared/secrets/*.properties` or
  `google-services.json`.
- Do not commit or push from a hub session.
