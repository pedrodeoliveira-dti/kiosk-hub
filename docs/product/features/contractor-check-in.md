# ISN contractor check in (badge scan, lookup, identity, terms)

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (b3b9fcaa), 2026-12-10.
> **Status:** Partial — scan, ISN-ID lookup, identity gate and Empower terms are implemented on both platforms and unit-tested, but only against the **MOCK** environment (no kiosk APIM/Auth0 path yet, `AGENTS.md`). Two hard blocks (company blocking, lapsed subscription) are built but **unreachable** until the services are regenerated, and nothing tells the host when a contractor abandons the flow.
> Strings: [`docs/translations/contractor-check-in.xlsx`](../../translations/contractor-check-in.xlsx) (125 strings)

Shared paths below are relative to `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`. The QuickCheck step that follows is in [`quickcheck-requirements.md`](quickcheck-requirements.md); the requirement screens it opens are in [`requirements-fulfillment.md`](requirements-fulfillment.md).

## Purpose

An ISN contractor identifies themselves at the kiosk with their ISN ID badge (scan or typed), confirms who they are, gives a phone or email if their profile has none, and goes on to the QuickCheck list that decides whether they can check in. It is the native version of the web kiosk's Integrated Badging flow (Epic 314440; Features 328543, 328744, 328768, 326265, 340196, 346156, 351059 in `docs/product/product-overview.md` §4).

## Screens and where they live

The flow is three tracker steps: **Scan → Identity → Requirements** `^[code: navigation/flow/ContractorFlow.kt]`.

| Screen | Shared logic | Android (`composeApp/src/main/kotlin/…/ui/contractor/…`) | iPad (`iosApp/iosApp/Screens/Contractor/…`) |
|---|---|---|---|
| Scan (step 1) | `contractor/scan/` + `scanner/` (read rules) | `scan/ContractorScanStep.kt`, `scan/components/ContractorScanCameraArea.kt`, decoder `ui/scanner/components/ZxingCppAnalyzer.kt` | `Scan/ContractorScanStep.swift`, `Scan/Views/ContractorScanCameraArea.swift`, decoder `iosApp/iosApp/Scanner/Capture/AVFoundationBarcodeDecoder.swift` |
| ISN-ID lookup (step 1, alternative) | `contractor/lookup/` | `lookup/ContractorLookupStep.kt` | `Lookup/ContractorLookupStep.swift` |
| Identity gate (step 2): "Is This You?", Profile Confirmation, contact form, hard block, notices | `contractor/gate/`, `contractor/identity/`, `ContractorSearchRelay.kt` | `gate/ContractorGateStep.kt`, `gate/components/*` | `Gate/ContractorGateStep.swift`, `Gate/Views/*` |
| Empower terms (step 3, when owed) | `contractor/terms/` | `terms/ContractorTermsStep.kt` | `Terms/ContractorTermsStep.swift` |
| Flow chrome (tracker, top bar) | `contractor/ContractorStepStore.kt` | `flow/ContractorFlowHost.kt` | `Flow/ContractorFlowHost.swift` |

## User journey

Entry points `^[code]`: the **ISN Contractor** tile on Home (shown only when the location has `contractorBadging.isEnabled`, `session/home/SessionHomeTile.kt`); **ISN Contractor Scan In** on the Check-in search; **Are you an ISN Subscriber? Scan in Here** on the Register type step (shown only when `isEnabled`, `register/type/RegisterTypeViewModel.kt`).

1. **Scan.** The front camera opens (permission requested the first time) with the title "Scan ISN-ID Barcode" and the status line "Scanning ID Barcode…". Below it: manual entry ("Input ISN-ID Manually", digits only, up to 8), **Help Me Find My ISN-ID**, **I Don't Have an ISN-ID**.
   - A badge is accepted only after **two identical reads in a row** (Code 39 has no checksum). Outer spaces and the Code 39 `*` start/stop characters are stripped first `^[code: scanner/BadgeRead.kt:11]`. A read of **fewer than 8 digits only** is a partial read and is **ignored silently** (no error, the camera keeps scanning); a read with any other character, or more than 8 digits (with or without `ISN-`), is rejected with "Unable to validate ISN ID, please try again." and a red frame `^[code: scanner/ScannedIsnId.kt:13-20]`; a valid one turns the frame green, plays a haptic and runs the search.
   - No match → same message, camera pauses 3 s ("The Scanner is Opening Again. Please Wait."), and the same badge is ignored for one more pause so a held badge is not searched every second. A 400 or a failure pauses 5 s ("Enter a valid ISN ID." / "Something went wrong. Please try again.").
   - Typed ID: Search is enabled with any text; a value that is not 8 digits shows "Enter a valid ISN ID." without calling the server.
   - Camera denied → "Turn On Camera" and a settings prompt ("Camera Access / Open Settings / Not Now"); no usable camera → manual entry only; **120 s** with no read → "The scanner turned off after 2 minutes without a scan." with **Resume Scanning**.
   - **Help Me Find My ISN-ID** lists where to look (ID card, Empower/ISNetworld app, company ISN Admin) with a way to the lookup. **I Don't Have an ISN-ID** leaves for Register with the Contractor type preset (purpose-of-visit path, `non-isn-contractor.feature`).
2. **ISN-ID lookup** (from Help, or directly): last name ("Last Name in ISNetworld") plus **either** email **or** phone (toggle "Search by Email" / "Search by Phone", country code for phone). Search runs the same `POST /contractors/searches`. Profiles without an ISN ID are dropped from the result `^[code: contractor/lookup/ContractorLookupRules.kt:50-53]`. One match → the gate by ISN ID, which **searches again** (a second `POST /contractors/searches`) and asks "Is This You?"; several → a list on the lookup itself, pick one → the gate with that person's ISN ID and ids (it re-reads the profile but skips a second "Is This You?") `^[code: ContractorLookupRules.kt:55-70]`; none → "No results found, please check your details and try again." plus **Not an ISN Subscriber? Click Here to Register as a Visitor**.
3. **Identity gate.** Reads the profile (the scan hands over its answer, so it doesn't search twice), then:
   - one profile → **Is This You?** card with photo/initials, name, company: *Yes, Continue* / *Cancel* (back to the opener);
   - several profiles (one person at several companies, or several people) → **Profile Confirmation**: pick one, then *Yes, Continue*;
   - **after** the visitor confirms (Is This You? or Profile Confirmation), a profile with neither email nor phone gets the **We need additional information** form (email, phone with country code); at least one is required and a filled one must be valid; errors show only after a refused Continue `^[code: contractor/gate/ContractorGateViewModel.kt:131-135,158-181]`;
   - then `POST /contractors/visits` ("Opening your visit") creates or returns today's visit and the QuickCheck; with no session location the gate shows "Something went wrong" **without calling** `^[code: ContractorGateViewModel.kt:187-188]`;
   - a hard block (suspended, company blocking, lapsed subscription) → modal with one button, **Return to Home**;
   - failures show on the step with **Try Again** ("Unable to validate ISN ID, please try again." goes back to the opener; "Something went wrong. Please try again." repeats the call).
4. **Empower terms** ("Outstanding Requirements") appear only when the contractor owes an online training or worker acknowledgement: checkbox "I have read and agree to the User Agreement and Privacy Policy." enables **I Agree**, which opens QuickCheck. Otherwise the gate goes straight to QuickCheck.
5. **Cancel** on any step asks "Cancel Check In" ("…you will have to start over…"); confirming goes Home. On the gate it opens only when no sheet, modal or loader covers the top bar (the contact form is allowed) `^[code: ContractorGateViewModel.kt:228-238]`.

## Business rules

- **Identity rule** `^[code: contractor/identity/ContractorIdentityRule.kt]`, first row that applies wins: two or more usable profiles → Profile Confirmation (suspended ones included); one usable and suspended → suspended modal at once, no visit; one usable with no email/phone → `MissingContact`; one usable → Is This You?; no usable but a suspended result → suspended; else not found. A usable profile has positive `employeeId` and `company.id`; the same employee at the same company counts once; a blank email or empty phone counts as missing. The gate rebuilds its decision from the profile list, so `MissingContact` and `IsThisYou` look the same to the visitor: "Is This You?" first, the contact form after confirmation `^[code: contractor/gate/ContractorGateViewModel.kt:128-140]`.
- **Suspension and blocks belong to one profile**, so someone suspended at one company can still check in for another. Order of the hard blocks: company blocking → lapsed subscription → suspension `^[code: contractor/gate/ContractorGateBlockRule.kt]`. A block can only be left through Return to Home (back, scrim and system back all go Home).
- **A suspended QuickCheck blocks even on 200/201** of the walk-in `^[code: ContractorGateWalkInRule.kt]` `^[web: 351059, 409693]`.
- **Contact details** `^[code: ContractorGateContactRule.kt]` `^[web: 340196]`: sent as `contact` of the walk-in only, never written back to ISNetworld; email trimmed and lowercased; US phone must be exactly 10 digits, other countries a plausible length; punctuation dropped; a country code typed in front of the number is removed so it is not sent twice. The server's `400 contact_information_required` / `invalid_email` re-opens the form with errors.
- **Walk-in** `^[code]` + `^[mock: kiosk-levers.md]`: the visit uses the location's contractor defaults (Contractor type, purpose, default host); if the contractor already has a visit today the server returns it (mock ISN-00000001 → 200 existing visit) `^[web: 330132]`. `404 contractor_not_found` → "Unable to validate ISN ID"; `404 location_not_found` or any other failure → "Something went wrong".
- **Terms rule** `^[code: contractor/terms/ContractorTermsRule.kt]`: owed when the outcome is outstanding and an `online_training` or `worker_acknowledgement` **module** is neither green nor waived (the module status decides, not its line items).
- **Timers.** Scanner idle **120 s**, rejected-read pause **3 s**, search-error pause **5 s** are constants in `ContractorScanViewModel` `^[code]` (requirements §9.1, from the web kiosk), **not** read from the session `policy` (see Gaps). The cancel confirmation on scan, lookup and terms closes itself after `policy.confirmationInactivitySeconds` and that close is a state change, not visitor activity `^[code]`; there is no guard for a value of 0 (*inferred*: it would close at once). **The gate's cancel confirmation has no self-closing timer** `^[code: ContractorGateViewModel.kt:228-238]`. Scan, lookup, gate, terms and QuickCheck are watched by the inactivity timer (warning and countdown from `policy`; the mock serves 90 s + 30 s, the app has no default) `^[code: session/inactivity/SessionInactivityTargets.kt]` `^[web: 379123]`.
- **Visitor data.** ISN ID, names, company, email and phone are `@Redacted` in logs; the scan's answer lives in `ContractorSearchRelay` and is dropped when the session ends; each step's ViewModel is ended when it leaves the flow history `^[code: ContractorStepStore.kt]`; profile photos are held in the gate ViewModel's memory (no disk write seen) `^[code: contractor/gate/ContractorGatePhotos.kt]`.
- **Feature flag:** the whole entry is gated per location by `contractorBadging.isEnabled` (Home tile, Register shortcut) `^[code]` `^[web: 341821]`.

## State, actions and effects

| ViewModel | State that matters | Actions (breadcrumb unless noted) | Exits (`NavCommand`) |
|---|---|---|---|
| `ContractorScanViewModel` | `camera` (NeedsPermission, Scanning, Reopening, Paused, Unavailable), `frame` (seeking/recognized/rejected), `status` (Idle, Searching, NotValidated, InvalidId, Failed), `manualIsnId`, `scanAttempt`, dialogs | `SymbolDecoded`, `ManualIsnIdChanged`, `Appeared` are **not** logged (per frame / per keystroke); permission, resume, help, search, cancel actions are | `To(ContractorGate(isnId))`, `To(IsnIdLookup)`, `To(Register(presetContractor))`, `PopTo(Home)` |
| `ContractorLookupViewModel` | mode, last name, email, phone + country, `status` (Idle, Searching, NoMatch, InvalidCriteria, Failed), matches list | form edits, search, pick, register-as-visitor, cancel | `To(ContractorGate(…))`, `To(Register(presetContractor))` |
| `ContractorGateViewModel` | one of `loading` (SEARCHING / OPENING_VISIT), `dialog` (IsThisYou, ProfileConfirmation, ContactNeeded, Blocked), `notice` (NOT_FOUND / FAILED), `showCancelConfirm` | `ConfirmTapped`, `ProfileTapped`, contact edits (not logged), `ContactSubmitted`, `DialogCancelled`, `ReturnHomeTapped`, `TryAgainTapped`, cancel trio | success: `To(ContractorTerms(visitId))` or `To(ContractorQuickCheck(visitId))` with `popUpTo = Home`; `Back`; `PopTo(Home)` |
| `ContractorTermsViewModel` | `locationName`, `isAgreed`, cancel confirm | checkbox, `AgreeTapped`, back, step tap, cancel trio | `To(ContractorQuickCheck(visitId))`, `Back`, `PopTo(Home)` |

State and Action are `@Serializable`, listed in the agent bridge contracts; telemetry follows the repo's `ActionTelemetry` classification `^[code]`.

## Backend calls

| Call | Shared service | When | Mock lever |
|---|---|---|---|
| `POST /contractors/searches` | `ContractorsApiService.searchContractors` | scan, manual ID, lookup, gate (when nothing was relayed) | body `searchCriteria.isnId`: `ISN-00000001` compliant with a visit today · `…02` OT + WACK outstanding · `…03` suspended to 2026-12-31 · `…04` no email/phone · `…05` not assigned, self-assign available · `…06` not assigned, ISN Admin · `…07` waived · `…08` compliant, no visit · `…09` two companies · `…11` company blocks · `…12` subscription lapsed · `…13`/`…14` the Twins (lookup last name `Twin`) · anything else → empty |
| `POST /contractors/visits` | `ContractorsApiService.createContractorVisit` | gate after confirmation (also QuickCheck when opened with employee + company) | `employeeId` 7001 → existing visit; 7004 without `contact` → 400 `contact_information_required`; 9999 → 404 `contractor_not_found` |
| `GET /contractors/{employeeId}/profile-image` | `ContractorsApiService.getContractorProfileImage` | gate photos | 7003–7007 → 404 (initials) |

Typed, scan and lookup searches add the `ISN-` prefix themselves. Lookup criteria: `lastName` trimmed plus only the toggle's email or phone `^[code: contractor/lookup/ContractorLookupRules.kt]`.

## Tablet and kiosk behaviour

- **Camera.** Android uses CameraX with zxing-cpp restricted to **Code 39 (standard)** and **Code 128**, front camera when the device has one, **otherwise the back camera** `^[code: ui/scanner/components/KioskCameraLens.kt]`. iPad uses AVFoundation metadata with `.code39` and `.code128` on the front camera (wide, ultra-wide or TrueDepth); Mod-43 is deliberately off `^[code: AVFoundationBarcodeDecoder.swift]`. The torch toggle exists but only appears when the camera has a torch (front cameras rarely do).
- **Brightness** goes to 100% while the scan step is on screen and is restored after, on both platforms (`MaxScreenBrightness.kt`, `ContractorScanFullBrightness.swift`) `^[code]` `^[web: 326265]`.
- **Keyboard.** Android: number keyboard with a Search IME key for the ISN ID. iPad: the docked number pad is forced because iPadOS 26's floating pad stays put, posts no keyboard notifications and has no Search key (`ContractorScanDockedNumberPad.swift`) `^[code]`. Contact form: email / phone keyboards on iPad; Return advances and the last field submits `^[code: ContractorGateAction.ContactSubmitted]`.
- **Orientation.** The Android manifest still declares `sensorLandscape`, but targetSdk 36 ignores it on windows of
  600 dp or wider and commit `7965ca66` dropped the runtime landscape request, so on tablets these screens must work in
  portrait `^[code: composeApp/src/main/AndroidManifest.xml:43-56]`; iPad's `KioskOrientation` returns `.all` on iPad `^[code: DesignSystem/Core/Layout/KioskOrientation.swift]`. Portrait layouts of these screens were not checked — `^[inferred]` nothing in the code locks them to landscape; see ADR-0002.
- **Lifecycle.** The scan restarts the camera when the app returns to the foreground (`ON_RESUME` / `scenePhase`) and again on `Appeared` after Back from the gate.
- **Idle and visitor data**: see Business rules. The scan's own 120 s idle is separate from the session's inactivity warning.

## Android vs iPad

Behaviour is shared (one ViewModel per step); differences are in the platform layer.

| Aspect | Android | iPad | Verdict |
|---|---|---|---|
| ISN-ID keypad | number keyboard, Search IME action | docked number pad, no Search key (field has its own Search button) | platform convention (iPadOS 26 workaround) |
| Dialogs | Compose sheets/modals | system alerts and sheets | platform convention (`native-ux.md` §1) |
| No front camera | falls back to the back camera | front camera required by the capture session (reports the camera unavailable) | **finding** — the wiki says front camera; Android's fallback is undocumented, and the iPad's own photo screen does fall back (`RequirementsPhotoLens.swift`), so the iPad is inconsistent with itself |
| Camera settings prompt | dialog | alert | platform convention |

String-table parity findings for this feature (generated by `.claude/skills/kiosk-translation/scripts/strings_tables.py`):

- `contractor_scan_flow_back`, `…flow_cancel`, `…settings_close`, `…help_close`, `…cancel_close`, `contractor_lookup_cancel_close`, `contractor_terms_cancel_close`, `contractor_gate_close` (Android only): labels for the close/back glyphs. Visible copy is the same; iPad takes its Back/Cancel from the shared `General` actions and system alert buttons `^[inferred: not every iPad counterpart was located]` — string organisation, not a behaviour difference.
- `contractor_gate_profile_line` (Android only, `%1$s · %2$s`): Android composes company · ISN ID from a string, iPad in Swift (`ContractorGateText.swift`) `^[inferred]` — low risk, but a translator should know the middle dot is a separator.
- `contactPhoneExample`, `phonePlaceholder` (iOS only, value `%@`): pass-through strings that show text built in code. **Do not translate.**

Wording worth knowing: the scan's cancel message says "…you will have to choose ISN Contractor from the dashboard" while every other cancel says "…start over from the beginning"; both mirror the web kiosk `^[code: strings]`.

## Test ids and tests

- Test ids: `ContractorFlowTestTags`, `ContractorScanTestTags`, `ContractorLookupTestTags`, `ContractorGateTestTags`, `ContractorTermsTestTags` in `contractor/` (one set for Compose, SwiftUI and the QA suite).
- Shared tests (`shared/src/commonTest/kotlin/…/contractor/`): `ContractorIdentityRuleTest`, `ContractorGateViewModelTest`, `ContractorGateBlockRuleTest`, `ContractorGateContactRuleTest`, `ContractorGateWalkInRuleTest`, `ContractorGateEntryTest`, `ContractorScanViewModelTest`, `ContractorScanReadRulesTest`, `ContractorScanManualEntryTest`, `ContractorLookupViewModelTest`, `ContractorLookupRulesTest`, `ContractorTermsViewModelTest`, `ContractorTermsRuleTest`, `ContractorScanToGateTest`, `ContractorSearchRelayTest`, `ContractorStepStoreTest`, redaction tests for gate, lookup and terms, plus `scanner/ScanViewModelTest`, `ScannedIsnIdTest` and `navigation/flow/ContractorFlowTest`.
- iPad tests (`iosAppTests/Screens/Contractor/…`): flow host/copy/models, gate dispatch/photos/step/text/contact field, lookup step/view/keyboard, scan step/view/keyboard/number pad/transition, terms step/pacing/view.
- Android tests are thin: `ContractorFlowActionsTest` and the scanner component tests (`KioskCameraLensTest`, `ScanViewfinderTest`, `ScanPreviewFreezeTest`). The Compose screens are not covered by UI tests in the repo.
- Gherkin: `acceptance/isn-contractor.feature` (scenarios "Scan screen", "The camera scans the ISN-ID card on Android", "Barcode types (Q17)", "Camera permission is denied", "The scanner closes itself", "Manual entry keeps digits only", "ISN ID not found", "One matching profile", "Several matching profiles", "Profile without contact details", "Suspended contractor", "The contractor's company blocks the hiring client", "Walk-in for a contractor with no visit today", "Help find my ISN ID", "The ISN-ID lookup form", "Lookup finds the contractor / finds nobody", "Register as a visitor after a lookup finds nobody") and `non-isn-contractor.feature`. Most Android/native-specific ones are tagged `@not-verified`; "Barcode types (Q17)" and "Walk-in…" carry `@ruling-needed`.

## Gaps and open questions

1. **Company blocking and lapsed subscription cannot trigger.** The code has the rule, modal and copy ("Your Company is Blocking <Hiring Client>", "ISN Subscription Lapsed"), but `ContractorGateProfile.from` reads `blocksHiringClient` and `subscriptionExpired` as `false` because the generated `Company` model lacks `company.isBlocked` / `isSubscriptionExpired` (comment in `ContractorGateProfile.kt`). The QuickCheck model also lacks `isVisibilityBlocked` / `isSubscriptionExpired`, and the check-in errors `contractor_visibility_blocked` / `contractor_subscription_expired` fall into the generic failure. The Mockoon contract on `master` and the mock already serve all of it (ISN IDs `…11` and `…12`), so the **services need regenerating** from the current contract; Gherkin (scenario "The contractor's company blocks the hiring client", tag `@D43`) still says "MOCK gap: needs company.isBlocked (task M1)"; the mock no longer has that gap.
2. **No host notification when a contractor abandons.** The web kiosk notifies the visit's host when a contractor scans red and times out or confirms *Cancel Check In* (`^[web: 379651, 410343]`). The contract and mock have `POST /visits/{visitId}/inactivity-timeouts`, but there is **no reference to it anywhere on `origin/native`**: timeout and cancel only navigate Home. Either the services lack the operation (same regeneration) or the call was never wired — open question for the native team; also whether Cancel Check In should call it (web does, 410343).
3. **The Check-in "ISN Contractor Scan In" shortcut is always shown**, in both UIs, while the Home tile and the Register shortcut respect `contractorBadging.isEnabled`. The wiki says that with the setting off only Check In, Register and Check Out are visible `^[web: 341821]`.
4. **Timers are hardcoded** (120 s scanner idle, 3 s / 5 s pauses) while ADR-0001 proposes every kiosk timer come from `policy`. The 120 s comes from requirements §9.1; the Figma has no scanner timer. Decide whether the scanner idle belongs in `policy`.
5. **Android camera fallback** (back camera when there is no front one) is not in the wiki, which describes the iPad front camera only (`product-overview.md` §4.8, open question on Android scanning). The Gherkin scenario "Barcode types (Q17)" is still `@ruling-needed`.
6. **Real backend unverified.** Everything above was read from code and the mock; no run against STG or a real Auth0/APIM session exists yet.
7. **Figma self-assignment options** (modal vs updated copy/button, "Work In Progress – Self Assign Updates") are still being discussed; the native QuickCheck uses a modal (see `quickcheck-requirements.md`).
8. **Gate cancel never closes itself.** Scan, lookup, terms and QuickCheck close their cancel confirmation after `policy.confirmationInactivitySeconds`; the gate does not. Decide whether that is intended (catalog `DEC-15` in [`../business-rules.md`](../business-rules.md)).
9. **Translation hazards** (`docs/translations/contractor-check-in.xlsx`): the whole Empower User License Agreement is one string (`terms`) and needs legal sign-off before translating; `expiredPhone` is a US phone number inside a string; `identityHint*` quote the button name ('Cancel') in the sentence.
