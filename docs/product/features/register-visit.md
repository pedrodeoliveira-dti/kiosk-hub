# Register a new visit

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (`b3b9fcaa`), 2026-12-10.
> **Status:** Implemented on both platforms, against the draft BFF contract and Mockoon only (the app has no real
> kiosk BFF yet, `AGENTS.md`). All 7 screens exist in Compose and SwiftUI, the shared logic is covered by 373 tests;
> the terms text is a placeholder (see Gaps).
> Strings: [`docs/translations/register-visit.xlsx`](../../translations/register-visit.xlsx) (151 strings)

Source notation: `^[code: <path>:<line>]` where `shared:` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`,
`android:` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/`, `ios:` = `iosApp/iosApp/`; `^[web: <id>]` = decision
settled in the web kiosk (`docs/product/web-kiosk-reference.md`); `^[feature: <file> "<scenario>"]` = the repo's Gherkin in
`docs/plans/kiosk-native-rewrite/acceptance/`; `^[inferred]` = not seen in code.

## Purpose

A visitor who has no visit scheduled registers themselves at the location's kiosk: accepts the terms, picks a visitor
type, enters their details, names a host, reviews and submits. Registration **always ends checked in** (or in the
requirements step, which ends in the same check-in), because a visit left `expected` becomes `no_show` at the end of
the day. It also covers returning visitors (directory record, no visit today), visitors who turn out to have a visit
today, ISN contractors found by the duplicate lookup, and contractors without an ISN ID.

## Screens and where they live

The registration is **one flow container** (`registerFlow`, four tracker steps: *Visitor Type · Visitor Info · Visit
Details · Review & Submit*); steps change inside the container, Home → Register and Review → Success are pushes
`^[code: shared:navigation/flow/RegisterFlow.kt:42]`. Step 0 reads "Purpose of Visit" on the non-ISN contractor path.

| Screen | Shared logic (`shared:register/…`) | Android (`android:ui/register/…`) | iPad (`ios:Screens/Register/…`) |
|---|---|---|---|
| Terms & Conditions + Visitor Type (step 0) | `type/` (`RegisterTypeViewModel`, phases `STARTING → AGREEMENT → TYPE`) | `type/RegisterTypeScreen.kt`, `RegisterTypeHost.kt` | `Type/RegisterTypeView.swift` |
| Purpose of Visit (step 0 on the contractor path) | `purpose/` | `purpose/RegisterPurposeScreen.kt` | `Purpose/RegisterPurposeView.swift` |
| Visitor Info (step 1) + 3 "Is This You?" modals | `info/` + `lookup/RegisterLookupRule.kt` | `info/RegisterInfoScreen.kt`, `info/components/*Sheet.kt` | `Info/RegisterInfoView.swift`, `Info/Views/*Modal.swift` |
| Visit Details (step 2) | `details/` | `details/RegisterDetailsScreen.kt` | `Details/RegisterDetailsContent.swift` |
| Review & Submit (step 3) | `review/` | `review/RegisterReviewContent.kt` | `Review/RegisterReviewView.swift` |
| Registration Complete (not a step) | `success/` | `success/RegisterSuccessScreen.kt` | `Success/RegisterSuccessView.swift` |
| Flow container, tracker, Back / Cancel | `navigation/flow/RegisterFlow.kt`, `draft/RegisterFirstStep.kt` | `flow/RegisterFlowHost.kt`, `flow/RegisterFlowActions.kt` | `Flow/RegisterFlowHost.swift`, `Flow/RegisterFlowChrome.swift` |
| Shared draft (no screen) | `draft/RegisterDraftStore.kt` | — | — |

## User journey

Entry points: Home "New Visitor" `^[code: shared:session/home/SessionHomeTile.kt:23]`; Check In "Not Scheduled? Register
Here" `^[code: shared:checkin/search/CheckinSearchViewModel.kt:61]`; Check In for a directory visitor with no visit
today (`prefillVisitorId`) `^[code: shared:checkin/routing/CheckInRouting.kt:39]`; contractor scan "I Don't Have an
ISN-ID" and the ISN-ID lookup's "register as visitor" (`presetContractor = true`).

1. **Terms.** "ISNetworld Visitor Management Terms & Conditions": checkbox "I have read and agree to the User
   Agreement and Privacy Policy." enables **I Agree**. Shown on every new registration; skipped for a pre-filled
   registration and for `presetContractor` `^[code: shared:type/RegisterTypeViewModel.kt:96]`
   `^[feature: registration.feature "Agree to the terms first"]`. A preset contractor goes straight to Purpose; if the
   location has no Contractor type it sees the type cards instead, **also without the terms**
   `^[code: shared:type/RegisterTypeViewModel.kt:100-111]`.
2. **Visitor Type.** One card per visitor type of the location (contractor always last); **Next** needs a selection.
   - Contractor + location with contractor badging → leaves for the **ISN ID scan** (contractor lane).
   - Contractor without badging → **Purpose of Visit**. Any other type → **Visitor Info**.
   - "Are you an ISN Subscriber? Scan in Here" shortcut → ISN ID scan, shown only when badging is on
     `^[code: shared:type/RegisterTypeRoute.kt:17, shared:type/RegisterTypeViewModel.kt:45]`.
   - Empty location: "This location has no visitor types enabled."
   - Choosing a type writes it to the draft and **drops any purpose picked earlier**
     `^[code: shared:type/RegisterTypeViewModel.kt:155-162]`.
3. **Purpose of Visit** (contractor path only). Cards from `GET /visit-purposes`; a `waiverRequired` purpose ("Waiver
   required" badge) sends the contractor to the ISN ID scan instead of Info and is **not** saved to the draft; any
   other purpose is saved `^[code: shared:purpose/RegisterPurposeRule.kt:9, shared:purpose/RegisterPurposeViewModel.kt:105-110]`.
4. **Visitor Info.** Company (type to search, or free text), first name, last name, email, country code + mobile.
   **Next** shows every field's error on an invalid form; on a valid one it runs the duplicate lookup
   (`POST /visitors/searches`) and the result decides, first rule that applies wins
   `^[code: shared:lookup/RegisterLookupRule.kt:32]`:

   | Lookup result | What the visitor sees | Next screen |
   |---|---|---|
   | A match is an ISNetworld contractor (with `isnContractor` block) | "Is This You?" listing contractors; **Yes, Continue** / **No, Continue as New Visitor** | Contractor gate (`POST /contractors/visits`), contractor lane |
   | Matches with a visit scheduled today | "Is This You?" listing every visit; **Yes, Check Me In** / **Not Me** | Requirements of that visit (draft cleared) |
   | Matches with no visit today | "Is This You?" listing records; **Yes, Continue** / **No, Continue as New Visitor** | Visit Details, with the record **locked** (name, company, masked contact) |
   | No usable match | nothing | Visit Details with the typed fields |
   | `400 invalid_email` / `400 invalid_search_criteria` | error on Email, or on the name sent blank (banner when both names were filled); any other `400` → generic banner; the error stays until that field is edited `^[code: shared:info/RegisterInfoServerError.kt:16-27]` | stays |
   | No session location | generic error, no call `^[code: shared:info/RegisterInfoViewModel.kt:348-351]` | stays |
   | Offline / 500 | "Something Went Wrong" banner, **Try Again**; offline retries once by itself on reconnect | stays, input kept |

   "No, Continue as New Visitor" re-runs the rule on the non-contractor matches, so a visit or record behind the
   contractor match is not lost; a record declined with *Not Me* / *No* is excluded from later lookups in the same
   registration `^[code: shared:info/RegisterInfoViewModel.kt:39]`. A suspended visitor without an ISN block is never
   reused; a suspended ISN contractor still reaches the gate, which shows the suspended modal.
5. **Visit Details.** Host (searchable, paged; the visitor type's default host pre-selected, for contractors the
   location's contractor-badging default, but only if that host is in the rows already loaded
   `^[code: shared:details/RegisterDetailsViewModel.kt:211]`), optional description, read-only visit time ("Now · 9:18 AM CDT") and
   location. **Next** needs a host `^[code: shared:details/RegisterDetailsState.kt:28]`.
6. **Review & Submit.** *Visit Details* (visitor type, purpose if any, host, description if any) and *Visitor Info*
   (name, company, mobile, email; the last two hidden for a reused record). **Submit**:
   1. `POST /visits` → 2. `GET /visits/{id}` (re-read: the create response's requirement status is not reliable) →
   3. green or green-waived → `POST /visits/{id}/check-in` → **Success**; any other status, or a failed re-read →
   **Requirements** (which ends in the same check-in) `^[code: shared:review/RegisterReviewViewModel.kt:117,127]`.
7. **Registration Complete!** Check mark, "Your host has been notified of your arrival and will meet you shortly.",
   the location's arrival instructions if any, **Done**; returns home by itself. If the create worked but the
   check-in call failed: warning mark and "Registration completed, but not checked in. Please complete the check in
   after tapping Done." `^[code: shared:success/RegisterSuccessState.kt:19]`.

**Cancel** (action bar or Back on the first step): "Cancel Visit Registration — Are you sure you wish to cancel
registering this visit? All details will be lost." **Cancel Visit** clears the draft and pops to Home; **Go Back**
stays. The confirmation closes itself after the policy's `confirmationInactivitySeconds`
`^[code: shared:type/RegisterTypeViewModel.kt:191]`. Tapping a finished tracker step goes back to it.

## Business rules

| Rule | Source |
|---|---|
| Terms first on every new registration; not for pre-filled or preset-contractor paths (including a preset contractor sent to the type cards because the location has no Contractor type) | `^[code: shared:type/RegisterTypeViewModel.kt:96-111]` |
| Choosing a type drops a purpose picked earlier; a `waiverRequired` purpose is never saved to the draft | `^[code: shared:type/RegisterTypeViewModel.kt:155-162, shared:purpose/RegisterPurposeViewModel.kt:105-110]` |
| Contractor with badging never registers here: the ISN ID scan comes first; without badging a contractor registers with a purpose | `^[code: shared:type/RegisterTypeRoute.kt:17]` `^[web: ace Kiosk rules §3.2]` |
| Company search starts at **3** characters, debounce **500 ms**; free-text company allowed (sent as `companyName`) | `^[code: shared:info/RegisterInfoRules.kt:16]` `^[feature: registration.feature "A company not in the list can be typed"]` |
| Names sent trimmed; email trimmed + lowercase, must match `x@y.z` | `^[code: shared:info/RegisterInfoRules.kt:40]` |
| **Company, first name, last name, email and phone are all required**; a value of only spaces counts as empty. Errors show once a field is left, or for every field on Next; Next stays tappable on an invalid form and sends nothing | `^[code: shared:info/RegisterInfoState.kt:56-70,103,115-116]` |
| **Email and phone are both required** (code comment cites web `VisitorInfoForm`; `docs/product/web-kiosk-reference.md` says phone is optional on the web); the contract only asks for one | `^[code: shared:info/RegisterInfoState.kt]` `^[feature: registration.feature "Email and phone are both required"]` |
| Phone keeps digits only; **+1 = exactly 10 digits**, any other code **3–12** (contract pattern); default code +1; shown as `(555) 555-0101` for +1 | `^[code: shared:info/RegisterInfoRules.kt:25,28,67,78]` |
| Country picker offers **9** codes: +1 US, +52 MX, +44 GB, +33 FR, +34 ES, +49 DE, +55 BR, +61 AU, +91 IN | `^[code: shared:info/RegisterPhoneCountry.kt:12-20]` |
| Phone goes out as `+<code>` + digits only when both parts are set | `^[code: shared:review/RegisterVisitRequestMapping.kt:32]` |
| Reused record: all fields disabled and shown masked (mobile keeps ≤ 4 digits `(***) ***-0101`, email keeps 3 chars `cla*****…@example.com`); `POST /visits` sends only `visitorId`; "Clear Visitor Info" drops it; a reused record needs no phone/email | `^[code: shared:info/RegisterInfoMasking.kt:22,33]` `^[feature: returning-visitor.feature "Register a returning visitor with locked details (Q13)"]` |
| Description: max **5000** characters ("Character count (n/5000)"), optional, **disabled for Contractor and Employee** types | `^[code: shared:details/RegisterDetailsRules.kt:12,24]` |
| Host search starts at 3 characters, debounce 500 ms; default host = type's default, else (contractor) the location's contractor-badging default; offered once per type, pre-selected only if it is in the loaded rows, never re-imposed after the visitor clears it | `^[code: shared:details/RegisterDetailsRules.kt:15,31, shared:details/RegisterDetailsViewModel.kt:206-214]` |
| Submit sends one visitor with `visitorTypeId`, optional `visitPurposeId`, `hostId`, trimmed description | `^[code: shared:review/RegisterVisitRequestMapping.kt:8]` |
| Registration always ends checked in; non-green visit → requirements step; check-in failure → warning screen, not a success | `^[code: shared:review/RegisterReviewViewModel.kt:127]` `^[feature: registration.feature "Registration created but check-in failed" (@not-verified)]` |
| Create errors: `400` → "Something is missing…"; `404 location_not_found` → "This location is no longer available…" + Location select; anything else → "Failed to submit registration. Please try again." (Submit can be retried) | `^[code: shared:review/RegisterReviewViewModel.kt:151]` |
| Once the visit exists the submit always runs to `Completed` and the draft is finished: nothing can submit twice | `^[code: shared:review/RegisterReviewPhase.kt]` |
| Success returns home after the policy's `confirmationInactivitySeconds` (30 s default when no policy), or on Done | `^[code: shared:success/RegisterSuccessViewModel.kt:57]` `^[web: 379119]` |
| The draft is in memory only (no persistence reference in `register/`), `@Redacted` fields, cleared on cancel, inactivity timeout, review finish, "Yes, Check Me In" on a scheduled visit and **sign-out**; **not** cleared when a contractor match's "Yes, Continue" leaves for the Contractor gate | `^[code: shared:draft/RegisterDraftStore.kt:43,49, shared:session/signout/SessionSignoutViewModel.kt:87, shared:info/RegisterInfoViewModel.kt:572-581]` |
| Inactivity watcher runs on every Register step and not on Success; its timeout clears the Register draft and pops to Home | `^[code: shared:session/inactivity/SessionInactivityTargets.kt:15]` `^[web: 379123]` |

## State, actions and effects

| ViewModel | State that matters | Actions (`Breadcrumb` telemetry, except typing, field focus, host query, description and screen-appear, which are `None`) | Effects / navigation |
|---|---|---|---|
| `RegisterTypeViewModel` | `phase`, `isAgreementChecked`, `options`, `selectedId`, `isScanShortcutVisible`, `isCancelConfirmVisible` | `ScreenAppeared`, `AgreementCheckedChanged`, `AgreeTapped`, `VisitorTypeTapped`, `NextTapped`, `ScanShortcutTapped`, `Back`, `Cancel*` | `TypeChosen`; `To(ContractorScan / RegisterPurpose / RegisterInfo)`; `PopTo(Home)` |
| `RegisterPurposeViewModel` | `load` (Loading/Loaded/Failed), `purposes`, `selectedId` | select, `Next`, `Back`, `Cancel*`, refresh | `To(ContractorScan or RegisterInfo)` |
| `RegisterInfoViewModel` | form fields, `touched`, `serverError`, `isLookingUp`, `lookupFailure`, `isOffline`, `modal`, `reusedRecord` | field edits, company pick, `Next`, modal confirm/decline/tap, `ClearVisitorInfo`, `Back`, `StepTapped`, `Cancel*` | `StepCompleted(result)`; `To(RegisterDetails / ContractorGate / VisitRequirements)` |
| `RegisterDetailsViewModel` | `hosts`, `hostsStatus`, `selectedHost`, `description`, `visitTime`, `locationName` | host query/tap/load-more/retry, `DescriptionChanged`, `Next`, `Back`, `Cancel*` | `DetailsCompleted`; `To(RegisterReview)` |
| `RegisterReviewViewModel` | `draft`, `phase` (Idle/Registering/CheckingIn/Completed), `error` | `SubmitTapped`, `BackTapped`, `StepTapped`, `Cancel*` | `To(RegisterSuccess(checkInFailed) or VisitRequirements, popUpTo Home)` |
| `RegisterSuccessViewModel` | `tone`, `title`, `message`, `arrivalInstructions` | `DoneTapped` | `PopTo(Home)` |

There are **no analytics events and no screen tracking** in `register/`: actions are breadcrumbs or `None` (typing in
form fields, focus, host query, description and screen-appear are `None`
`^[code: shared:register/info/RegisterInfoViewModel.kt:187-193, shared:register/details/RegisterDetailsViewModel.kt:78-83, shared:register/type/RegisterTypeViewModel.kt:60]`),
and no Register screen calls `TrackScreen`/`.trackScreen` `^[code: grep over android:ui/register, ios:Screens/Register: none]`.

## Backend calls

| Call | Shared service | When | Mock lever (`Mockoon/docs/kiosk-levers.md`) |
|---|---|---|---|
| `GET /visit-purposes` | `ReferenceApiService.getVisitPurposes` | Purpose opens | `X-ISN-App-Version` suffix `+mock-purposes-fail` → 500 (error state) |
| `GET /companies?search_term` | `ReferenceApiService.getCompanies` | company field ≥ 3 chars | `search_term=None` empty, `search_term=Fail` 500 |
| `POST /visitors/searches` | `VisitorsApiService.searchVisitors` | Info **Next** | `lastName` `Doe` (visit today), `Lee` (ISN contractor), `Patel` (record, no visit), `Fail` 500, empty 400, anything else no match |
| `GET /hosts?search_term&page_number` | `ReferenceApiService.getHosts` | Details opens / search / load more | `search_term=None` empty, `Fail` 500, `page_number=2` page 2 |
| `POST /visits` | `VisitsApiService.registerVisit` | Review **Submit** | `description: Fail` 500; `description: FailCheckIn` → visit `…0016` whose check-in answers 500; `visitorTypeId …0003` (Employee) / `…0002` (Contractor) nothing outstanding; `locationId …0002` adds licence-plate custom requirement; `visitorId` Priya Patel → `…0015`; `locationId …0404` 404 |
| `GET /visits/{id}` | `VisitsApiService.getVisit` | right after create (re-read) | per visit id |
| `POST /visits/{id}/check-in` | `VisitsApiService.checkIn` | green / green-waived re-read | `…0016` → 500 |

Visitor types, the location's contractor-badging settings, default hosts and arrival instructions come from the
session's location (`GET /locations/{id}`, already in memory): the type step fetches nothing. Note that `description:
Fail` / `FailCheckIn` can only be typed for types whose description is enabled (not Contractor / Employee).

## Tablet and kiosk behaviour

- **Orientation:** the Android manifest still declares `sensorLandscape`, but its comment notes it only applies to
  windows narrower than 600 dp (targetSdk 36+ ignores it on wider ones), so on kiosk tablets landscape comes from
  device management and every screen must work in portrait; commit `7965ca66` removed the runtime
  `requestedOrientation` request from `MainActivity` `^[code: composeApp/src/main/AndroidManifest.xml:43-56]`; the iPad
  allows all four orientations so the window always fills the display, laid out against the window size, landscape
  first `^[code: ios:DesignSystem/Core/Layout/KioskOrientation.swift]` (the repo's `AGENTS.md` still says landscape only:
  `docs/engineering/sources-of-truth.md`, ADR-0002). Figma has only 1194 × 834 landscape frames.
- **Keyboard:** Return moves Next on company/names/email and runs **Done** on the phone field on both platforms;
  email field uses the email keyboard, phone the phone pad, autocorrect off on email and phone
  `^[code: android:ui/register/info/RegisterInfoScreen.kt:138-191, ios:Screens/Register/Info/Views/RegisterInfoPhoneField.swift:33]`.
  Description capitalises sentences; host search disables autocorrect and capitalisation.
- **Visitor data lifetime:** the draft is a Koin single in memory; it is cleared on Cancel Visit, on the inactivity
  timeout, on sign-out, on "Yes, Check Me In" and when review completes (before either next screen opens). It is
  **not** cleared on the contractor "Yes, Continue" exit to the Contractor gate (see Gaps). Stored contact of a reused record is only
  ever held masked. Contact rows are hidden on Review for a reused record.
- **Idle:** all Register steps are watched (Success is not); a cancel confirmation left open closes itself after
  `confirmationInactivitySeconds`, and that closing is not counted as visitor activity.
- **Content width:** the iPad flow scaffold caps the content column (`KioskTheme.dimens.contentColumnWidth`)
  `^[code: ios:DesignSystem/Flow/KioskFlowScaffold.swift:200]`; the Android screens set no explicit max width in
  `ui/register` (the kit's dimensions apply) `^[inferred]`: verify on a 16:10 tablet.
- **Camera/scanner:** none in this feature; the ISN ID scan belongs to the contractor lane.
- **Autofill on a shared device:** the iPad fields set `textContentType` (`givenName`, `familyName`, `emailAddress`,
  `telephoneNumber`, `organizationName`), which may let iOS offer the device owner's details in the QuickType bar.
  Android sets no autofill hints. Unverified on a device: see Gaps.

## Android vs iPad

Shared logic is identical (one set of ViewModels). The differences are all in the platform layer; the string
table's 19 parity findings for this feature (17 Android only, 2 iOS only, 0 text differences) are explained here:

| Finding | Cause found in code | Verdict |
|---|---|---|
| `register_flow_back`, `register_flow_cancel`, `register_flow_language` Android only | The Android kit "carries no copy" (`KioskFlowCopy`), so each flow's strings file supplies Back, Cancel and the language item (`register_flow_*`); the iPad kit takes Back/Cancel from `General` actions and its language item shows the current language's name (`KioskFlowKit.languageHint` is only the VoiceOver hint) | *Platform organisation.* One catch: Android's language item is a per-flow string ("English"), so it must be kept in step with the current language when Spanish/French exist: **finding (low)** `^[inferred]` |
| `register_type_agreement_*`, `register_type_agree` Android only | iPad reads the shared design-system `Agreement.xcstrings` (`agreementRegister*`, also the check-in "Outstanding Requirements" agreement); Android keeps its own copy in the Register type strings. Text is identical | *Platform organisation, duplicated copy:* the tables list it under `register-visit` (Android) and `common` (iOS), so translators must translate both. **Finding (low)** |
| `country_us … country_in` Android only (9 names) | Android shows names from its own strings; iPad builds `United States (+1)` from the **system locale** (`Locale.localizedString(forRegionCode:)`) | *Platform convention*, but **finding** for translation: iPad names follow the device language, not the app's language |
| `selectedAnnouncement` iOS only | VoiceOver announcement when a type card is selected (`RegisterTypeSelectionSpeech`); Android uses `selectable(role = RadioButton)` semantics | *Platform convention* |
| `hostClear` iOS only (and `General.actionClear` used by the iPad Info text fields) | iPad's host search and its Info text fields have an accessible clear button; no Android Register screen uses a clear label (clear by deleting text) | **Finding (minor)** |
| QA ids | Type and Success tags are shared objects (`RegisterTypeTestTags`, `RegisterSuccessTestTags`); Info, Details, Purpose, Flow tags are written twice ("the same strings as the Android…"); Review tags are inline literals on Android and an enum on iPad | *Parity risk:* drift is only caught by review; **finding (low)** |
| Autofill hints | iPad sets `textContentType`, Android none | **Finding** (shared-device privacy, unverified) |
| System Back | Android handles hardware Back per step; iPad has none | *Platform convention* |

## Test ids and tests

- Ids: `registerType.*`, `registerPurpose.*`, `registerInfo.*` (21), `registerDetails.*` (13), `registerReview.*`,
  `registerSuccess.*`, `registerFlow.*` (root; kit adds `.back`, `.cancel`, `.steps.step<n>`, `.content`); each
  step's primary button is `<root>.primary`.
- Tests: **shared** 36 files / 373 tests `^[code: shared/src/commonTest/…/register]` (e.g. `RegisterReviewViewModelTest`
  40: green / green-waived / red / unknown / failed re-read, check-in failure, 400 / 404 / 500, reused visitor id only;
  `RegisterInfoViewModelTest` 61: lookup outcomes, *Not Me* remembered after Back, offline retry, masking; `RegisterDetailsViewModelTest`
  41: default host, description disabled, debounce); **Android** 11 files / 44 tests (flow actions/labels/copy, phone
  transformation, loaders, review fields); **iPad** 30 files / 109 tests (views, accessibility, host picker taps, cancel pacing).
- Not covered by a test found: end-to-end on a device (the repo's rule is real taps in the PR); an inactivity
  timeout while Review is *Registering*; the Android max-width on a 16:10 tablet.

## Gaps and open questions

**Native vs web / Figma / contract**

1. **Terms text is a placeholder.** "Placeholder for the visitor User Agreement and Privacy Policy. The final text
   is pending from Legal…" (Android `register_type_agreement_terms`, iPad `agreementRegisterTerms`); the web shows the
   Empower User License Agreement `^[feature: registration.feature "Agree to the terms first" @ruling-needed D12]`.
2. **Description limit: app 5000, contract 500.** `RegisterVisitRequest.description` is `maxLength: 500` in
   `VmsKiosk_v1.yaml`, while both apps allow and count to 5000 (as the web). A 501–5000 character description
   breaks the draft contract. Decide which is right and fix the other.
3. **Description is optional and disabled for Contractor/Employee; the web requires it for every type**
   `^[web: ace Kiosk rules §4 "descriptionOfVisit"]` `^[feature: registration.feature "Describe the visit" @ruling-needed D9]`.
4. **Phone countries and lengths differ from the web rule.** Web offers +1 / +44 / +52 with 10-digit national
   numbers `^[web: 401879]`; native offers 9 countries and accepts 3–12 digits outside +1, with no trunk-prefix or
   duplicated-country-code clean-up on typed numbers (401879 concerns contractor-record phones built by the BFF, a
   different path). A UK number typed `07911 123456` (11 digits) is accepted.
5. **Flagged visitor → host notification** (`bypassHostNotifications = !flagged` on the web): the native request has
   no such field; the contract says the BFF applies the location's defaults. Whether a flagged visitor still
   notifies the host is a BFF question to confirm.
6. **Custom requirements** are not asked during the register steps and are not a separate `PUT` before check-in as on
   the web: a non-green visit goes to the requirements step, which sends them in the check-in call (`CheckInRequest.customRequirements`).
7. **Check-in failure** is no longer shown as success (web debt), but the title still reads "Registration
   Complete!" and the warning relies on the body line; scenario is `@not-verified`. The green copy "Your host has
   been notified" is shown whatever the BFF did `^[inferred]`.
8. **Pre-filled Visitor Type step:** a pre-filled registration skips the terms, so a returning visitor registers
   without agreeing; web behaviour matches (`skipAgreement`), but `registration.feature` says terms are shown on
   *every* new registration. Confirm intent.
9. **No analytics events and no `TrackScreen`** on any Register screen, against the repo's convention that screen
   views are tracked at view level (`AGENTS.md`).
10. **Dead field:** `RegisterDraft.createdVisitId` ("a second Submit must reuse it") is declared and never read or
    written by app code (only one test writes it); the submit sequence makes a second `POST /visits` impossible by
    other means.
11. **Multiple visitors per visit:** the contract accepts a list; the app always sends one.
12. **Android 16:10 layout and the iPad autofill suggestions** (Tablet section) are unverified without a device run.
13. **Visitor data left in the draft on the contractor exit.** "Yes, Continue" on a contractor match writes the typed
    name, email and phone to the draft and goes to the Contractor gate without clearing it; no contractor-lane code
    touches `RegisterDraftStore`, so the data stays in memory until the next registration, a timeout or sign-out
    `^[code: shared:info/RegisterInfoViewModel.kt:572-581]`.
14. **`visitPurposeId` is never sent for Employee, Truck Driver or Custom** (purpose is only asked on the contractor
    path), while the model says it is "required when the location has visit purposes"
    `^[code: shared:services/KioskModels.kt:520]`. If the BFF enforces it, those registrations get a `400` ("missing
    input") `^[inferred]`.
15. **Possible loop for a non-ISN contractor:** a `waiverRequired` purpose sends them to the ISN ID scan, whose "I
    Don't Have an ISN-ID" opens Register as a preset contractor, which forwards back to Purpose
    `^[code: shared:purpose/RegisterPurposeRule.kt:13, shared:contractor/scan/ContractorScanViewModel.kt:114]`; the only
    way out is another purpose or Cancel `^[inferred]`.

**Unverified:** nothing here was run on a simulator; all behaviour comes from reading code, tests and the Mockoon
contract. No real BFF exists yet, so server behaviour (host notification, default host, requirements status
timing) is the mock's.
