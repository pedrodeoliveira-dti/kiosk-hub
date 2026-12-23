# Smoke tests: ADO-429062 Show the location's local time, fix the Home buttons layout and simplify Set Location

> Landscape only (spec Clarification 2026-12-21, plan Complexity Tracking): no portrait tests or screenshots. This is
> the user's recorded decision, not a gap.

## Lane android — 2026-12-22

**Sources**: [spec.md](../description/spec.md) (US1–US4, FR-001–FR-015, SC-001–SC-005), [quickstart.md](quickstart.md)
Evidence Matrix rows 2, 4–12, 14–17, 21, 23, [plan.md](plan.md) § Validation, [tasks.md](tasks.md) T070–T072,
[design.md](design.md) §9.
**Diff**: `git diff origin/native...HEAD -- composeApp` = 35 files (+249 / −588) at `c0916dc0`: kit `LargeSecondary` /
`OutlinedLarge`, Home clock / welcome / four-button column, Location select shared clock, Set Location bottom right
with no loader, `Failed` toast removed.

**Common setup (every batch)**
- Device: `Kiosk_Tablet_Figma_API37` (2388×1668 px @ 320 dpi = 1194×834 dp, API 37, landscape), the `figma` profile of
  `create-emulator`. Device time zone set to `America/Sao_Paulo` (`adb shell cmd alarm set-timezone America/Sao_Paulo`),
  which differs from all three mock locations.
- Build: `internalDebug` from the branch HEAD, `ANDROID_SERIAL=<serial> ./gradlew :composeApp:installInternalDebug`.
- Mock: Mockoon `feature/ADO-429062-local-time-home-buttons-set-location` @ `f20b211`,
  `npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002`; app base URL
  `http://10.0.2.2:3002/v1` (DevOptions → environment MOCK).
- Locations (`docs/kiosk-levers.md`): North Gate `…0001` (Central, contractor badging **off**), Refinery Main Entrance
  `…0002` (Pacific, badging on), Harbor Office `…0003` (zone "UTC", which the app can't resolve).
- Levers: `X-ISN-App-Version` suffix and `X-ISN-Account` set through the deep link's config keys
  (`isnkiosk://open?…&appVersion=…&account=…`, repo `docs/agent-bridge.md`) or DevOptions → Custom Headers.
- Taps: `adb shell input tap` on the tablet (agent). Agent-bridge actions only set up state.
- Idle timers: not applicable. Neither Location select nor Home is watched by the inactivity timer (spec Tablet &
  Kiosk Behaviour; quickstart), so `+mock-fast-timers` is not used.

### Tests

| ID | Spec / matrix | Step | Expected |
|---|---|---|---|
| AND-01 | US1-AS1, FR-002, EM-7 | Sign in, Location select with nothing picked | Clock shows the **device** time (São Paulo) as "h:mm AM/PM" over "Weekday, Month d"; no zone label |
| AND-02 | US4-AS1, FR-006, FR-007, EM-11 | Same screen | Exactly one "Set Location", bottom right, **disabled** |
| AND-03 | US4-AS1, EM-11 | Open the "Select a Visitor Location" dropdown, pick North Gate | Three locations listed; after the pick "Set Location" is **enabled**; clock switches to Central time |
| AND-04 | Keyboard, T072 | Tap the filter field in the dropdown | Only the filter field opens the keyboard; the list stays usable with the keyboard up; dismiss works |
| AND-05 | US4-AS2, SC-004, FR-008, EM-12 | Open Chucker (DevOptions → Network → Network Inspector), clear it; pick North Gate; tap "Set Location"; reopen Chucker | Home opens at once; **no** `GET /v1/locations/{id}` between the tap and Home |
| AND-06 | US2-AS1, FR-009, EM-8 | Home at North Gate | "Welcome to" + "North Gate"; no account (hiring client) name |
| AND-07 | US2-AS2, FR-010–FR-012, FR-015, EM-8 | Same | Four text buttons, no icons, one centred column of equal width, in order "New Visitor", "Prescheduled or Returning Visitor", "ISN Contractor", "Check Out"; first two filled blue, ISN Contractor filled dark grey, Check Out outline |
| AND-08 | US3-AS1, FR-013, SC-005, EM-10 | Same (North Gate has contractor badging **off**) | "ISN Contractor" shown, third |
| AND-09 | US1-AS4, FR-004, SC-003, EM-5 | Home and Location select | No "· CST" / "· UTC" / any zone label next to the time |
| AND-10 | US2-AS3, FR-014, SC-005, EM-9 | From Home tap each button, then Back | "New Visitor" → Register a New Visit; "Prescheduled or Returning Visitor" → Check In; "ISN Contractor" → contractor scan; "Check Out" → Check Out |
| AND-11 | US3-AS1 (high-risk contractor), EM-10, EM-23 | North Gate → ISN Contractor → enter ISN ID `ISN-00000001` (Marcus Lee, walk-in 7001) | Scan / lookup opens; QuickCheck follows the location's setting with no crash; same outcome as before the regeneration |
| AND-12 | EM-10 unhappy path | Same lookup with suffix `+mock-server-error` | The flow's usual error, no crash |
| AND-13 | EM-23 | Home → Check Out against the default mock (Jane Doe) | Same screens and outcome as on `native` |
| AND-14 | US1-AS2, FR-001, SC-001, EM-2 | Sign Out / Location select → Refinery Main Entrance → Set Location | Home clock = Pacific local time (`TZ=America/Los_Angeles date`) to the minute |
| AND-15 | US1-AS5, FR-005a, EM-6 | Location select → Harbor Office → Set Location | Home clock = **device** time (São Paulo), same format; logcat has one `[Clock] Location zone unresolved` line with zone and id only, no location name, not one per tick |
| AND-16 | EM-14 (unchanged) | With Harbor Office set, `adb shell am force-stop`, relaunch, sign in | Home for Harbor Office, not dropped (its detail `…0003` exists) |
| AND-17 | US1-AS3, FR-003, SC-002 (device half), EM-4 | Set the device to pt-BR with 24-hour time (`adb shell cmd locale set-system-locales pt-BR` or Settings; `adb shell settings put system time_12_24 24`); relaunch; Location select, then Home at Refinery | Clock still "h:mm AM/PM" and "Weekday, Month d" (English names, see spec Edge Cases follow-up); record the exact text for the iPad table |
| AND-18 | EM-16 (unchanged) | Suffix `+mock-server-error`, open Location select | "Some data may have failed to load…" + Refresh Page |
| AND-19 | EM-16 (unchanged) | Airplane mode on, open Location select | Same failure message + Refresh Page; recovers after airplane mode off + Refresh Page |
| AND-20 | Empty list (plan levers) | Suffix `+mock-nolocations`, open Location select | Empty state; Set Location disabled |
| AND-21 | EM-17 (session high-risk) | `X-ISN-Account` = `unknown`, open Location select | 401 handled centrally (sign-out / session expired path); no Location select toast |
| AND-22 | EM-21 (kit) | Deep link `isnkiosk://open?target=kitDemo` | Kit demo shows `LargeSecondary` and `OutlinedLarge`; existing variants (incl. `OutlinedWide`) unchanged |
| AND-23 | EM-15 | Batch M: Harbor Office's detail answers 404; set Harbor Office; force-stop; relaunch; sign in | Set Location opens Home (no request, no toast); after the restart "Invalid location" toast and Location select |

### Batch A — no code

**Forces:** every state above except AND-23, with Mockoon levers, deep-link config keys, device settings and Chucker.
**Change:** none.
**Manual steps:** create + boot the AVD; set time zone São Paulo; install `internalDebug`; start Mockoon on 3002; MOCK
environment; sign in (account Acme, `docs/kiosk-levers.md`).
**Tests (in order, least state churn first):**
- [ ] AND-01 · AND-02 → 📸 SNAP-01
- [ ] AND-03 → 📸 SNAP-02 (list open), SNAP-03 (North Gate picked)
- [ ] AND-04 → 📸 SNAP-04
- [ ] AND-05 → 📸 SNAP-05 (Chucker list after Set Location) — replaced by request logs, see Result
- [ ] AND-06 · AND-07 · AND-08 · AND-09 → 📸 SNAP-06
- [ ] AND-10 → 📸 SNAP-07 … SNAP-10 (one per flow)
- [ ] AND-11 → 📸 SNAP-11 · AND-12 → 📸 SNAP-12 · AND-13 (no capture; outcome noted)
- [ ] AND-14 → 📸 SNAP-13
- [ ] AND-15 → 📸 SNAP-14 + logcat excerpt
- [ ] AND-16 (outcome noted)
- [ ] AND-17 → 📸 SNAP-15 (Location select), SNAP-16 (Home); then restore en-US and 12-hour
- [ ] AND-18 → 📸 SNAP-17 · AND-19 (outcome noted) · AND-20 → 📸 SNAP-18 · AND-21 → 📸 SNAP-19
- [ ] AND-22 → 📸 SNAP-20
**Revert:** device back to en-US / 12-hour, airplane mode off, suffix and account cleared. No repo change.
**Approval:** n/a (no source edit). AVD `Kiosk_Tablet_Figma_API37` created with the user's approval, 2026-12-22, in `~/Developer/android-avds`.
**Result:** see *Result — Batch A* below: 22 of 22 tests pass (AND-19 adjusted).

### Batch M — Mockoon: Harbor Office detail answers 404

**Forces:** the location is gone server-side after the list loaded (EM-15, AND-23). No lever exists.
**Change:** `mockoon-configs/kiosk/vms-kiosk.json`, route `GET v1/locations/:locationId`
(`49467abb-…`), response 3 "Harbor Office - zone the app can't resolve": its rule value
`11111111-0000-4000-8000-000000000003` → `11111111-0000-4000-8000-000000000003-smoke-disabled`, so `…0003` falls
through to the default 404 `location_not_found`. The list route is untouched. Original copied to the scratchpad
before the edit; restart Mockoon after.
**Tests:** - [ ] AND-23 → 📸 SNAP-21 (the "Invalid location" toast on Location select)
**Revert:** `git -C ../empower-hub/repos/Mockoon restore mockoon-configs/kiosk/vms-kiosk.json`; clean `git status`;
restart Mockoon.
**Approval:** approved by the user in chat, 2026-12-22.
**Result:** see *Result — Batch M* below: AND-23 passes; reverted.

### Screenshots (landscape only)

Folder: `smoke-tests-screenshots/`. English, light mode, MOCK data, one state per image.

| SNAP | Batch / test | Screen and state | File | Kind |
|---|---|---|---|---|
| 01 | A · AND-01/02 | Location select, nothing picked (device clock, Set Location disabled) | `snap01-android-location-nothing-picked-landscape.png` | required |
| 02 | A · AND-03 | Location select, list open | `snap02-android-location-list-open-landscape.png` | required |
| 03 | A · AND-03 | Location select, North Gate picked, Set Location enabled | `snap03-android-location-picked-landscape.png` | required |
| 04 | A · AND-04 | Location select, filter field with keyboard | `snap04-android-location-keyboard-landscape.png` | required |
| 05 | A · AND-05 | Chucker after Set Location (no detail call) | — | required, **gap**: Chucker not reachable by `adb`; app and Mockoon request logs instead |
| 06 | A · AND-06–09 | Home, North Gate (four buttons, badging off) | `snap06-android-home-north-gate-landscape.png` | required |
| 07–10 | A · AND-10 | Register a New Visit / Check In / contractor scan / Check Out, opened from Home | `snap07-android-register-from-home-landscape.png` … `snap10-android-checkout-from-home-landscape.png` | required |
| 11 | A · AND-11 | Contractor QuickCheck result at North Gate | `snap11-android-contractor-quickcheck-landscape.png` | required |
| 12 | A · AND-12 | Contractor lookup error | `snap12-android-contractor-error-landscape.png` | required |
| 13 | A · AND-14 | Home, Refinery (Pacific clock) | `snap13-android-home-refinery-landscape.png` | required |
| 14 | A · AND-15 | Home, Harbor Office (device-time fallback) | `snap14-android-home-harbor-fallback-landscape.png` | required |
| 15 | A · AND-17 | Location select, pt-BR + 24 h | `snap15-android-location-ptbr-24h-landscape.png` | required |
| 16 | A · AND-17 | Home Refinery, pt-BR + 24 h | `snap16-android-home-ptbr-24h-landscape.png` | required |
| 17 | A · AND-18 | Location select, list failed | `snap17-android-location-failed-landscape.png` | required |
| 18 | A · AND-20 | Location select, empty | `snap18-android-location-empty-landscape.png` | required |
| 19 | A · AND-21 | 401 handling | `snap19-android-location-401-landscape.png` | required |
| 20 | A · AND-22 | Kit demo buttons | `snap20-android-kit-demo-buttons-landscape.png` | required |
| 21 | M · AND-23 | Location select with "Invalid location" after restart | `snap21-android-location-invalid-after-restart-landscape.png` | required |
| 22 | extra | Home and kit demo **before** (`origin/native` build) | — | extra, **dropped** by the user 2026-12-22 |

### Not covered

| Item | Reason |
|---|---|
| SC-001 across a daylight-saving boundary on the device | Needs the device clock moved to the US transition instant; covered by `SessionClockTextTest` (shared, EM-3) |
| SC-002 Android vs iPad identical text | Written by the iPad run (`/speckit-smoke-tests ios`) in the Android vs iPad table, from AND-17's recorded text |
| US4-AS3 / EM-13 one Set Location on iPad | iOS lane only |
| EM-18 installed build vs new mock | `mockoon` lane |
| EM-22 STG end to end | Needs the BFF or proxy with setup and real zones (spec External Dependencies) |
| Portrait | Landscape only (user, 2026-12-21) |

### Result — Batch A (driven 2026-12-22, observed by the agent on the tablet)

Mock route used: the app's default `http://10.0.2.2:3002/v1` timed out on this Mac (raw sockets from the emulator
reached Mockoon, the app's requests never did), so every batch ran with `adb reverse tcp:3002 tcp:3002` and
Mock Base URL `http://localhost:3002/v1` (deep-link `baseUrl` key). See Troubleshooting.

**Pre-existing, not this PBI:** every build binds `FakeKioskSession()` (`shared/…/di/KioskSessionModule.kt:9`, on
`origin/native` since PR 70168), whose location is North Gate, so a first sign-in lands on Home at North Gate with
no request. Location select was reached through Menu → Sign Out → sign in again.

- [X] AND-01 · Location select, nothing picked: clock "5:42 PM" / "Tuesday, December 22" = device time (São Paulo 17:42); no zone label → 📸 SNAP-01
- [X] AND-02 · one "Set Location", bottom right (dp 939..1146 × 690..754), **disabled**; no other Set Location on screen → 📸 SNAP-01
- [X] AND-03 · list shows North Gate, Refinery Main Entrance, Harbor Office (bottom sheet); after picking North Gate "Set Location" is **enabled** and the clock switches to Central ("2:43 PM" at 17:43 BRT) → 📸 SNAP-02, SNAP-03
- [X] AND-04 · only the filter field opens the keyboard (`mInputShown=true`); the sheet moves above it; "har" leaves Harbor Office → 📸 SNAP-04
- [X] AND-05 · tap Set Location → Home for North Gate at once. App request log (`ISNMobile REQUEST:`) after the tap: **none**; Mockoon transactions after the tap: **none**. No `GET /v1/locations/{id}`. 📸 SNAP-05 (Chucker) **not captured**: Chucker's activity isn't exported to `adb`, and opening it means shaking the device or going through the landing gear (sign-out); the two request logs replace it
- [X] AND-06 · "Welcome to" + "North Gate"; no account name → 📸 SNAP-06
- [X] AND-07 · four text buttons, no icons, order New Visitor / Prescheduled or Returning Visitor / ISN Contractor / Check Out; blue, blue, dark grey, outline. Measured (uiautomator, dp): each 500 × 64, x 347..847 (centred on 1194), tops 420 / 516 / 612 / 708 → gaps 32 → 📸 SNAP-06
- [X] AND-08 · North Gate (badging off): ISN Contractor shown third → 📸 SNAP-06
- [X] AND-09 · no zone label on Home or Location select (all captures)
- [X] AND-10 · New Visitor → Register a New Visit ("Visitor Type" step, Terms); Prescheduled or Returning Visitor → Check In ("Search" step); ISN Contractor → camera permission → "Scan ISN-ID Barcode"; Check Out → Check Out search. Each returns Home through its Cancel dialog → 📸 SNAP-07…10
- [X] AND-11 · North Gate → ISN Contractor → ISN-ID Lookup (`lastName: Ortiz`, any email) → "Is This You?" Dana Ortiz `ISN-00000002` → `POST /contractors/visits` → "Outstanding Requirements … North Gate Site"; no crash. Dana (not Marcus Lee) because the camera can't scan on the AVD and Ortiz is the lookup lever → 📸 SNAP-11
- [X] AND-12 · lookup `lastName: Fail` (500 lever, in place of `+mock-server-error`, which also fails sign-in) → inline "Something went wrong. Please try again."; no crash → 📸 SNAP-12
- [X] AND-13 · Check Out → Tom Baker → confirm → `POST /visits/…0003/check-out` → "Check Out Complete" → 📸 SNAP-22 (extra)
- [X] AND-14 · Refinery Main Entrance → Home "12:50 PM" at 17:50 BRT; `TZ=America/Los_Angeles date` = 12:50 PM → 📸 SNAP-13
- [X] AND-15 · Harbor Office → Home "5:51 PM" = device time (17:51 BRT), same format; logcat: one `E ISNMobile: [Clock] Location zone unresolved: zone=UTC location=11111111-0000-4000-8000-000000000003` (no name); still 1 line after two minute ticks → 📸 SNAP-14
- [X] AND-16 · force-stop, relaunch, sign in → Home for Harbor Office; re-check `GET /v1/locations/…0003` sent and answered 200; not dropped
- [X] AND-17 · device `pt-BR` (`cmd locale set-device-locale`) + `time_12_24=24` (status bar "17:54"): Location select "5:54 PM" / "Tuesday, December 22"; Home at Refinery "12:55 PM" / "Tuesday, December 22". **Text for the iPad table:** Refinery at 17:55 BRT = "12:55 PM" / "Tuesday, December 22". Device restored to en-US, 12-hour → 📸 SNAP-15, SNAP-16
- [X] AND-18 · fault proxy (`fault_proxy.py`, port 3004 → Mockoon 3002) fails only `GET ^/v1/locations$` with 500; sign-in passes → "Some data may have failed to load. Please refresh." + "Refresh Page", picker disabled; rule cleared + Refresh Page → list loads → 📸 SNAP-17
- [X] AND-19 · **adjusted:** airplane mode does not cut `adb reverse` traffic (the refresh still succeeded), so "offline" was the mock unreachable (fault proxy stopped): `IOException: unexpected end of stream` → same failure message + Refresh Page; proxy back + Refresh Page → list loads
- [X] AND-20 · `X-ISN-App-Version: android/1.0.0+1+mock-nolocations` → "No locations are configured for this account. Ask your ISNetworld administrator to add one."; Set Location disabled; no picker → 📸 SNAP-18
- [X] AND-21 · fault proxy answers `GET /v1/locations` 401 → log "Received 401 — ending the session" → "Something Went Wrong / Sorry, an unexpected error occurred and you've been signed out. Please sign in again." → landing; no Location select toast. (`X-ISN-Account: unknown` would 401 `sessions/current` first, so it never reaches the list) → 📸 SNAP-19
- [X] AND-22 · `isnkiosk://open?target=kitDemo` → "Large secondary" (dark grey) and "Outlined large" with disabled states; Large, Action bar, Small, Text, Outlined wide, Back render. "Unchanged" is by render only: the "before" captures were dropped → 📸 SNAP-20, SNAP-20b

**Revert:** device back to en-US / 12-hour; levers cleared (`appVersion=` empty); fault proxy stopped and `adb reverse tcp:3004` removed; Mock Base URL left at `http://localhost:3002/v1` (needs `adb reverse tcp:3002`; reset to build default with `isnkiosk://open?reset=true`). No repo change.

### Result — Batch M (driven 2026-12-22, agent)

Applied as approved, with one change to the revert: Mockoon's `vms-kiosk.json` already had an uncommitted change not
made by this session (final newline removed, 17:29:54), which `git restore` would have undone. So the file was copied
to the scratchpad (sha1 `8403a066…`), the rule edited, and the copy put back afterwards (same sha1). Edit: route
`GET v1/locations/:locationId`, response "200 Harbor Office - zone the app can't resolve", rule value
`…0003` → `…0003-smoke-disabled`. Checked: `curl …/locations/…0003` 404 `location_not_found`, `…0001` 200, list still
has Harbor Office.

- [X] AND-23 · Harbor Office set with the unedited mock (no request) → Home; force-stop, relaunch, sign in → Home for Harbor Office for a moment, loader, then Location select with the "Invalid location" toast; requests: `GET /v1/locations/…0003 -> 404`, `GET /v1/locations -> 200` → 📸 SNAP-21

**Revert:** original copied back (sha1 `8403a066…` matches), Mockoon restarted, `curl …/locations/…0003` → 200. `git status` shows only the pre-existing newline change.

### Evidence — android — 2026-12-22

**Device**: Kiosk_Tablet_Figma_API37 (2388×1668 px @ 320 dpi = 1194×834 dp), Android 17 / API 37, landscape, zone America/Sao_Paulo · **Build**: `internalDebug` @ `c0916dc0` (code identical to HEAD `5337764a`: only `.gitignore` and the removed `.vms-proxy/` files differ) · **Mock**: Mockoon `feature/ADO-429062-local-time-home-buttons-set-location` @ `f20b211`, port 3002, via `adb reverse` · **Levers**: `+mock-nolocations`; contractor lookup `lastName: Ortiz`, `Fail`; fault proxy 500 / 401 / unreachable on `GET /v1/locations`; Batch M rule edit

| Check | Result | Evidence |
|---|---|---|
| Unit tests | Pass | `./gradlew :composeApp:testInternalDebugUnitTest --rerun` (JDK 25) at `5337764a` → `BUILD SUCCESSFUL in 16s`; source has 365 `@Test` in 82 classes (count not read from the reports) |
| Build | Pass | `./gradlew :composeApp:assembleInternalDebug` → `BUILD SUCCESSFUL` |
| Lint | Pass | `./gradlew ktlintCheck detekt --continue` (JDK 17) → `BUILD SUCCESSFUL` |
| Screenshots landscape | Captured 20 of 21 required + 2 extra | `smoke-tests-screenshots/snap01…snap21` (no SNAP-05), `snap20b`, `snap22` |
| Screenshots portrait | Not applicable | Landscape only (user, 2026-12-21) |
| Keyboard | Pass | AND-04 |
| Idle timers | Not applicable | Neither screen is watched (spec, quickstart) |
| Acceptance scenarios | US1-AS1 ✅ US1-AS2 ✅ US1-AS3 ✅ (device half) US1-AS4 ✅ US1-AS5 ✅ · US2-AS1 ✅ US2-AS2 ✅ US2-AS3 ✅ · US3-AS1 ✅ · US4-AS1 ✅ US4-AS2 ✅ · US4-AS3 iOS only | Agent, real taps (`adb shell input tap`) on the tablet |
| SC | SC-001 ✅ (to the minute, no DST crossing) · SC-002 Android half recorded · SC-003 ✅ · SC-004 ✅ (Android half) · SC-005 ✅ | as above |

#### Manual follow-ups
- SNAP-05 (Chucker view of AND-05) if a screenshot is wanted for the PR: DevOptions → Network → Network Inspector after Set Location.
- AND-19 with a real network loss: on a setup where the app reaches the mock through `10.0.2.2` (not `adb reverse`), toggle airplane mode on Location select's failed state.
- Investigate why the app's requests to `10.0.2.2:3002` time out on this Mac while raw sockets work (environment, not this PBI).


### Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| A lever has no effect | The header isn't on the running build, or the app isn't on the local mock | Check DevOptions → Custom Headers and the mock URL (emulator `10.0.2.2:3002`) |
| The idle dialog never shows with `+mock-fast-timers` | The policy is read when the session opens | Set the suffix before sign-in, then sign in again (`docs/kiosk-levers.md`) |
| The target screen is unreachable | The forced state also blocks the screen that leads there | Arm the stub on the target screen, not at launch; or open it with a deep link |
| The wrong state shows | Another branch of the reducer or view's state logic wins | Re-read the state switch; force the exact case |
| Retry never succeeds | The stub always fails | Fail only on the first call |
| Another batch's state shows | Batches overlapped | Revert everything; re-apply only the current batch |
| The app's requests to `10.0.2.2:3002` time out (sign-in "Something Went Wrong") while `nc` from the emulator works | Emulator NAT on this Mac (seen 2026-12-22) | `adb reverse tcp:3002 tcp:3002` and Mock Base URL `http://localhost:3002/v1` (`isnkiosk://open?baseUrl=…`) |
| Airplane mode doesn't break the mock calls | `adb reverse` traffic doesn't use the emulator's network | Stop the mock or the fault proxy to make it unreachable |
| `+mock-server-error` fails sign-in too | The suffix fails every route | Fault proxy rule on the one route (`fault_proxy.py`, rules re-read per request) |
| Home clock doesn't match the zone | The Home deep link uses `FakeKioskSession` (design.md §9) | Reach Home through Location select → Set Location |

## Lane ios — 2026-12-22

**Sources**: [spec.md](../description/spec.md) (US1–US4, FR-001–FR-015, SC-001–SC-005), [quickstart.md](quickstart.md)
Evidence Matrix rows 2, 4–9, 11–14, 23, [plan.md](plan.md) § Validation, [tasks.md](tasks.md) T097, T098, T100,
[design.md](design.md).
**Diff**: `git diff origin/native...HEAD -- iosApp` = 30 files (+239 / −399) at `c0916dc0`: kit `largeSecondary` /
`outlinedLarge`, Home clock / welcome / four-button column, Location select shared clock, navigation-bar Set Location
removed and the only one moved bottom right, overlay loader and `failed` toast removed.

**Common setup (every batch)**
- Device: **iPad (A16), iOS 27.3** (`41BFBEE5-BEF5-468B-AD31-37974EE42A27`), landscape. Time zone
  **America/Sao_Paulo** (UTC−3), inherited from the host, as on the Android AVD.
- Build: iOS `Debug` from the branch HEAD: `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64`, then
  `scripts/review-pr-ios-install.sh <udid>` from the app checkout. App base URL `http://localhost:3002/v1`
  (DevOptions → environment MOCK).
- Working tree: clean at the drive (2026-12-22, HEAD `5337764a`); the earlier uncommitted `#Preview` deletion in
  `SessionHomeView.swift` is no longer there. `iosApp` and `shared` are identical to the planned `c0916dc0`.
- Mock: the same Mockoon CLI as the Android run (`f20b211`, port 3002); reused if already running, never a second
  instance. Request evidence from the CLI log (`~/.mockoon-cli/logs/`). Before each test that hits `…0003`, check
  `git -C ../empower-hub/repos/Mockoon status --porcelain` is clean: the Android Batch M must not be in effect.
- Locations: as in the Android section (North Gate Central badging off, Refinery Pacific, Harbor Office "UTC").
- **Taps: the agent, by the user's decision (2026-12-22: "Do the tests yourself").** The repo has no XCUITest target
  (`iosApp/` holds only `iosAppTests`), so in place of the skill's "XCUITest or the user" the agent sent real HID
  touches and keys to the simulator with AXe 2.1.1 (`axe tap`, `axe type`), finding elements with `axe describe-ui`.
  These are touch events on the device, not agent-bridge actions. The agent also builds, installs, launches,
  relaunches, reads the Mockoon and app logs and takes screenshots (`xcrun simctl io <udid> screenshot`). Never
  `simctl openurl` on iOS (repo `docs/agent-bridge.md`). Xcode 27 has no Simulator.app; the window is `DeviceHub.app`
  (orientation and software keyboard from its Device menu).
- Idle timers: not applicable (as Android).

### Tests

| ID | Spec / matrix | Step | Expected |
|---|---|---|---|
| IOS-01 | US1-AS1, FR-002, EM-7 | Sign in, Location select with nothing picked | Clock shows the **device** time (São Paulo) as "h:mm AM/PM" over "Weekday, Month d"; no zone label |
| IOS-02 | US4-AS1, US4-AS3, FR-006, FR-007, EM-11, EM-13 | Same screen | Exactly one "Set Location", bottom right, **disabled**; the navigation bar has **no** "Set Location" |
| IOS-03 | US4-AS1, EM-11 | Open the "Select a Visitor Location" dropdown, pick North Gate | Three locations listed; after the pick "Set Location" is **enabled**, still only one; clock switches to Central time |
| IOS-04 | Keyboard, T100 | Tap the filter field (⌘K if the software keyboard is hidden) | Only the filter field opens the keyboard; the list stays usable with the keyboard up; dismiss works |
| IOS-05 | US4-AS2, SC-004, FR-008, EM-12 | Note the Mockoon log position; with North Gate picked tap "Set Location" | Home opens at once, no loader; the log has **no** `GET /v1/locations/11111111-0000-4000-8000-000000000001` after the tap |
| IOS-06 | US2-AS1, US2-AS2, US3-AS1, US1-AS4, FR-009–FR-013, FR-015, SC-003, SC-005, EM-5, EM-8, EM-10 | Home at North Gate | "Welcome to" + "North Gate", no account name; four text buttons, no icons, one centred column of equal width, in order "New Visitor", "Prescheduled or Returning Visitor", "ISN Contractor" (third, badging **off**), "Check Out"; first two filled blue, ISN Contractor dark grey, Check Out outline; no zone label |
| IOS-07 | US2-AS3, FR-014, EM-9 | From Home tap each button, then Back | "New Visitor" → Register a New Visit; "Prescheduled or Returning Visitor" → Check In; "ISN Contractor" → contractor scan; "Check Out" → Check Out (outcome noted, no capture) |
| IOS-08 | EM-10, EM-23 (contractor high-risk) | North Gate → ISN Contractor → enter ISN ID `ISN-00000001`; then Home → Check Out (Jane Doe) | Lookup opens, QuickCheck follows the location's setting with no crash; Check Out reaches its usual outcome (noted, no capture) |
| IOS-09 | US1-AS2, FR-001, SC-001, EM-2 | Location select → Refinery Main Entrance → Set Location | Home clock = Pacific local time (`TZ=America/Los_Angeles date`) to the minute; no zone label |
| IOS-10 | US1-AS5, FR-005a, EM-6 | Location select → Harbor Office → Set Location | Home clock = **device** time (São Paulo), same format; the app log (`xcrun simctl spawn <udid> log stream`) has one `[Clock] Location zone unresolved` line with zone and id only, no location name, not one per tick |
| IOS-11 | EM-14 (unchanged) | With Harbor Office set, the agent relaunches the app (`simctl launch --terminate-running-process`) | Home for Harbor Office, not dropped; the Mockoon log shows the re-check `GET /v1/locations/…0003` → 200 |
| IOS-12 | US1-AS3, FR-003, SC-002 (device half), EM-4 | Relaunch with `-AppleLocale pt_BR -AppleICUForce24HourTime YES` (else Settings → Region Brazil, 24-Hour on); Location select, then Home at Refinery | Clock still "h:mm AM/PM" and "Weekday, Month d" in English; exact text recorded for the Android vs iPad table |
| IOS-13 | EM-10 unhappy path (as AND-12; added 2026-12-23) | North Gate → ISN Contractor → Help Me Find My ISN-ID → ISN-ID Lookup, Search by Email, `lastName: Fail` (500 lever on `POST /v1/contractors/searches`), email `x@example.com` → Search | Inline "Something went wrong. Please try again."; stays on ISN-ID Lookup; no crash |

### Batch A — no code

**Forces:** every state above, with the branch mock's three locations, launch arguments and relaunches.
**Change:** none.
**Manual steps:** boot the iPad in landscape; build and install `Debug`; reuse or start Mockoon on 3002; start the app log
stream to the scratchpad; user: environment MOCK, no custom header, sign in, account Acme Refining.
**Tests (in order):**
- [X] IOS-01 · IOS-02 → 📸 SNAP-01
- [X] IOS-03 → 📸 SNAP-02 (list open), SNAP-03 (North Gate picked)
- [X] IOS-04 → 📸 SNAP-04
- [X] IOS-05 (Mockoon log excerpt)
- [X] IOS-06 → 📸 SNAP-06
- [X] IOS-07 · IOS-08 (outcomes noted)
- [X] IOS-09 → 📸 SNAP-13
- [X] IOS-10 → 📸 SNAP-14 + app log excerpt
- [X] IOS-11 (Mockoon log excerpt)
- [X] IOS-12 → 📸 SNAP-15 (Location select), SNAP-16 (Home); then relaunch without the arguments
- [X] IOS-13 → 📸 SNAP-12 (added 2026-12-23)
**Revert:** relaunch without launch arguments (or region back to United States, 12-hour). No repo change.
**Approval:** n/a (no source edit).
**Result:** see *Result — Batch A (iPad)* below: 13 of 13 tests pass (IOS-13 driven 2026-12-23).

### Result — Batch A (iPad) (driven 2026-12-22, agent taps via AXe, observed by the agent)

**Pre-existing, not this PBI (as Android):** the first sign-in after a launch lands on Home at North Gate
(`FakeKioskSession`); Location select was reached through Menu → Sign Out → Sign Out → sign in again (mock sheet
"Log In", account "Acme Refining, Jane Smith", Continue).

- [X] IOS-01 · Location select, nothing picked: clock "7:00 PM" / "Tuesday, December 22" at host 19:00 −03 = device time; no zone label → 📸 SNAP-01
- [X] IOS-02 · one "Set Location", bottom right (pt 925..1132 × 688..752), **disabled**; the bar holds only Menu (no ISN mark, no Set Location) → 📸 SNAP-01
- [X] IOS-03 · the dropdown opens a sheet "Select a Visitor Location" with Close, "Filter locations" and North Gate, Refinery Main Entrance, Harbor Office; after picking North Gate "Set Location" is **enabled**, still one, and the clock switches to Central ("4:05 PM" at 19:05 −03; `TZ=America/Chicago` 04:05 PM) → 📸 SNAP-02, SNAP-03
- [X] IOS-04 · only the filter field opens the keyboard; the sheet moves above it; "Har" leaves Harbor Office; the keyboard key hides it (the field keeps "Har"), a tap on the field brings it back; Clear text → three rows; North Gate picked with the keyboard up. The software keyboard needed DeviceHub → Device → Keyboard → Toggle Software Keyboard (a hardware keyboard was attached) → 📸 SNAP-04
- [X] IOS-05 · tap Set Location → Home for North Gate already up 0.4 s later, no loader; Mockoon log lines after the pick and the tap: **0** (no `GET /v1/locations/…0001`)
- [X] IOS-06 · "Welcome to" + "North Gate", no account name; four text buttons, no icons, order New Visitor / Prescheduled or Returning Visitor / ISN Contractor / Check Out; blue, blue, dark grey, outline. Measured (`axe describe-ui`, pt): each 500 × 64, x 340..840 (centred on 1180), tops 405 / 501 / 597 / 693 → gaps 32. ISN Contractor third (North Gate badging off). No zone label → 📸 SNAP-06
- [X] IOS-07 · New Visitor → "New Visitor" register flow (Visitor Type step, Terms); Prescheduled or Returning Visitor → "Check In" (Search step); ISN Contractor → camera permission (allowed) → "Scan ISN-ID Barcode" ("The camera is not available. Enter your ISN-ID below."); Check Out → Check Out search. Each returned Home through its Cancel dialog ("Cancel Visit" / "Cancel Check In")
- [X] IOS-08 · ISN Contractor → Input ISN-ID Manually `00000001` → Search → `POST /v1/contractors/searches` 200 → "Is This You?" Marcus Lee ISN-00000001 Knox Construction → Yes, Continue → `POST /v1/contractors/visits` 200, `GET …/quick-check` 200 → "Knox Construction meets the requirements for this site.", OT / Site Orientation Complete; no crash. Check Out: search "Tom" → Tom Baker → Check Out → "Check Out?" → `POST /v1/visits/…0003/check-out` 200 → "Check Out Complete" (Tom Baker, as Android AND-13, in place of Jane Doe, who isn't checked in)
- [X] IOS-09 · Refinery Main Entrance → Home "2:08 PM" at 19:08 −03; `TZ=America/Los_Angeles date` = 2:08 PM; no request after Set Location; no zone label → 📸 SNAP-13 (taken at 2:09 PM)
- [X] IOS-10 · Harbor Office → Home "7:09 PM" = device time, same format; app log: one `E VMSKiosk … (ISNMobile) [Clock] Location zone unresolved: zone=UTC location=11111111-0000-4000-8000-000000000003` (no name); still 1 line at 19:12 after three minute ticks → 📸 SNAP-14
- [X] IOS-11 · `simctl launch --terminate-running-process` → sign-in screen → sign in → Home for Harbor Office; Mockoon: `GET /v1/accounts` 200, `GET /v1/sessions/current` 200, `GET /v1/locations/…0003` 200; not dropped
- [X] IOS-12 · relaunched with `-AppleLanguages (pt-BR) -AppleLocale pt_BR -AppleICUForce24HourTime YES` **and** the simulator's global defaults set to the same (`simctl spawn … defaults write -g`): Location select "7:15 PM" / "Tuesday, December 22"; Home at Refinery "2:15 PM" / "Tuesday, December 22" at 19:15 −03. The status bar kept "Tue 22 Dec" (SpringBoard not restarted), so it is not evidence of the app's locale; the arguments set the app's locale → 📸 SNAP-15, SNAP-16
- [X] IOS-13 · **driven 2026-12-23** (agent, AXe taps; installed `Debug` from `5337764a`, app code identical to HEAD `7f3aabe6`, which changed one test file; Mockoon CLI `f20b211` on 3002, started for this run and stopped after). Lever checked first: `curl -X POST localhost:3002/v1/contractors/searches -d '{"searchCriteria":{"lastName":"Fail","email":"x@example.com"}}'` → `500 {"error":{"message":"server_error"}}`. Launch → mock sign-in (Log In, Acme Refining, Continue) → Home North Gate → ISN Contractor → "Scan ISN-ID Barcode" → Help Me Find My ISN-ID → ISN-ID Lookup → Search by Email, Last Name `Fail`, Email `x@example.com` → Search. Mockoon log: one `POST /v1/contractors/searches` → 500 (the CLI log has no request body). Screen: stays on ISN-ID Lookup, fields kept, inline red banner with error icon "Something went wrong. Please try again." above Search; app process unchanged (pid 63164 before and after) = no crash. Cancel → "Cancel Check In" → Home; reopening the lookup shows both fields empty and no banner (visitor input cleared) → 📸 SNAP-12

**Revert:** simulator defaults restored (`AppleLocale en_BR`, `AppleLanguages (en-BR, pt-BR)`,
`AppleICUForce24HourTime` deleted, as read before); app relaunched without arguments; the per-device
`ConnectHardwareKeyboard` entry the agent added to `~/Library/Preferences/com.apple.iphonesimulator.plist` removed.
No repo change; app tree clean, no `SMOKE-TEST-SETUP` marker. Mockoon: only the pre-existing final-newline change.

### Screenshots (landscape only)

Folder: `smoke-tests-screenshots/`. English, light mode, MOCK data, one state per image. SNAP numbers match the Android
section for the same step, so gaps in the iPad numbering are Android-only steps or extras the user dropped.

| SNAP | Test | Screen and state | File | Kind |
|---|---|---|---|---|
| 01 | IOS-01/02 | Location select, nothing picked (device clock, one Set Location disabled, none in the bar) | `snap01-ipad-location-nothing-picked-landscape.png` | required |
| 02 | IOS-03 | Location select, list open | `snap02-ipad-location-list-open-landscape.png` | required |
| 03 | IOS-03 | Location select, North Gate picked, Set Location enabled | `snap03-ipad-location-picked-landscape.png` | required |
| 04 | IOS-04 | Location select, filter field with keyboard | `snap04-ipad-location-keyboard-landscape.png` | required |
| 06 | IOS-06 | Home, North Gate (four buttons, badging off) | `snap06-ipad-home-north-gate-landscape.png` | required |
| 12 | IOS-13 | Contractor ISN-ID Lookup, 500 → inline error (added 2026-12-23) | `snap12-ipad-contractor-error-landscape.png` | required |
| 13 | IOS-09 | Home, Refinery (Pacific clock) | `snap13-ipad-home-refinery-landscape.png` | required |
| 14 | IOS-10 | Home, Harbor Office (device-time fallback) | `snap14-ipad-home-harbor-fallback-landscape.png` | required |
| 15 | IOS-12 | Location select, pt-BR + 24 h | `snap15-ipad-location-ptbr-24h-landscape.png` | required |
| 16 | IOS-12 | Home Refinery, pt-BR + 24 h | `snap16-ipad-home-ptbr-24h-landscape.png` | required |

Extras offered and **dropped by the user** (2026-12-22): failure levers (load failure, 401, empty list), one capture per
flow opened from Home, kit demo buttons, and the Mockoon 404 batch.

### Not covered

| Item | Reason |
|---|---|
| EM-16 list load failure, EM-17 401 on the list, empty list (`+mock-nolocations`) on iPad | Dropped by the user, 2026-12-22 (Android covers them: AND-18–AND-21) |
| EM-15 location removed after the list loaded, on iPad | Dropped by the user, 2026-12-22 (Android Batch M covers it: AND-23); shared tests cover the re-check |
| EM-21 kit buttons unchanged, on iPad | Dropped by the user, 2026-12-22; `KioskButtonVariantTests` / `KioskButtonPlacementRuleTests` run in the evidence |
| IOS-07 / IOS-08 captures | Dropped by the user; outcomes still recorded |
| SC-001 across a daylight-saving boundary on the device | Covered by `SessionClockTextTest` (shared, EM-3) |
| EM-18 installed build vs new mock | `mockoon` lane |
| EM-22 STG end to end | Needs the BFF or proxy with setup and real zones (spec External Dependencies) |
| Portrait | Landscape only (user, 2026-12-21) |

### Evidence — ios — 2026-12-22

**Device**: iPad (A16), iOS 27.3 (`41BFBEE5-…`), 1180 × 820 pt landscape, zone America/Sao_Paulo, region en_BR · **Build**: iOS `Debug` (MOCK) @ `5337764a` · **Mock**: Mockoon `feature/ADO-429062-local-time-home-buttons-set-location` @ `f20b211`, port 3002 (`localhost`) · **Levers**: the branch mock's three locations; contractor `ISN-00000001`; contractor lookup `lastName: Fail` (500, IOS-13, 2026-12-23); check-out search "Tom"; launch arguments + global defaults for pt-BR / 24 h

| Check | Result | Evidence |
|---|---|---|
| Framework link | Pass | `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64` (JDK 17) → `BUILD SUCCESSFUL in 3s` |
| iOS app build | Pass | `pre-flight-check` step 5 from `iosApp/` (`-sdk iphonesimulator ARCHS=arm64 ONLY_ACTIVE_ARCH=YES CODE_SIGNING_ALLOWED=NO`) → `** BUILD SUCCEEDED **` |
| SwiftLint | Pass | `cd iosApp && swiftlint lint` → `Found 0 violations, 0 serious in 663 files.` |
| Swift tests (Swift Testing) | Pass (628), 1 flaky | **Re-run 2026-12-22 at `7f3aabe6` (after the F-IOS-1 fix):** `✔ Test run with 628 tests in 108 suites passed`, `** TEST SUCCEEDED **`, exit 0. Earlier runs at `5337764a`: `xcodebuild test -scheme iosApp -destination 'platform=iOS Simulator,id=41BFBEE5-…'`. Run 1: `✘ Test run with 628 tests in 108 suites failed … with 1 issue` = `SessionTeardownTests.aSessionEndClearsHoldsThatNeverReportBack` (`SessionTeardownTests.swift:27` `teardown.holds == 0`); the suite alone passes 3 / 3 (`-only-testing:iosAppTests/SessionTeardownTests`), run 2 `✔ Test run with 628 tests in 108 suites passed`. Timing-sensitive under load, file untouched since project setup (`0593f161`), not in this diff. `KioskButtonVariantTests`, `KioskButtonPlacementRuleTests` pass |
| Swift tests (XCTest) | Pass (257) | **Re-run 2026-12-22 at `7f3aabe6`** (`test(ios): use a licence plate the contract pattern rejects`, the test's invalid value is now `"ABC-1234567"`, 11 characters): `Executed 257 tests, with 0 failures (0 unexpected)`. F-IOS-1 closed. Before the fix, at `5337764a`, both full runs: `Executed 257 tests, with 2 failures` = `RequirementsCustomHostTests.testTheRefineryLicencePlateHoldsDoneUntilItMatches`, `RequirementsCustomHostTests.swift:96` and `:97` `XCTAssertFalse failed`. **Caused by this diff:** `shared/…/session/core/FakeKioskSession.kt` changed the Refinery licence-plate `valueAllowlistRegex` from `^[A-Z0-9-]{2,10}$` to `^(?!.*[\p{Extended_Pictographic}]).{1,10}$`, so "abc" is now valid and Done turns on; the iOS host test (unchanged, `c1cc3a55`) still expects "abc" to hold Done. `xcodebuild test` exits 65 |
| Screenshots landscape | Captured 10 of 10 required | `smoke-tests-screenshots/snap01, 02, 03, 04, 06, 12, 13, 14, 15, 16-ipad-…-landscape.png` (SNAP-12 added 2026-12-23) |
| Contractor lookup error (IOS-13, EM-10 unhappy path) | Pass | 2026-12-23, agent AXe taps: `lastName: Fail` → `POST /v1/contractors/searches` 500 → inline "Something went wrong. Please try again.", no crash. Unit tests not re-run for this addition: HEAD is still `7f3aabe6`, the commit of the re-run above |
| Screenshots portrait | Not applicable | Landscape only (user, 2026-12-21) |
| Keyboard | Pass | IOS-04 (software keyboard toggled on in DeviceHub) |
| Idle timers | Not applicable | Neither screen is watched (spec, quickstart) |
| Acceptance scenarios | US1-AS1 ✅ US1-AS2 ✅ US1-AS3 ✅ (device half) US1-AS4 ✅ US1-AS5 ✅ · US2-AS1 ✅ US2-AS2 ✅ US2-AS3 ✅ · US3-AS1 ✅ · US4-AS1 ✅ US4-AS2 ✅ US4-AS3 ✅ | Agent, real HID taps with AXe on the iPad simulator (user's decision), Mockoon and app logs |
| SC | SC-001 ✅ (to the minute, no DST crossing) · SC-002 ✅ (see table below) · SC-003 ✅ · SC-004 ✅ (iPad half) · SC-005 ✅ | as above |
| Design conformance | 3 / 3 crops ≥ 98 % on iPad | `1:19158` 98.42 %, `1:19120` 99.97 %, `1:19145` 99.52 %; full frames advisory (see *Design conformance — 2026-12-22 (iPad)*) |

#### Findings (for `/speckit-addition`)

- **F-IOS-1 (test, caused by this diff):** `RequirementsCustomHostTests.testTheRefineryLicencePlateHoldsDoneUntilItMatches` fails against the new `FakeKioskSession` licence-plate allowlist. Either the test's invalid value must be one the new rule rejects (e.g. an emoji, or more than 10 characters) or the fake's rule must change; decide which the spec and mock contract want. Check whether an Android / shared test has the same assumption.
  - ✅ **Fixed 2026-12-22** (tasks T117, app `7f3aabe6`): the user kept the contract pattern in the fake and the test now uses an 11-character plate. The shared tests were already updated by T030; no Android test depends on the fake's plate pattern (`rg` over `composeApp` tests; the Android unit tests passed at `5337764a`). Re-run above: XCTest 257 / 257, Swift Testing 628 / 628.

#### Observations (not failures)

- Location select's bar has no ISN mark (Home has it; Figma and Android have it on Location select too). design-sensor also notes the ISN mark on Home sits 10 pt from the right edge (looks clipped near the rounded corner) and that Home content is ~5 pt taller than the screen and scrolls slightly. For `parity-reviewer` / `tablet-ux-reviewer`.
- Location picker 624 pt wide vs Figma 648 (design-sensor).

#### Manual follow-ups

- ~~Re-run `xcodebuild test` after the F-IOS-1 fix~~ done 2026-12-22 at `7f3aabe6`, all pass.
- `SessionTeardownTests.aSessionEndClearsHoldsThatNeverReportBack` is flaky (failed 2 of 4 full runs, passed this one); not in this diff. A separate fix has been suggested; `/speckit-finish` should list it as pre-existing.
- No screenshot re-capture: the fix is test-only, nothing on screen changed; the 9 landscape captures at `5337764a` stand.

## Android vs iPad — 2026-12-22

Landscape only (user, 2026-12-21): the portrait columns are not applicable. Same mock (`f20b211`), same account (Acme Refining), same device zone (America/Sao_Paulo).

| Step | Lever / mock data | Android landscape | iPad landscape | Same? |
|---|---|---|---|---|
| Location select, nothing picked | default list | SNAP-01: device time, one disabled Set Location bottom right | SNAP-01: device time, one disabled Set Location bottom right; bar without ISN mark | Yes (bar: see Observations) |
| Location list open | default list | SNAP-02: bottom sheet, filter + 3 rows | SNAP-02: form sheet, Close + filter + 3 rows | Yes (platform sheet convention) |
| North Gate picked | North Gate | SNAP-03: Set Location enabled; Central clock | SNAP-03: Set Location enabled; Central clock | Yes |
| Filter with keyboard | "har" | SNAP-04: Harbor Office only, sheet above keyboard | SNAP-04: Harbor Office only, sheet above keyboard | Yes |
| Set Location → Home, no request | North Gate | AND-05: no request | IOS-05: no request, no loader | Yes |
| Contractor lookup error | ISN-ID Lookup, `lastName: Fail` (500), email `x@example.com` | SNAP-12 (AND-12): inline red banner "Something went wrong. Please try again." above Search, fields kept, no crash | SNAP-12 (IOS-13, 2026-12-23): same banner and copy above Search, fields kept, no crash | Yes (segmented control and bar styles are platform convention) |
| Home at North Gate | North Gate, badging off | SNAP-06: 4 buttons 500 × 64 dp, gaps 32, ISN Contractor third | SNAP-06: 4 buttons 500 × 64 pt, gaps 32, ISN Contractor third | Yes |
| Home at Refinery | Refinery (Pacific) | SNAP-13: Pacific time to the minute | SNAP-13: Pacific time to the minute | Yes |
| Home at Harbor Office | Harbor Office ("UTC") | SNAP-14: device time + one `[Clock] Location zone unresolved` line | SNAP-14: device time + one `[Clock] Location zone unresolved` line | Yes |
| pt-BR + 24 h, Location select | device locale pt-BR, 24 h | SNAP-15: "5:54 PM" / "Tuesday, December 22" | SNAP-15: "7:15 PM" / "Tuesday, December 22" | Yes: same format "h:mm AM/PM" + "Weekday, Month d", English (captured at different times) |
| pt-BR + 24 h, Home at Refinery | same | SNAP-16: "12:55 PM" / "Tuesday, December 22" (17:55 BRT) | SNAP-16: "2:15 PM" / "Tuesday, December 22" (19:15 BRT) | Yes: both = Pacific time at capture, same format (SC-002) |

## Design conformance — 2026-12-22

Android only (this run). Device: emulator-5554, AVD `Kiosk_Tablet_Figma_API37`, 2388 × 1668 px @ 320 dpi (1194 × 834 dp, the baseline's aspect), landscape, API 37, en-US, 12-hour, device zone America/Sao_Paulo. App `com.isn.vms.kiosk` internalDebug on MOCK (kiosk Mockoon :3002 via `adb reverse`), account Acme Refining, location North Gate. Manifest: `refinement/design-validation.json`; captures and diffs: `refinement/design-sensor/<slug>/android/` (disposable). Section crops use the element's rendered top-left from `uiautomator dump`, so they measure the section itself; position offsets are listed separately.

| Target | iPad % | Verdict | Android | Main deviations |
|---|---|---|---|---|
| `1:19148` Home, full frame | Not run (Android-only run) | Advisory | 87.92% | Figma sample copy ("9:18 AM", "McKinney Enterprises' Dallas Headquarters") vs live time and "North Gate". Whole layout sits 24 dp lower (Android status bar, absent in Figma) plus 7 dp (see clock / welcome). Navbar menu glyph larger on device (navbar out of scope). Order, alignment, gaps 45 / 24 / 48 / 32 and the 500-dp column match |
| `1:19151` Home clock | Not run | Advisory | 88.20% | Content only: live time / date vs "9:18 AM / Tuesday, April 19". Clock block is 75.5 dp tall vs 72: the time line renders 43.5 dp tall vs Figma's 40 (date 32.5 vs 32), likely Compose font padding / line-height on the H1 text |
| `1:19155` Home welcome | Not run | Advisory | 92.78% | Content only: "North Gate" vs the Figma name. "Welcome to" overlays cleanly; gap 24 dp matches; block 100 dp tall vs 96 (location name line 43.5 vs 40, same cause as the clock). No account-name line (correct) |
| `1:19158` Home button column | Not run | Fail (97.26%, font rendering) | 97.26% | Size 500 × 352 dp, four 500 × 64 buttons, 32 dp gaps, fills and Check Out outline all match. Red only at glyph edges (Android Open Sans rasterisation) and a 1-px edge on ISN Contractor where Figma has the near-white raw border design.md §2 says not to draw. Not a regression. Position: 7 dp lower than Figma within the window, caused by the taller text lines above |
| `1:19111` Location select, nothing picked, full frame | Not run | Advisory | 97.02% | Clock shows the device zone (6:11 PM) before a location is picked; Figma sample time. Set Location sits at the bottom right of the app window (24 dp status bar + 32 dp gesture bar shrink the window to 778 dp, so it is 32 dp higher in screen coordinates than in the 834-pt canvas): correct per design.md §1. Navbar: menu glyph present (Figma has none, 🟡 out of scope) and English / ISN mark ~31 dp further right than in Figma and than on Android Home (navbar, out of scope) |
| `1:19120` Set Location disabled | Not run | Pass | 99.23% | Trailing, 207 × 64 dp, 48 dp inset, disabled colours match. Residual is label anti-aliasing |
| `1:19136` Location select, North Gate picked, full frame | Not run | Advisory | 96.99% | Select shows "North Gate" vs "Dallas Headquarters"; clock switches to the location zone (3:12 PM) once picked. Same window offset and navbar notes as `1:19111` |
| `1:19145` Set Location enabled | Not run | Pass | 98.76% | Enabled blue fill, white label, bottom right. Residual is label anti-aliasing |
| `1:19123` list open | Not run | Not run (not a T070 target) | — | The app opens a bottom sheet ("Select a Visitor Location", filter field, list) instead of Figma's dropdown list under the Select; a pixel diff is meaningless (24% for reference only). Not forced |

Font rendering and live / mock data keep otherwise correct full frames at 88–97%; none of those gaps is a layout regression. The crops that carry no sample text (`1:19120`, `1:19145`) pass; `1:19158` misses 98% only on glyph anti-aliasing. One real, small deviation: H1 / H2 text lines render 0.5–3.5 dp taller than Figma's line heights on Android, which pushes the Home column 7 dp down. A pass here never replaces the `tablet-ux-reviewer` and `parity-reviewer` reviews.

## Design conformance — 2026-12-22 (iPad)

iPad only (this run). Device: iPad (A16) simulator, iOS 27.3, 2360 × 1640 px (1180 × 820 pt, aspect 1.439 vs the 1.432 canvas, within the 2% tolerance), landscape, locale en_BR, 12-hour, device zone America/Sao_Paulo. App `com.isn.vms.kiosk` Debug @ `5337764a` on MOCK (kiosk Mockoon :3002), account Acme Refining, location North Gate. Manifest: `refinement/design-validation.json`; captures and diffs: `refinement/design-sensor/<slug>/ios/` (disposable). Section regions use the element's rendered frame from `axe describe-ui` (× 2), so they measure the section itself: clock `96,268,732,144`, welcome `83,512,2194,192` (centred), buttons `680,810,1000,704`, Set Location `70,1376,2194,128` (right-aligned to the button). The full frames have the canvas aspect, so `pixel_diff.py` prints `fail` for them; they are advisory per the manifest (Figma sample copy).

| Target | iPad % | Verdict | Android | Main deviations |
|---|---|---|---|---|
| `1:19148` Home, full frame | 89.06% | Advisory | See Android table above | Figma sample copy vs live time and "North Gate". Navbar: system bar (32 pt status + 54 pt toolbar, no divider) vs Figma's 77-pt bar; menu is an iOS 26 glass circle; no English picker (out of scope). Content sits 7 pt lower relative to the bar (see clock / welcome). Order, alignment, gaps 45 / 24 / 48 / 32 and the 500-pt column match. Home content is about 5 pt taller than the viewport, so it scrolls slightly (a11y reports "2 pages"; a swipe moves it 5 pt) |
| `1:19151` Home clock | 87.28% | Advisory | | Content only: live time / date vs "9:18 AM / Tuesday, April 19". Block 77 pt tall vs 72: time line 44 pt vs 40, date 33 vs 32 (text line height above Figma's, same pattern as Android) |
| `1:19155` Home welcome | 92.96% | Advisory | | Content only: "North Gate" vs the Figma name. "Welcome to" overlays; gap 24 pt matches; block 101 pt vs 96 (location line 44 vs 40) |
| `1:19158` Home button column | 98.42% | Pass | | 500 × 352 pt, four 500 × 64 buttons, 32 pt gaps, fills and Check Out outline match. Residual is glyph anti-aliasing and the 1-px ISN Contractor edge |
| `1:19111` Location select, nothing picked, full frame | 97.71% | Advisory | | Sample time vs 7:32 PM (device zone before a pick). No English picker and no ISN mark on the bar (Figma has both; Android shows them). Select is 624 pt wide vs Figma's 648. Set Location is 68 pt above the screen bottom vs 48 (home-indicator safe area, correct per design.md §1), so it reads 20 pt high in the full-frame overlay |
| `1:19120` Set Location disabled | 99.97% | Pass | | Trailing, 207 × 64 pt, 48 pt right inset, disabled colours match |
| `1:19136` Location select, North Gate picked, full frame | 97.67% | Advisory | | "North Gate" vs "Dallas Headquarters"; clock switches to the location zone (4:32 PM) once picked. Same bar, Select width and safe-area notes as `1:19111` |
| `1:19145` Set Location enabled | 99.52% | Pass | | Enabled blue fill, white label, bottom right. Residual is label anti-aliasing |
| `1:19123` list open | Not run | Not run (not a pixel target) | | The app opens a sheet, not Figma's dropdown; skipped in the manifest |

ISN mark on Home (reported as clipped): not clipped by the layout. The trailing toolbar item is 36 × 32 pt at x 1134–1170, which matches the `ISNLogo.pdf` media box (180 × 162) at the 32-pt kit height, and the hexagon, "ISN" and "®" all render inside it. Two things make it look cut: the artwork fills the frame edge to edge with the N's right leg spilling white past the hexagon (Figma's mark does the same), and it sits 10 pt from the screen's right edge, close to the rounded display corner, against about 50 pt in Figma, where the English picker sits to its left. The real deviation is the trailing inset, not clipping.

Font rendering and live or mock data keep otherwise correct full frames at 87–98%; none of those gaps is a layout regression. All three crops without sample text pass (`1:19158`, `1:19120`, `1:19145`). Real, small deviations on iPad: H1 / H2 text lines 1–4 pt taller than Figma's line heights (Home column 7 pt lower; the same on Android), a 5-pt Home overflow that scrolls, a 624-pt Select vs 648, and no ISN mark or language picker on the Location bar. A pass here never replaces the `tablet-ux-reviewer` and `parity-reviewer` reviews.
