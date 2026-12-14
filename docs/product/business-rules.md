# Business rules (native kiosk)

> Catalog of every business rule the native CheckPoint app implements, by flow, read from the logic files of `VMS.Kiosk.Mobile` @ `origin/native` (`b3b9fcaa`), 2026-12-10.
> **Everything here runs against the MOCK environment only**: the app has no kiosk APIM path and Auth0 is not provisioned outside MOCK (`AppConfig.kt`).

For POs, QA and developers who need to know what the app actually enforces today. The feature docs in [`features/`](features/) tell each journey screen by screen; this page lists the rules alone, numbered, so a spec, test plan or bug can cite them (`CI-07`). The repo's `AGENTS.md`, `.claude/architecture.md` and the acceptance `.feature` files win over anything here. Business intent (what the product *should* do) lives in [`product-overview.md`](product-overview.md); where the code and that intent disagree, the rule is listed as the code has it and the disagreement goes to [Decisions needed](#decisions-needed).

**How to read a row.** *Kind*: validation, limit, timer, gate (what enables or blocks), routing (where the visitor goes), error (what a failure does), data-lifetime (what is kept or cleared), flag, gap. *Source*: `S/` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `A/` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/` (some paths under `ui/`), `I/` = `iosApp/iosApp/`; read them with `git -C VMS.Kiosk.Mobile show origin/native:<path>`. *Tested*: a shared or platform unit test covers it (Yes), only part of it or only one platform (Partly), or none (No).

## At a glance

| Flow | Rules | Not fully tested | Feature doc |
|---|--:|--:|---|
| [Sign-in and session](#sign-in-and-session) (`SES`) | 23 | 4 | [sign-in-and-session.md](features/sign-in-and-session.md) |
| [Location and Home](#location-and-home) (`LOC`) | 21 | 2 | [location-and-home.md](features/location-and-home.md) |
| [Inactivity timeout](#inactivity-timeout) (`IDL`) | 13 | 3 | [inactivity-timeout.md](features/inactivity-timeout.md) |
| [Flags, version and privacy](#flags-version-and-privacy) (`PLT`) | 9 | 1 | — |
| [Check in](#check-in) (`CI`) | 44 | 2 | [check-in.md](features/check-in.md) |
| [Check out](#check-out) (`CO`) | 13 | 1 | [check-out.md](features/check-out.md) |
| [Register a new visit](#register-a-new-visit) (`REG`) | 47 | 2 | [register-visit.md](features/register-visit.md) |
| [ISN contractor check in](#isn-contractor-check-in) (`CTR`) | 24 | 2 | [contractor-check-in.md](features/contractor-check-in.md) |
| [QuickCheck requirements](#quickcheck-requirements) (`QC`) | 9 | 0 | [quickcheck-requirements.md](features/quickcheck-requirements.md) |
| [Completing requirements](#completing-requirements) (`REQ`) | 17 | 4 | [requirements-fulfillment.md](features/requirements-fulfillment.md) |
| **Total** | **220** | | |

## Decisions needed

Rules where the code, the contract, the web kiosk or the product overview disagree, or where visitor data outlives the flow. Each needs a PO or tech-lead ruling before it is specified again.

| # | Issue | Type | Flows | What the code does / why it matters |
|---|---|---|---|---|
| DEC-01 | **Inactivity timeout is never reported to the BFF** | gap | IDL, CI, CTR | POST /visits/{id}/inactivity-timeouts is not called anywhere, although the contract and the web kiosk send it. Host notifications for abandoned check-ins (ace PBIs 379651, 410343) will not fire from the native app. |
| DEC-02 | **Check-out sends one call per visit, with no rollback** | ruling | CO | One POST /visits/{id}/check-out per selected visit, all sent even after a failure; the contract's all-or-nothing POST /check-outs is unused, although Mockoon's kiosk-levers.md describes it as the multi-select call (its open question 12). A crew can end up partly checked out with no receipt. |
| DEC-03 | **Register description: 5000 in the app, 500 in the contract** | ruling | REG | The app caps at 5000 (like the web) but the contract says maxLength 500 (confirmed in VmsKiosk_v1.yaml); the web also requires a description while the app makes it optional and disables it for Contractor and Employee (Gherkin @ruling-needed D9). |
| DEC-04 | **Email and phone both required at registration** | ruling | REG | The app requires both. The contract (RegisterVisitor) requires email OR phoneNumber; the hub's web reference says phone is optional on the web. |
| DEC-05 | **Phone rules looser than the web** | ruling | REG, CTR | 9 country codes and 3–12 digits outside +1 in the app; the web offers +1, +44 and +52 with 10 digits each. The contract allows 3–12 digits, so the app follows the contract. |
| DEC-06 | **visitPurposeId never sent for Employee, Truck Driver or Custom** | risk | REG | Purpose is only asked on the contractor path. The contract says it is required when the location has visit purposes; if the BFF enforces it, those registrations fail with 'missing input' (enforcement inferred). |
| DEC-07 | **Terms skipped on some registrations; terms text is a placeholder** | ruling | REG | Prefilled directory visitors and preset contractors never see the Terms; registration.feature says 'on every new registration' (Gherkin @ruling-needed D12). |
| DEC-08 | **Timers hardcoded instead of read from the session policy** | ruling | CI, CO, CTR, QC | Check-in and check-out success return after a fixed 30 s, error notices after 3 s, the scanner idles after 120 s, scan errors pause 3–5 s. Only Register success reads confirmationInactivitySeconds (ADR-0001). |
| DEC-09 | **Visitor data outlives the flow in three places** | risk | CI, REG, REQ | Check-in custom values (e.g. a licence plate) are not cleared on inactivity, Return Home or sign-out; the Register draft (name, email, phone) stays after the contractor 'Yes, Continue' exit; an acknowledgement PDF stays in cache until the next one. |
| DEC-10 | **Contractor 'company blocks hiring client' and 'subscription lapsed' can never fire** | gap | CTR, QC | The contract and the mock serve isBlocked, isSubscriptionExpired and 409 contractor_visibility_blocked / contractor_subscription_expired, but the generated models lack them, so those check-ins fail with a generic 'Check in failed'. |
| DEC-11 | **Kiosk account picker not wired; hasKioskAccess never checked at login** | gap | SES | The live admission chooses an account without checking kiosk access; an account without access passes login and fails later at Session open with a 403. The kiosk picker exists but only DevOptions opens it. |
| DEC-12 | **Auth0 is not provisioned outside MOCK** | gap | SES | Every client id is blank in DEV, STAGING and PROD, so no real sign-in rule can be exercised outside MOCK. |
| DEC-13 | **The session does end on its own** | ruling | SES | The product overview says the guard's session never ends on its own; the code ends it after 30 days, and (inferred) every app restart needs a new sign-in because nothing restores the session at launch. |
| DEC-14 | **Contractor badging setting is not live** | ruling | LOC, REG | The ISN Contractor tile and the scan shortcut read the setting only at Set Location or a restart; the heartbeat does not refresh the location. The product overview says the change takes effect immediately. |
| DEC-15 | **Cancel dialogs behave differently across flows** | risk | CI, CO, CTR | Check-out and the contractor gate dialogs never close themselves; the others close after confirmationInactivitySeconds without a guard for 0 (a 0 would close them at once). |
| DEC-16 | **Course screen has no inactivity timeout before launch** | risk | REQ | The Course screen is never watched, so a course card left open before Launch keeps the visitor's flow on screen indefinitely. |
| DEC-17 | **Custom-field length: Gherkin says 10, code has no limit** | ruling | REQ, CI | requirements.feature expects input limited to 10 characters; the code only enforces a 2-character minimum and the location's pattern. |
| DEC-18 | **allowTrainingsOnTablet defaults disagree** | risk | QC, REQ | With no location, QuickCheck rows say 'Watch in Empower' while the Course screen would let the same course run here. |
| DEC-19 | **No WRK 2.0 and no work_type on QuickCheck** | gap | QC | The legacy module model only; requiredToPass and isProjectAssignmentRequired are decoded but unused (PI 17 work). |
| DEC-20 | **Automatic check-in that timed out shows 'already checked in' on retry** | risk | CI | If the automatic check-in times out but went through, Review's retry gets 409 visit_already_checked_in and returns Home instead of showing Success. |
| DEC-21 | **Possible loop for a non-ISN contractor** | risk | REG, CTR | A waiver-required purpose sends the visitor to the ISN ID scan; 'I Don't Have an ISN-ID' there returns to Purpose. |
| DEC-22 | **Android and iPad differ on visitor-facing details** | risk | CO, REG, CTR | iPad's check-out confirmation shows only name and company (two visits of one person look the same); iPad sets autofill content types on a shared tablet; iPad's scanner has no back-camera fallback. |

## Sign-in and session

`SES` · 23 rules · feature doc: [features/sign-in-and-session.md](features/sign-in-and-session.md)

A guard signs in (password or SSO through Auth0), the account is admitted, the kiosk session opens and is kept alive by a heartbeat until sign-out or a bound ends it. Works on MOCK only today: Auth0 client ids are blank in DEV, STAGING and PROD.

### Sign-in and session: Landing and sign-in

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| SES-01 | Only one sign-in runs at a time: Log in and 'Log in with SSO' are ignored while one is running; a sign-in that ends without a session re-enables the buttons. | validation | `S/session/landing/SessionLandingViewModel.kt:46,55-59` | Yes |  |
| SES-02 | The SSO email is checked only on Continue, after trimming, against an email regex; an empty or malformed email shows the field error and makes no call. Any edit clears the error and banner. | validation | `S/session/sso/SessionSsoViewModel.kt:71-82; S/ui/sso/SsoLoginViewModel.kt:208-211` | Yes | The regex lives in the legacy file. |
| SES-03 | POST /sso/connections gets the trimmed email with a 15 s timeout; 0 connections → 'failed' banner, 1 → web login starts at once, 2+ → organisation sheet. | routing | `S/session/sso/SessionSsoViewModel.kt:78-99` | Yes | 15 s hardcoded. |
| SES-04 | Lookup errors: 400 → field error; 404 → not-found banner; 409 → password-only banner (back to landing); 426 → update wall; anything else → failed banner. | error | `S/session/sso/SessionSsoViewModel.kt:101-110,132-137` | Yes |  |
| SES-05 | Web login cancelled → back to editing with no banner; failed → failed banner; admission rejected → reset to the landing. | error | `S/session/sso/SessionSsoViewModel.kt:60-65` | Yes |  |
| SES-06 | The credential prompt is forced on every login (Android prompt=login, iPad ephemeral browser session), so no browser cookie is reused on the shared tablet. | gate | `A/auth/Auth0AuthenticationService.kt:173; I/Auth/AuthenticationService.swift:302` | No | Same intent, different mechanism. |
| SES-07 | A fresh login never offers biometric enrollment on the kiosk, and an app launch never restores a session from the keychain: every process restart needs a new sign-in. | gate | `S/auth/session/SessionStateMachine.kt:59-60,85-87` | Partly | Restart consequence is inferred. |
| SES-08 | Outside MOCK sign-in cannot work: every auth0ClientId / machineClientId is blank. | flag | `S/config/AppConfig.kt:30-64` | No | Blocks every non-MOCK environment. |

### Sign-in and session: Account admission

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| SES-09 | Before Main, GET /accounts runs (15 s timeout) with the stored account as a hint: 0 accounts → 'Unable to Log In'; 1 → chosen silently; several with one preSelected → chosen silently; otherwise the account picker opens. | routing | `S/auth/AccountAdmission.kt:76-118` | Yes | The live gate never checks hasKioskAccess. |
| SES-10 | Errors: 409 → 'Single Sign-On Required' (status alone, body never read); network or 5xx → 'Something Went Wrong'; anything else → 'Something Went Wrong'. A rejected login is torn down and returns to the landing (fails closed). | error | `S/auth/AccountAdmission.kt:24-56,93-104; S/auth/session/SessionStateMachine.kt:507-512` | Yes |  |
| SES-11 | The picker's Continue stores the account only while the session is still active; Exit asks for confirmation, clears the stored selection and signs out. | routing | `S/ui/account/AccountSelectionViewModel.kt:95-121` | Yes | Legacy picker is the live one. |
| SES-12 | The kiosk account picker (only accounts with hasKioskAccess selectable) is built and tested but not wired: only DevOptions opens it. | gate | `S/session/accounts/SessionAccountsSelection.kt:6-13` | Yes | Not in production. An account without access fails later with a 403. |

### Sign-in and session: Session open

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| SES-13 | Every sign-in starts at Session open: GET /sessions/current; on 200 the account and the policy (heartbeat, warning, countdown, confirmation seconds) are stored, then Location select (no location) or Home (restored) replaces it. | routing | `S/session/open/SessionOpenViewModel.kt:91-99; SessionOpenRules.kt:13-25` | Yes | All kiosk timers come from this policy, never from constants. |
| SES-14 | 401 → 'Your session has ended' and sign in again; 403 → access-denied page whose only exit is Sign Out; 426 → update wall; anything else → banner with Retry (one call at a time). | error | `S/session/open/SessionOpenOutcome.kt:26-34; SessionOpenViewModel.kt:62-112` | Yes |  |

### Sign-in and session: Heartbeat

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| SES-15 | The heartbeat runs only while the session has an account and a policy, every heartbeatIntervalSeconds (0 or less = only on foreground), and immediately on each return to foreground; never two at once. | timer | `S/session/open/SessionHeartbeatViewModel.kt:53-79` | Yes |  |
| SES-16 | Heartbeat 200 refreshes names and policy (keeps account and location); 401 or 403 ends the session (403 shows the generic 'Something Went Wrong'); 426 stops the heartbeat; network or 5xx errors are ignored. | error | `S/session/open/SessionHeartbeatViewModel.kt:82-108` | Yes | The heartbeat does not refresh the location (badging setting not live). |
| SES-17 | Any 401 inside the Main flow forces one logout per session ('session ended' alert); a 401 outside Main is left to the login path. Any 426 raises the update wall. | error | `S/di/Koin.kt:365-412,432-439` | Yes |  |

### Sign-in and session: Credential lifetime

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| SES-18 | Kiosk bounds: idle off, absolute off, credential 30 days. A breach ends the session with the 'Login Expired' alert. | timer | `S/auth/session/SessionTimeouts.kt:39-58` | Yes | product-overview says the session never ends on its own. |
| SES-19 | An anchor more than 5 minutes ahead of the device clock ends the session (clock-tamper rule); an unreadable anchor counts as expired (fail closed). | validation | `S/auth/session/SessionActivityStore.kt:35-46,76-85` | Yes |  |

### Sign-in and session: Sign out

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| SES-20 | Sign Out (menu on Home and Location select only) opens 'Please Confirm', which has no timeout. | gate | `S/session/signout/SessionSignoutViewModel.kt:26,71-79` | Yes | No sign-out from inside a visitor flow. |
| SES-21 | On confirm, the kiosk session and Register draft are emptied before DELETE /sessions/current; any result, including a network failure, still signs out. Once signing out, all input is ignored. | data-lifetime | `S/session/signout/SessionSignoutViewModel.kt:43,81-96` | Yes |  |
| SES-22 | Sign-out clears web-view cookies and storage, then logs out of Auth0 locally; the refresh-token revoke is best effort. Neither platform calls Auth0 /v2/logout. | data-lifetime | `A/ui/session/signout/RunSessionSignoutLogout.kt:10-19; A/auth/Auth0AuthenticationService.kt:139-159` | Partly | iPad skips the revoke if the token has less than 60 s left. |
| SES-23 | Every logout ends the kiosk session and removes the saved location snapshot, so the next sign-in lands on Location select; on the kiosk the credential is always dropped. | data-lifetime | `S/session/shell/SessionShellKeeper.kt:51-55; S/auth/LogoutReason.kt:86-122` | Yes | Credential drop on every logout is inferred (no biometric enrollment exists). |

## Location and Home

`LOC` · 21 rules · feature doc: [features/location-and-home.md](features/location-and-home.md)

The guard picks the kiosk's location once; the app remembers it across restarts and shows Home with the clock and the tiles the location allows.

### Location and Home: Location select

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| LOC-01 | The account's locations (GET /locations) load on open, in the server's order; Refresh is ignored while loading or setting. | routing | `S/session/location/SessionLocationViewModel.kt:37-38,63-81` | Yes |  |
| LOC-02 | A failed load shows a Refresh banner; a failed refresh keeps the last list and selection; a successful refresh drops a selection no longer listed. | error | `S/session/location/SessionLocationViewModel.kt:74,78` | Yes | Missing from the feature doc. |
| LOC-03 | Zero locations shows 'No locations are configured…'; a filter with no match shows 'No locations match your filter'. | validation | `S/session/location/SessionLocationState.kt:26,29` | Yes |  |
| LOC-04 | Filter is a case-insensitive 'contains' on the trimmed name, with no minimum length; typing that hides the selection clears it. | validation | `S/session/location/SessionLocationFilter.kt:3-13` | Yes | The 3-character minimum is for visitor search only. |
| LOC-05 | Set Location is enabled only with a selection; it calls GET /locations/{id}, stores the location and pops to Home (the only way to reach Home with a new location). | routing | `S/session/location/SessionLocationViewModel.kt:97-107` | Yes |  |
| LOC-06 | Set Location errors: 404 'Invalid location' toast; 401 and 426 no toast (central handlers); anything else 'could not be set'. The screen stays and allows retry. | error | `S/session/location/SessionLocationSetFailure.kt:14-27` | Yes |  |
| LOC-07 | The header clock uses the device zone until a location is picked, then the location's zone; it ticks on the minute. | timer | `A/ui/session/location/SessionLocationClockFormat.kt:18-22; I/Screens/Session/Location/Views/SessionLocationClockView.swift:13-18` | Partly | Platform layer on both (parity). |
| LOC-08 | A location's Windows zone maps to IANA through a fixed list of 13 zones (US, Canada, Mexico); a zone outside the list keeps only its offset. | limit | `S/session/home/SessionHomeZone.kt:25-37,58` | Yes | Hardcoded. |
| LOC-09 | Location config: an unknown requirement type is dropped, an unknown visitor type becomes CUSTOM. | validation | `S/session/location/LocationConfigurationMapper.kt:47-64,86` | Yes |  |

### Location and Home: Home

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| LOC-10 | Tiles in fixed order: New Visitor → Register; Prescheduled or Returning Visitor → Check In; ISN Contractor → Contractor scan; Check Out → Check Out. | routing | `S/session/home/SessionHomeTile.kt:8-27` | Yes |  |
| LOC-11 | The ISN Contractor tile shows only when contractorBadging.isEnabled on the stored location. | gate | `S/session/home/SessionHomeTile.kt:31-32` | Yes | Read only at Set Location or the restore re-check: not live (product overview §4.4 says immediate). |
| LOC-12 | Home fetches nothing; it shows the session location and account company and redraws when they change; with no location there is no clock and no tiles. | validation | `S/session/home/SessionHomeViewModel.kt:21-25,101-111` | Yes |  |
| LOC-13 | The first tile tap wins; later taps do nothing until Home is back on screen. | gate | `S/session/home/SessionHomeViewModel.kt:49-50,89-99` | Yes |  |
| LOC-14 | The clock shows device time on the location's wall clock with daylight saving; Hawaii, Arizona, Mazatlan and Mexico City have no daylight variant. It ticks on the minute and resyncs on every appearance and return to foreground. | timer | `S/session/home/SessionHomeClock.kt:37-57; SessionHomeZone.kt:47-54` | Yes |  |
| LOC-15 | The menu on Home and Location select has one item: Sign Out. | routing | `S/session/home/SessionHomeAction.kt:18-20` | Yes | No sign-out from inside a visitor flow. |

### Location and Home: Restore and re-check

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| LOC-16 | The kiosk saves an encrypted, device-scoped snapshot (location, plus account and policy) rewritten on every change; none while there is no location. | data-lifetime | `S/session/shell/SessionShellStore.kt:7-24; SessionShellKeeper.kt:59-72` | Yes | Device-scoped: another guard inherits it after a crash or restart. |
| LOC-17 | Restore runs once per process before the first screen; account and policy are restored only together, the location always. | routing | `S/session/shell/SessionShellKeeper.kt:35-45` | Yes |  |
| LOC-18 | Any logout (Sign Out, 401, refused session, timeout, credential expiry, forced logout) removes the snapshot; the next sign-in starts at Location select. | data-lifetime | `S/session/shell/SessionShellKeeper.kt:47-55` | Yes |  |
| LOC-19 | A restored location is re-checked once (GET /locations/{id}): 200 replaces it, 404 sends the kiosk to Location select with the 'Invalid location' toast (only once Home is on screen; during a visitor flow it waits), any other failure keeps it. | error | `S/session/shell/SessionShellLocationCheck.kt:46-69` | Yes | Stale answers are discarded. |
| LOC-20 | Opening a success screen clears everything above Home, so Back from it goes Home. | routing | `S/session/shell/SessionShellCompletion.kt:6-15` | Yes |  |
| LOC-21 | The screen stays awake: Android window-wide flag; iPad disables the idle timer while active. | timer | `A/MainActivity.kt:49; I/Screens/Session/Shell/SessionShellKeepAwake.swift:22-30` | Partly | Android changed in 7965ca66; no Android test. |

## Inactivity timeout

`IDL` · 13 rules · feature doc: [features/inactivity-timeout.md](features/inactivity-timeout.md)

An abandoned flow on the shared tablet warns, counts down and returns Home, clearing the visitor's draft.

### Inactivity timeout: Visitor watcher

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| IDL-01 | Watched: Check In, Requirements, Review, Check Out, every Register step, contractor Gate/Scan/Lookup/QuickCheck/Terms, custom requirements, acknowledgement, photo, scanner. Never watched: sign-in screens, Location select, Home, the 3 success screens, Course. | gate | `S/session/inactivity/SessionInactivityTargets.kt:15-46` | Yes |  |
| IDL-02 | The watcher runs only on a watched screen, with no course open and a policy whose warning and countdown are both above 0; there is no in-app fallback. | gate | `S/session/inactivity/SessionInactivityState.kt:23-28` | Yes | 90 s / 30 s are mock values, not app defaults. |
| IDL-03 | After inactivityWarningSeconds without input, 'Are you still there?' shows a countdown from inactivityCountdownSeconds; at 0 the kiosk goes Home. | timer | `S/session/inactivity/SessionInactivityViewModel.kt:95-116` | Yes |  |
| IDL-04 | Touch, key or keyboard input restarts the idle time; behind the warning, input is ignored. A new screen counts as activity and closes the warning. | validation | `S/session/inactivity/SessionInactivityViewModel.kt:69-75` | Yes |  |
| IDL-05 | 'Yes, I'm Still Here', system Back or a tap outside close the warning and restart the idle time. | routing | `S/session/inactivity/SessionInactivityViewModel.kt:76-80` | Yes |  |
| IDL-06 | Go Home or the countdown ending clears the Register draft and any unread scan, keeps location and session, and pops to Home. | data-lifetime | `S/session/inactivity/SessionInactivityViewModel.kt:124-132` | Yes | Does not clear check-in custom values. |
| IDL-07 | An open course suspends the watcher; when it closes a full idle period starts again. | gate | `S/session/inactivity/SessionInactivityViewModel.kt:49-54` | Yes |  |
| IDL-08 | The keyboard is hidden when the warning shows. | validation | `A/ui/session/inactivity/SessionInactivityHost.kt:55-64; I/Screens/Session/Inactivity/SessionInactivityHost.swift:43-47` | Partly |  |
| IDL-09 | The warning is not shown over the 'Update Required' wall (iPad only). | gate | `I/Screens/Session/Inactivity/SessionInactivityHost.swift:54-74` | Partly | No Android equivalent. |
| IDL-10 | The inactivity timeout is never reported to the BFF (POST /visits/{id}/inactivity-timeouts is not called). | gap | `no reference in S/` | No | The web sends it; host notifications for abandoned check-ins may depend on it. |

### Inactivity timeout: App session bounds

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| IDL-11 | The app's own session timer has idle and absolute bounds off for the kiosk; the credential bound is 30 days. | timer | `S/auth/session/SessionTimeouts.kt:52-59` | Yes | Not the visitor watcher. |
| IDL-12 | Internal builds may only shorten a bound; production never reads overrides. | flag | `S/auth/session/SessionTimeouts.kt:62-84` | Yes |  |
| IDL-13 | A device clock moved backwards ends the session as CredentialExpired (fail closed); activity anchors persist at most every 60 s. | error | `S/auth/session/SessionTimeoutManager.kt:299-302,435` | Yes |  |

## Flags, version and privacy

`PLT` · 9 rules

Cross-cutting rules: Remote Config flags, the update wall, logging and how visitor data is kept off logs and analytics.

### Flags, version and privacy: Feature flags and version

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| PLT-01 | A flag resolves as: DevOptions override (internal builds only) → Remote Config value → local default. An undeclared Bool defaults to false. | flag | `S/featureflags/DefaultFeatureFlagProvider.kt:5-43` | Yes |  |
| PLT-02 | Flags: pendo_enabled (false), min_required_version (1.0.0), min_recommended_version (1.0.0), empower_app_link. No visitor flow is gated by a flag. | flag | `S/featureflags/LocalFeatureFlags.kt:6-14` | Yes | Repo docs/feature-flags.md still lists 7 ISN Mobile flags that don't exist. |
| PLT-03 | Remote Config is fetched at every launch with interval 0; a failed fetch keeps local defaults (fail closed). | flag | `S/di/Koin.kt:489-516` | Yes | The 3600 s minimum interval is never applied. |
| PLT-04 | Installed version < min_required_version → blocking 'Update Required' wall; < min_recommended_version → dismissable alert; an unparseable version counts as required. Checked only at launch. | gate | `S/version/VersionUpdateChecker.kt:9-25` | Yes |  |

### Flags, version and privacy: Logging, analytics and privacy

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| PLT-05 | Production builds log errors only; internal builds log everything; before the build type is known only errors are logged. | gate | `S/logging/LoggingPolicy.kt:8-34` | Yes |  |
| PLT-06 | @Redacted values are masked in logs and agent-bridge replies in every environment except MOCK ('<redacted len=N>'). Visitor text in every flow's state is @Redacted. | data-lifetime | `S/logging/Redaction.kt:29-52` | Yes |  |
| PLT-07 | Pendo runs only when pendo_enabled; the session is bound to the signed-in user (never a visitor, never anonymous) and sends only platform, app version and environment. It ends on every logout. | flag | `S/pendo/PendoSession.kt:15-19,123-188` | Yes |  |
| PLT-08 | Typing in search, form and filter fields is never recorded as telemetry; taps are breadcrumbs. No visitor flow sends an analytics event. | data-lifetime | `S/session/location/SessionLocationViewModel.kt:44-50` | Yes |  |
| PLT-09 | Any logout clears the unread scan; the user-scoped disk cache is cleared only for user sign-out and biometric change. | data-lifetime | `S/navigation/RootViewModel.kt:68-102` | No |  |

## Check in

`CI` · 44 rules · feature doc: [features/check-in.md](features/check-in.md)

A visitor with a visit today (or in the directory) finds themselves, clears outstanding requirements, confirms and is checked in. The same search routes walk-ins to Register and ISN contractors to the contractor gate.

### Check in: Search

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CI-01 | Nothing is searched or listed until the query has at least 3 characters after trimming; an empty query lists nobody and nothing loads on open. | validation | `S/checkin/search/CheckinSearchRule.kt:9-12` | Yes | Same as the web MIN_SEARCH_TERM_LENGTH. Hardcoded. |
| CI-02 | A search starts after a 500 ms pause in typing, or at once on the keyboard's Search key, Refresh or Retry. | timer | `A/kit/searchlist/KioskSearchRules.kt:13; I/DesignSystem/SearchList/KioskSearchRules.swift:9` | Partly | Platform UI only, one copy per platform (not in shared). Hardcoded. |
| CI-03 | Dropping below 3 characters cancels the search in flight and clears the list and the selection. | data-lifetime | `S/checkin/search/CheckinSearchViewModel.kt:72-75` | Yes |  |
| CI-04 | A different term or a new search clears the selection; a whitespace-only edit that gives the same term keeps it. | data-lifetime | `S/checkin/search/CheckinSearchViewModel.kt:76,93` | Yes | Defect 359208. |
| CI-05 | The search runs for the session's location; with no location it shows the failed state and makes no call. | gate | `S/checkin/search/CheckinSearchViewModel.kt:124-131` | Yes |  |
| CI-06 | Page size is never sent (server default). page_number is sent only from page 2; Load more works only while pages remain and no read is running. | limit | `S/checkin/search/CheckinSearchViewModel.kt:107-111,130` | Partly | Contract default page_size 25, max 100. Load-more trigger is about 3 rows from the end (platform UI). |
| CI-07 | A failed first page replaces the rows with 'Failed to load, please refresh.' and Refresh; a failed later page keeps the rows and shows Retry. | error | `S/checkin/search/CheckinSearchStatus.kt:5-18` | Yes |  |
| CI-08 | Today's Visits are listed before All Visitors whatever order the server sends; a row repeated across pages is listed once. | validation | `S/checkin/search/CheckinSearchViewModel.kt:173-177` | Yes |  |
| CI-09 | Only one tile can be selected and Next is enabled only with a selection. | validation | `S/checkin/search/CheckinSearchState.kt:24-26` | Yes | Android: tapping the selected tile again does not clear it. |
| CI-10 | A tile's visit time is the part of localizedVisitDate after the date ('10/09/2026 1:30 PM' shows '1:30 PM'). | validation | `S/checkin/search/CheckinSearchRule.kt:18-23` | Yes |  |
| CI-11 | The requirements pill comes from the server and is never recalculated: green = Complete, green_waived = Waived, red = Outstanding, unknown = no pill. | gate | `S/checkin/search/CheckinSearchRequirements.kt:17-22` | Yes |  |
| CI-12 | Back, Cancel or system back ask the cancel question; the dialog closes itself after the policy's confirmationInactivitySeconds (never, with no policy) and that close is not visitor activity. | timer | `S/checkin/search/CheckinSearchViewModel.kt:148-166` | Yes | No guard for a policy value of 0. |
| CI-13 | A directory visitor's record is passed to Register as a prefill only when the ids match. | data-lifetime | `S/checkin/search/CheckinSearchViewModel.kt:139-146` | Yes |  |

### Check in: Routing on Next

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CI-14 | An ISN contractor always goes to the Contractor Gate, before any scheduled-visit check (a contractor's scheduled visit also goes to the gate). | routing | `S/checkin/routing/CheckInRouting.kt:33-41` | Yes | The tile still sits under Today's Visits with 'Visit Time'. |
| CI-15 | A scheduled visit (not a contractor) opens Requirements for that visit; a directory visitor (not a contractor) opens Register prefilled. | routing | `S/checkin/routing/CheckInRouting.kt:38-39` | Yes |  |
| CI-16 | An unknown kind with a visit routes as a scheduled visit, without a visit as a directory visitor; a scheduled_visit with no visit routes as a directory visitor. | routing | `S/checkin/routing/CheckInRouting.kt:51-55` | Yes |  |
| CI-17 | The gate uses the contractor link (employee + company), else the visitor's ISN ID, else it opens Contractor Scan. | routing | `S/checkin/routing/CheckInRouting.kt:57-68` | Yes |  |
| CI-18 | Row labels: scheduled visit = 'Visit Time' under Today's Visits; contractor = 'Check In as ISN Contractor'; others = 'Select to register for today's visit'. | routing | `S/checkin/routing/CheckInRouting.kt:44-48` | Yes |  |

### Check in: Requirements step

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CI-19 | Each read of the visit applies the first match: (1) usesQuickCheck = QuickCheck; (2) status CHECKED_IN = already checked in; (3) green or green_waived with no CUSTOM item = automatic check-in; (4) otherwise show the requirements. | routing | `S/checkin/requirements/CheckinRequirementsArrival.kt:23-29` | Yes |  |
| CI-20 | The QuickCheck hand-off happens only on the first read and replaces the flow down to Home. | routing | `S/checkin/requirements/CheckinRequirementsViewModel.kt:151-156` | Yes |  |
| CI-21 | Automatic check-in runs at most once per step: POST /visits/{id}/check-in with an empty body; on 200 the flow is replaced by Success, skipping Review. | gate | `S/checkin/requirements/CheckinRequirementsViewModel.kt:157-179` | Yes | Gherkin scenario is @not-verified. |
| CI-22 | If automatic check-in fails: requirements_not_met or generic keep the rows with an error (Next goes to Review); already checked in / not found show a message and go Home after 3 s; suspended shows a hard block whose only exit is Home. | error | `S/checkin/requirements/CheckinRequirementsViewModel.kt:181-195` | Yes | 3 s hardcoded. |
| CI-23 | While automatic check-in runs, every tap waits (Back, Cancel, tracker, Next, Refresh). | gate | `S/checkin/requirements/CheckinRequirementsViewModel.kt:86,124-128` | Yes |  |
| CI-24 | A 404 or visit_not_found means 'not found' with a way home; any other read failure shows 'Failed to load, please refresh.' | error | `S/checkin/requirements/CheckinRequirementsViewModel.kt:232-236` | Yes |  |
| CI-25 | Rows are ordered red, unknown, then green/waived (server order within a group); a CUSTOM requirement with a field is an input, not a row. | validation | `S/checkin/requirements/CheckinRequirementRow.kt:26-30,51-56` | Yes |  |
| CI-26 | Only a red row gets an action: acknowledgement 'View Document', course 'Watch Video', photo 'Add Photo'. Custom and unknown rows have none. | gate | `S/checkin/requirements/CheckinRequirementRow.kt:38,44-49` | Yes |  |
| CI-27 | Next needs: visit loaded, not already checked in, not busy, server says met OR (custom fields exist AND every other row is green/waived), and every custom field valid. An unknown row status blocks. The device never computes a row's status. | gate | `S/checkin/requirements/CheckinRequirementsState.kt:45-46,67-73` | Yes |  |
| CI-28 | A custom field is valid with at least 2 trimmed characters AND a match for the location's allowlist regex (blank or invalid pattern = no regex; i/m/s flags and /src/flags literals supported). | validation | `S/requirements/custom/CustomRequirementField.kt:24-31; CustomRequirementAllowlist.kt:15-33` | Yes | 2 is hardcoded; the server re-validates at check-in. The contract's valueAllowlistRegexFlags is not in the app models. |
| CI-29 | A field shows an error only when it holds a failing value; an untouched field shows the value the server already stores. | validation | `S/requirements/custom/CustomRequirementInputs.kt:29-35` | Yes |  |
| CI-30 | Banner: 'Already checked in at {time}', 'Complete' when ready, else 'Does Not Meet {hiring client}' using the session account's company name. | gate | `S/checkin/requirements/CheckinRequirementsState.kt:37-43` | Yes |  |
| CI-31 | The cancel dialog closes itself after confirmationInactivitySeconds; confirming cancel clears the stored custom values and returns Home. | data-lifetime | `S/checkin/requirements/CheckinRequirementsViewModel.kt:104-122` | Yes |  |
| CI-32 | The profile photo is fetched only if hasProfileImage, once per visitor; on failure initials are shown. | data-lifetime | `S/checkin/requirements/CheckinRequirementsViewModel.kt:199-208` | Yes |  |

### Check in: Review

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CI-33 | Each time Review appears it re-reads the visit and stored custom values and clears the last error. | data-lifetime | `S/checkin/review/CheckinReviewViewModel.kt:85-113` | Yes |  |
| CI-34 | If the read fails a banner shows but Check In stays enabled (the server decides); custom values are not re-validated here. | gate | `S/checkin/review/CheckinReviewState.kt:12-13,27` | Yes |  |
| CI-35 | Check In sends the typed custom values first, then any value the server already holds for other custom requirements; a typed value replaces the stored one. | validation | `S/checkin/review/CheckinReviewCustomRequirements.kt:10-22` | Yes |  |
| CI-36 | Errors: 409 requirements_not_met = not met (stay, re-read); 409 contractor_is_suspended = hard block (Return Home only); 409 visit_already_checked_in or 404 = message then Home after 3 s; anything else = generic with retry. | error | `S/checkin/review/CheckinReviewErrorMapping.kt:10-21` | Yes | RETURN_HOME_DELAY = 3 s hardcoded. |
| CI-37 | After a generic failure (the call may have landed), a later visit_already_checked_in is treated as success. | error | `S/checkin/review/CheckinReviewViewModel.kt:51-52,125-127` | Yes |  |
| CI-38 | Once submitting or completed, Back, Cancel and a second Check In are ignored; Completed never resets. | gate | `S/checkin/review/CheckinReviewViewModel.kt:56-59,92-94` | Yes |  |
| CI-39 | On 200 the custom values are cleared and the flow is replaced by Success in one command (Back can never reach Submit again). | routing | `S/checkin/review/CheckinReviewViewModel.kt:136-142` | Yes |  |
| CI-40 | The summary's requirements status comes from the server and is never recalculated. | gate | `S/checkin/review/CheckinReviewRequirements.kt:22-27` | Yes |  |

### Check in: Success

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CI-41 | Success returns Home after 30 s or on Done, whichever is first, navigating once. | timer | `S/checkin/success/CheckinSuccessViewModel.kt:29-50` | Yes | Hardcoded, not the session policy (ADR-0001). |
| CI-42 | Details come from the check-in response, are read once, shown only if the visit id matches, and dropped when the session ends. | data-lifetime | `S/checkin/success/CheckinSuccessRelay.kt:14-32` | Yes |  |
| CI-43 | The host row is hidden with no host; the check-in time row is hidden when blank. | validation | `S/checkin/success/CheckinSuccessDetails.kt:22-30` | Yes |  |
| CI-44 | Success screens are not watched for inactivity. | timer | `S/session/inactivity/SessionInactivityTargets.kt:23-24` | Yes |  |

## Check out

`CO` · 13 rules · feature doc: [features/check-out.md](features/check-out.md)

A visitor (or a crew) finds their open visits, selects one or more, confirms and is checked out.

### Check out: Search and selection

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CO-01 | Nothing is searched until at least 3 trimmed characters, with the same 500 ms debounce as check-in. | validation | `S/checkin/checkout/CheckinCheckoutSearchRule.kt:5-8` | Yes | A second shared copy of the same constant. |
| CO-02 | GET /check-outs/candidates runs for the session's location; no location = failed state, no call. Page size not sent; load more and page errors work as in check-in. | gate | `S/checkin/checkout/CheckinCheckoutViewModel.kt:99-122` | Yes |  |
| CO-03 | Dropping below 3 characters resets the screen (list, selection, notice); a different term clears selection and notice. | data-lifetime | `S/checkin/checkout/CheckinCheckoutViewModel.kt:66-90` | Yes |  |
| CO-04 | Any number of visits can be selected; the selection is limited to listed visits. | validation | `S/checkin/checkout/CheckinCheckoutViewModel.kt:124-129` | Yes | Matches the web (multi-select). |
| CO-05 | Check Out opens a confirmation only with at least one selection; nothing is sent before it is confirmed. | gate | `S/checkin/checkout/CheckinCheckoutViewModel.kt:131-134,147-149` | Yes | Native addition (@native-change). |
| CO-06 | The cancel dialog has no self-closing timer (unlike check-in's). | timer | `S/checkin/checkout/CheckinCheckoutViewModel.kt:55-62,141-145` | Yes |  |
| CO-07 | Check Out is watched for inactivity. | timer | `S/session/inactivity/SessionInactivityTargets.kt:31` | Yes | check-out.md said 'not verified'. |

### Check out: Check-out call and Success

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CO-08 | One POST /visits/{id}/check-out is sent per selected visit, in list order; every call is sent even after an earlier failure, with no rollback. | error | `S/checkin/checkout/CheckinCheckoutViewModel.kt:150-153` | Yes | The contract's batch POST /check-outs is never used. |
| CO-09 | Success only if every call returns 200; a 409 visit_not_checked_in shows 'no longer checked in' (takes priority), anything else 'Failed'; the search is then re-read with nothing selected. | error | `S/checkin/checkout/CheckinCheckoutOutcome.kt:18-26` | Yes |  |
| CO-10 | The receipt is published only when all succeeded and shows the first selected visit (name, check-in and check-out times); dropped when the session ends. | data-lifetime | `S/checkin/checkoutsuccess/CheckOutReceiptRelay.kt:13-34` | Yes |  |
| CO-11 | Check-out Success returns Home after 30 s or on Done, once. | timer | `S/checkin/checkoutsuccess/CheckinCheckoutSuccessViewModel.kt:28-50` | Yes | Hardcoded. |
| CO-12 | Tiles show contact details already masked by the BFF and the location-local check-in time. | data-lifetime | `S/checkin/checkout/CheckinCheckoutCandidate.kt:19-21` | Yes |  |
| CO-13 | The confirmation lists each selected visitor: Android shows company, masked contact and check-in time; iPad shows only '{name}, {company}'. | validation | `A/checkin/checkout/components/CheckinCheckoutConfirmDialog.kt:37-42; I/Screens/Checkin/Checkout/CheckinCheckoutCandidate+Lines.swift` | Partly | Platform divergence. |

## Register a new visit

`REG` · 47 rules · feature doc: [features/register-visit.md](features/register-visit.md)

A walk-in accepts the terms, picks a visitor type (or purpose), enters their details, picks a host and submits; the app creates the visit and checks them in when requirements are already met.

### Register a new visit: Whole flow

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REG-01 | Registration is one 4-step flow: Visitor Type (or Purpose) → Visitor Info → Visit Details → Review & Submit; Success is not a step. | routing | `S/navigation/flow/RegisterFlow.kt:42-50` | Yes |  |
| REG-02 | Step 0 is 'Purpose of Visit' when the draft has a purpose or the flow opened as a preset contractor, otherwise 'Visitor Type'. | routing | `S/register/draft/RegisterFirstStep.kt:21-26` | Yes |  |
| REG-03 | Entry points: Home 'New Visitor'; Check In 'Register Here'; a directory visitor with no visit today (prefilled); contractor scan 'I Don't Have an ISN-ID' and ISN-ID lookup 'register as visitor' (preset contractor). | routing | `S/checkin/search/CheckinSearchViewModel.kt:61; S/contractor/scan/ContractorScanViewModel.kt:114` | Partly |  |
| REG-04 | One draft lives in memory only and is shared by every step; starting a registration wipes the previous draft. | data-lifetime | `S/register/draft/RegisterDraftStore.kt:18-52` | Yes |  |
| REG-05 | The draft is cleared on Cancel Visit, on finishing Review, on 'Yes, Check Me In' for a scheduled visit, on inactivity timeout and on sign-out. | data-lifetime | `S/register/draft/RegisterDraftStore.kt:49-52; S/session/signout/SessionSignoutViewModel.kt:87` | Yes | Sign-out clearing is missing from the feature doc. |
| REG-06 | The cancel dialog ('Cancel Visit Registration') closes itself after confirmationInactivitySeconds; Cancel Visit clears the draft and returns Home, Go Back keeps the input. | timer | `S/register/type/RegisterTypeViewModel.kt:186-205` | Yes | Same pattern on every step. |

### Register a new visit: Terms and Visitor Type

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REG-07 | A new registration starts on the Terms; 'I Agree' works only once the checkbox is ticked. | gate | `S/register/type/RegisterTypeViewModel.kt:112,121-125` | Yes | Terms text is still a placeholder. |
| REG-08 | A prefilled registration (directory visitor) skips the Terms. | gate | `S/register/type/RegisterTypeViewModel.kt:105-111` | Yes | registration.feature says 'every new registration' (Gherkin @ruling-needed D12). |
| REG-09 | A preset contractor goes straight to Purpose (type = Contractor) without Terms; if the location has no Contractor type it sees the type cards, also without Terms. | routing | `S/register/type/RegisterTypeViewModel.kt:100-111` | Yes | Second half not in the feature doc. |
| REG-10 | The cards are the location's configured visitor types with Contractor last; nothing is fetched. | gate | `S/register/type/RegisterTypeViewModel.kt:44-45` | Yes |  |
| REG-11 | Contractor + contractor badging on → ISN ID scan; Contractor + badging off → Purpose; Employee, Truck Driver and Custom → Visitor Info. | routing | `S/register/type/RegisterTypeRoute.kt:16-21` | Yes |  |
| REG-12 | The 'Are you an ISN Subscriber? Scan in Here' shortcut shows only when contractor badging is on. | flag | `S/register/type/RegisterTypeViewModel.kt:54,168-172` | Yes | Location setting, not a Remote Config flag. |
| REG-13 | Choosing a type drops any purpose picked earlier. | data-lifetime | `S/register/type/RegisterTypeViewModel.kt:155-162` | Yes | Not in the feature doc. |

### Register a new visit: Purpose of Visit

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REG-14 | Purposes come from GET /visit-purposes on open; failure shows an error with Refresh; an empty list shows an empty state and Next needs a selection. | error | `S/register/purpose/RegisterPurposeViewModel.kt:39-41,79-98` | Yes |  |
| REG-15 | On refresh the selection is kept only if that purpose is still offered; a blank description is hidden. | validation | `S/register/purpose/RegisterPurposeViewModel.kt:91; PurposeOption.kt:22` | Yes |  |
| REG-16 | A waiverRequired purpose sends the visitor to the ISN ID scan and is not saved; any other purpose is saved and goes to Visitor Info. | routing | `S/register/purpose/RegisterPurposeRule.kt:12-13` | Yes |  |

### Register a new visit: Visitor Info

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REG-17 | Company, first name, last name, email and phone are all required; a value of only spaces counts as empty. | validation | `S/register/info/RegisterInfoState.kt:56-66,115-116` | Yes | The contract (RegisterVisitor) requires email OR phoneNumber; the web reference says phone is optional on the web. Needs a ruling. |
| REG-18 | Email must match ^[^@\s]+@[^@\s]+\.[^@\s]+$ after trimming and lower-casing; names and company are sent trimmed. | validation | `S/register/info/RegisterInfoRules.kt:40,50-55` | Yes |  |
| REG-19 | Default country code +1; the picker offers 9 codes: +1 US, +52 MX, +44 GB, +33 FR, +34 ES, +49 DE, +55 BR, +61 AU, +91 IN. | limit | `S/register/info/RegisterPhoneCountry.kt:12-20` | Yes | Matches the contract (basePhoneNumber ^[0-9]{3,12}$); the web is stricter (+1, +44, +52, 10 digits). Hardcoded list. |
| REG-20 | Phone keeps digits only: +1 needs exactly 10 digits, other codes 3–12; extra input is cut off at the maximum; +1 shows as (555) 555-0100 while typing. | validation | `S/register/info/RegisterInfoRules.kt:25-29,58-85` | Yes |  |
| REG-21 | Field errors show only after a field is left, or for every field when Next is tapped; Next stays tappable on an invalid form and sends nothing. | validation | `S/register/info/RegisterInfoState.kt:69-70,103` | Yes |  |
| REG-22 | Company search starts at 3 trimmed characters after a 500 ms pause and uses only page 1 of GET /companies; free text is allowed (also when search fails); editing a picked company un-picks it. | limit | `S/register/info/RegisterInfoRules.kt:16,19,47` | Yes |  |
| REG-23 | The duplicate lookup (POST /visitors/searches) runs only on a valid form, online, with no modal open; without a session location it shows a generic error. | gate | `S/register/info/RegisterInfoViewModel.kt:316-321,348-351` | Partly |  |
| REG-24 | Suspended visitors without an ISN-contractor block and records already declined in this registration are dropped from the matches. | gate | `S/register/info/RegisterInfoViewModel.kt:607-609` | Yes |  |
| REG-25 | Lookup outcome, first match wins: (1) ISN contractor → 'Is This You?'; (2) a scheduled visit today → scheduled-visit modal listing every visit; (3) any other match → profile modal; (4) otherwise new visitor. | routing | `S/register/lookup/RegisterLookupRule.kt:32-50` | Yes | requirementsStatus does not affect the outcome. |
| REG-26 | A single match is pre-selected; with several, 'Yes' waits for a pick. | gate | `S/register/info/RegisterInfoModal.kt:14-39` | Yes |  |
| REG-27 | Contractor 'Yes, Continue' → Contractor Gate; 'No, Continue as New Visitor' judges the remaining matches again. | routing | `S/register/info/RegisterInfoViewModel.kt:433-452` | Yes |  |
| REG-28 | 'Yes, Check Me In' on a scheduled visit opens its requirements, replacing the Register flow and clearing the draft; 'Not Me' declines every listed visitor. | routing | `S/register/info/RegisterInfoViewModel.kt:455-492` | Yes |  |
| REG-29 | Profile 'Yes, Continue' reuses the record and locks the form: phone masked to the last ≤4 digits (always ≥3 hidden), email to 3 local characters plus domain. 'Clear Visitor Info' drops it. | data-lifetime | `S/register/info/RegisterInfoMasking.kt:22-41` | Yes | Stored contact is never kept unmasked. |
| REG-30 | 400 invalid_email marks Email; 400 invalid_search_criteria marks the blank name (or a banner); other 400s show the banner. 500/other → 'Something went wrong' with Try Again (progress shown ≥1 s). Offline → retried once automatically on reconnect. | error | `S/register/info/RegisterInfoServerError.kt:16-27; RegisterInfoViewModel.kt:397-421` | Yes |  |
| REG-31 | Any edit after a lookup drops its result, so the form is looked up again. | validation | `S/register/info/RegisterInfoViewModel.kt:222-230` | Yes |  |

### Register a new visit: Visit Details

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REG-32 | Next needs a selected host. Hosts come from GET /hosts (server page size, merged without duplicates); host search needs 3+ trimmed characters after 500 ms; typing clears the selected host. | validation | `S/register/details/RegisterDetailsRules.kt:15-21; RegisterDetailsViewModel.kt:144-231` | Yes |  |
| REG-33 | Only host first and last names are shown, never contact details. | data-lifetime | `S/register/details/RegisterHostOption.kt:9-14` | Yes |  |
| REG-34 | Default host: the visitor type's defaultHostId, else (Contractor only) the location's contractor-badging default host; offered once per type and pre-selected only if already in the loaded rows. | routing | `S/register/details/RegisterDetailsRules.kt:31-36; RegisterDetailsViewModel.kt:206-214` | Yes |  |
| REG-35 | The description is optional, capped at 5000 characters (cut) with a counter (n/5000), sent trimmed, and not sent when blank. | limit | `S/register/details/RegisterDetailsRules.kt:12,38-42` | Yes | Contract maxLength is 500 (VmsKiosk_v1.yaml RegisterVisitRequest). The web requires a description. |
| REG-36 | The description is disabled and cleared for Contractor and Employee types. | gate | `S/register/details/RegisterDetailsRules.kt:24-25` | Yes | @ruling-needed D9. |
| REG-37 | Visit time is read-only 'now' in the location's zone (12-hour + zone abbreviation), refreshed every minute; blank if the location has no zone. | timer | `S/register/details/RegisterVisitTime.kt:18-28` | Yes |  |

### Register a new visit: Review and Submit

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REG-38 | Submit needs a visitor type and a host in the draft; otherwise 'missing input' and no call. Without a session location Submit opens Location Select. | gate | `S/register/review/RegisterDraftReviewSource.kt:20-22; RegisterReviewViewModel.kt:102-112` | Yes |  |
| REG-39 | A reused or prefilled-locked record is sent by visitorId only; a new visitor is sent with trimmed names, companyId or companyName, email if not blank and phone only when code and number are both set. One visitor per visit. | validation | `S/register/review/RegisterVisitRequestMapping.kt:8-35` | Yes | The contract accepts a list. |
| REG-40 | visitPurposeId is sent only for a non-waiver purpose, so never for Employee, Truck Driver or Custom. | routing | `S/register/review/RegisterVisitRequestMapping.kt:12` | Yes | Contract: 'Required when the location has visit purposes'. |
| REG-41 | Review hides Mobile and Email for a reused record. | data-lifetime | `S/register/review/RegisterReviewVisitor.kt:25-35` | Yes |  |
| REG-42 | Submit: POST /visits → GET /visits/{id} → if GREEN or GREEN_WAIVED, POST /visits/{id}/check-in → Success; otherwise (or if the re-read fails) Visit Requirements. | routing | `S/register/review/RegisterReviewViewModel.kt:117-137` | Yes |  |
| REG-43 | A failed check-in call still goes to Success, in its 'not checked in' form. | error | `S/register/review/RegisterReviewViewModel.kt:135-136` | Yes | @not-verified in Gherkin. |
| REG-44 | Create errors: 404 location_not_found → Location Select; other 400 → 'missing input'; other 404, 500 or network → generic with retry. | error | `S/register/review/RegisterReviewViewModel.kt:120-121,145-155` | Yes |  |
| REG-45 | Once a visit exists the sequence always completes; a second submit can never create a second visit; Back and Cancel are ignored while submitting. | gate | `S/register/review/RegisterReviewViewModel.kt:56-58,99-101,139-143` | Yes |  |

### Register a new visit: Success

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REG-46 | Checked in: 'Registration Complete!', 'Your host has been notified…' and the location's arrival instructions (if any). Check-in failed: warning, 'Registration completed, but not checked in…', no instructions. | gate | `S/register/success/RegisterSuccessViewModel.kt:37,47-53` | Yes | Host-notified copy shows whatever the BFF did. |
| REG-47 | Returns Home after confirmationInactivitySeconds (if above 0), else 30 s; Done returns at once. | timer | `S/register/success/RegisterSuccessViewModel.kt:56-68` | Yes | The only success screen that reads the policy. |

## ISN contractor check in

`CTR` · 24 rules · feature doc: [features/contractor-check-in.md](features/contractor-check-in.md)

An ISN contractor scans their ISN ID badge (or finds it by name and contact), confirms who they are, passes the hard blocks and the Empower terms, and lands on QuickCheck.

### ISN contractor check in: Scan

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CTR-01 | A badge is valid only with exactly 8 ASCII digits, bare or after an 'ISN-' prefix (any case); outer spaces and Code 39 '*' characters are stripped first. | validation | `S/scanner/ScannedIsnId.kt:10-21; S/scanner/BadgeRead.kt:11` | Yes |  |
| CTR-02 | An all-digit read with fewer than 8 digits is a partial read and is ignored silently; any other character, or more than 8 digits, rejects the read. | validation | `S/scanner/ScannedIsnId.kt:16-18` | Yes | The feature doc says 'not 8 digits → rejected'. |
| CTR-03 | A read counts only when the same text arrives twice in a row. | validation | `S/scanner/ConsecutiveReadConfirmer.kt:11-15` | Yes |  |
| CTR-04 | Only Code 39 (Mod-43 off) and Code 128 are decoded, and only inside the viewfinder. | limit | `A/ui/scanner/components/ZxingCppAnalyzer.kt:16,26; I/Scanner/Capture/AVFoundationBarcodeDecoder.swift:13-16` | Partly | UI layer only. Gherkin Q17 @ruling-needed. |
| CTR-05 | Manual entry keeps digits only, at most 8; anything but 8 digits shows 'Enter a valid ISN ID' without a call. Every search sends isnId = 'ISN-' + 8 digits to POST /contractors/searches. | validation | `S/contractor/scan/ContractorScanManualEntry.kt:8-10; ContractorScanViewModel.kt:193-207` | Yes |  |
| CTR-06 | The scanner turns itself off after 120 s with no read and waits for 'Resume Scanning'. | timer | `S/contractor/scan/ContractorScanViewModel.kt:166-173,306` | Yes | Hardcoded, not from the policy. |
| CTR-07 | Invalid read or no match: 'Unable to validate ISN ID', camera paused 3 s, the same badge ignored for 3 s more. A 400 shows 'Enter a valid ISN ID'; 5xx or network 'Something went wrong'; both pause 5 s. | error | `S/contractor/scan/ContractorScanViewModel.kt:184,209-253` | Yes | Hardcoded. |
| CTR-08 | Any profile found opens the identity gate with the answer handed over (no second search). | routing | `S/contractor/scan/ContractorScanViewModel.kt:215-229` | Yes |  |
| CTR-09 | Camera permission is asked once per scan screen; after that the screen shows 'Turn On Camera'. Manual entry always works. | gate | `S/contractor/scan/ContractorScanViewModel.kt:132-145` | Yes |  |
| CTR-10 | 'I Don't Have an ISN-ID' opens Register with Contractor preset; 'Help Find' opens the ISN-ID lookup. | routing | `S/contractor/scan/ContractorScanViewModel.kt:114,274-278` | Yes |  |
| CTR-11 | Screen brightness goes to 100% on the scan step; the scanner uses the front camera (Android falls back to the back camera, iPad reports it unavailable). | gate | `A/ui/scanner/components/KioskCameraLens.kt:8-12; I/Scanner/Capture/BarcodeCaptureSession.swift:97-100` | Partly | Platform divergence. |

### ISN contractor check in: ISN-ID lookup

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CTR-12 | Search needs a non-blank last name plus email OR phone (never both); email and phone follow the Registration rules (+1 = 10 digits, others 3–12). | validation | `S/contractor/lookup/ContractorLookupRules.kt:19,32-42` | Yes |  |
| CTR-13 | Profiles without an ISN ID are dropped. One match opens the gate by ISN ID (which searches again); several are listed and the pick opens the gate with its ids. | routing | `S/contractor/lookup/ContractorLookupRules.kt:50-68` | Yes |  |
| CTR-14 | No usable match: 'No results found' and 'Register as a Visitor'; 400 → invalid-criteria banner; other failures → failed banner. | error | `S/contractor/lookup/ContractorLookupRules.kt:70-80` | Yes |  |

### ISN contractor check in: Identity and gate

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CTR-15 | A profile counts only with employeeId > 0 and company.id > 0; the same employee at the same company counts once. | validation | `S/contractor/identity/ContractorIdentityRule.kt:48-49` | Yes |  |
| CTR-16 | Identity, first match wins: 2+ profiles → Profile Confirmation; one suspended → Suspended; one → Is This You?; none usable but a suspended result → Suspended; otherwise Not Found. | routing | `S/contractor/identity/ContractorIdentityRule.kt:52-58` | Yes |  |
| CTR-17 | Hard blocks on the confirmed profile, in order: company blocks the hiring client → lapsed subscription → suspended. A block at one company does not stop another. A hard block's only exit is Home. | gate | `S/contractor/gate/ContractorGateBlockRule.kt:13-21; ContractorGateViewModel.kt:245-252` | Yes | Company-blocking and lapsed-subscription can never fire: the contract has isBlocked / isSubscriptionExpired and 409 contractor_visibility_blocked / contractor_subscription_expired, the generated models lack them. |
| CTR-18 | A profile without contact gets 'We need additional information' after confirmation: at least one of email or phone, each valid if filled. Contact goes only to POST /contractors/visits, never back to ISNetworld. | validation | `S/contractor/gate/ContractorGateContactRule.kt:2-63` | Yes |  |
| CTR-19 | The walk-in sends the session location (none = 'Something went wrong' without a call). If quickCheck.isSuspended the Suspended block shows suspendedUntil; otherwise the gate is replaced by the Empower terms when owed, else QuickCheck. | routing | `S/contractor/gate/ContractorGateWalkInRule.kt:25-31; ContractorGateViewModel.kt:187-208` | Yes |  |
| CTR-20 | Walk-in errors: contact_information_required or invalid_email reopen the contact form; contractor_not_found → 'Unable to validate ISN ID'; anything else → 'Something went wrong'. | error | `S/contractor/gate/ContractorGateWalkInRule.kt:35-38` | Yes |  |
| CTR-21 | The gate's Cancel confirmation has no auto-close timer (scan, lookup, terms and QuickCheck have one). | timer | `S/contractor/gate/ContractorGateViewModel.kt:228-238` | Yes | Inconsistent. |
| CTR-22 | Profile photos are fetched only when hasProfileImage, once per employee, in memory only; the scan answer is read once and dropped when the session ends. | data-lifetime | `S/contractor/gate/ContractorGatePhotos.kt:12-43; S/contractor/ContractorSearchRelay.kt:13-31` | Yes |  |

### ISN contractor check in: Empower terms

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| CTR-23 | Terms are owed only when QuickCheck is outstanding AND an online_training or worker_acknowledgement module is neither green nor green_waived (module status decides). | gate | `S/contractor/terms/ContractorTermsRule.kt:21-39` | Yes |  |
| CTR-24 | 'I Agree' works only while the checkbox is ticked, then opens QuickCheck; the tracker jumps back only to Scan. | validation | `S/contractor/terms/ContractorTermsViewModel.kt:56-69` | Yes | The terms string is the whole Empower licence (legal sign-off pending). |

## QuickCheck requirements

`QC` · 9 rules · feature doc: [features/quickcheck-requirements.md](features/quickcheck-requirements.md)

The contractor sees their ISNetworld compliance for this site; the server decides whether check-in is allowed, and the kiosk offers the training and acknowledgements that can be done here.

### QuickCheck requirements: Verdict

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| QC-01 | The server's checkInAllowed always wins: green_waived → Waived (banner shows waivedUntil), otherwise Green. The kiosk never recomputes compliance. | gate | `S/quickcheck/matrix/QuickCheckMatrix.kt:38-44` | Yes |  |
| QC-02 | When not allowed, first match wins: suspended → Suspended (Home only); not assigned and self-assign available → Assign; not assigned → Contact ISN Admin; an outstanding OT/WACK item that can be opened → Actionable; any module → ISN Admin only; no module → 'Not assigned to this site'. | gate | `S/quickcheck/matrix/QuickCheckMatrix.kt:47-55` | Yes | isProjectAssignmentRequired and requiredToPass are decoded but unused; no WRK 2.0. |
| QC-03 | An item is actionable only inside a module that is not done, with a courseId or acknowledgmentId; unknown status counts as not done. | validation | `S/quickcheck/matrix/QuickCheckMatrix.kt:59-91` | Yes |  |

### QuickCheck requirements: Cards and actions

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| QC-04 | Row button: 'Watch Here' when the course is mobileEnabled and the location's allowTrainingsOnTablet is on; other courses 'Watch in Empower'; acknowledgement 'View Document'; done rows none. | flag | `S/quickcheck/screen/QuickcheckScreenCards.kt:94-100` | Yes | With no location allowTrainingsOnTablet counts as false here (the Course screen treats it as true). |
| QC-05 | TQ, OQ and company grade are one card each ('Contact ISN Admin' when requiresIsnAdminToResolve); every other module goes into 'Additional requirements'. | routing | `S/quickcheck/screen/QuickcheckScreenCards.kt:29-71,110-114` | Yes |  |
| QC-06 | Check In is enabled only when idle, loaded, no modal, checkInAllowed, and every custom field valid. The location's contractor custom requirements are sent only with the check-in call. | gate | `S/quickcheck/screen/QuickcheckScreenState.kt:55-60; QuickcheckScreenViewModel.kt:316,429-430` | Yes |  |
| QC-07 | Check-in errors: 409 requirements_not_met re-reads ('requirements changed'); 409 contractor_is_suspended → Suspended for the rest of the screen; 409 already checked in or 404 → notice then Home after 3 s; anything else 'Check in failed'. | error | `S/quickcheck/screen/QuickcheckScreenErrorRule.kt:40-47` | Yes | No codes for visibility-blocked or subscription-expired. |
| QC-08 | Self-assign success re-reads and opens the terms when owed; 409 self_assignment_not_available → Contact ISN Admin; 404 → Home after 3 s. | routing | `S/quickcheck/screen/QuickcheckScreenViewModel.kt:344-366` | Yes |  |
| QC-09 | QuickCheck is re-read on every return from a course or acknowledgement; a 'cannot go on' message stays 3 s then goes Home. | timer | `S/quickcheck/screen/QuickcheckScreenViewModel.kt:135-142,381-391` | Yes | 3 s hardcoded. |

## Completing requirements

`REQ` · 17 rules · feature doc: [features/requirements-fulfillment.md](features/requirements-fulfillment.md)

Acknowledgements, online courses, custom fields and visitor photos completed on the tablet, from Check In or QuickCheck.

### Completing requirements: Acknowledgement

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REQ-01 | The agreement checkbox opens only once every document has loaded and rendered; Acknowledge needs it ticked and sends POST /acknowledgements/{id}/completions, then goes Back. | gate | `S/requirements/acknowledgement/RequirementsAcknowledgementState.kt:28-43` | Yes |  |
| REQ-02 | An already-acknowledged document is read-only with the agreement ticked and its date. | gate | `S/requirements/acknowledgement/RequirementsAcknowledgementState.kt:36-38` | Yes |  |
| REQ-03 | A 404 on load shows a notice and closes the screen; a 404 on submit shows the notice but keeps the screen open. | error | `S/requirements/acknowledgement/RequirementsAcknowledgementViewModel.kt:113-121,200-215` | Partly |  |
| REQ-04 | Only the document on screen is written to app-private cache (sanitised file name) and stays there until the next PDF or OS cleanup. | data-lifetime | `S/pdf/PdfFileStore.kt:8-12` | Yes |  |

### Completing requirements: Online course

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REQ-05 | A course runs on the tablet only when mobileEnabled (and, from QuickCheck, the location's allowTrainingsOnTablet is not false); otherwise an 'Open in Empower' QR (empower_app_link) opens automatically. | gate | `S/requirements/course/RequirementsCourseViewModel.kt:53-54,122,274-280` | Yes |  |
| REQ-06 | Consent shows only when required; Launch needs it. Launch sends the visitor id, owner type, exitUrl isnkiosk://course-exit and the device. | validation | `S/requirements/course/RequirementsCourseState.kt:36-45` | Yes |  |
| REQ-07 | Launch errors: any 409 → Empower; 404 or course_not_found → notice and Back; others 'launch failed'. The launch URL must be https. | error | `S/requirements/course/RequirementsCourseViewModel.kt:160-188,307-311` | Yes | Feature doc says only course_not_mobile_enabled. |
| REQ-08 | Web view allow-list: the exit URL closes the course; only https; the main page stays on the launch host (or its parent domain when it has 3+ labels). | allow-list | `S/requirements/course/RequirementsCourseUrlRules.kt:33-75` | Yes |  |
| REQ-09 | The Course screen is never watched for inactivity, even before launch; the exit and Empower dialogs close after confirmationInactivitySeconds. | timer | `S/session/inactivity/SessionInactivityTargets.kt:26` | Yes | A course card left open has no timeout. |
| REQ-10 | No web data survives between visitors (Android clears cookies and storage; iPad uses a non-persistent store). | data-lifetime | `A/ui/requirements/course/components/RequirementsCourseWebData.kt; I/Screens/Requirements/Course/Views/RequirementsCourseWebView.swift:21` | Partly |  |

### Completing requirements: Custom fields

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REQ-11 | A value is valid with at least 2 trimmed characters AND a match for the location's allowlist pattern; values are sent only with the check-in call, never saved alone. | validation | `S/requirements/custom/CustomRequirementField.kt:24-31; CustomRequirementInputs.kt:26-27` | Yes |  |
| REQ-12 | No maximum length exists; both platforms type in capitals with autocorrect off. | limit | `A/ui/requirements/custom/components/CustomRequirementInputField.kt:55-56` | No | Gherkin expects 'limited to 10 characters'. |
| REQ-13 | The standalone custom-requirements screen is opened only from Developer Options. | gate | `S/navigation/NavDestinations.kt:33` | No | Orphaned screen. |

### Completing requirements: Photo

| ID | Rule | Kind | Source | Tested | Note |
|---|---|---|---|---|---|
| REQ-14 | Take Picture works only when the camera is ready; a capture with no answer fails after 10 s; nothing is uploaded until 'Use Photo'. | gate | `S/requirements/photo/RequirementsPhotoViewModel.kt:112-145,184` | Yes | Native change from the web (@D36). |
| REQ-15 | The crop is a square 1.2 × the oval height, at most 512 px, JPEG 85%. | limit | `S/requirements/photo/RequirementsPhotoFraming.kt:14-46; RequirementsPhotoUpload.kt:13-24` | Yes |  |
| REQ-16 | Upload 404 → notice and Back; 400 → 'photo could not be read' until Retake; others can be retried. Back with a photo asks to discard. | error | `S/requirements/photo/RequirementsPhotoUpload.kt:26-35` | Yes |  |
| REQ-17 | The photo is kept only in memory and cleared on Retake, discard and when the screen closes. | data-lifetime | `S/requirements/photo/RequirementsPhotoViewModel.kt:39-42,86-89` | Yes |  |

## Feature-doc corrections

No shared business rule changed between the feature docs' base (`67df9af5`) and `b3b9fcaa`; the 22 commits in between are CI, Android orientation and keep-awake, and iOS internals. The scan found omissions and errors in the feature docs; all were corrected with `refresh-hub-docs` on 2026-12-10 (docs now at `b3b9fcaa`):

- `check-out.md` says inactivity on Check Out is not verified: it is watched (`SessionInactivityTargets.kt:31`).
- `check-in.md` says custom values are cleared on cancel, Home and success: not on Return Home, the 3 s auto-Home or inactivity. It also implies iPad shares `CheckinVisitStep`; iPad has its own Swift copy.
- `check-in.md` / `check-out.md` miss the 500 ms debounce, the 2-character custom-field minimum, that Review ignores custom-field validity and that every check-out call is sent after a failure.
- `register-visit.md` misses: sign-out clears the draft; type change drops the purpose; a waiver purpose is not saved; company and names are required; preset contractor without a Contractor type sees the cards without Terms; the default host is pre-selected only if loaded. Its 'all actions are Breadcrumb' is wrong (typing is `None`) and the orientation note (`sensorLandscape` locks) is stale.
- `location-and-home.md` misses: refresh drops a vanished selection and keeps the list on failure; stale re-check answers are discarded; account and policy restore together; success screens pop to Home; the Location-select clock follows the device zone until a pick.
- `inactivity-timeout.md` gives 90 s / 30 s as defaults: the app has none (a missing or zero policy turns the watcher off). The iPad update-wall guard it marks inferred is confirmed; Android has none.
- `sign-in-and-session.md` / `sign-out.md`: Android keep-awake is now window-wide (`MainActivity.kt:49`); Android does not skip the password screen (`prompt=login`); a heartbeat 403 shows 'Something Went Wrong' (confirmed); a recoverable expiry cannot happen in production (idle and absolute bounds are off) and the credential is always dropped.
- `contractor-check-in.md`: short all-digit reads are ignored, not rejected; the gate's Cancel dialog does not close itself; a profile without contact sees 'Is This You?' before the contact form.
- `requirements-fulfillment.md`: a 404 on acknowledgement submit keeps the screen open; any 409 on course launch switches to Empower.
- `quickcheck-requirements.md` presents the walk-in entry (employee + company ids) as normal: only the iOS Dev launcher opens it.
- Repo `docs/feature-flags.md` lists 7 ISN Mobile flags that do not exist in the kiosk; candidate for the drift table in `docs/engineering/sources-of-truth.md`.

## How this catalog was built

Read-only sweep of every `*Rule(s).kt`, ViewModel, State, policy and service file under `shared/` on `origin/native` (`b3b9fcaa`), with the Compose and SwiftUI layers read only for rules that live on one platform, and the shared tests checked for coverage. Contract limits were checked in Mockoon `specs/VMS-Kiosk/VmsKiosk_v1.yaml` (`master` @ `2e25880`); known drift is tracked in [`../engineering/sources-of-truth.md`](../engineering/sources-of-truth.md). To refresh: re-run the sweep per flow and keep the IDs stable (append new rules at the end of their step; never renumber).
