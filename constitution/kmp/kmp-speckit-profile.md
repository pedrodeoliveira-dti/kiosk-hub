# Spec Kit profile — VMS.Kiosk.Mobile (kmp)

Read by every `speckit-*` skill for the lanes `shared`, `android`, `ios` and `wrapper`. Format: [`speckit-specify` → Repo profile](../../.claude/skills/speckit-specify/SKILL.md#repo-profile-shared-with-the-later-spec-kit-skills).
Facts read from `VMS.Kiosk.Mobile` at `origin/native` (`1cccf1dc`) on 2026-12-04 (`AGENTS.md`, `.claude/skills/pre-flight-check`, `.claude/skills/create-pr`, `.github/pull_request_template.md`), plus the kiosk hub's former `speckit.*` commands. The repo's own documentation wins on conflict (hub constitution §4).

## Identity

| Item | Value |
|---|---|
| Repo path | `VMS.Kiosk.Mobile` (`workspace.config.json`) |
| Integration branch | `native` (all native work). `master` ships the legacy `wrapper` and is the remote's default HEAD: never base native work on it |
| Protected branches | `master`, `native`, `native-release`, `release/*`; never `git checkout native` (work branches start from `origin/native`) |
| Hosting / PR tool | GitHub `ISN-Software-Corp/VMS.Kiosk.Mobile` → `gh pr create --draft --base native` (always pass `--base`; the repo's `create-pr` defaults to `master`) |
| PR template | `.github/pull_request_template.md`: Work Item (`AB#<id>`, required by the *Require Work Item* check), Description, Root Cause (bugs only), Solution (bugs only), Links, Testing Steps, Screenshots and Recordings (UI), Design-system deviations, Checklist |
| PR title | Conventional Commits `<type>(<scope>): <description>`, ≤ 100 characters (`create-pr`) |
| Branch types | `feature/ADO-<id>-<slug>` (PBI, Task, Spike), `bugfix/ADO-<id>-<slug>` (Bug). The repo's `create-pr` parses `{type}/ADO-<id>-<desc>`; `task/` and `spike/` are not types it accepts |
| Source roots | `shared/`, `composeApp/`, `iosApp/`, `wrapper/`, `buildSrc/` |

## Lanes

| Lane | Folder | What it holds | Notes |
|---|---|---|---|
| `shared` | `shared/` | KMP logic: MVI State/Action/Effect/ViewModel per screen, services, session, navigation contract, DI | Bundled with the first UI lane, or run alone. A change here must also build the Android app and link the iOS framework |
| `android` | `composeApp/` | Compose hosts and screens, Android strings, nav route table, previews | One UI lane per session |
| `ios` | `iosApp/` | SwiftUI hosts and screens via `ScreenModel`, String Catalogs, `Router.swift`, previews; Swift call sites of `shared` | One UI lane per session; no `project.pbxproj` edits (synchronized groups) |
| `wrapper` | `wrapper/` | Legacy WebView kiosk, built separately | Out of scope unless the work item names it; ask before touching it |

Folder scheme per screen (`<group>` ∈ `session`, `checkin`, `register`, `contractor`, `quickcheck`, `requirements`; check-out screens live in `checkin`): `AGENTS.md` § Kiosk folder scheme.

## Rule sources

Read in this order before planning, implementing or reviewing (paths relative to the repo, on `origin/native`; when the checkout is elsewhere use `git -C VMS.Kiosk.Mobile show origin/native:<path>`):

1. `AGENTS.md` — canonical instructions (`CLAUDE.md` imports it): folder scheme, build commands, architecture, navigation, environments, commit convention, code quality, key conventions.
2. `.claude/architecture.md` — MVI, networking, DI, SKIE, session state machine, telemetry, Pendo, in depth.
3. UI work: `docs/design-system.md` (Odyssey tokens, text styles, components, Figma classification) and `docs/plans/kiosk-native-rewrite/native-ux.md` (presentation, flow container, keyboard, orientation, PR proof). Then the hub's [`docs/engineering/tablet-guidelines.md`](../../docs/engineering/tablet-guidelines.md).
4. Acceptance and screens: `docs/plans/kiosk-native-rewrite/acceptance/*.feature`, `screen-map/`, `requirements.md`, `lanes.md`.
5. When the area is touched: `docs/feature-flags.md`, `docs/ci.md`, `docs/dependency-locking.md`, `docs/agent-bridge.md`, `docs/network-inspector.md`.
6. Repo agents used as review lenses: `.claude/agents/Code-Reviewer.md`, `.claude/agents/Security-Review.md`.
7. Hub map and known drift: [`docs/engineering/sources-of-truth.md`](../../docs/engineering/sources-of-truth.md).

There is no stack constitution; `AGENTS.md` and `REVIEW.md` play that role.

## Quality gates

1. `./gradlew ktlintCheck detekt --continue` pass (`shared`, `android`); `cd iosApp && swiftlint lint` pass (`ios`).
2. `./gradlew :shared:allTests` pass; `./gradlew :composeApp:testInternalDebugUnitTest` pass when `composeApp` changed.
3. Coverage gate: `./gradlew :composeApp:koverVerifyMain :shared:koverVerifyMain --continue` (per-module minimum line and branch, ratcheting to 85 / 75; `docs/ci.md`). Swift coverage is separate.
4. The Android app builds (`:composeApp:assembleInternalDebug`) and the iOS framework links (`:shared:linkDebugFrameworkIosSimulatorArm64`) for **any** `shared` change; the iOS app builds when Swift or exported API changed.
5. Folder scheme per screen, one declaration per file, `Foo.kt` / `Foo.android.kt` / `Foo.ios.kt` naming in `shared/`.
6. MVI: State/Action `@Serializable`, every ViewModel listed in `AgentContracts.kt`; timeouts via `startTimer`, never `scope.launch { delay() }`; no `toString()` overrides on State/Action.
7. Telemetry rides the dispatch seam: Actions classified in `telemetry(action)`; high-frequency Actions are `ActionTelemetry.None`; no imperative `logEvent` in views or VMs; screen views are view-level (`TrackScreen` / `.trackScreen`).
8. Every new analytics event fits Firebase limits (name and param keys ≤ 40 chars) and is added to `analyticsCatalogSamples`; a yes/no decision is one `…_choice` event.
9. Personal data and typed text are `@Redacted`; nothing in the never-log list (hub constitution §7) reaches a log, crash report or analytics event.
10. Generated services under `shared/.../kiosk/services/` are regenerated, never hand-edited; URLs via `appConfig.apiUrl(...)`.
11. Strings: one file per screen, keys prefixed `<group>_<screen>_` (Android) and the `<Group><Screen>` table (iOS); same keys on both platforms; placeholders, never concatenation.
12. Design-system tokens and components, no raw values; a token, text style or component added → `docs/design-system.md` updated in the same PR; deviations listed in the PR.
13. A feature flag added or removed → `docs/feature-flags.md` updated in the same PR.
14. No dependency or lockfile change unless the plan says so; when it does, all four lockfiles regenerated (`AGENTS.md` § Lockfiles) and committed.
15. Tablet rules (hub constitution §12): window-size layouts, landscape only (ADR-0002), no phone previews or devices, touch targets ≥ 48dp / 44pt.
16. No secrets read or printed; no `project.pbxproj`, `azure-pipelines*.yml`, signing or release-config edits.

## Architecture and layer order

- `shared` (commonMain + androidMain + iosMain) is consumed by `composeApp` (Android) and, through SKIE, by `iosApp` (SwiftUI). MVI `BaseViewModel<State, Action, Effect>`; Koin DI; Ktor via `AuthenticatedHttpClient`; navigation contract `NavTarget` / `NavCommand` with one interpreter per platform (`AGENTS.md` § Navigation).
- Task order inside a user story: contract / mock (`mockoon` lane) → generated service or `add-api-call` → shared models and rules → `<Screen>TestTags` → State / Action / Effect / ViewModel (+ `AgentContracts.kt`, telemetry) → DI → `NavTarget` (owned seam: flag it) → Android host + screen + strings + route table → iOS host + view + String Catalog + `Router.swift` → previews (tablet, landscape) → tests → repo docs (`feature-flags.md`, `design-system.md`, `.claude/architecture.md`).
- Seams other tasks own (services, `KioskSession`, navigation tables, DevOptions, UI kit) are touched only when the task says so.

## Build, lint and test

| Item | Value |
|---|---|
| **Who runs builds and tests** | **The agent**, on every lane. Report real output only; a step that cannot run is `Not run` with the reason |
| **Prerequisites** | A Java runtime for Gradle (`JAVA_HOME`, e.g. Android Studio's bundled JDK); Xcode + Kotlin/Native toolchain for the `ios` lane (macOS only); `swiftlint` (skip, don't fail, if missing). `/validate-workspace` checks them |
| Where | From the repo root (`cd VMS.Kiosk.Mobile && ./gradlew …`); iOS commands from `iosApp/` |
| `shared` | `./gradlew :shared:allTests`, `./gradlew ktlintCheck detekt --continue`, `./gradlew :composeApp:assembleInternalDebug`, `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64` |
| `android` | `./gradlew :composeApp:testInternalDebugUnitTest :composeApp:assembleInternalDebug`, `./gradlew ktlintCheck detekt --continue` |
| `ios` | `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64`, then the iOS app build exactly as `pre-flight-check` step 5 writes it (from `iosApp/`, `-sdk iphonesimulator ARCHS=arm64 ONLY_ACTIVE_ARCH=YES CODE_SIGNING_ALLOWED=NO`, no bare `build` action, no `-project`), and `cd iosApp && swiftlint lint` |
| Lint fix | `./gradlew ktlintFormat`; `cd iosApp && swiftlint lint --fix` |
| Coverage gate | `./gradlew :composeApp:koverVerifyMain :shared:koverVerifyMain --continue` |
| Pre-PR gate | the repo's `pre-flight-check` skill (lockfile drift, ktlint + detekt, Android build, iOS framework link, iOS app build, SwiftLint, `:shared:allTests`) plus `:composeApp:testInternalDebugUnitTest`. A `SKIPPED` step is not a pass. On lockfile drift the step rewrites the lockfiles in the working tree: report it as Failed and leave them to the user (quality gate 14) |
| Variants | Android `internalDebug` (daily, MOCK, DevOptions), `productionRelease`; iOS `Debug` (MOCK), `Internal`, `AdHoc`, `AppStore` |

## Test policy

- `kotlin.test` (multiplatform). `shared` tests in `src/commonTest/kotlin/` (plus `src/androidHostTest/kotlin/`), against the generated fakes; `composeApp` tests in `src/test/kotlin/`; Swift tests in `iosApp/iosAppTests/` when Swift logic changes.
- Tests come before the code they cover in `tasks.md`. Compose and SwiftUI views are covered by previews and tablet screenshots, not unit tests.
- Naming and structure: as the repo's `AGENTS.md` § Code Quality and `.claude/architecture.md` § Testing say.

## Repo skills

Invoke the repo skill instead of hand-writing the pattern (they surface while working under the repo path).

| Task type | Skill | Notes |
|---|---|---|
| `api-endpoint` | `add-api-call` | BFF call / service + models from the contract; run before the screen |
| `new-screen` | `create-feature-screen` | Shared MVI + Compose + SwiftUI + nav + strings + analytics |
| `previews` | `generate-previews` | Tablet size, landscape |
| `pre-flight` | `pre-flight-check` | Mirrors CI; used by `/speckit-finish` stage 1 |
| PR description | `create-pr` (format only) | `/speckit-pull-request` reuses its format and always passes `--base native` |
| `feature-flag` | hub `add-feature-flag` | One shared `FeatureFlagProvider`, both apps |
| `translations` | hub `kiosk-translation` | Key parity Android ↔ iOS |
| Vendored third-party | `kotlin-tooling-agp9-migration`, `kotlin-tooling-native-build-performance`, `swift-concurrency`, `edge-to-edge`, `camerax`, `android-intent-security` | Generic platform guidance; repo docs and pins win |
| commit message | hub `commit-message` | Rules below |

## Localization

English only today; Spanish and French are planned (`kiosk-translation`, `docs/translations/`). Android `composeApp/src/main/res/values/strings_<group>_<screen>.xml`; iOS `iosApp/iosApp/Resources/Strings/<Group><Screen>.xcstrings`.

## Feature flags

`FeatureFlagProvider` in `shared/.../featureflags/`: Remote Config if fetched, else `LocalFeatureFlags` default; DevOptions overrides on internal builds. Every flag defaults **ON** (kill-switch style) except `pendo_enabled` and `quarterly_verification_enabled`. `docs/feature-flags.md` is the runbook, updated in the same PR. Use the hub's `add-feature-flag`.

## Commit messages

From `AGENTS.md` § Commit Convention (these override any default formatting): one line `<type>(<scope>): <description>`, the whole message ≤ 100 characters, **no body, no work-item number, no AI attribution trailer**. Types `feat`, `fix`, `refactor`, `chore`, `docs`, `test`, `build`, `ci`, `perf`, `style`; scopes `shared`, `android`, `ios`, `compose`, `auth`, `network`, `di`, `mvi`, `devtools` (or the feature area). `BREAKING CHANGE:` footer for incompatible API changes. Stage explicit paths only, never `git add -A`.

## Agent protocol

- A hub session does not load the repo's `.claude/settings.json`: the hub forwards its hooks (`.claude/hooks/run-repo-hooks.sh`): `own_folders.py` (per-task folder ownership via `.task-folders`), `telemetry-classification-reminder.sh`, `comment-narration-reminder.sh`. The hub re-applies the repo's secret and `project.pbxproj` deny rules in its own `settings.json`.
- `AGENTS.md` § Agents Without a Human in the Loop applies when no developer can answer mid-task.
- The agent bridge (`docs/agent-bridge.md`) drives the running app on internal builds; bridge actions set up state, they are not proof of a tap.

## Smoke-test recipes

- **Mock:** Mockoon kiosk environment from the Mockoon repo (`npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002`); Android emulator `http://10.0.2.2:3002/v1`, iPad simulator `http://localhost:3002/v1`; physical Android device: `adb reverse tcp:3002 tcp:3002`.
- **No-code levers (Batch A):** DevOptions → Custom Headers sets the `X-ISN-App-Version` suffix (`+mock-<scenario>`, e.g. `+mock-fast-timers`), plus the account blob, location and body values in `docs/kiosk-levers.md` (Mockoon repo); DevOptions environment and flag overrides; deep link `isnkiosk://open?target=<name>&location=northGate|refinery` (internal builds); rotation; airplane mode. Fault injection without touching STG: `figma-flow-parity`'s `fault_proxy.py`.
- **Code recipes (Batches B+):** hub convention. Return a fixed `ApiResult` (empty success or an error) from the one service method involved, or build the State directly in a preview; never touch DI, navigation tables or generated services for a smoke setup.
- **Marker:** every temporary line ends with `// SMOKE-TEST-SETUP` (Kotlin and Swift). Leftover check: `rg -n "SMOKE-TEST-SETUP" shared composeApp iosApp`.
- **Devices:** a tablet AVD and an iPad simulator only (`create-emulator`); screenshots `adb exec-out screencap -p > <file>` and `xcrun simctl io booted screenshot <file>`, in landscape, same step and mock data on both.
- **Install:** Android `ANDROID_SERIAL=<serial> ./gradlew :composeApp:installInternalDebug`; iPad simulator `scripts/review-pr-ios-install.sh <udid>`, run from the app checkout (repo `docs/review-pr-verify.md`; its mock section is drift, see `docs/engineering/sources-of-truth.md`).
- **Variants:** Android `internalDebug`, iOS `Debug`, both on MOCK.

## Out-of-code checklist

| Changed path | Action outside the code |
|---|---|
| `LocalFeatureFlags`, a new flag key | Create/align the key in Firebase Remote Config (`vmskiosk-dev`, `vmskiosk-prod`); `docs/feature-flags.md` |
| `composeApp/src/*/google-services.json`, `iosApp/iosApp/Firebase/*/GoogleService-Info.plist` | Firebase project change (never read or printed by the hub); keep the `productionSecurity` copy in sync (`docs/ci.md#nowsecure`) |
| `AndroidManifest.xml` permissions, `Info.plist` keys | Flag for release review |
| `shared/secrets/*.properties` keys | Pipeline variables on CI; never committed |
| `azure-pipelines*.yml` | Out of scope for the hub; flag for the repo owners |
| Dependencies (`*.gradle.kts`, version catalog) | All four lockfiles regenerated and committed in the same PR |
| `isn.versionName` | `:shared:syncIosVersion`, commit both files (release only) |
| New or changed endpoint | Matching contract + Mockoon route and lever (`mockoon` lane) |
| Agent bridge / DevOptions code | `verifyAgentBridgeStripped` for release variants |

## Open questions

- `AGENTS.md` says landscape only; `native-ux.md` §5 says portrait must fill. The hub follows `AGENTS.md` ([ADR-0002](../hub/adr/hub-adr-0002-tablet-orientation.md), Accepted); native-ux §5 awaits a repo work item.
- The repo's `create-pr` still names `ISN.Mobile` and defaults the base to `master` (drift row in `docs/engineering/sources-of-truth.md`).
- `docs/feature-flags.md` still lists ISN.Mobile flags.
- The repo has its own `Spec-Driven-Development` agent; it overlaps with this hub's flow.
- Base branch for the `wrapper` lane: `integrationBranch` is `native`, but the wrapper ships from `master` (protected). Until decided, a work item that names `wrapper` asks the user for the base before any branch is created.
- No scripted smoke demo exists yet for the kiosk screens (`AGENTS.md` § Release Checklist 4b).
