# Completing requirements on the kiosk (acknowledgement, course, custom fields, photo)

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (b3b9fcaa), 2026-12-10.
> **Status:** Partial — all four requirement types are implemented on both platforms with shared logic and tests, but only against the **MOCK** environment (the course player there is a stub page, not a real SCORM course). Missing against the web kiosk: the 10 s pause after a worker acknowledgement, and group rules ("One / All Item Required to Pass"). The standalone *Custom requirements* screen exists but no flow opens it.
> Strings: [`docs/translations/requirements-fulfillment.xlsx`](../../translations/requirements-fulfillment.xlsx) (96 strings)

Shared paths are relative to `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`. These screens are opened from the Check-in requirements step (visitors) and from the QuickCheck list (ISN contractors); see [`check-in.md`](check-in.md) and [`quickcheck-requirements.md`](quickcheck-requirements.md).

## Purpose

A visitor or contractor with outstanding requirements can finish what the site allows without staff: read and acknowledge a policy document, watch an online training, take a profile photo, and type the site's custom information (a licence plate, a badge number). Everything that cannot be done on the tablet is sent to Empower (QR code) or to the ISN Admin. `^[web: 357763, 374404, 346156]` `docs/product/product-overview.md` §4.5.

## Screens and where they live

| Screen | Shared logic | Android (`composeApp/src/main/kotlin/…/ui/requirements/…`) | iPad (`iosApp/iosApp/Screens/Requirements/…`) | Opened by |
|---|---|---|---|---|
| Acknowledgement (`NavTarget.Acknowledgement`) | `requirements/acknowledgement/`, `pdf/PdfFileStore.kt` | `acknowledgement/RequirementsAcknowledgementHost.kt`, `…Screen.kt`, `components/*`; PDF: `ui/components/PdfDocumentRenderer.kt` (Android `PdfRenderer`) | `Acknowledgement/RequirementsAcknowledgementHost.swift`, `…View.swift`, `Views/*`; viewer pane uses PDFKit | Check-in requirements row "View Document"; QuickCheck row "View Document" |
| Online training (`NavTarget.Course`) | `requirements/course/` (state, URL rules, QR encoder, stub page) | `course/RequirementsCourseHost.kt`, `…Screen.kt`, `components/RequirementsCourseWebView.kt`, `…WebViewClient.kt`, `…EmpowerModal.kt` | `Course/RequirementsCourseHost.swift`, `…View.swift`, `Views/RequirementsCourseWebView.swift`, `…EmpowerSheet.swift` | Check-in row "Watch Video" (owner `Visit`); QuickCheck row "Watch Here" / "Watch in Empower" (owner `QuickCheck`) |
| Profile photo (`NavTarget.PhotoCapture`) | `requirements/photo/` | `photo/RequirementsPhotoHost.kt`, `components/RequirementsPhotoCameraView.kt` (CameraX) | `Photo/RequirementsPhotoHost.swift`, `RequirementsPhotoCaptureSession.swift` (AVFoundation) | Check-in row "Add Photo" only |
| Custom fields | `requirements/custom/` (`CustomRequirementInputs`, `CustomRequirementField`, allowlist) | shown **inline** via `components/CustomRequirementInputList.kt` on the Check-in requirements and QuickCheck screens; standalone `custom/RequirementsCustomHost.kt` | inline via `Views/CustomRequirementInputList.swift`; standalone `Custom/RequirementsCustomHost.swift` | Inline in Check-in requirements and QuickCheck; the standalone screen (`NavTarget.CustomRequirements`) is registered in both routers but **no flow navigates to it** — only the Developer Options screen launcher lists it `^[code: navigation/NavDestinations.kt]` |

## User journey

**Acknowledgement.** The screen reads the acknowledgement for the visitor (`GET /acknowledgements/{id}`), then fetches every attached document, showing the first in the PDF viewer. The agreement checkbox ("I have read and agree to comply with these requirements") opens only after every document loaded; ticking it enables **Acknowledge**. A document that failed shows "Could not open" on its row and a Try Again in the viewer. An already acknowledged one is read-only ("Acknowledged on {date}. This acknowledgement is read-only."). Success returns to the caller, which re-reads the visit or QuickCheck. A 404 (or `acknowledgement_not_found`) **on load** closes the screen with a notice. A 404 **on submit** shows the same not-found notice but **keeps the screen open**, and Acknowledge works again `^[code: requirements/acknowledgement/RequirementsAcknowledgementViewModel.kt:200-208]`; any other save failure keeps it open with "Your acknowledgement could not be saved. Please try again."

**Online training.** The course card shows preview image, duration, status, scoring/attempts and owner; a course that requires consent shows an "I agree" checkbox that enables **Launch Training**. Launch calls `POST /courses/{id}/launches` ("Starting the training…") and opens a full-screen web view; the course finishes by navigating to the exit URL, which closes it and returns to the caller (which re-reads). Back in the player asks "Exit Training — Are you sure…?" (*Leave* / *Keep Watching*). A failed page offers Try Again, which asks for a fresh launch URL (the URL is one-time). A completed course is read-only ("Completed on {date}. Nothing to do here.").
- If the course is not mobile-enabled, the launch answers **any 409** (not only `course_not_mobile_enabled`) `^[code: requirements/course/RequirementsCourseViewModel.kt:307-308]`, or (QuickCheck owner only) the location has `allowTrainingsOnTablet` explicitly `false` (with no session location the course is **not** restricted here, while the QuickCheck row says "Watch in Empower"; see [`quickcheck-requirements.md`](quickcheck-requirements.md) gap 9), the screen opens the **Open in Empower** modal on its own: a QR code for the Empower app link, "Scan the QR Code with your mobile device…", **Continue** when done. Continue or Cancel closes the modal **and goes Back** so the caller re-reads.

**Photo.** Camera permission → live front-camera preview with an oval guide ("Center your face in the oval.") → **Take Picture** → review ("Check your photo, then use it or retake it.") → **Use Photo** uploads (`POST /visitors/{id}/profile-image`, "Saving your photo…") and returns; **Retake** is instant because the camera stays bound. Back with a photo on screen asks "Discard this photo? Your photo has not been saved."

**Custom fields.** Each field shows the location's name and placeholder; a value must be at least 2 characters and match the location's allowlist; an invalid typed value shows "Check the value, for example …" (a field left empty shows no error but keeps the next step disabled). Values are carried by the screen that embeds the fields and sent only with its check-in call.

## Business rules

- **Acknowledgement documents** `^[code: RequirementsAcknowledgementViewModel.kt]`: all documents are fetched up front; only the shown one is written to a file because `PdfFileStore` keeps one file per directory and deletes the previous on the next write; the agreement stays closed until all documents loaded; `acknowledge` sends `visitorId` to `POST /acknowledgements/{id}/completions`. Server paths are sanitised before being used as file names. **The staged PDF stays in the app-private cache after the screen closes** until the next write or the OS reclaims it `^[code: pdf/PdfFileStore.kt]` (the documents are site policies, not visitor data).
- **No 10 s pause after a worker acknowledgement.** The web kiosk waits 10 s after a WACK before continuing (`docs/product/web-kiosk-reference.md`); the native screen goes Back as soon as the completion call succeeds. The only 10 s in this code is the photo capture timeout.
- **Course rules** `^[code: RequirementsCourseState.kt, RequirementsCourseViewModel.kt]`: runs on the tablet only when `isDeviceEnabled` (mobile enabled) and not tablet-restricted; consent shown only when required and runnable; launch enabled only when loaded, runnable, not completed, not launching and consent given. The launch request carries `requirementOwnerType` (`visit` or `quick_check`), `exitUrl = isnkiosk://course-exit` and the device model/OS. The Empower link is the Remote Config value `empower_app_link`, encoded to a QR **inside the shared module** (`CourseQr*`).
- **Web view is locked down** `^[code: RequirementsCourseUrlRules.kt]`: only the course itself and its exit; https only; the page may stay on the launch host or a host under the same parent domain; frames may load any https page; every other scheme (`intent:`, `mailto:`, `tel:`, `market:`, `file:`) and other sites are blocked; `about:blank` allowed; new windows are judged as the main page. JavaScript, DOM storage and inline media are on, file/content access off (Android); multiple windows off.
- **No residue between visitors**: Android clears cookies, web storage and cache when the player closes (`RequirementsCourseWebData.kt`, `webView.clearCache`); iPad uses a non-persistent website data store `^[code]`. The MOCK stub page deliberately reports whether data from an earlier launch survived.
- **Inactivity** `^[code: session/inactivity/SessionInactivityTargets.kt]` `^[web: 393701]`: while the course web view is open the session's `isCourseWebViewOpen` flag suspends the inactivity watcher (the Course target is unwatched from the moment it opens, "because a training can run 20 minutes and more"); it drops when the web view closes or the ViewModel is cleared, and a full warning period (from `policy`) starts again `^[code: session/inactivity/SessionInactivityViewModel.kt:49-54]` (tested: `SessionInactivityViewModelTest`). Because the Course screen is never watched, **a course card left open before Launch has no timeout** `^[inferred from SessionInactivityTargets.kt:26]`.
- **Confirmation timers**: the Exit Training confirmation and the Empower modal close themselves after `policy.confirmationInactivitySeconds` (only when it is above 0); closing the Empower modal also goes Back `^[code]`.
- **Photo** `^[code: requirements/photo/*]`: front camera; the oval is 75% of the frame's shorter side (aspect 0.75); the picture is cut to a square with a 1.2 margin around the oval, scaled to **at most 512 px**, encoded as **JPEG at 85%**, base64 in the body. The image is held only in the ViewModel's memory (a `StateFlow` that is nulled on discard and on clear); it is not part of State, so no log or agent-bridge reply carries it. A capture the platform never answers frees Take Picture after **10 s**. Upload errors: 404 → Back silently; 400 → "The photo could not be read. Please retake it." (Use Photo disabled); others → "Your photo could not be saved. Check the connection and try again."
- **Custom field validation** `^[code: requirements/custom/CustomRequirementAllowlist.kt]`: the location's pattern is an ICU regex tested with *find* semantics (its own anchors decide); a JavaScript literal `/…/flags` is still read; a blank or non-compiling pattern applies none so a bad configuration cannot lock visitors out (the server validates again at check-in). Values are trimmed. Contractors get the location's `contractorBadging.customRequirements`; visitors get the custom items of their visit `^[code: CustomRequirementInputs.kt]`. **There is no maximum length** in shared code or either UI; both platforms type in capitals with autocorrect off `^[code: composeApp/…/custom/components/CustomRequirementInputField.kt:55-56; iosApp/…/Custom/Views/CustomRequirementInputField.swift:41-42]`. The location's `valueAllowlistRegexFlags` is not in the models, so flags apply only when the pattern is written as a JS literal.

## State, actions and effects

| ViewModel | State that matters | Notable actions | Exits |
|---|---|---|---|
| `RequirementsAcknowledgementViewModel` | `load`, `details`, `files` (None/Loading/Ready/Failed per document), `shownDocumentId`, `isAgreed`, `isSubmitting` | `DocumentTapped`, `DocumentRetryTapped`, `DocumentRendered` (not logged), `AgreementChanged`, `AcknowledgeTapped`, `BackTapped` (blocked while submitting) | always `Back`; effect `ShowNotice(NotFound | SubmitFailed)` |
| `RequirementsCourseViewModel` | `load`, `details`, `preview`, `isConsentGiven`, `isLaunching`, `player` (launch URL `@Redacted`, page Loading/Loaded/Failed, leave confirm), `empower` | `ConsentChanged`, `LaunchTapped`, `PageFinished` (not logged), `ExitReached`, `PageRetryTapped`, `LeaveConfirmed`, `KeepWatchingTapped`, `EmpowerContinueTapped/CancelTapped` | always `Back`; effect `ShowNotice(NotFound | LaunchFailed)` |
| `RequirementsPhotoViewModel` | `camera` (CheckingPermission, Starting, Ready, PermissionDenied, Unavailable), `isCapturing`, `hasPhoto`, `isUploading`, `error` (CaptureFailed, UnreadablePhoto, UploadFailed), discard dialog; the JPEG is a separate `photo` flow | `CameraPermissionResolved`, `TakePictureTapped`, `PhotoCaptured`, `RetakeTapped`, `UsePhotoTapped`, discard pair | always `Back` |
| `RequirementsCustomViewModel` | `requirements` (fields + values), `load` | `ValueChanged` (not logged), `DoneTapped` (stays disabled until every field validates) | `Back`; with a visit id it hands values to `CheckInCustomRequirementsStore` for the review step |

The Android Acknowledgement and Course screens show their notices as a Toast; the iPad shows the Acknowledgement notice as a system alert with an OK (`RequirementsAcknowledgementNoticeAlert`, "the iPad's counterpart of the Android toast") `^[code]`.

## Backend calls

| Call | Shared service | When | Mock lever |
|---|---|---|---|
| `GET /acknowledgements/{id}` | `RequirementsApiService.getAcknowledgement` | screen load / retry | `8801` not acknowledged · `8802` acknowledged, two documents · `8803` two documents, the second fails (500) · other → 404 |
| `GET /acknowledgements/{id}/documents/{documentId}` | `getAcknowledgementDocument` | per document, retry | `8801`/`8802` any → PDF; `8803`/`d-8803-2` → 500 |
| `POST /acknowledgements/{id}/completions` | `completeAcknowledgement` | Acknowledge | `8999` → 404, else 204 |
| `GET /courses/{id}` | `getCourse` (owner type `visit` / `quick_check`) | screen load | `77777777-…-1001` Site Orientation, mobile-enabled · `…1002` H2S Awareness, completed · `…1003` Crane Signalling, not mobile-enabled · other → 404 |
| `GET /courses/{id}/preview-image` | `getCoursePreviewImage` | when the course has one | `…1003` → 404 |
| `POST /courses/{id}/launches` | `launchCourse` | Launch / Try Again | `…1003` → 409 `course_not_mobile_enabled`; `…1999` → 404; else a launch URL after 1.5 s |
| `POST /visitors/{id}/profile-image` | `VisitorsApiService.uploadVisitorProfileImage` | Use Photo | Priya Patel's upload turns visit `…0005`'s photo green (global mock variable, shared by everyone on the mock, cleared only by restarting it) |

On the MOCK environment the launch URL points at a host that does not exist, so the web view shows `RequirementsCourseStubPage` ("Mock course player" with *Finish Training* → exit URL, plus two links that try to leave and must be blocked). A real course player has not been exercised `^[code: usesStubPlayer]`.

## Tablet and kiosk behaviour

- **Camera/photo**: front camera on both (Android `KioskCameraLens`: front if present, else back); permission denied shows "The camera is not allowed for this app. Ask the front desk to allow camera access, then try again." — wording aimed at the guard.
- **PDF viewing**: Android renders pages with `PdfRenderer` (white background composited; it cannot be used concurrently, which shapes `PdfDocumentRenderer`); iPad uses PDFKit. Large documents and landscape/portrait behaviour of the viewer were not verified.
- **Keyboard**: custom fields use each platform's keyboard handling (`RequirementsCustomKeyboard.swift` on iPad; `RememberHideKeyboard.kt` on Android); the iPad course screen has its own keyboard handling (`RequirementsCourseKeyboard.swift`) `^[inferred: purpose not read]`.
- **Orientation**: the Android manifest still declares `sensorLandscape`, but targetSdk 36 ignores it on windows of
  600 dp or wider, and commit `7965ca66` dropped the runtime landscape request, so on tablets every screen must work
  in portrait ^[code: `composeApp/src/main/AndroidManifest.xml:43-56`]; iPad `KioskOrientation` allows all orientations; portrait layouts of these screens were not checked.
- **Visitor data**: the photo and the launch URL never reach logs (`@Redacted` / not in State); photo bytes are dropped on discard or when the ViewModel is cleared; the web view's cookies/storage are cleared (see rules). The acknowledgement PDF stays in the cache (policy document).
- **Idle**: the inactivity watcher covers the acknowledgement, photo and custom screens and is suspended during a course.

## Android vs iPad

One ViewModel per screen; differences are presentation.

| Aspect | Android | iPad | Verdict |
|---|---|---|---|
| Notices | Toast | system alert with OK (acknowledgement) | platform convention (documented in the iPad code) |
| PDF viewer | `PdfRenderer` | PDFKit | platform |
| Web view data | cookies/storage/cache cleared on close | non-persistent store | equivalent |
| Camera for photo | CameraX | AVFoundation capture session | platform |
| Top bar title | `…top_bar_title` ("Acknowledgement", "Online Training", "Site Requirements", "Photo") | course has `topBarTitle`; acknowledgement, custom and photo show a heading in the content (`title`) | **finding to check** in side-by-side screenshots: copy differs only in where it sits |

String-table parity findings:

- `requirements_acknowledgement_top_bar_title`, `requirements_custom_top_bar_title`, `requirements_photo_top_bar_title` (Android only): the Android top-bar titles above; see the last row of the table.
- `noticeOk` (iOS only): the OK button of the iPad's alert notice; Android uses a Toast with no button.
- `siteText` (iOS only, value `%@`): pass-through of the location's configured text. **Do not translate.**
- `factScoringValue` ("text differs"): the same sentence — "Pass at N% · N attempt(s) left" — built as one plural on Android and as a plural substitution on iPad; the generated table does not model substitutions, so this is a false positive in the tool, not a copy difference.

## Test ids and tests

- Test ids: `RequirementsAcknowledgementTestTags`, `RequirementsCourseTestTags`, `RequirementsPhotoTestTags`, `RequirementsCustomTestTags` (custom field n = `RequirementsCustomTestTags.field(list, n)`, reused by the Check-in and QuickCheck screens).
- Shared tests (`shared/src/commonTest/kotlin/…/requirements/`): acknowledgement (`…ViewModelTest`, `…DetailsTest`, `…ModuleTest`, `DeletingPdfFileStore`), course (`RequirementsCourseViewModelTest`, `…UrlRulesTest`, `…DetailsTest`, `…QrCodeTest`, `…StubPageTest`), photo (`RequirementsPhotoViewModelTest`, `…FramingTest`, `…UploadTest`), custom (`CustomRequirementAllowlistTest`, `…FieldTest`, `…InputsTest`, `RequirementsCustomViewModelTest`), plus redaction tests per screen and `checkin/requirements/CheckInCustomRequirementsStoreTest`.
- iPad: acknowledgement host/view/notice, course (device, empower push, host, keyboard, leave pacing, navigation policy, text, view, web coordinator, web view), custom (host, keyboard, view), photo (host, pacing, model, session event, view).
- Android: components only — `RequirementsCourseExitCopyTest`, `RequirementsCourseLabelsTest`, `RequirementsCourseNavigationHandlingTest`, `RequirementsCourseWebDataTest`, `CustomRequirementFieldTextTest`. No Compose UI tests for the acknowledgement, photo or custom screens.
- Gherkin (`acceptance/requirements.feature`): "Requirement rows", "Acknowledge a document" (`@verified-web`), "Read the acknowledgement document", "Leave a training course" (`@verified-web`), "Finish a training course", "A course that cannot run on the tablet", "Camera permission for the photo", "Add a profile photo" (`@native-change`), "Custom requirement inputs" (`@verified-web`), "Custom values are sent with the check-in"; `privacy.feature` "Nothing from an earlier visitor can be reached" (`@not-verified`).

## Gaps and open questions

1. **10 s pause after WACK is missing** (web `docs/product/web-kiosk-reference.md`). Was it intentional (product wants it gone) or an oversight? Nothing in the Gherkin mentions it.
2. **Group rules are not displayed.** `requiredToPass` ("one" / "all") is decoded for modules and line items but never shown; the Figma Training Groups frames and WRK 2.0 (PBI 428568) show "Complete One to Pass" / "One Item Required to Pass" badges. A group's children only appear while the group is outstanding (QuickCheck cards), which hides what is already done.
3. **Real course player untested.** The MOCK stub covers navigation rules and cleanup, but not a real SCORM session, long trainings (the inactivity suspension exists because they can last 20+ minutes), or the exit URL a real player emits (`isnkiosk://course-exit` replaces the web's `/kiosk/course-exit` route).
4. **Standalone Custom requirements screen is orphaned** (reachable only from the Developer Options launcher). Decide whether to delete it or use it (it can pre-fill a visit's values and hand them to the review step).
5. **Photo is only reachable from the Check-in requirements row** ("Add Photo"); a QuickCheck item is never a photo. The wiki lists the profile photo among the requirements a visitor completes on the kiosk after registering (`docs/product/product-overview.md` §4.3), so confirm that the native Register flow lands on the Check-in requirements step (see `register-visit.md`).
6. **Acknowledgement PDFs persist in the cache** after the screen closes. Acceptable for policy documents, but confirm none of them can carry visitor-specific content.
7. **Course screen has no inactivity timeout before Launch** (web 393701 only asks to suspend the watcher while a training runs). The suspension and the fresh idle period after the course closes are confirmed and tested; the unwatched card before Launch is not covered by any rule (catalog `DEC-16` in [`../business-rules.md`](../business-rules.md)).
8. **`AGENTS.md` says nothing about the 10 s photo timeout, 512 px / JPEG 85 or the oval guide**: product values chosen in code ("the contract sets no size"); confirm with design.
9. **Custom-field length: Gherkin vs code.** `acceptance/requirements.feature:120` says "the value is limited to <max> characters" (10 in its examples); the code has no cap, and an 11-character value is rejected only if the location's pattern says so. Decide which is right (catalog `DEC-17`).
10. **Translation hazards** (`docs/translations/requirements-fulfillment.xlsx`): `empowerMessage` references the app name and a tap on "Continue" by name; `permissionDenied` addresses the front desk; `siteText` and `%@` pass-through strings must stay untranslated.
