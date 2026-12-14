# Inactivity timeout

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (`b3b9fcaa`), 2026-12-10.
> **Status:** Implemented on both platforms (watcher, warning, return to Home, course suspension, tests). All timer values come from the session policy. The contract's "report the timeout to the BFF" call is **not implemented**.
> Strings: [`docs/translations/inactivity-timeout.xlsx`](../../translations/inactivity-timeout.xlsx) (5 strings)

Path shorthand: `shared/…` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `composeApp/…` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`, `iosApp/…` = `iosApp/iosApp/Screens/`.

## Purpose

The kiosk is a shared tablet at an entrance. When a visitor walks away in the middle of a flow, the screen must not keep showing their name, email or phone for the next person. After a period of inactivity the app asks "Are you still there?", and if nobody answers it cancels the flow and returns to Home with the partial input discarded.

## Screens and where they live

| Screen | Shared logic (`shared/…`) | Android (`composeApp/…`) | iPad (`iosApp/…`) |
|---|---|---|---|
| Watcher + warning ("Are you still there?") | `session/inactivity/` (`SessionInactivityViewModel`, `SessionInactivityTargets`, `SessionInactivityState`) | `session/inactivity/` (`SessionInactivityHost`, `ObserveVisitorActivity`, `components/SessionInactivityDialog`) | `Session/Inactivity/` (`SessionInactivityHost`, `SessionInactivityWarningWindow`, `SessionInactivityTouchRecognizer`, `Views/SessionInactivityAlert`) |
| Session policy that carries the timers | `session/core/KioskSessionModels.kt` (`KioskSessionPolicy`) | — | — |
| Course suspension flag | `session/core/KioskSession.kt` (`isCourseWebViewOpen`), raised by `requirements/course/RequirementsCourseViewModel.kt` | — | — |

One watcher exists per Main flow, around every screen.

## User journey

1. The visitor is on a **watched** screen: a step of Check In, Check Out, Register, or the ISN Contractor flow (scan, ISN ID lookup, gate, terms, QuickCheck screen), or Custom Requirements, Acknowledgement, Photo, or the Scanner.
2. No touch, key or keyboard edit for `policy.inactivityWarningSeconds` (90 s in the mock; the app has no default of its own).
3. The warning appears: **"Are you still there?"** — "It looks like you've stepped away." and "To protect visitor privacy, this session will end in N seconds and return to the welcome screen." (one / other plural forms). It counts down one second at a time from `policy.inactivityCountdownSeconds` (30 s in the mock).
4. The visitor can answer **"Yes, I'm Still Here"** (the warning closes, idle time starts over) or **"Go Home"** (leaves at once). A tap outside the warning or the system Back also counts as "still here" (Android dialog; the iPad host passes its dismiss to the same `Dismissed` action, `SessionInactivityHost.swift:67`).
5. If the countdown reaches 0, or on Go Home: the Register draft and any unread scan are cleared and the app pops to **Home**. The location and the signed-in account stay.
6. Any navigation to a new screen counts as activity: it closes a warning and restarts the idle time.

## Business rules

- **Where it runs:** only inside flows. Never on Landing, SSO, account, Session open, Location select, Home, the three success screens (check-in, check-out, registration) or the Course screen. The table is exhaustive per `NavTarget`, so a new screen must be classified. ^[code: `SessionInactivityTargets.kt`]
- **Values are never constants.** Warning and countdown seconds are read from `KioskSession.policy`; the watcher does nothing until the session is open and both are greater than 0. **There is no in-app fallback:** with no policy, or a 0 in either value, the watcher is off (and confirmation dialogs never auto-close). The session ending (policy null) stops the watcher; a new policy from the heartbeat applies at once. ^[code: `SessionInactivityState.kt:23-28`, `SessionInactivityViewModel.kt:43-48,95`] Mock values: 90 s warning, 30 s countdown (3600 s heartbeat, 30 s confirmation); `+mock-fast-timers` gives 5 s / 5 s / 5 s. ^[code: `SessionInactivityState.isWatching`; mock: `docs/kiosk-levers.md`, `VmsKiosk_v1.yaml` `SessionPolicy`]
- **What resets the idle time:** every touch and every key on the window, edits from the on-screen keyboard (Android intercepts the input connection; iPad's recogniser also reports hardware key presses), and every destination change. The warning itself ignores background activity: only its own buttons answer it. A timer firing is not activity. ^[code: `SessionInactivityAction.UserActivity`, `ObserveVisitorActivity.kt`, `SessionInactivityTouchRecognizer.swift`]
- **Course suspension:** while `KioskSession.isCourseWebViewOpen` is true the watcher is off (loading state through the course's post-completion delay), and the Course screen is also unwatched before the flag goes up: a course card left open before Launch never times out (only its exit and Empower dialogs auto-close). A fresh idle period starts when the course closes. ^[code: `SessionInactivityState`, `RequirementsCourseViewModel.kt:99,166,270`; web: ace PBI 393701]
- **What is discarded on timeout:** the Register draft (`RegisterDraftStore.clear()`) and the unread scan result (`ScanResultRelay.clear()`); each screen's own ViewModel is destroyed by the pop to Home. Go Home with no warning showing is ignored. **Not cleared:** the Check In custom values (`CheckInCustomRequirementsStore`), which survive until the next visit's values replace them (see [check-in](check-in.md)). ^[code: `SessionInactivityViewModel.kt:124-132`; other state dies with the ViewModels ^[inferred]]
- **What is kept:** the signed-in session, account, policy and location, so the next visitor starts a fresh flow at Home. ^[code: KDoc "the location is kept"]
- **Timers use the ViewModel timer helper** (`startTimer`), never `scope.launch { delay() }`, per the repo's MVI rule. ^[code; AGENTS.md "MVI"]
- **Related timer, not owned here:** `confirmationInactivitySeconds` (30 s in the mock, "idle time on a confirmation modal before it auto-closes") is read by the Check In search, requirements and review ViewModels and the contractor lookup, and referenced by both completion screens' ViewModels. See [check-in](check-in.md) and [check-out](check-out.md).
- **Not the session timeout:** the app's `SessionTimeoutManager` idle and absolute bounds are off for the kiosk (credential bound 30 days, see [sign-in-and-session](sign-in-and-session.md)). A screen view counts as activity for that manager, not for this watcher. ^[code: `auth/session/SessionTimeouts.kt:52-59`, `analytics/SessionActivityAnalyticsProvider.kt:15-33`]
- **Web precedent:** same model and values in the web kiosk (inactivity after 90 s, 30 s countdown, suspended while a course is open, partial data discarded, tap/typing resets). ^[web: ace PBIs 379123, 393701, 379119; `docs/product/web-kiosk-reference.md`] Figma's "2 minutes" note is outdated (ADR-0001).

## State, actions and effects

| Item | Detail |
|---|---|
| State | `policy`, `isDestinationWatched`, `isCourseOpen`, `secondsLeft` (null while no warning); derived `isWarningVisible`, `isWatching` |
| Actions | `DestinationShown(isWatched)`, `UserActivity`, `StillHereTapped`, `Dismissed`, `GoHomeTapped` |
| Effects | none (the warning is state); going home is `NavCommand.PopTo(Home)` |
| Telemetry | `UserActivity` and `DestinationShown` are `None` (too frequent for the breadcrumb window); the three answers are breadcrumbs. No analytics event. ^[code: `telemetry()` in the ViewModel] |

## Backend calls

| Call | Shared service | When | Mock lever |
|---|---|---|---|
| none | — | — | `+mock-fast-timers` on `GET /sessions/current` shortens the timers for QA |
| `POST /visits/{visitId}/inactivity-timeouts` (contract only) | **not in `VisitsApiService`** (register / get / check in / check out only) | should fire once per timeout when a visit is selected on Check In search, requirements or review, after the countdown and before going home | `55555555-0000-4000-8000-000000000404` → 404 |

## Tablet and kiosk behaviour

- **Visitor data lifetime** is the reason the feature exists: input is discarded on timeout and never carried to the next visitor.
- **Keyboard and sheets:** on iPad the warning lives in a window of its own above the flow so it can show over a sheet, an alert and the keyboard; it closes every sheet and alert before popping to Home (SwiftUI would leave an alert over Home). Android reports activity from dialog and sheet windows through `reportVisitorActivity` on watched screens. ^[code: `SessionInactivityWarningWindow.swift`, `ObserveVisitorActivity.kt` KDoc]
- **Orientation:** the dialog is a centred modal on both; portrait is not specially handled (ADR-0002).
- **Blocking update wall (iPad only):** the iPad flow tracks whether the "Update Required" wall is up (`SessionInactivityUpdateWall`, latched for the process) and does not show the warning while it is; leaving the flow then skips dismissing the flow's modals but still pops to Home. ^[code: `iosApp/…/Session/Inactivity/SessionInactivityHost.swift:54-74`, `SessionInactivityUpdateWall.swift:3-17`] Android has no such check (`composeApp/…/session/inactivity/SessionInactivityHost.kt`); whether its dialog can draw over the wall was not determined.
- **Keyboard:** hidden and focus cleared when the warning shows, on both platforms. ^[code: `composeApp/…/session/inactivity/SessionInactivityHost.kt:55-64`, `iosApp/…/Session/Inactivity/SessionInactivityHost.swift:43-47`]
- **Camera/scanner:** the scanner screens are watched; a stalled scan returns Home like any other flow screen.

## Android vs iPad

- **Dismissal.** Android's dialog treats a scrim tap and system Back as "still here". The iPad warning is a system alert with its two buttons, and its host also routes a dismiss to `Dismissed` (= "still here"); when iOS triggers that dismiss was not determined. *Platform convention* (alert vs dialog); both end with the visitor staying. ^[code: `SessionInactivityDialog.kt`, `SessionInactivityAlert.swift`, `SessionInactivityHost.swift:67`]
- **Update wall.** Only the iPad suppresses the warning under the "Update Required" wall (see above). *Finding (low).*
- **Message layout.** A system alert shows one text block, so the iPad merges "It looks like you've stepped away." and the countdown sentence into one string; Android shows them as two paragraphs. *Platform convention.*
- **Activity capture.** Android listens in Compose plus the IME connection; iPad adds a recogniser on the window (so touches in sheets and alerts count) and hardware keys. Same effect, different mechanism.
- **Strings:** all 5 strings are identical on both platforms (no parity findings).

## Test ids and tests

- `SessionInactivityTestTags` (dialog, message, countdown) with `SessionInactivityTestTagsTest`.
- Shared: `SessionInactivityViewModelTest`, `SessionInactivityStateTest`, `SessionInactivityTargetsTest`, `SessionInactivityModuleTest`.
- Android: none under `ui/session/inactivity` was found in the test tree. iPad: `SessionInactivityHostTests`, `SessionInactivityAlertTests`, `SessionInactivityActivityProbeTests`, `SessionInactivityRoutesTests`, `SessionInactivityFlowFixture`.
- Not covered by anything found: the app going to the background mid-warning, and an end-to-end run on a device against `+mock-fast-timers`.

## Gaps and open questions

- **The timeout is not reported to the BFF.** The contract (`post-visit-inactivity-timeouts`) says the app sends it once per timeout for the selected visit, ignoring failures, and the web kiosk sends the same report; the BFF maps it to `POST /visits/check-ins/inactivity-timeouts`. Native has no service method or call. If the host notification for an abandoned red-scan check-in (ace PBIs 379651 and 410343) rides on that report, it will not fire from the native app. The generated services may predate that contract operation: regenerate and wire it. ^[code vs contract: `VisitsApiService.kt`, `VmsKiosk_v1.yaml:1105-1120`]
- **Android has no UI test for the watcher** (iPad has four). Not verified whether the shared tests cover the activity capture.
- **Background/foreground:** behaviour when the OS suspends the app mid-flow (count the elapsed time as inactivity, or restart) was not found in the code; the web spec left it undefined too. The idle and countdown timers run on coroutine delays, which likely do not advance while the device sleeps (as the Home clock's KDoc notes) ^[inferred]. ^[web: ace PBI 379123 edge cases]
- **Course card before Launch has no timeout** (Course is never watched). Decide whether the card should be watched until the web view opens. ^[code: `SessionInactivityTargets.kt:26`]
- **Confirmation timer** and success-screen auto-return are specified as "30 s" in the web kiosk (PBI 379119) and `confirmationInactivitySeconds` here; the mock default is 30 s. Whether a tap on a success screen resets it is not defined in the contract.
- **Open modal or keyboard as activity:** the web spec asked that an open modal or keyboard must not keep the timer alive. Native resets only on real touches, keys and edits (not on a modal merely being open) ^[inferred], but typing in an open field legitimately resets the timer.
- **Dead strings:** none in this feature's table.
