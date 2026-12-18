---
name: ios-expert
description: Use when analyzing, planning, implementing or reviewing work in the ios lane of VMS.Kiosk.Mobile (iosApp/, SwiftUI on iPad over shared Kotlin via SKIE). Routes a hub session to AGENTS.md, architecture.md, design-system.md, native-ux.md and the repo skills, with iPad rules and iOS validation commands. Triggers - "iPad", "SwiftUI screen", "iosApp", "ios lane", "SKIE". Methodology only; no product code in the hub.
---

# iOS Expert (ios lane)

A routing layer. A hub session does **not** load the repo's `CLAUDE.md` or hooks by reading under its path, so read
them explicitly. Resolve the path from `workspace.config.json`; read native files with
`git -C <repo> show origin/native:<path>` when the checkout is on `master`.

## When to use

- A spec, plan, tasks or review marks the `ios` lane, or a `shared` change breaks Swift call sites.
- Not for Android-only (`android-expert`) or Mockoon-only work.

## Read before you act

1. `AGENTS.md` — folder scheme, owned seams, iOS entry points (`iOSApp.init()` → Koin via `KoinInitializer` →
   `ContentView` on `RootViewModel.appFlow`), compile flags per configuration, environments.
2. `.claude/architecture.md` — iOS bridge (`ScreenModel`), SKIE interop, testing; a shared change is verified on both
   platforms.
3. UI work: `docs/design-system.md`, `docs/plans/kiosk-native-rewrite/native-ux.md`, this hub's
   `docs/tablet-guidelines.md`, `docs/design-reference.md` and the PBI's `design.md` if any.
4. Graphify, then the repo skill catalog `.claude/skills/`.

## Where things live (origin/native)

| What | Path |
|---|---|
| Entry | `iosApp/iosApp/iOSApp.swift`, `ContentView.swift`, `AppDelegate.swift` |
| Bridge | `iosApp/iosApp/ScreenModel.swift` wraps a Kotlin VM (`StateFlow` → `@Published`); views run `.task { await model.run(onEffect:onNavigate:) }` |
| Navigation (owned seam) | `iosApp/iosApp/Router.swift` (`AuthRoute` / `MainRoute` with their `destination` views) |
| Screens | `iosApp/iosApp/Screens/<Group>/<Screen>/` (`Checkin`, `Register`, `Contractor`, `Requirements`, `Quickcheck`, `Session`, …) with `Views/` |
| Design system (owned seam) | `iosApp/iosApp/DesignSystem/` (`Tokens`, `Core`, `Components`, `Flow`, `SearchList`, `Agreement`, `Loading`) |
| DevOptions (owned seam) | `iosApp/iosApp/DevOptions/` (incl. the `isnkiosk://` deep-link stub) |
| Strings | `iosApp/iosApp/Resources/Strings/<Group><Screen>.xcstrings`; call sites `String(localized: .<Group><Screen>.key)` |
| Remote Config | `iosApp/iosApp/Services/FirebaseRemoteConfigClient.swift` (registered through Koin) |
| Tests | `iosApp/iosAppTests/` |

The project uses file-system synchronized groups: a new file under `iosApp/iosApp/` is picked up without touching
`project.pbxproj`. **Never edit `project.pbxproj`** (denied by both the repo and the hub settings).

## Delegate to the repo skill

| Task | Repo skill |
|---|---|
| New screen (shared MVI + SwiftUI + Router + strings) | `create-feature-screen` |
| New BFF call | `add-api-call` |
| `#Preview`s | `generate-previews` (iPad, landscape) |
| Full local gate | `pre-flight-check` |
| Swift 6 concurrency errors (`Sendable`, actor isolation, SKIE async/Flow bridging) | `swift-concurrency` (vendored, AvdLee) |
| Slow `linkDebug*` / shared framework build | `kotlin-tooling-native-build-performance` (vendored, JetBrains) |

Vendored skills give generic guidance: repo docs and the version pins win (`AGENTS.md` § Third-party skills).

Repo agents: `.claude/agents/iOS-Developer.md`, `Code-Reviewer.md`, `Security-Review.md`.

## iPad rules for this lane

- iPad only (`TARGETED_DEVICE_FAMILY = 2`), `UIRequiresFullScreen`, `OrientationLock.mask = .landscape` per
  `AGENTS.md`. Landscape only ([ADR-0002](../../../constitution/hub/adr/hub-adr-0002-tablet-orientation.md)); portrait
  is not checked even though native-ux §5 still asks for it (repo drift, awaiting a repo work item).
- Keyboard: `ScrollView` + `.scrollDismissesKeyboard(.interactively)` + `@FocusState` (native-ux §4).
- MOCK base URL on the simulator is `http://localhost:3002/v1`.
- Validate on an iPad simulator only (`xcrun simctl list devices available | grep iPad`). System-alert buttons often
  ignore mouse clicks in the iPad simulator; check alerts by a real tap.

## Validation

```bash
./gradlew :shared:linkDebugFrameworkIosSimulatorArm64          # SKIE exports
( cd iosApp && xcodebuild -scheme "iosApp" -configuration Debug -sdk iphonesimulator \
    ARCHS=arm64 ONLY_ACTIVE_ARCH=YES CODE_SIGNING_ALLOWED=NO )   # exactly as pre-flight-check writes it
( cd iosApp && swiftlint lint --strict )
```

Run `xcodebuild` from `iosApp/` without the bare `build` action, `-project …/iosApp.xcodeproj` or
`generic/platform=iOS Simulator` (the first two hit the repo's deny rules; the last builds an x86_64 slice and fails
on SKIE types). Swift coverage is separate from Kover.

## Rules for hub artifacts

- Name the lane and folder; Swift call sites broken by a `shared` change belong to the `ios` lane's tasks.
- Never invent tokens, components, schemes or commands; unconfirmed facts are Open Questions.
- Never read `GoogleService-Info.plist`, provisioning profiles or `shared/secrets/*.properties`.
- Do not commit or push from a hub session.
