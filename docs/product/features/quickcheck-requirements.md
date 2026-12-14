# QuickCheck requirements screen

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (b3b9fcaa), 2026-12-10.
> **Status:** Partial — the screen, decision matrix, self-assignment and check-in are implemented on both platforms for the **current (legacy) QuickCheck module model**, tested in `shared`, and run only against the MOCK environment. The **WRK 2.0 redesign is not present** (no "Complete on this Kiosk" / "See Empower for More Details" split, no group-rule badges, no new module fields), and the company-blocking / lapsed-subscription states are not read.
> Strings: [`docs/translations/quickcheck-requirements.xlsx`](../../translations/quickcheck-requirements.xlsx) (58 strings)

Shared paths are relative to `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`. How the contractor gets here is in [`contractor-check-in.md`](contractor-check-in.md); the screens its rows open are in [`requirements-fulfillment.md`](requirements-fulfillment.md).

## Purpose

After the contractor is identified, this is the compliance screen of the site: it shows what ISNetworld's QuickCheck says about them for this location, lets them finish what can be finished on the tablet (online trainings, worker acknowledgements), points the rest to their ISN Admin or to Empower, and enables **Check In** only when the server says they may enter. The kiosk never recomputes compliance `^[code: quickcheck/matrix/QuickCheckOutcome.kt]` `^[web: 328761, 351059]`.

## Screens and where they live

| Screen | Shared logic | Android (`composeApp/src/main/kotlin/…/ui/quickcheck/screen/…`) | iPad (`iosApp/iosApp/Screens/Quickcheck/Screen/…`) |
|---|---|---|---|
| QuickCheck list (step 3 of the contractor flow) | `quickcheck/screen/` (state, cards, rows, banners, modals, error rule), `quickcheck/matrix/` (decision table) | `QuickcheckScreenHost.kt`, `QuickcheckScreenContent.kt`, `components/QuickcheckScreenModuleCard.kt`, `…LineItemRow.kt`, `…BannerView.kt`, `…HeaderCard.kt`, `…SelfAssignModal.kt`, `…SuspendedModal.kt`, `…ContactAdminModal.kt`, `…CancelModal.kt` | `QuickcheckScreenHost.swift`, `QuickcheckScreenView.swift`, `QuickcheckScreenContent.swift`, `Views/QuickcheckScreenModuleCard.swift`, `…LineItemRow.swift`, `…BannerView.swift`, `…HeaderCard.swift`, `…SelfAssignModal.swift`, `…SuspendedModal.swift`, `…ContactAdminModal.swift`, `…CancelAlert.swift` |

## User journey

1. The step opens with a visit id (from the gate, after the Empower terms, or from a Check-in visit whose requirements use QuickCheck). The navigation target can also carry employee + company (the screen then makes the walk-in call itself), but **no production screen opens it that way: only the iOS DevOptions launcher does** `^[code: iosApp/iosApp/DevOptions/Launcher/LauncherTargets.swift:116-120]`. It reads `GET /visits/{id}/quick-check` and, beside it until one succeeds, `GET /visits/{id}` for the header (photo or initials, name, ISN ID, company, visit date). The list waits for the header so the banner never appears without a name.
2. The **banner** and, for three outcomes, a **modal** are chosen by the decision table (below). Check In is enabled only when the server's `checkInAllowed` is true **and** every custom requirement field validates.
3. **Rows** the contractor can complete show a button: **Watch Here** (a mobile-enabled course at a location that allows trainings on the tablet; with no session location `allowTrainingsOnTablet` counts as **false** here `^[code: quickcheck/screen/QuickcheckScreenViewModel.kt:220]`), **Watch in Empower** (any other course, opens the course screen, which shows the QR), **View Document** (worker acknowledgement). Returning from those screens re-reads the QuickCheck, so the list picks up what was just finished.
4. **Self-assignment** (outcome "not assigned, self-assignment available"): modal "Assign requirements?" — *Assign requirements* calls `POST …/quick-check/assignments`, then re-reads; *Decline* opens the Cancel Check In confirmation. If the re-read now owes trainings or acknowledgements, the screen is replaced by the **Empower terms** page, whose "I Agree" opens QuickCheck again. A `409 self_assignment_not_available` turns into the "Contact your ISN Admin" modal.
5. **Check In** (`POST /visits/{id}/check-in` with the custom requirement values) → on 200 the flow is replaced by the check-in success screen, so Back can never return to this Check In.
6. **Refresh** (button, pull to refresh, "Refresh Page" on the does-not-meet banner) re-reads the list.
7. **Cancel** → "Cancel Check In" confirmation (closes itself after `policy.confirmationInactivitySeconds`); confirming goes Home. **Back** returns to the screen that opened the step; the tracker lets the contractor tap back to **Scan**.

## Business rules

**Decision table** `^[code: quickcheck/matrix/QuickCheckMatrix.kt]` (`GET /visits/{id}/quick-check` → one outcome):

| # | Condition | Outcome | Banner | Modal | Check In |
|---|---|---|---|---|---|
| 0 | `checkInAllowed` (server verdict, wins over everything) | `Green` or `GreenWaived` (status `green_waived`) | "{company} meets the requirements for this site." / "Requirements waived until {date} by {hiring client}." | — | on |
| 1 | `isSuspended` or status `red_suspended` | `Suspended` | "Suspended until {date}. Contact your ISN Admin." | "Check-in not available", Return to Home only | off |
| 2 | not assigned, self-assignment available | `OfferSelfAssignment` | "Requirements are not assigned to you for this location. Assign them now?" | "Assign requirements?" | off |
| 3 | not assigned | `ContactIsnAdmin` | "…Contact your ISN Admin." | "Contact your ISN Admin", Return to Home only | off |
| 4 | an outstanding `online_training` / `worker_acknowledgement` item with a course or acknowledgement to open | `OutstandingActionable` | "Does Not Meet {hiring client} Completion Requirements or No Data Available" + Refresh Page | — | off |
| 5 | any module | `OutstandingIsnAdminOnly` | same | — | off |
| 6 | no module | `NoRequirements` | "Not assigned to this site." (assigned, but nothing listed) | — | off |

Fallbacks `^[code]`: `green`/`green_waived` with `checkInAllowed` false is judged by rows 1–6 (the server blocked it); an `unknown` status counts as not done; an unknown module type is informational; a line item without course or acknowledgement id has no button. `isProjectAssignmentRequired` is read into the model but **not used** by the matrix (the web used it to skip the assignment check, `^[web: Kiosk-Visitor-Management-Rules §3.4]`).

**Cards** `^[code: quickcheck/screen/QuickcheckScreenCards.kt]`, in server order: `online_training` and `worker_acknowledgement` list their line items (a group's children show one level deeper, only while the group is outstanding); `training_qualifications`, `operator_qualifications` and `company_grade` are one card each, with a **Contact ISN Admin** chip when `requiresIsnAdminToResolve` and not done; every other module type (drug and alcohol, background check, IMSS, waiver, unknown…) becomes a row of one **Additional requirements** card placed where the first appeared. A green or waived module hides its children and its buttons. Status pills: Complete, Waived ("Waived until {date}"), Incomplete, Unknown.

**Custom requirements** `^[code: requirements/custom/CustomRequirementInputs.kt]` `^[web: 357763, 374404]`: the location's `contractorBadging.customRequirements` appear as text fields on this screen; each needs at least 2 characters and must match the location's allowlist pattern; an empty field shows no error but still keeps Check In off (`isComplete` needs every field accepted); the values travel only inside the check-in call and survive re-reads.

**Check-in failures** `^[code: QuickcheckScreenErrorRule.kt]`: `409 requirements_not_met` → re-read with "Your requirements changed. Review them and try again."; `409 contractor_is_suspended` → the suspended modal; `409 visit_already_checked_in` → notice, then Home after 3 s; `404` → notice, then Home; anything else → "Check in failed. Please try again." and Check In stays available. Any other error code, including `contractor_visibility_blocked` and `contractor_subscription_expired`, is the generic failure.

**Walk-in from this screen** (dev launcher only, see the journey) `^[code: QuickcheckScreenErrorRule.kt:17-22]`: `contact_information_required` → back to identity; `contractor_not_found` or a bare 404 → "Scan Again"; any other code **including `invalid_email`** → generic failure. The gate's own walk-in mapper treats `invalid_email` as a contact problem and reopens the form (`ContractorGateWalkInRule.kt:36`), so the two mappers disagree.

**Timers**: a "cannot go on" message stays 3 s before the step leaves for Home (`RETURN_HOME_DELAY`, hardcoded `^[code]`); the cancel confirmation uses `policy.confirmationInactivitySeconds`; the screen is watched by the inactivity timer (warning and countdown from `policy`; the mock serves 90 s + 30 s, the app has no default) `^[code: session/inactivity/SessionInactivityTargets.kt]`.

## State, actions and effects

- **State** `QuickcheckScreenState`: `visitId`, `phase` (Idle, Loading, Assigning, CheckingIn, Leaving — anything but Idle blocks Back, Cancel, row buttons and a second Check In), `load` (Loading, Loaded, Failed, NotFound, ContractorNotFound, ContactRequired), `header`, `verdict`, `isCheckInAllowed`, `cards`, `customRequirements`, `notice`, `serverModal` (a block a call answered after the list showed; wins over the verdict), `isCancelConfirmShown`. Names, ISN ID, dates and field values are `@Redacted`.
- **Actions**: `Appeared`, `CustomValueChanged` (not logged); breadcrumbs for `RefreshTapped`, `PulledToRefresh`, `RowActionTapped`, `CheckInTapped`, `AssignTapped`, `DeclineTapped`, `ReturnHomeTapped`, `ScanAgainTapped`, `BackTapped`, `StepTapped`, cancel trio.
- **Exits**: `To(CheckInSuccess, popUpTo = Home)`, `To(ContractorTerms, popUpTo = Home)`, `To(Course | Acknowledgement)` for rows, `To(ContractorScan, popUpTo = Home)` (Scan Again), `Back`, `PopTo(Home)`.
- Notices (`QuickcheckScreenNotice`): RequirementsChanged, AlreadyCheckedIn, VisitNotFound, CheckInFailed, AssignFailed, RefreshFailed.

## Backend calls

| Call | Shared service | When | Mock lever |
|---|---|---|---|
| `POST /contractors/visits` | `ContractorsApiService.createContractorVisit` | only when opened with employee + company (iOS DevOptions launcher only) | see `contractor-check-in.md` |
| `GET /visits/{id}/quick-check` | `ContractorsApiService.getQuickCheck` | first load, every appearance, refresh | `66666666-…-7001/7004/7008/7009/7013/7014` green · `…7002` red with an OT not mobile-enabled + WACK · `…7003` suspended · `…7005` not assigned (self-assign) · `…7006` not assigned (ISN Admin) · `…7007` waived · `…7011` / `…7012` blocked, no modules |
| `POST /visits/{id}/quick-check/assignments` | `ContractorsApiService.selfAssignQuickCheck` | Assign requirements | `…7005` → 204 and the next read becomes assigned with OT + WACK outstanding; `…7006` → 409 `self_assignment_not_available` |
| `GET /visits/{id}` | `VisitsApiService.getVisit` | header | any contractor walk-in id |
| `POST /visits/{id}/check-in` | `VisitsApiService.checkIn` | Check In | `…7003` → 409 `contractor_is_suspended`; `…7011` → 409 `contractor_visibility_blocked`; `…7012` → 409 `contractor_subscription_expired`; `…0004` → 409 `requirements_not_met` |
| `GET /contractors/{employeeId}/profile-image` | `ContractorsApiService.getContractorProfileImage` | header photo | 7003–7007 → 404 (initials) |

Mock state is global: the 7005 assignment is shared by everyone on the same mock and cleared by the next walk-in for 7005 `^[mock: kiosk-levers.md]`.

## Tablet and kiosk behaviour

- Scrolling list with the header card; the custom-requirement fields bring the keyboard (iPad: `QuickcheckScreenKeyboard.swift` keeps the focused field and the primary button in view; Android relies on the flow container's `imePadding`) `^[code]` `^[inferred: Android behaviour not read in detail]`.
- Photo: the ISNetworld image is held in memory by the ViewModel (`profileImage` flow); a 404 or no image shows initials; nothing is written to disk `^[code]`.
- Orientation, idle timers and visitor-data lifetime: as in `contractor-check-in.md`. Everything the screen shows is cleared when the flow ends because the ViewModel is dropped with the flow history `^[code: ContractorStepStore.kt]`.
- A hard server block after the list showed (check-in 409 suspended) opens the suspended modal and wins for the rest of the screen's life.

## Android vs iPad

One ViewModel, two renderings; both implement status look, banners and modals from the shared enums, so behaviour is the same by construction.

| Aspect | Android | iPad | Verdict |
|---|---|---|---|
| Modals | Compose dialogs | system alert / modal views | platform convention |
| Row buttons / chips | `QuickcheckScreenLineItemRow.kt` | `QuickcheckScreenLineItemRow.swift`, `QuickcheckScreenRowNote.swift` | iPad has an extra row-note helper; content equal `^[inferred]` |
| Banner copy and tone | `QuickcheckScreenBannerView.kt` | `QuickcheckScreenBannerCopy.swift` | copy lives in each platform's strings (see parity table) |

String parity: only `quickcheck_screen_close` (Android only) differs — an accessibility label for the dialog close glyph; the visible copy is identical `^[inferred]`.

## Test ids and tests

- Test ids: `QuickcheckScreenTestTags` (shared); custom fields use `RequirementsCustomTestTags.field(CUSTOM, n)`.
- Shared tests (`shared/src/commonTest/kotlin/…/quickcheck/`): `QuickCheckMatrixTest`, `QuickcheckScreenViewModelTest`, `QuickcheckScreenCardsTest`, `QuickcheckScreenErrorRuleTest`, `QuickcheckScreenStateTest`, `QuickcheckScreenVerdictTest`, `QuickcheckScreenModuleTest`, `QuickcheckScreenRedactionTest`.
- iPad: `QuickcheckScreenHostTests`, `QuickcheckScreenViewTests`, `QuickcheckScreenKeyboardTests`. Android: only `QuickcheckScreenStatusLookTest`; no Compose UI test for the screen.
- Gherkin (`acceptance/isn-contractor.feature`): "QuickCheck with a red module that needs the ISN Admin" (`@verified-web`), "QuickCheck decides the next screen", "Outstanding-requirements terms before QuickCheck", "Check in a compliant contractor", "Cancel a contractor check-in" (`@verified-web`), "Walk-in for a contractor with no visit today" (`@ruling-needed`).
- Not covered: the real BFF; a QuickCheck with WRK-shaped modules.

## Gaps and open questions

1. **WRK 2.0 is not implemented** (PBI 428568, flag `EnableWrk2`, `docs/product/web-kiosk-reference.md`). The code has no `enableWrk2`/`code`/`requirementTypeCode` handling, no `companyGrade` / `operatorQualification` / `trainingQualification` contexts, no "Complete on this Kiosk" and "See Empower for More Details" sections, no Empower link or requirement table with type chips, and no "One / All Item Required to Pass" badge: `requiredToPass` is decoded into the models but never displayed (grep over shared, Android and iPad finds no use in the UI). The only WRK trace is an icon asset (`icWrkOq`). OQ, TQ and company grade render as plain cards with a Contact ISN Admin chip; there is no Empower QR for them (the QR exists only inside the course screen). Decide with the native team whether to build the current screen further before the contract moves.
2. **`work_type` requirements** (web Feature 351059): the string appears neither in the code nor in the contract; any unknown module type goes to "Additional requirements". Open question: is `work_type` a module type, a requirement type or a WRK 2.0 concept?
3. **Company blocking and lapsed subscription** are not read here either: the QuickCheck model lacks `isVisibilityBlocked` / `isSubscriptionExpired` and the check-in codes are not mapped. With the mock's contractors `…7011` / `…7012` (no modules, `checkInAllowed` false) the table lands on rows 2/3/6, so a blocked contractor would see "not assigned" messages instead of the block modal. Services need regenerating (see `contractor-check-in.md` gap 1).
4. **Figma state not implemented:** the Training Groups frame with the alert "You are unable to check in because you have requirements that cannot be completed at this time…" and only **Return to Home** (`docs/product/design-reference.md`) has no matching string; the native list stays interactive with Back/Cancel. Likely the design for `OutstandingIsnAdminOnly` — confirm.
5. **Self-assignment UX**: native uses Figma option 1 (a modal on landing); option 2 (copy + button text) is still under discussion.
6. **Host notification on abandon / cancel** (web 379651, 410343) is not sent from here: no call to `POST /visits/{id}/inactivity-timeouts` exists on `origin/native` (details in `contractor-check-in.md` gap 2).
7. **Auto check-in** when the last requirement completes (web 379126, draft) does not apply here: the contractor always taps Check In `^[code]`.
8. `isProjectAssignmentRequired` is ignored by the matrix; the web pipeline used it. Confirm the BFF folds it into `isAssigned`.
9. **`allowTrainingsOnTablet` defaults disagree when the location is missing.** QuickCheck rows treat a missing location as "not allowed" and show **Watch in Empower**; the Course screen restricts only on an explicit `false` (`requirements/course/RequirementsCourseViewModel.kt:53-54`), so the same course would run on the tablet if opened. Pick one default (catalog `DEC-18` in [`../business-rules.md`](../business-rules.md)).
10. **Walk-in entry is dev-only** and its error mapper disagrees with the gate's on `invalid_email` (see Business rules). Either wire it to a real entry and align the mapper, or remove it.
