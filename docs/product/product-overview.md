# Product overview — VMS Kiosk (Checkpoint)

Sources: ADO wiki *Empower Products / VMS (Visitor Management System) / Functionality & Business Rules - Kiosk
(Checkpoint)* (page 6433, last completeness review 2026-05-15, status "In Progress"), Epic
[314440](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/314440) and its child Features. Pulled 2026-11-26. The wiki describes the
**shipping wrapper** (React web kiosk inside a native shell). The native rewrite on `native` must reproduce these
rules; where the native BFF contract or the repo's Gherkin differ, the repo wins and the difference is noted in
`docs/engineering/sources-of-truth.md`.

## 1. What it is

**VMS** (Visitor Management System) lets an ISN **hiring client (HC)** manage everyone who visits its sites.
**Checkpoint** (a.k.a. Kiosk) is the VMS app that stands at a site entrance on a tablet: visitors register, check in
and check out by themselves, and ISN contractors prove they meet the site's requirements before they get in.

Release history: iOS wrapper released 2025-07-01; Android wrapper not yet released; Contractor Integrated Badging
first features Q1 2026, rest in progress. The native app (this hub's main target) is in development.

## 2. Shared compliance data

The kiosk **scans** the ISN ID card barcode (Code 39 / Code 128) to identify the contractor. A visit registered in the
portal or on the kiosk is the same visit in the backend. Some requirements cannot be completed on the kiosk; it then
shows **"Watch in Empower"**, a QR code that sends the contractor to finish the training on their own phone (the label
is the app's literal copy).
QuickCheck status vocabulary:
`GREEN` (met), `GREEN_WAIVED` (waived), `RED` (not met), `RED_SUSPENDED` (suspended by the HC). A change to a status,
a requirement type or the barcode format affects every app that reads it and must be raised with their owners.

## 3. Users

- **HC user / guard**: signs in with ISN HC credentials, needs the **VMS Kiosk** permission and an active login, picks
  the account and the location, then leaves the device to visitors. Only they can sign out.
- **Visitor**: anyone arriving at the location (visitor, employee, truck driver… per the location's visitor types).
- **ISN contractor**: a visitor who is an ISNetworld subscriber, identified by ISN ID, subject to QuickCheck.
- **VMS administrator** (portal, not kiosk): configures locations, visitor types, requirements, contractor badging.

## 4. Journeys and business rules

### 4.1 Sign in and session
- Login with ISN HC credentials; without the VMS Kiosk permission or an inactive user → error. Data is scoped to the
  HC account signed into. Native: account picker from `GET /accounts` (`hasKioskAccess`), session from
  `GET /sessions/current` (403 `kiosk_access_denied`).
- The session never ends on its own; it ends only when the HC user signs out from the side menu (wrapper: Lime
  persistent-session APIs; native: heartbeat on `GET /sessions/current`, end on 401).
- Idle timers on screen (warning, countdown, back to location home) are client behaviour driven by the session
  `policy`, not a session end. Web kiosk values: 90 s idle → 30 s countdown; success screens return home after 30 s;
  inactivity is suspended while a course is open (`docs/product/web-kiosk-reference.md`).

### 4.2 Location
- After login the HC user selects a location (configured in the portal's Location Settings).
- **The location cannot be changed without signing out**, so visitors cannot move the kiosk to another site.

### 4.3 Register a new visit (not prescheduled)
- "Register" runs the same stepper as the portal registration.
- If the selected visitor type has requirements (profile photo, WACK, online training) they can be completed on the
  kiosk.
- **Contractor during registration** (F330675): choosing visitor type *Contractor* asks for an ISN ID (scan or manual).
  Valid + compliant → pre-filled name/company, green status. Non-compliant → outstanding requirements, complete the
  available ones. Invalid / not found → error, registration cannot continue until a valid ID is entered.
- **"Are you an ISN Subscriber? Scan in Here"** on registration (F328768): a scan pre-fills the contractor's data,
  selects *Contractor* and jumps to *Purpose of Visit*.
- **"Help me find my ISN-ID"** (F328744): lookup by *Last Name + Email* or *Last Name + Phone*; result shows name,
  company, ISN-ID for confirmation and fills the form. Errors for no results / invalid data.

### 4.4 Check in
- Any registered visitor (kiosk or portal) can check in. Outstanding requirements must be completed first.
- Search by first name, last name or company, pick the result. **One person at a time.**
- Search results (F342339) separate today's prescheduled visits from directory visitors without an appointment, and
  route: scheduled → check in to the booked visit; unscheduled non-contractor → pre-filled registration; unscheduled
  contractor → new visit + check in.
- **ISN Contractor entry** (F328543): a distinct home button, visible only when the location has *Enable Contractor
  Kiosk Badging* (F341821, takes effect immediately). Identify by badge scan or manual ISN ID → profile from
  ISNetworld → **"Is This You?"** confirm. Deny → retry or standard registration. Cancel to home at any point.
- **"Scan in Here" on check-in** (F328768): a scan finds the pre-registered visit and goes straight to requirements.
- **Suspended contractors** (F351059) can never check in: button disabled, clear warning, evaluated even when the
  location has no requirements.
- **Missing contact info** (F340196): a contractor without phone or email is asked for it; saved in VMS only, not
  synced back to ISN.
- **Default host** (F330132): each location must have a default host for contractor kiosk check-ins; optional
  notification to that host on check-in.

### 4.5 Requirements (contractor)
- Requirements screen (F328761) shows the contractor profile and each requirement type (Drug Test, WACK, Online
  Training, plus `work_type` requirements — F351059) with status: red not met, green met, green *Waived*.
- **Check In is enabled only when every requirement is met or waived.**
- "Watch in Empower" for applicable trainings → QR modal to continue on a phone.
- **Self-assignment** (F340054): missing QuickCheck requirements + self-assignment available → offer it; accept →
  assigned via API, continue; decline → confirm cancelling the check-in; not available → "contact your ISN Admin".
- OT runs in the ISN SCORM engine (progress handled by SCORM). WACK is a PDF (Syncfusion in the wrapper) signed on the
  kiosk, progress via Red Spades API. Profile photo: camera permission owned by MobE, capture/display by VMS.
- Contractor profile photos (F346156) appear in scan/lookup, search results, confirmations and CICO, fetched live.

### 4.6 Check out
- Any checked-in visitor (portal or kiosk) taps Check Out on home, searches by name or company, selects, confirms.
  The wiki says one person at a time; the web kiosk and the native app allow selecting several (`docs/product/features/check-out.md`). Check-out tiles show masked contact info (F328764).

### 4.7 Back office effects (portal, not kiosk UI)
- Kiosk contractor check-ins appear immediately on the Visitor Log (type *ISN Contractor*, compliance Met / Not Met
  / Waived, ISN ID from the scan) and the Visitor Directory (F330646, F351065).

### 4.8 Scanning (F326265)
- iPad **front camera**, opens automatically on the scan page, auto-detects Code 39 and Code 128 (no capture tap),
  brightness 100% while scanning, camera permission must already be granted. Wrapper uses AVFoundation. Test with ISN
  ID cards from Wallet.

### 4.9 Translation (F335864)
- Every visitor-facing string is translated (wrapper: ISN Translation API resources; missing keys render
  `XXmissing textXX`). Native: per-screen string files / String Catalogs (repo `AGENTS.md`).

## 5. Teams and integrations

| Team | Owns for the kiosk |
|---|---|
| Software Engineering VMS (DTI + ISN) | VMS product, portal, kiosk flows |
| MobE | App shell, camera permissions, native barcode scanning |
| Lime | Authentication / persistent session |
| Red Spades | WACK retrieval and progress, Visitor QuickCheck API (compliance, suspended, work-type) |
| Green Aces | Assign OT and WACK, location requirements in WRK on registration |
| Emerald | Complete / view OT, list of mobile-compatible trainings |

## 6. Design and API references

- **Screens, flows and designer annotations captured from Figma: `docs/product/design-reference.md`** (Kiosk 2.0, PI 12).
- Figma, Kiosk: https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/222303-VMS-Kiosk (V 2.0.0 page: node 15707-16324)
- Figma, Contractor Integrated Badging: https://www.figma.com/design/yIcxwl162vEpf3shNxYcSg/269953---VMS---Kiosk-Contractor-Badging?node-id=2290-21585
- Stoplight: Develop › reference › VMS (web). Native BFF draft: Mockoon `specs/VMS-Kiosk/VmsKiosk_v1.yaml`.

## 7. Epic 314440 — Contractor Integrated Badging via Kiosk (In Progress)

Goal: ISNetworld contractors self-check-in with their ISN ID badge, QuickCheck verifies compliance, they complete
outstanding requirements and get a digital badge. Child Features (all Done unless noted): 201341 Worker QuickCheck
APIs · 326265 Badging implementation [MobE] · 328543 Contractor entry & identity verification · 328744 ISN-ID
lookup · 328761 Contractor check in · 328764 Search results UI · 328768 Subscriber quick access · 330132 Default
host · 330646 Visitor Log · 330675 Contractor validation on registration · 335864 Translation hardening · 340054
Self-assignment · 340196 Missing contact info · 341821 Permission-gated visibility · 342339 Check-in/registration
enhancements · 346156 Profile photo · 351059 Enhanced QuickCheck & suspended handling · 351065 Visitor Directory ·
240096 Kiosk Contractor Badging (Removed). Related: Epic 220829 Integrated Badging via Portal (Done).

## 7b. Where kiosk work lives in Azure DevOps (checked 2026-11-26)

| Stream | Area | Structure |
|---|---|---|
| **Native app (current)** | `ISN\Ninja Storm`, sprints `PI17 S1…`, PI18 created | Epic 429005 "CheckPoint Native App" → Feature 429008 "CheckPoint App - UI/UX Improvements" → `Mobile Engineering PBI`s (429009, 429020, 429026, 429032, 429038, 429044); each PBI has tasks Development, Code Review, Design Review, Create Test Plan, QA Test |
| Native AI Day (done) | `ISN\Mobile Engineering`, `ISN\MobE\PI16 S2` | PBI 415800 with 197 tasks `[<plan id>] <screen> (shared + Android)` / `[<plan id>i] <screen> (iOS)`, tag `ai-day` |
| Web kiosk (VMS.Ui) | `ISN\VMS`, `PI 16\PI16 SP5…` | "VMS - Kiosk: …" PBIs, tag `VMS Theme: Kiosk`; Epic 314440 above lives here |

`workspace.config.json` → `azureDevOps.streams` holds the same data for the skills.

## 8. Glossary

HC hiring client · VMS Visitor Management System · CICO check-in / check-out · QuickCheck per-site compliance snapshot
· WACK worker acknowledgement (signed document) · OT online training · ISN ID contractor identifier on the badge ·
WRK work/requirements system · BFF backend-for-frontend (`VMS.Kiosk.Api`).

## 9. Open questions

- Which physical tablet models are deployed (drives reference devices in `docs/engineering/tablet-guidelines.md` §2)?
- ~~Native Android scanning~~ Answered by the code (`docs/product/features/contractor-check-in.md`): CameraX + zxing-cpp on Android, AVFoundation on iPad, both Code 39 / Code 128; Android falls back to the back camera when there is no front one.
- "Digital badge" on successful check-in (Epic goal): what the native app shows or issues is not described in the wiki.
- Is device pinning (Guided Access / Android lock task / MDM) in app scope or site setup?
