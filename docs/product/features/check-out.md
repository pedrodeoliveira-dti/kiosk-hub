# Check out

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (b3b9fcaa), 2026-12-10.
> **Status:** Implemented — multi-select search, confirmation, check-out and receipt screen exist in `shared/`,
> Compose and SwiftUI and are unit-tested; runs against the Mockoon kiosk mock only. **It checks out one visit per
> call, not with the contract's batch `POST /check-outs`** (see Gaps).
> Strings: [`docs/translations/check-out.xlsx`](../../translations/check-out.xlsx) (35 strings)

Path shorthand: `S/` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `A/` =
`composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`, `I/` = `iosApp/iosApp/Screens/`.

## Purpose

A visitor who is on site finds their checked-in visit, ticks it (or a whole crew's visits), confirms, and ends the
visit, so the site's headcount is right and the visit shows as checked out in the portal.

## Screens and where they live

| Screen | Shared logic (`S/…`) | Android (`A/…`) | iPad (`I/…`) |
|---|---|---|---|
| Check Out (search, select, confirm, cancel) | `checkin/checkout/` | `checkin/checkout/CheckinCheckoutScreen.kt`, `CheckinCheckoutHost.kt`, `components/` | `Checkin/Checkout/CheckinCheckoutView.swift`, `CheckinCheckoutHost.swift`, `Views/` |
| Check Out Complete | `checkin/checkoutsuccess/` | `checkin/checkoutsuccess/CheckinCheckoutSuccessScreen.kt` | `Checkin/CheckoutSuccess/CheckinCheckoutSuccessView.swift` |

Unlike check-in, Check Out has **no flow container and no stepper**: it is one screen whose bar follows the shared
first-step rule (`KioskFlow.showsBack`): it offers exactly one way out, Back or Cancel, and either (and the system
back, and the iPad edge swipe) asks the cancel question. ^[code: `S/checkin/checkout/CheckinCheckoutChrome.kt`]

## User journey

1. **Home → Check Out.** Search field "Search by name or company"; nothing is listed until **3 characters**
   (trimmed), with the prompt "Search term must be at least 3 characters". A 500 ms pause in typing, the keyboard's
   Search key or Refresh runs page 1 of `GET /check-outs/candidates` for the session's location; with no session
   location the search shows the failed state and makes no call. ^[code: `A/kit/searchlist/KioskSearchRules.kt:13`, `S/checkin/checkout/CheckinCheckoutViewModel.kt:99-122`]
2. **Results** are the visits checked in at this location. Each tile shows name, company, **masked** email and phone
   ("{email} · {phone}") and "Checked in {time}" (the BFF's `localizedCheckedInAt`, already in the location's time
   zone), so two visits of the same person can be told apart. "Load more" pages the list. Failures: first page "Failed
   to load, please refresh." with Refresh; next page "More visitors could not be loaded." with Retry. No match: "No
   Results Found" / "There are no onsite visitors that match your search."
3. **Tick one or more** tiles (check boxes). A new search, or clearing below 3 characters, empties the selection; the
   selection is always a subset of what is listed.
4. **Check Out** (enabled with at least one tick) opens "Check Out?" — "Checking out ends the visit now for:" followed
   by the selected visitors — with **Check Out** / **Cancel**.
5. Confirming shows the loader "Checking out" over everything; every input is ignored until the calls answer.
6. The app sends **`POST /visits/{id}/check-out` once per ticked visit**, in list order, one after another, and
   **sends every call even after an earlier one has failed** ^[code: `S/checkin/checkout/CheckinCheckoutViewModel.kt:150-153`]. If **all** succeed, the first
   visit's receipt is published and the screen is replaced by **Check Out Complete** (`To(CheckOutSuccess, popUpTo =
   Home)`): "Thank you for visiting. Have a nice day!", "Checked in {time}", "Checked out {time}". **Done** or 30 s
   returns Home. ^[code: `S/checkin/checkout/CheckinCheckoutViewModel.kt` `checkOut`]
7. **If any call fails** the screen stays, nothing is published, a notice is kept on show and the search is read again
   with nothing selected:
   - any `409 visit_not_checked_in` wins: "A visitor you selected is no longer checked in. The list has been
     refreshed."
   - anything else (404, 500, no network): "Failed to check out, please try again."

   Visits whose call already succeeded **stay checked out** (no rollback), which is why the list is re-read.
   ^[code: `CheckinCheckoutOutcome.kt`]
8. **Cancel / Back** opens "Cancel Check Out?" — "Are you sure you wish to cancel checking out?" with **Keep Checking
   Out** and **Cancel Check Out**; the latter goes Home. Back while a dialog is open closes the dialog.

## Business rules

- Search starts at 3 characters, empty query lists nobody ^[code: `CheckinCheckoutSearchRule.kt`] (web `MIN_SEARCH_TERM_LENGTH`).
- **Multi-select is the decision**: the checked-out list takes any number of visits. ^[web: Gherkin "Check out several visits at once" `@verified-web` D13; repo `requirements.md` §14 Q12 default "multi-select"] The wiki and Figma's "one query / one person at a time" note is outdated for this point.
- A confirmation before anything is sent is a native addition (web checks out with one tap): Gherkin "Confirm before
  checking out" is `@not-verified @native-change`. ^[code: `CheckinCheckoutDialog.ConfirmCheckOut`]
- A new search clears the previous selection (defect 359208). ^[code: `CheckinCheckoutViewModel.onQueryChanged`]
- Check-in time is shown on every tile and in the confirmation (Android) so identical-looking visits differ
  (`@not-verified @native-change` D13).
- A crew shows **one** visitor on the receipt: the first visit sent, because the success screen has one name slot.
  ^[code: `CheckinCheckoutViewModel.publishReceipt`]
- Contact details are masked by the BFF (`maskedEmail`, `maskedPhoneNumber`); the app never sees the full values.
- Timers: success returns Home after a **hard-coded 30 s** (`HOME_DELAY`, "not the policy's confirmation timer").
  The cancel dialog here has **no** self-closing timer (check-in's modals have one).
  ^[code: `CheckinCheckoutSuccessViewModel.kt`]
- Visitor data lifetime: `CheckOutReceiptRelay` holds the receipt until the success screen consumes it once, and drops
  it when the session ends (sign-out or 401). State fields with personal data are `@Redacted`.
- `platformOrigin` is set by the BFF, not sent by the app. No feature flag is read by the ViewModel.

## State, actions and effects

State: `query`, `searchTerm`, `status` (Idle/Loading/Loaded/Failed/Appending/AppendFailed), `candidates`, paging,
`selectedVisitIds` (a set), `dialog` (None/ConfirmCheckOut/ConfirmCancel), `isCheckingOut`, `notice`
(NoLongerCheckedIn/Failed). Actions: `QueryChanged`, `SearchRequested`, `LoadMoreRequested`, `SelectionChanged`,
`CheckOutTapped`, `CheckOutConfirmed`, `DialogDismissed`, `CancelTapped`, `CancelConfirmed`, `BackTapped`. While
`isCheckingOut`, every action is ignored. Typing, searching and selecting are `None` telemetry; the rest breadcrumbs.
Exits: `To(CheckOutSuccess, popUpTo = Home)`, `PopTo(Home)`. The iPad host holds the pop until the alert has gone.

## Backend calls

| Call | Shared service | When | Mock lever (`Mockoon/docs/kiosk-levers.md`) |
|---|---|---|---|
| `GET /check-outs/candidates` | `CheckInOutApiService.getCheckOutCandidates` | search, load more, re-read after a failure | default Tom Baker + Omar Haddad; `search_term=Jane` Jane's stale visit `…0001`; `None` empty; `Fail` 500 |
| `POST /visits/{id}/check-out` | `VisitsApiService.checkOut` | once per ticked visit | `…0003`, `…0010` 200; `…0001` 409 `visit_not_checked_in`; other ids 404 |

## Tablet and kiosk behaviour

- Single screen with a list, an action bar ("Check Out") and kit loader; the iPad hides the keyboard before opening a
  dialog so it does not return when the alert closes (`CheckinCheckoutKeyboard.hide`), and sequences alerts through a
  pacer because an alert closed while opening, or opened while another closes, stays on screen
  (`CheckinCheckoutDialogPacer`, `KioskDialogPacing`).
- Previews exist in landscape (1194×834) and portrait (834×1194, `.portrait`) for the confirmation dialog on both
  platforms; the whole screen's portrait behaviour is not otherwise evidenced here (ADR-0002).
- Idle: Check Out **is** watched by the in-flow "Are you still there?" watcher (owned by `inactivity-timeout`); the
  success screen is not. ^[code: `S/session/inactivity/SessionInactivityTargets.kt:23-24,31`]
- Visitor data: the list shows other visitors' masked contact data on a shared screen by design of the BFF; nothing is
  persisted on the device.

## Android vs iPad

| Aspect | Android | iPad | Verdict |
|---|---|---|---|
| Confirmation content | kit modal listing a **person card** per visitor: name, company, masked contact, check-in time | alert whose message is plain text lines "{name}, {company}" (`confirmPerson`) | *platform convention* (an alert's message is plain text, per the code comment), but iPad omits contact and check-in time — confirm with design that the confirmation need not tell identical visits apart |
| `confirmPerson` string | not used | iOS-only string | explains the single parity finding (34 of 35 identical, 1 iOS-only) |
| Dialogs | kit modal | native `.alert` through the pacer | *platform convention* |
| Selection | check box row | `KioskSearchList` with `selectionMode: .multi` | same behaviour |
| Back / Cancel | one of the two, by the shared rule | same (`CheckinCheckoutView` uses both labels from the table) | same |

## Test ids and tests

- Ids (shared `CheckinCheckoutTestTags`): `checkOut.root`, `.topBar`, `.back`, `.cancel`, `.title`, `.intro`, `.list`,
  `.actionBar`, `.checkOut`, `.confirmDialog`, `.cancelDialog`, `.notice`, `.root.loader`; success (shared):
  `checkoutSuccess.root`, `.topBar`, `.icon`, `.title`, `.message`, `.visitor`, `.done`.
- Tests (counts shared with check-in): shared `commonTest` covers the ViewModel, search rule, outcome, candidate,
  chrome, module and the receipt relay; Android has only `CheckinCheckoutNoticeLookTest` and `CheckinCheckoutQueryEchoTest`
  for check-out; iPad has chrome, host, keyboard-layout, selection and view tests plus success host/view tests.
- Not covered: instrumented UI tests on Android, a real-device tap run, the real BFF.

## Gaps and open questions

- **Batch endpoint not used.** The kiosk contract and mock define `POST /check-outs { visitIds[] }`, all-or-nothing
  (error for the first failing visit, nothing changes), and `docs/kiosk-levers.md` says "Check Out sends one call with
  both ids". The app has no reference to `/check-outs` and sends one `POST /visits/{id}/check-out` per visit, so a
  partial success is possible: every call is sent even after a failure, so any mix of visits can end up checked out,
  with no receipt shown. Decide which is right and align the app, the contract
  or the doc (`requirements.md` Q12 planned to "change the contract to `POST /check-outs`").
- **Product overview is stale on selection.** `docs/product/product-overview.md` §4.6 and Figma say one person at a time; the
  code and the verified web behaviour are multi-select. (The web code also allows it: ace business rules §3.6.)
- **Receipt shows one name for a crew** (the first visit sent), by design of the single-visitor success screen.
- **Failure copy differs from the plan:** `requirements.md` §7 says a toast for 409 and a generic error for 404; the
  code keeps a banner notice over the refreshed search for both ("Failed to check out, please try again." for 404).
  Gherkin "The visit is no longer checked in" is `@not-verified`.
- **Cancel wording is resolved in code:** "Keep Checking Out" / "Cancel Check Out" answer the `@ruling-needed D27`
  scenario ("The cancel check-out buttons are clear"), whose web wording was "Cancel" / "Cancel Check Out".
- **Success timer is a constant, not `policy`** (ADR-0001 open question); the cancel dialog has no auto-close.
- Not verified: the "today's range in the location's time zone" filter (done by the BFF; the client trusts the
  response), behaviour against the real BFF, portrait layout of the whole screen.

Gherkin: `check-out.feature` — "Search starts at 3 characters", "Find visitors on site", "Check out several visits at
once", "Nobody matches", "A new search clears the selection", "Cancel check-out" (`@verified-web`); "Two visits of
the same person can be told apart", "Confirm before checking out", "The visit is no longer checked in" (`@not-verified`);
"The cancel check-out buttons are clear" (`@not-verified @ruling-needed`). `shared-flow.feature` — "Completion screens
return home by themselves", "Done returns home at once" (`@verified-web`).
