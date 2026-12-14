# Sign-in, account selection and session

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (`b3b9fcaa`), 2026-12-10.
> **Status:** Partial — the whole flow works on the `MOCK` environment only. DEV, STAGING and PROD build but cannot sign in: every `auth0ClientId` and `machineClientId` is blank (`KIOSK_AUTH0_NOT_PROVISIONED`). The kiosk-specific account picker (S3) is built and tested but **not wired into the live sign-in**: the old ISN.Mobile account gate still runs.
> Strings: [`docs/translations/sign-in-and-session.xlsx`](../../translations/sign-in-and-session.xlsx) (47 strings)

Path shorthand: `shared/…` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `composeApp/…` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`, `iosApp/…` = `iosApp/iosApp/Screens/`.

## Purpose

The guard or hiring-client user signs in once with their ISNetworld account (password, or SSO through their company), picks the account the kiosk will run under, and the app opens a **kiosk session** with the BFF. The visitor never sees these screens ("Visitors never see this screen" is the landing's own subtitle). Once open, the session stays alive through a heartbeat and ends on Sign Out, when the server says the user lost access, or when the 30-day credential bound runs out.

## Screens and where they live

| Screen | Shared logic (`shared/…`) | Android (`composeApp/…`) | iPad (`iosApp/…`) |
|---|---|---|---|
| Landing (S1): Log in / Log in with SSO | `session/landing/` | `session/landing/SessionLandingHost` | `Session/Landing/` |
| SSO email (S2) and organisation sheet | `session/sso/` | `session/sso/` (`SessionSsoHost`, `SessionSsoProviderPickerHost`) | `Session/Sso/` |
| Account gate, **live** (ISN.Mobile legacy) | `auth/AccountAdmission.kt`, `auth/session/AccountGates.kt` | `ui/account/AccountSelectionScreen.kt` via `ui/ContentScreen.kt` (`MainFlowScreen.AccountSelection`) | `Screens/AccountSelection/AccountSelectionView.swift` via `ContentView.swift` |
| Account picker S3, **built, not reachable in the app** | `session/accounts/` | `session/accounts/` | `Session/Accounts/` |
| Session open (S4): loader, retry, access denied, session ended | `session/open/` | `session/open/` | `Session/Open/` |
| Heartbeat (no UI) | `session/open/SessionHeartbeatViewModel.kt` | `session/open/SessionOpenForeground*` | `Session/Open/SessionOpenForeground.swift` |
| Shell: keep awake, saved location, back sinks | `session/shell/` | `session/shell/` | `Session/Shell/` |
| Root: Auth vs Main flow, app-level alerts | `navigation/RootViewModel.kt`, `auth/session/SessionStateMachine.kt` | `ui/ContentScreen.kt`, `ui/nav/AuthNavHost.kt` | `ContentView.swift`, `Router.swift` |

## User journey

1. The app opens on the **Landing** (Auth flow). A build line under the buttons reads e.g. `MOCK · v1.0.0 (1)` (environment, version, build; from the build, never the API).
2. **Log in** hands the sign-in to the platform: Auth0 web auth, or on `MOCK` a local sign-in page whose "log in" link signs in. Both buttons are disabled while a sign-in runs; a cancel or failure re-enables them.
3. **Log in with SSO** opens the SSO email step:
   - a malformed email shows "Enter a valid email address." without calling the server;
   - `POST /sso/connections` runs; **one** connection starts the web login at once, **several** open the "Choose your organization" sheet, none shows the generic failure banner;
   - `400` keeps the field error; `404` "We could not find an SSO account for that email."; `409` "This account signs in with a password. Use "Log in" instead." (button "Back to Log in"); `426` shows no banner (the update dialog covers it); anything else "Something went wrong. Please try again.";
   - a cancelled web login returns to editing; a failed one adds the failure banner; a rejected one resets to the Landing.
4. A successful login swaps the root to the **Main flow** (`RootAction.LoggedIn`). Before Home, admission runs `GET /accounts` through the legacy gate:
   - an empty list raises the app alert "Unable to Log In" (account not supported); `409` raises "Single Sign-On Required"; a network failure or `5xx` ends the session with the generic "Something Went Wrong" alert;
   - one account is selected silently; several with one `preSelected` also continue silently; several with none pre-selected show the legacy picker "Select an Account", whose Exit asks "Exit Log In?".
   - the `409` is matched on the status alone (the body is never read), and a rejected fresh login is torn down and returns to the Landing; a network failure also fails closed. ^[code: `auth/AccountAdmission.kt:93-118`, `auth/session/SessionStateMachine.kt:507-512,581-588`]
5. The Main flow's first screen is always **Session open**: `GET /sessions/current` with the chosen `X-ISN-Account` blob.
   - `200` writes account and policy into the kiosk session, then replaces itself with Location select (no location yet) or Home (a location was restored). See [location-and-home](location-and-home.md).
   - `401` "Your session has ended" + "Sign in"; `403` "Access denied" page whose only action is **Sign Out** (`DELETE /sessions/current`, then the platform logout); `426` leaves to the blocking update dialog; anything else shows "Could not open the kiosk session. Check the connection and try again." with **Retry**.
6. From then on the **heartbeat** calls `GET /sessions/current` every `policy.heartbeatIntervalSeconds` and on every return to the foreground.

## Business rules

- **Timers come from the server.** Heartbeat interval and the three idle timers are `KioskSessionPolicy` fields read from `GET /sessions/current`; none is a constant. A policy with no positive heartbeat interval beats only on foreground. ^[code: `session/open/SessionOpenRules.kt`, `session/core/KioskSession.kt`]
- **Heartbeat outcomes:** `200` refreshes names and policy (a new interval applies at once); `401` ends the session; `403` ends it and runs a forced logout; `426` stops the heartbeat; network or server failure is ignored and the next beat runs on schedule. A sign-out that ran while a beat was in flight is not undone by its answer. ^[code: `SessionHeartbeatViewModel.kt`]
- **The session lives in memory only.** `RealKioskSession` starts empty on every launch, but `SessionShellKeeper.restore` refills location (and account and policy, when both were saved) from the saved snapshot before the first Main screen (see [location-and-home](location-and-home.md)); the KDoc's "a restart starts it empty" is misleading. ^[code: `session/core/RealKioskSession.kt:3-6`, `session/shell/SessionShellKeeper.kt:35-45`] The sign-in itself is never restored: the state machine starts `LoggedOut` and a stored credential is usable only by biometric login, which nothing calls, so every process restart needs an interactive sign-in. ^[code: `auth/session/SessionStateMachine.kt:85-87`; the restart consequence is inferred]
- **A session ends** on Sign Out, a `401` inside the Main flow (central handling in `AuthenticatedHttpClient` starts a forced logout, at most once per session; the breaker re-arms only when a new session is established, and a `401` outside Main is left to the login path), a heartbeat `403`, or the **30-day credential bound** (`SessionTimeoutThresholds.DEFAULT`: `credential = 30.days`; `idle` and `absolute` are off for the kiosk; internal builds may only shorten a bound or arm one that is off in DevOptions, production never reads overrides). The credential bound raises the "Login Expired" alert. ^[code: `auth/session/SessionTimeouts.kt:52-84`, `di/Koin.kt:365-412,432-439`; checked on foreground from `MainActivity.kt` / `ContentView.swift`]
- **Clock and storage fail closed:** an activity anchor more than 5 minutes ahead of the device clock ends the session as `CredentialExpired`; an unreadable anchor counts as an expired credential (read retried once); a missing one counts as a first launch. Anchors are per environment, encrypted, written at most every 60 s plus on backgrounding. ^[code: `auth/session/SessionActivityStore.kt:35-46,76-85,108`, `SessionTimeoutManager.kt:299-302,435`]
- **What a logout keeps depends on why it happened** (`LogoutReason`): a user logout drops the credential, account selection, date-format preference, biometric enrollment and user-scoped caches; a credential expiry drops the credential but keeps the selection. A recoverable expiry keeps the selection and keeps the credential **only when a biometric enrollment exists**, which the kiosk never creates, so on the kiosk every logout drops the credential ^[inferred]; and since `idle` and `absolute` are off, a recoverable expiry cannot happen in production. ^[code: `auth/LogoutReason.kt:86-122`, `auth/biometrics/BiometricLoginManager.kt:55-56`, `di/Koin.kt:454-478`, `navigation/RootViewModel.kt:96-102`]
- **Account blob:** the selected `encryptedId` is stored and sent as `X-ISN-Account` on every kiosk call; it and the names are `@Redacted` in logs and `KioskAccount.toString()` prints "redacted". ^[code: `session/accounts/SessionAccount.kt`, `session/core/KioskSessionModels.kt`]
- **Environments:** `MOCK` (default `http://10.0.2.2:3002/v1` on the Android emulator, `http://localhost:3002/v1` on the iPad simulator), `DEV`, `STAGING`, `PROD` against the kiosk APIM paths of `VmsKiosk_v1.yaml`. Only `MOCK` uses `MockAuthenticationService`; every other environment uses the real Auth0 service. ^[code: `config/AppConfig.kt`, `KioskApplication.kt`; AGENTS.md "Environment Configuration"]
- **Biometrics:** the adapters keep `loginWithBiometrics()` but nothing calls it, and the "Enable Biometrics" screens have no caller. ^[code; AGENTS.md "Auth"]
- **Web precedent:** the web kiosk never signs a user out except through Sign Out (Lime persistent session); it has no equivalent of the native 30-day credential bound. ^[web: product-overview §4.1]

## State, actions and effects

| ViewModel | State (key fields) | Actions | Effects / navigation | Telemetry |
|---|---|---|---|---|
| `SessionLandingViewModel` | `environment`, `versionName`, `buildNumber` (both `@Redacted`), `isSigningIn` | `LogInTapped`, `SsoLogInTapped`, `SignInEnded` | `StartSignIn`; `To(SsoEmail)` | taps are events (`LandingTappedLogin`, `LandingTappedSSOLogin`), a tap refused during sign-in is only a breadcrumb |
| `SessionSsoViewModel` | `email` (`@Redacted`), `phase` EDITING / LOOKING_UP / CHOOSING / SIGNING_IN, `hasFieldError`, `notice`, `connections` | `EmailChanged`, `ContinueTapped`, `ConnectionTapped`, `PickerDismissed`, `PasswordLogInTapped`, `BackTapped`, `WebAuth{Cancelled,Failed,Rejected}` | `StartWebAuth(connectionName)`; `Back`, `ResetTo(Auth)` | typing is `None`, rest breadcrumbs |
| `SessionAccountsViewModel` (S3, unwired) | `load`, `accounts`, `selectedId`, `blocker` (NotSupported / SsoRequired), `isContinuing`, `isLeaving` | `RefreshTapped`, `AccountTapped`, `ContinueTapped`, `BlockerAcknowledged` | `To(SessionOpen)`; `LeaveSignIn` | breadcrumbs |
| `SessionOpenViewModel` | `phase` OPENING / OPENED / FAILED / ACCESS_DENIED / SIGNING_OUT / SESSION_ENDED / UPDATE_REQUIRED, `logout` | `RetryTapped`, `SignOutTapped`, `SignInTapped`, `Back` | `To(LocationSelect)` when pushed; logout requested through state | breadcrumbs |
| `SessionHeartbeatViewModel` (Koin single) | `isSessionOpen`, `intervalSeconds`, `beatCount`, `lastResult` | `Foregrounded` | none | breadcrumb |
| `RootViewModel` | `AppFlow` Auth / Main | `LoggedIn`, `LoggedOut(reason)`, `OpenDevOptions`, `CloseDevOptions` | `OpenDevOptions`, `CloseDevOptions` | — |

Every ViewModel follows the repo's MVI base (`BaseViewModel`) and is listed in `AgentContracts.kt` ^[code: AGENTS.md "MVI"]. A tap is guarded in state before the effect fires, so a double tap in one frame cannot start two sign-ins.

## Backend calls

| Call | Shared service | When | Mock lever (`docs/kiosk-levers.md`) |
|---|---|---|---|
| `POST /sso/connections` | `SsoApiService` (`session/sso`) | SSO Continue | email `single@example.com` one connection, other emails two; empty 400; `notfound@example.com` 404; `legacy@example.com` 409. Sent with an app-level token: `AppTokenProvider` returns no token when the environment has no machine client credentials, so outside `MOCK` this call is unauthenticated until Auth0 is provisioned ^[code: `network/AppTokenProvider.kt:33`] |
| `GET /accounts` | `AccountsApiServiceImpl` (live legacy gate); `SessionAccountsApiImpl` (S3, unwired) | after login | `X-ISN-App-Version` suffix `+mock-single`, `+mock-nokiosk`, `+mock-none`, `+mock-inactive`, `+mock-unauthorized`, `+mock-sso-only` |
| `GET /sessions/current` | `SessionsApiService` | Session open, heartbeat | blob `kAcme01Rfn=` default (policy 3600 / 90 / 30 / 30 s); `kGlobex02=` 403; `kInactive0=` 401; suffix `+mock-fast-timers` 5 s timers |
| `DELETE /sessions/current` | `SessionsApiService.endCurrentSession` | Sign Out; Sign Out on Access denied | always 204; failures are ignored and only the error type is logged |
| any call | `AuthenticatedHttpClient` | every request | suffix `0.0.0` → `426`; `+mock-server-error` → 500; missing or unknown account → 401 |

## Tablet and kiosk behaviour

- **Screen stays awake** from the first screen, before anyone signs in. Android sets `FLAG_KEEP_SCREEN_ON` on the activity window, so it is app-wide (sign-in, root gates and the compromised-device dialog included); commit `7965ca66` moved it there from per-screen `keepScreenOn()` modifiers. iPad: `SessionShellKeepAwake` disables the idle timer while the app is active and hands it back on background. ^[code: `composeApp/src/main/kotlin/com/isn/vms/kiosk/MainActivity.kt:49`, `iosApp/…/Session/Shell/SessionShellKeepAwake.swift:22-30`]
- **Orientation:** Android still declares `sensorLandscape` in the manifest, but commit `7965ca66` dropped the runtime landscape request, and the manifest notes that with targetSdk 36 Android ignores it on windows 600 dp or wider: tablets are held in landscape by device management, and every screen must work in portrait. ^[code: `composeApp/src/main/AndroidManifest.xml:43-56`] On iPad `KioskOrientation` allows all orientations (`idiom == .pad ? .all`), which matches native-ux §5 and not AGENTS.md's "landscape only" (ADR-0002). ^[code: `DesignSystem/Core/Layout/KioskOrientation.swift`]
- **Visitor data:** none is handled here. Account and company names are customer data and are masked in logs.
- **Camera / scanner:** not used by these screens. A device-integrity check at launch blocks a compromised device with an alert (`MainActivity`, `ContentView`).
- Idle timers do not run on these screens (`SessionInactivityTargets`): sign-in, location and Home are unwatched. See [inactivity-timeout](inactivity-timeout.md).

## Android vs iPad

- Same shared ViewModels on both sides; the 47-string file is identical except the findings below.
- **SSO "Continue":** Android key `continue`, iOS `continueButton` — same text; the key differs because `continue` is a Swift keyword. ^[inferred] *Platform convention.*
- **Biometric prompt text** (`biometric_prompt_*` vs iOS `biometricPrompt*Reason`): different wording ("Enable Biometrics" vs "Enable biometric login for ISNetworld") for the system prompt. *Platform convention*; unreachable today anyway.
- **`alert_session_ended_ok`** exists only on Android: the iOS alert uses the system default button. *Platform convention.*
- **iOS-only `landing*` general strings** ("Collect. Verify. Connect.", "Contact Us", "Privacy Policy") belong to the old `Screens/Landing/LandingView.swift`, which no screen calls. Not a parity gap: dead code (see Gaps).
- **Inactivity-style alerts** (session ended, expired, SSO required, account not supported) share one copy on both platforms; keys differ (`alert_session_ended_*` vs `sessionEnded*`) but text is identical (table marks them "keys differ").
- **Forcing the password prompt:** Android sends `prompt=login`; iPad uses an ephemeral web-auth session (no shared browser cookie). Same intent. *Platform convention.* ^[code: `composeApp/…/auth/Auth0AuthenticationService.kt:173`, `iosApp/iosApp/Auth/AuthenticationService.swift:302`]
- **Refresh-token revoke on logout:** Android always tries (best effort); iPad revokes only if the access token has 60 s or more left, else skips it. *Finding (low)*; the code flags it as a follow-up. ^[code: `Auth0AuthenticationService.kt:142-159`, `iosApp/iosApp/Auth/AuthenticationService+Credentials.swift:17,75`]
- The root differs structurally: Android `ContentScreen` + `AuthNavHost`/`MainNavHost`, iPad `ContentView` + `Router` + `MainFlowStartModel` (twin of `followMainRoot`); behaviour matches by design ^[code: `MainFlowStartModel.swift` header].

## Test ids and tests

- `SessionLandingTestTags`, `SessionSsoTestTags`, `SessionAccountsTestTags`, `SessionOpenTestTags` (root ids `sessionLanding.root`, `sessionSso.root`, `sessionAccounts.root`, `sessionOpen.root`), each with a `…TestTagsTest`.
- Shared: ViewModel tests for landing, SSO, accounts, open and heartbeat, `SessionOpenOutcomeTest`, `SessionOpenRulesTest`, `RootViewModelTest`, `SessionShellKeeperTest`, `KioskSessionLogoutTest`, redaction tests per screen (`commonTest/…/session/`).
- Android: `RunSessionLandingSignInTest`, `RunSessionSsoWebAuthTest`, `SessionOpenControlsTest`, `SessionOpenForegroundTrackerTest`, `RunSessionOpenLogoutTest`, `SessionReopenAfterSignOutTest`, `SessionAccountsLeaveTest`, `MainStartRouteTest`.
- iPad: `SessionLandingHostTests/ViewTests`, `SessionSsoViewTests`, `SessionSsoWebAuthTests`, `SessionOpenHostTests/ViewTests`, `SessionOpenForegroundTests`, `SessionAccountsViewTests`, `MainFlowStartModelTests`, `SessionEndsTests`, `SessionTeardownTests`.
- Not covered by anything found: a real Auth0 round trip (impossible until provisioned) and the legacy account gate's UI.

## Gaps and open questions

- **Real sign-in is not possible outside `MOCK`.** Auth0 application ids (user and machine) are blank in DEV, STAGING and PROD, and the kiosk APIM paths are not provisioned. Owner and date unknown. ^[code; AGENTS.md]
- **S3 account picker is dead in production.** Nothing issues `NavTarget.AccountPicker` except the DevOptions launcher, so the live path uses the ISN.Mobile gate. That gate never checks `hasKioskAccess` and shows ISN.Mobile copy ("associated with multiple ISNetworld accounts"): an account without kiosk access passes admission and only fails later with `403` on Session open. The wiki/contract intent (list explains refusal before any kiosk call) is not what runs. Decide: wire S3 or delete it.
- **30-day credential bound vs the web rule "never signed out."** The native kiosk ends the session after 30 days without an interactive login. Confirm with the PO that the guard re-entering credentials monthly is intended. ^[code vs web: product-overview §4.1]
- **Dead or unreachable leftovers** (all ISN.Mobile): `EnableBiometricsScreen` / `EnableBiometricsView` (no caller outside previews), iOS `Screens/Landing/LandingView.swift` (no caller), the ISN.Mobile landing composable that Android's `AuthNavHost` still passes to `SessionLandingHost` as a `skeleton` parameter and never draws, legacy `ui/sso/*` and `Screens/SSO/Sso*View` (no callers found), and the "switch account warning" / biometric alerts that only the legacy root can raise.
- **No Contact Us / Privacy links** on the kiosk landing (web kiosk has none either); the `leaving_app_*` alert exists only for the legacy landing.
- A heartbeat `403` (access revoked) runs the same forced logout as a `401` (`onAccessRevoked = KoinInitializer::handleUnauthorized`, `forceLogoutOnce()` in `di/Koin.kt`), and the guard sees the generic "Something Went Wrong" session-ended alert, not an "access removed" message. Confirm the copy with the PO. ^[code: `SessionOpenModule.kt:24` → `di/Koin.kt:432` → `auth/session/SessionStateMachine.kt:308`]
- **Comments disagree with the config:** `LogoutReason.kt:56` describes "the 60-minute inactivity bound or the 24-hour absolute one" and `Koin.kt:409-410` "reset the 24h anchor", while `SessionTimeouts.kt:54-58` turns both bounds off.
- Neither platform opens Auth0's `/v2/logout` page: logout clears credentials locally and revokes the refresh token best effort (see [sign-out](sign-out.md)). ^[code: `Auth0AuthenticationService.kt:139`, `AuthenticationService+Credentials.swift:81-83`]
- Not verified: behaviour of an in-flight heartbeat while the app is backgrounded.
