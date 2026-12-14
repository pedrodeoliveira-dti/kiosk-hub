# Sign out

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (`b3b9fcaa`), 2026-12-10.
> **Status:** Implemented on both platforms; one confirmation dialog, state-driven so a rebuilt screen still finishes the logout. Works against `MOCK` today (the real Auth0 logout cannot be exercised until Auth0 is provisioned).
> Strings: [`docs/translations/sign-out.xlsx`](../../translations/sign-out.xlsx) (4 strings)

Path shorthand: `shared/…` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `composeApp/…` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`, `iosApp/…` = `iosApp/iosApp/Screens/`.

## Purpose

Only the guard or hiring-client user can end the kiosk session. Sign Out empties everything the kiosk holds for that user (account, location, policy, any half-filled registration), tells the BFF, clears the web views' cookies and storage, ends the Auth0 session and returns to the sign-in landing, so the next person signs in from scratch.

## Screens and where they live

| Screen | Shared logic (`shared/…`) | Android (`composeApp/…`) | iPad (`iosApp/…`) |
|---|---|---|---|
| "Please Confirm" dialog + loader overlay | `session/signout/` (`SessionSignoutViewModel`, `SessionSignoutPhase`) | `session/signout/` (`SessionSignoutHost`, `components/SessionSignoutDialog`, `SessionSignoutOverlay`, `SessionSignoutWebStorage`) | `Session/Signout/` (`SessionSignoutHost`, `Views/SessionSignoutAlert`, `SessionSignoutOverlay`, `SessionSignoutWebData`) |
| Menu entry "Sign Out" | `session/home/`, `session/location/` (`MenuTapped`) | `session/home/components/SessionHomeTopBar`, `session/location/components/SessionLocationTopBar`, `components/SessionSignoutMenuButton` | `Session/Home/Views/SessionHomeToolbar`, `Session/Location/Views/SessionLocationToolbar`, `Views/SessionSignoutMenu` |
| Session teardown (reasons, caches) | `auth/LogoutReason.kt`, `navigation/RootViewModel.kt`, `session/shell/SessionShellKeeper.kt` | `auth/Auth0AuthenticationService.kt`, `auth/MockAuthenticationService.kt` | `Auth/AuthenticationService.swift`, `Auth/MockAuthenticationService.swift` |

## User journey

1. On **Home** or **Location select** the guard opens the top-bar menu (its only item is **Sign Out**).
2. The dialog **"Please Confirm"** asks "Are you sure you wish to sign out?" with **Cancel** and **Sign Out**. It has no timeout of its own, as on the web. Cancel or Back closes it and leaves the screen exactly as it was.
3. **Sign Out** shows a loader over the screen. The kiosk session is emptied first, then `DELETE /sessions/current` runs; whatever it answers, the logout continues.
4. The platform then clears the web views' cookies and storage and runs the Auth0 logout (`LogoutReason.UserInitiated`). That flips the auth state last, which swaps the root to the Auth flow: the **Landing**.
5. The next sign-in goes through the normal journey and ends on **Location select**, because the saved location is gone ([sign-in-and-session](sign-in-and-session.md)).

Sign Out is also reachable from the **Access denied** page of Session open (`403`); that variant calls the same endpoint and the platform logout without the confirmation dialog.

## Business rules

- **Where it is offered:** the menu exists only on Home and Location select; not inside Check In, Check Out, Register or the contractor flow. ^[code: `SessionSignoutHost` is composed by `SessionHomeHost` and `SessionLocationHost`, and by `SessionHomeToolbar` / `SessionLocationToolbar` on iPad]
- **Order matters:** `KioskSession.end()` and `RegisterDraftStore.clear()` run **before** the network call, because a `401` on `DELETE /sessions/current` would start the central forced logout in parallel and could clear the ViewModel mid-call. ^[code: `SessionSignoutViewModel.signOut`]
- **The server call never blocks the logout:** an error is logged by its type only (its message can carry a server body) and the phase still moves to `LOGGING_OUT`. ^[code]
- **Once confirmed, it only moves forward:** `CLOSED → CONFIRMING → SIGNING_OUT → LOGGING_OUT`; a second confirm is ignored. `LOGGING_OUT` is state, not a one-shot, so a host rebuilt while the logout was suspended (Android activity recreation) runs it again; the logout is a no-op once the auth session is over. ^[code: `awaitLogoutDue`, host contract in the KDoc]
- **A forced logout closes an open dialog:** the ViewModel closes the dialog when the account becomes null (a `401`, the heartbeat), but leaves a sign-out already running alone. ^[code: `init` collector, `SessionSignoutViewModel.kt:43,76-83`]
- **What the web views lose:** every cookie and all website data (Android `CookieManager` + `WebStorage`; iPad `WKWebsiteDataStore.default()` with all data types), so a course never carries one user's login to the next. If the Android device has no WebView provider the step is skipped with a warning. ^[code: `SessionSignoutWebStorage.kt`, `SessionSignoutWebData.swift`]
- **What `UserInitiated` drops:** the biometric enrollment, the stored credential, the saved account selection and the per-account date-format preference, and data stored for the user (`RootViewModel` clears user-scoped caches and any unread scan result). The in-memory session and the Register draft always go. ^[code: `auth/LogoutReason.kt:86-122`, `di/Koin.kt:459,471-478`, `navigation/RootViewModel.kt:68-102`, `SessionSignoutViewModel.kt:87`]
- **Auth0 logout** clears the stored credential locally and revokes the refresh token best effort; **neither platform** opens Auth0's `/v2/logout` page (Android skips `WebAuthProvider.logout()`, which would open a Custom Tab). Android always tries the revoke; iPad revokes only when the access token has 60 s or more left, else skips it. ^[code: `composeApp/…/auth/Auth0AuthenticationService.kt:139-159`, `iosApp/iosApp/Auth/AuthenticationService+Credentials.swift:17,75,81-83`] The browser-side Auth0 session cookie is not cleared by the app, but the next sign-in still asks for credentials: Android sends `prompt=login` and iPad uses an ephemeral web-auth session. ^[code: `Auth0AuthenticationService.kt:173`, `iosApp/iosApp/Auth/AuthenticationService.swift:302`]
- **The saved location is removed** (`SessionShellKeeper.endSession` removes the snapshot) so the next launch starts at Location select. ^[code]
- **Web precedent:** web Sign Out is only in the left-nav menu; the session never ends otherwise. Native keeps the menu placement and, per its own KDoc, the "no timeout on the dialog" behaviour; the web dialog's wording was not checked. ^[web: product-overview §4.1; code KDoc]

## State, actions and effects

| Item | Detail |
|---|---|
| State | `phase` (`CLOSED`, `CONFIRMING`, `SIGNING_OUT`, `LOGGING_OUT`); derived `isConfirmVisible`, `isSigningOut` (covers the screen until the landing replaces it), `isLogoutDue` |
| Actions | `MenuSignOutTapped`, `SignOutTapped`, `CancelTapped`, `Back` |
| Effects | none by design; the dialog and the logout are both state |
| Telemetry | all four actions are breadcrumbs; no analytics event |
| Wiring | each screen with the menu hosts its own ViewModel and dispatches `MenuSignOutTapped`; sign-out never navigates itself |

## Backend calls

| Call | Shared service | When | Mock lever |
|---|---|---|---|
| `DELETE /sessions/current` | `SessionsApiService.endCurrentSession` | after the session is emptied | always `204` |
| Auth0 refresh-token revoke | `Auth0AuthenticationService` (Android), the iOS `AuthenticationService` | inside the platform logout, not on `MOCK` | none (`MockAuthenticationService` fakes it) |

## Tablet and kiosk behaviour

- **Visitor data lifetime:** the Register draft is cleared, the unread scan result is cleared, the session and location are forgotten, web data is wiped. Nothing of the guard's session or a visitor's partial input survives a sign-out. ^[code]
- **Orientation:** a small centred modal on both platforms; no portrait-specific handling verified (ADR-0002).
- **Idle:** the dialog has no timer; the inactivity watcher does not run on Home or Location select.
- The iPad waits for the alert to finish dismissing before leaving the Main flow, so the crossfade snapshot does not catch the closing alert (`settle = .alertDismissal`). ^[code: `SessionSignoutLogout.swift`]

## Android vs iPad

- **Same copy, same keys**: all four screen strings are identical on both platforms (no parity findings).
- **Dialog vs alert** (Compose `KioskModal` vs system alert): *platform convention*.
- **Web-data clearing** uses each platform's own store API with the same intent.
- **Logout call:** iPad `SessionSignoutLogout` runs `clearWebData()` then `auth.logout()` only if still authenticated; Android runs the same sequence through `runSessionSignoutLogout` with an `isAuthenticated` guard. Equivalent. ^[code]
- **Auth0 `/v2/logout`:** skipped on both. **Refresh-token revoke:** Android always tries; iPad skips it when the access token has under 60 s left. *Finding (low)*; the code flags it as a follow-up. ^[code: see Business rules]
- **Forcing the password prompt:** Android `prompt=login`, iPad ephemeral session. *Platform convention*, same effect.

## Test ids and tests

- `SessionSignoutTestTags` with `SessionSignoutTestTagsTest`.
- Shared: `SessionSignoutViewModelTest`, `SessionSignoutStateTest`, `SessionSignoutLogoutTest`, `SessionSignoutModuleTest`, `KioskSessionLogoutTest`, `SessionShellKeeperTest`.
- Android: `SessionSignoutControlsTest`, `SessionSignoutCopyTest`, `RunSessionSignoutLogoutTest`, `SessionHomeSignoutTest`, `SessionReopenAfterSignOutTest`.
- iPad: `SessionSignoutHostTests`, `SessionSignoutLogoutTests`, `SessionSignoutViewTests`, `SessionHomeSignoutTests`, `SessionEndsTests`, `SessionTeardownTests`.
- Not found: a test of the real Auth0 logout (needs provisioning) and of web-data clearing on a device with a populated cookie jar.

## Gaps and open questions

- **No sign-out from inside a flow.** The guard must return to Home first (the visitor-facing flows have no menu). The web kiosk has the left-nav menu on every kiosk page; confirm that native's narrower placement is intended. ^[code vs web: ace business rules]
- **Auth0 browser session is not cleared** on either platform (`/v2/logout` is never opened). The earlier concern that a following "Log in" could skip the password screen does not hold: every login forces the credential prompt (Android `prompt=login`, iPad ephemeral session), so the next guard must type their password. That Auth0 honours `prompt=login` over a live session cookie is inferred from standard OIDC behaviour, not tested here (Auth0 is not provisioned). ^[code: `Auth0AuthenticationService.kt:173`, `AuthenticationService.swift:302`; inferred]
- **Revoke is fire-and-forget:** a failed revoke leaves the refresh token live until the tenant's 30-day cap (the code comment says so). ^[code]
- **No analytics event** for sign-out, only a breadcrumb; confirm whether product wants a funnel event.
- **Dead strings in the table's `general` section:** `log_out_confirmation_message` ("You are about to log out. Do you wish to proceed?") belongs to ISN.Mobile's log-out alert; `AlertType.LOG_OUT_CONFIRMATION` is never raised and sign-out uses its own `session_signout_*` copy. Claimed only by key prefix.
