# Check in

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (b3b9fcaa), 2026-12-10.
> **Status:** Implemented — search, requirements, review and success exist in `shared/`, Compose and SwiftUI and are
> unit-tested; runs against the Mockoon kiosk mock only (the repo has no kiosk APIM/Auth0 path yet, `AGENTS.md`).
> The contractor branch hands off to other features (`contractor-check-in`, `quickcheck-requirements`).
> Strings: [`docs/translations/check-in.xlsx`](../../translations/check-in.xlsx) (111 strings)

Path shorthand: `S/` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `A/` =
`composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`, `I/` = `iosApp/iosApp/Screens/`.

## Purpose

A visitor who already has a visit today (or is in the directory) finds themselves by name or company, clears any
outstanding requirements, confirms a summary and is checked in, with the host notified. The same entry also routes
walk-ins to registration and ISN contractors to the badge flow, so one search serves every returning visitor.

## Screens and where they live

| Screen | Shared logic (`S/…`) | Android (`A/…`) | iPad (`I/…`) |
|---|---|---|---|
| Flow container (stepper *Search → Requirements → Review*, Back, Cancel, language) | `navigation/flow/CheckInFlow.kt`, `checkin/CheckinVisitStep.kt` (used by Android only) | `checkin/flow/CheckinFlowHost.kt`, `CheckinFlowActions.kt`, `CheckinFlowCopy.kt` | `Checkin/Flow/CheckinFlowHost.swift`, `CheckinFlowChrome.swift`, `CheckinFlowLabels.swift`, `CheckinVisitModel.swift` (the iPad's own Swift copy of `CheckinVisitStep`) |
| Search | `checkin/search/`, `checkin/routing/` | `checkin/search/CheckinSearchStep.kt`, `CheckinSearchContent.kt` | `Checkin/Search/CheckinSearchStep.swift`, `CheckinSearchView.swift` |
| Requirements | `checkin/requirements/` | `checkin/requirements/CheckinRequirementsStep.kt`, `CheckinRequirementsContent.kt` | `Checkin/Requirements/CheckinRequirementsStep.swift`, `CheckinRequirementsView.swift` |
| Review | `checkin/review/` | `checkin/review/CheckinReviewStep.kt`, `CheckinReviewContent.kt` | `Checkin/Review/CheckinReviewStep.swift`, `CheckinReviewView.swift` |
| Success (outside the flow, a push) | `checkin/success/` | `checkin/success/CheckinSuccessScreen.kt` | `Checkin/Success/CheckinSuccessView.swift` |

Success is not a step of the flow: a 200 replaces the whole flow with it (`To(CheckInSuccess, popUpTo = Home)`), so
Back or a late Cancel can never return to a Submit button. ^[code: `S/checkin/review/CheckinReviewViewModel.kt`]

## User journey

1. **Home → Check In.** The flow opens on the Search step; Registration opens it on the Requirements step once the
   visit exists. ^[code: `A/checkin/flow/CheckinFlowHost.kt` doc]
2. **Search.** Nothing is listed until the visitor has typed **3 characters** (trimmed); under that the screen shows
   "Search term must be at least 3 characters". A 500 ms pause in typing, the keyboard's Search key or Refresh runs page
   1 of `GET /check-ins/candidates` for the session's location; with no session location the search shows the failed
   state and makes no call. A different term drops the selection (defect 359208).
   ^[code: `A/kit/searchlist/KioskSearchRules.kt:13`, `iosApp/iosApp/DesignSystem/SearchList/KioskSearchRules.swift:9`, `S/checkin/search/CheckinSearchViewModel.kt:124-131`]
3. **Results**, grouped **Today's Visits** (tile shows "Visit Time: {time}" and an Outstanding / Complete / Waived
   pill) then **All Visitors** (row label "Select to register for today's visit", or "Check In as ISN Contractor").
   "Load more" pages the list. Failures: a failed first page replaces the list with "Failed to load, please refresh."
   and Refresh; a failed next page keeps the rows and shows "More visitors could not be loaded." with Retry. No match:
   "No Results Found" / "There are no visitors that match your search." and **Register a New Visit**.
4. **Select one tile** (single selection) and tap **Next**. Shortcuts under the field: **Not Scheduled? Register Here**
   (→ Register) and **ISN Contractor Scan In** (→ contractor scan).
5. **Routing on Next** (feature 342339):

   | Tile | ISN contractor? | Next screen |
   |---|---|---|
   | Scheduled visit | no | Requirements for that visit |
   | Scheduled visit | yes | Contractor gate (as if they had scanned their ISN ID) |
   | Directory visitor | no | Register, pre-filled with the visitor |
   | Directory visitor | yes | Contractor gate |

6. **Requirements.** The step reads `GET /visits/{id}` and applies the first matching rule:

   | The visit is… | The step does |
   |---|---|
   | an ISN contractor visit (uses QuickCheck) | on the first read, replaces the flow with the QuickCheck screen; this list is never shown |
   | already checked in | banner "Already checked in at {time}." and **Return to Home** |
   | green or green-waived and has no custom inputs | **checks in automatically** ("Checking you in"), skipping Review |
   | anything else | shows the rows, outstanding first, and the custom input fields |

   Row buttons open the requirement's own screen: **View Document** (acknowledgement), **Watch Video** (course),
   **Add Photo**. Banner: "All requirements are complete. Continue to review." or "Does Not Meet {client} Completion
   Requirements or No Data Available" with Refresh Page. **Next** is enabled when the server says the visit is met,
   or when custom fields are all that is left and each validates. ^[code: `S/checkin/requirements/CheckinRequirementsArrival.kt`, `CheckinRequirementsState.kt`]
7. **Review.** Summary (visitor, company, location, host, visit time, purpose, requirements status, custom values)
   read again on every appearance; **Check In** sends `POST /visits/{id}/check-in` with the custom values (typed
   values first, then the values the server already holds for any other custom requirement). Review does **not**
   re-validate the custom values, and if the visit read fails it shows a banner but keeps **Check In** enabled: the
   server decides. ^[code: `S/checkin/review/CheckinReviewState.kt:12-13,27`, `CheckinReviewCustomRequirements.kt:10-22`]
8. **Success.** "You are now checked in" with "Your host has been notified of your arrival and will meet you
   shortly." and Name / Company / Checked in / Host / Location. **Done** or 30 s returns Home.

**Check-in errors** (same mapping on Review and on the automatic check-in) ^[code: `S/checkin/review/CheckinReviewErrorMapping.kt`]:

| Answer | What the visitor sees |
|---|---|
| 409 `requirements_not_met` | stays; "Requirements changed since the last read. Please complete them and try again."; the visit is read again |
| 409 `contractor_is_suspended` | modal "Check-in not available", only way out is **Return to Home** |
| 409 `visit_already_checked_in` | "This visit is already checked in. Returning home." then Home after 3 s; **but** after an earlier ambiguous failure it is treated as success, because that call may have checked the visit in |
| 404 (`visit_not_found` or no code) | "We could not find this visit. Returning home." then Home after 3 s |
| 500, no network, an unmapped code | "Failed to check in, please try again." — stays, the visitor can retry |

A failed check-in never reaches the success screen: success only follows a 200 (or the already-checked-in case above,
which re-reads the visit first). ^[code: `S/checkin/review/CheckinReviewViewModel.kt` `succeed`/`fail`]

## Business rules

- Search starts at 3 characters, empty query lists nobody, no on-appear list ^[code: `S/checkin/search/CheckinSearchRule.kt`] (AI Day ruling 2026-10-16, overrides `requirements.md` §6.1; same as web `MIN_SEARCH_TERM_LENGTH`).
- Single selection; selection is always one of the listed rows; a new search clears it. ^[code: `CheckinSearchState.kt`]
- Routing is decided in one place, `CheckInRouting`, which also decides each tile's section and label, so a tile and
  Next cannot disagree. Unknown `kind` falls back on whether a `visit` exists; a contractor without a link opens the
  gate by ISN ID, or the scan screen. ^[code: `S/checkin/routing/CheckInRouting.kt`]
- Requirements status is never computed on the device except custom fields: a value is valid with **at least 2
  characters** after trimming **and** a match for the location's allowlist regex (a blank or uncompilable pattern
  applies no regex). There is no maximum length. ^[code: `S/requirements/custom/CustomRequirementField.kt:24-31`, `CustomRequirementAllowlist.kt:15-33`]
- Auto check-in runs at most once per step, on arrival or after the last requirement completes; a failure leaves the
  rows on screen with Next to Review so the visitor retries there. ^[code: `CheckinRequirementsViewModel.kt`]
- Timers: the cancel-confirmation modal closes itself after `confirmationInactivitySeconds` from the session
  `policy` ^[code: `CheckinSearchViewModel.kt` `showCancelConfirm`]; the success screen returns Home after a
  **hard-coded 30 s** (`HOME_DELAY`, "not the policy's confirmation timer"); Review's "Returning home" delay is a
  hard-coded 3 s. ^[code: `CheckinSuccessViewModel.kt`, `CheckinReviewViewModel.RETURN_HOME_DELAY`]
- Visitor data lifetime: custom values live in memory in `CheckInCustomRequirementsStore` for one visit at a time.
  They are cleared on Cancel (Requirements and Review), on Review's Return Home and on success, but **not** on
  Requirements' Return Home, on the automatic check-in's 3 s auto-Home, on the inactivity timeout or on sign-out (the
  store has no session-end hook): they stay until the next visit replaces them. `CheckinVisitStep` (Android) and its
  Swift copy `CheckinVisitModel` (iPad) end the earlier visit's ViewModel (running call, timer) when another visit is
  chosen; the success/receipt relay is dropped when the session ends. State fields carrying personal data are
  `@Redacted`. ^[code: `S/checkin/requirements/CheckinRequirementsViewModel.kt:100,192`, `S/session/inactivity/SessionInactivityViewModel.kt:129-130`, `CheckInCustomRequirementsStore.kt`, `CheckinVisitStep.kt`, `CheckinSuccessRelay.kt`]
- `platformOrigin` is set by the BFF, not sent by the app. ^[code: `S/services/VisitsApiService.kt` doc]
- No feature flag is read by these ViewModels (constructor dependencies are API services, session, stores, telemetry).

## State, actions and effects

| Step | State (what matters) | Actions | Navigation out |
|---|---|---|---|
| Search | `query`, `searchTerm`, `status` (Idle/Loading/Loaded/Failed/Appending/AppendFailed), `candidates`, paging, `selectedRowId`, `showCancelConfirm` | `QueryChanged`, `SearchRequested`, `LoadMoreRequested`, `CandidateTapped`, `NextTapped`, `RegisterTapped`, `ContractorScanTapped`, `BackTapped`, `Cancel*` | `To(next)` per routing; `PopTo(Home)` |
| Requirements | `load`, `visit` (rows, custom fields), `customValues`, `autoCheckIn` (Submitting/Failed/Leaving), `checkInError`, `isCancelConfirmShown` | `Appeared`, `RefreshTapped`, `RowActionTapped`, `CustomValueChanged`, `NextTapped`, `StepTapped`, `Cancel*`, `ReturnHomeTapped` | Review, requirement screens, QuickCheck, success, Home |
| Review | `summary`, `phase` (Loading/Idle/Submitting/Completed), `error`, custom rows | `Appeared`, `CheckInTapped`, `BackTapped`, `Cancel*`, `ReturnHomeTapped` | success, Home |
| Success | `details` | `DoneTapped` | Home |

Steps have no one-shot effects; every exit is a `NavCommand`. Telemetry: typing and custom values are `None`, every
other action a breadcrumb. ^[code: each `*ViewModel.kt` `telemetry()`]

## Backend calls

| Call | Shared service | When | Mock lever (`Mockoon/docs/kiosk-levers.md`) |
|---|---|---|---|
| `GET /check-ins/candidates` | `CheckInOutApiService.getCheckInCandidates` | search, load more | default (Jane scheduled, Marcus ISN contractor, Priya and Dana directory); `search_term=Jane` one visit, `None` empty, `Fail` 500; `page_number=2` |
| `GET /visits/{id}` | `VisitsApiService.getVisit` | Requirements, Review, re-reads | visit `…0001` green (auto check-in), `…0005` photo + custom outstanding, `…0003` already checked in |
| `GET /visitors/{id}/profile-image` | `VisitorsApiService` | Requirements header photo | 404 shows initials |
| `POST /visits/{id}/check-in` | `VisitsApiService.checkIn` | Review, automatic check-in | `…0001/0002/0005` 200; `…0004` 409 not met; `…0003` 409 already; `…0016` 500; contractor `…7003` 409 suspended |

## Tablet and kiosk behaviour

- All three steps render inside the kit's flow container, so the bar and stepper stay put while content slides;
  while a step's work runs its loader covers the flow and the chrome is disabled. ^[code: both `CheckinFlowHost`]
- Keyboard: the Android search hides it before dialogs (`RememberHideKeyboard`); the iPad search has keyboard tests
  (`CheckinSearchKeyboardTests`, `CheckinSearchKeyboardLayoutTests`) but no separate keyboard helper like check-out's.
  Gherkin "Actions stay visible with the on-screen keyboard up" is `@not-verified @native-change`: not proven here.
- Idle: the in-flow "Are you still there?" watcher belongs to `inactivity-timeout`; this feature only adds its own
  self-closing cancel modal.
- Portrait: previews exist at both sizes for some screens, but portrait behaviour of these steps was not checked
  end to end here (see ADR-0002).

## Android vs iPad

| Aspect | Android | iPad | Verdict |
|---|---|---|---|
| Cancel dialogs | kit dialog with a "×" (content descriptions `cancel_close`, `close` on Search, Requirements, Review) | native `.alert`, no close glyph | *platform convention* — explains the 4 Android-only `close`/`cancel_close` strings |
| Flow Back / Cancel labels | `flow_back`, `flow_cancel` in the check-in table | taken from `General.actionBack` / `actionCancel` in the kit scaffold | same visible text "Back"/"Cancel"; structural duplication, explains the 2 Android-only strings |
| Flow title | `checkin_search_flow_title` | `CheckinSearch.flowTitle` | same text "Check In" |
| `flowTitle` in Requirements and Review catalogs (iOS only) | — | **0 references** in Swift | *finding*: dead strings |
| Back from the first step | `BackTapped` asks the cancel question | same; plus the edge swipe is the flow's one step back (`SwipeBackEnabler`) | *platform convention* |
| Language item | shown, inert | shown, inert | same |

String parity for this feature: 104 of 111 identical on both platforms, 0 differ, 5 Android-only, 2 iOS-only — all
seven explained above. ^[code: `docs/translations/check-in.xlsx`]

## Test ids and tests

- Ids: `checkInFlow`; `checkinSearch` (`.title .intro .registerShortcut .scanShortcut .list .registerNewVisit .next
  .cancelDialog`, in shared `CheckinSearchTestTags`); `checkinSuccess.*` (shared); `checkinRequirements.*`
  (`root title subtitle header banner loadError loader empty next returnHome cancelModal checkInError custom`) and
  `checkinReview` live in **platform-local** objects (Android `internal object`, a Swift twin on iPad), not in `shared/`,
  so the two copies are kept in sync by hand.
- Tests (counts cover check-in **and** check-out together): `shared/commonTest/…/checkin/**` 40 files / ~332 test
  annotations (view models, rules, routing, auto check-in, redaction, wiring); Android unit tests 5 files / ~20 (no
  `androidTest` folder, so no instrumented Compose UI tests); iPad 24 files / ~127 (hosts, views, keyboard layout,
  dialog pacing).
- Not covered: end-to-end taps on a tablet (done by hand, `native-ux.md` §6); portrait layout; the real BFF.

## Gaps and open questions

- **Search is one call, Figma/web describe two.** Native uses a single paged `GET /check-ins/candidates` and groups
  rows by the server's `kind`; Figma notes "Today's Visits and All Visitors are separate calls that fail
  independently, each with its own error placeholder". Native has one `status`, so a failure hides both sections.
  "No duplicates" rests on the BFF: the client only de-duplicates by row id (`visit:{id}` vs `visitor:{id}`).
- **No "I Agree" step.** The web check-in has a mandatory Terms step first (ace business rules §3.3). The native flow is
  Search → Requirements → Review; the `AgreementStep` kit component has a check-in variant but is wired only to the
  contractor terms screen. Confirm that dropping it is intended.
- **Auto check-in is implemented and skips Review** (web PBI 379126, draft there; Gherkin "Automatic check-in when
  everything is green" is `@not-verified`). `requirements.md` §6.2 still says a green visit goes to Review.
- **Inactivity report missing.** The contract and Mockoon describe `POST /visits/{id}/inactivity-timeouts` sent when
  the countdown ends with a visit selected, and Gherkin "An inactivity timeout reports the selected visit" is
  `@verified-web`; the app never calls it (no reference in `shared/`, `composeApp/`, `iosApp/`).
- **Success auto-return is a 30 s constant, not from `policy`**, which ADR-0001 proposes (open question there).
- **Unmapped 409s.** The mock serves `contractor_visibility_blocked` and `contractor_subscription_expired` on
  check-in for contractor walk-ins; `KioskErrorCode` has neither, so Review/Requirements would show the generic
  "Failed to check in".
- **Custom requirements** go in the check-in call itself, not in a separate `PUT …/custom-requirements/values` before
  it as the web does.
- **Flagged visitors:** `isFlagged` is in the model but unused; host notification is suppressed server-side
  (`requirements.md`, PR 65478), the app sends nothing.
- **Directory visitor already checked in** (returning-visitor.feature, `@not-verified @ruling-needed`): routing has no
  case for it; only a *visit* already checked in is handled (banner + Return to Home).
- **Automatic check-in that timed out, then a retry on Review.** The Requirements step does not remember that its
  call may have landed (Review's `mayHaveLanded` is set only by Review's own generic failure). If the automatic
  check-in times out but went through, Review's retry gets 409 `visit_already_checked_in` and shows "already checked
  in, returning home" instead of Success. No test covers it. ^[code: `S/checkin/review/CheckinReviewViewModel.kt:52,151`]
- **Custom values outlive the flow** on Return Home, inactivity and sign-out (see Business rules): a typed value such
  as a licence plate stays in memory until the next visit. Visitor-data-lifetime finding.
- **Cancel-modal timer with a policy value of 0:** Search, Requirements and Review start it with no `> 0` guard, so a 0
  would close the modal at once ^[inferred]; Course and Register success do guard. ^[code: `CheckinSearchViewModel.kt:151`, `CheckinRequirementsViewModel.kt:110`, `CheckinReviewViewModel.kt:69`]
- Not verified: behaviour against the real BFF, portrait layout, whether web "today's range in the location's time
  zone" is enforced by the BFF (the client trusts the candidates response).

Gherkin: `prescheduled-check-in.feature` (find today's visit, nothing outstanding, outstanding requirements,
completed stay completed — `@verified-web`; automatic check-in, check-in errors — `@not-verified`),
`returning-visitor.feature` (3-character start, find, new search clears — `@verified-web`; locked-details
registration `@ruling-needed`), `shared-flow.feature` (cancel a check-in with outstanding requirements, completion
screens return home, Done returns home — `@verified-web`).
