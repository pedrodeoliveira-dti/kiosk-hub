# Smoke tests: ADO-429044 CheckPoint App - Shared Components: Search Picker

## Lane android — 2026-12-17

**Build**: `internalDebug` @ `96e7a641` (branch `feature/ADO-429044-shared-components-search-picker`, 8 commits on `origin/native`) · **Device**: `emulator-5554`, `sdk_gphone64_arm64`, Android 17, 1920 × 1200 px at 240 dpi (1280 × 800 dp, a 16:10 tablet) · **Mock**: the Mockoon desktop app on port 3002 (kiosk environment), app at `http://10.0.2.2:3002/v1`.

Sources: spec US1–US3 and FR-001–FR-015, SC-001, SC-005; quickstart Evidence Matrix rows EM-3 to EM-13; tasks T025–T027; design.md frames 01–06.

### Tests

The MOCK account has two locations: North Gate and Refinery Main Entrance. Accent and multi-word matching are proven by `SearchPickerMatchTest` and `SearchPickerFoldTest` (shared lane), not on the device.

| ID | Source | Steps | Expected | Result |
|---|---|---|---|---|
| A1 | US2-AS1, EM-3, FR-007 | With Refinery Main Entrance picked, tap the location field | Modal opens, search field focused, keyboard up, both rows listed, ✓ on Refinery Main Entrance | ✅ agent: reopened with North Gate picked: `sessionLocation.option0.selected`, focus on `sessionLocation.filter`, `mInputShown=true` |
| A2 | US2-AS2, EM-4, EM-11, FR-005 | Type "gate"; clear; type "north g" | Placeholder "Filter locations" before typing; only North Gate listed after each; ✕ shown while there is text | ✅ agent: "gate" and "north g" list only North Gate; ✕ shown |
| A3 | US2-AS3, EM-5, EM-11, FR-009 | Type "xyz" | List replaced by the search icon and "No locations match your filter." | ✅ agent: `sessionLocation.noMatches` with icon and copy; keyboard stays up |
| A4 | US2-AS4, EM-6, FR-008 | Type "ref", tap ✕; type "ref", delete every letter | Both rows listed again; focus and keyboard stay in the search field | ✅ agent: both rows back after ✕ and after deleting "ref"; focus and keyboard stay |
| A5 | US3-AS3, EM-12, FR-015 | Type "ref", press the keyboard's Search key | Keyboard hides; modal stays open with "ref" and the filtered list; selection unchanged | ✅ agent: on-screen Search key and hardware Enter hide the keyboard; modal stays with "ref"; no `LocationTapped` |
| A6 | US3-AS1, US3-AS2, EM-10, FR-012 | Open with the keyboard up; then hide it (first Back) | Search field, Close and the list fully visible above the keyboard; after hiding, the modal grows back to full height | ✅ agent: modal 513–1407 × 78–600 px with the keyboard up; 132–1062 (620 dp, centred) after the first Back |
| A7 | US2-AS5, EM-7, FR-010 | Tap North Gate | Modal closes; field shows "North Gate"; Set Location enabled | ✅ agent: `LocationTapped {"locationId":"…0001"}`; field "North Gate"; Set Location enabled |
| A8 | US2-AS6, EM-8, FR-011 | With North Gate picked: reopen, type "ref" (North Gate filtered out), close with Close; repeat closing with Back (twice: the first hides the keyboard); repeat with a tap outside the modal | Each time the modal closes and the field still shows "North Gate" | ✅ agent: Close, Back ×2 and a tap at (200, 400) each closed it; 3× `PickerOpened`, no `LocationTapped`, field still "North Gate" |
| A9 | US2-AS7, EM-9 | Reopen after a pick; hide the keyboard | Search empty, both rows listed, ✓ on the picked row | ✅ agent: search empty, both rows, ✓ on North Gate; keyboard hidden by Back (SNAP-05) |
| A10 | US1, FR-013 | Pick a location, tap Set Location | Home shows the picked location, as before this change | ✅ agent: `SetLocationTapped` → `sessionHome.locationName` "North Gate" |
| A11 | EM-13 | Lever `+mock-nolocations`, then `+mock-server-error`, open Location select | No locations: the screen's empty message, no field. Server error: the load-failed banner with Refresh Page. Same as before this change | ✅ agent: no locations: `sessionLocation.empty`, no field, Set Location disabled. Server error: `sessionLocation.errorBanner` with Refresh Page; the field shows disabled (`enabled=false`, kit disabled fill) and a tap does nothing, as `SessionLocationControls.isPickerEnabled` on `origin/native` requires a non-empty list |
| B1 | SC-005, EM-3 | 120 locations; pick "Site 117"; reopen | The list opens scrolled so "Site 117" and its ✓ are visible | ✅ agent (re-run at `ddf44866`, after T048): landscape reopen with the keyboard up shows Site 113–118 with ✓ on 117 (SNAP-07); portrait 110–120 with ✓. First run at `96e7a641`: ❌ landscape showed Site 110–114 with the ✓ hidden (`finding-b1-…-landscape.png`); portrait passed |
| B2 | SC-005, FR-004 | Type "117" | Only "Site 117" listed (word start), found without scrolling | ✅ agent: only Site 117 listed (both orientations; re-run at `ddf44866`) |
| B3 | US3-AS1, FR-012 | Keyboard up, scroll the list to the end | The last row can be reached above the keyboard | ✅ agent (re-run at `ddf44866`): with the keyboard up, Site 120 at 526–554 px in landscape (modal bottom 600) and 1090–1118 px in portrait (modal bottom 1164), above the keyboard |
| R1 | T026, T027 | Repeat A1–A3, A6, A7, A9 in portrait | Same results; the modal keeps its width, centred; nothing hidden behind the keyboard | ✅ agent: A1–A3, A6, A7, A9 in portrait: modal 596 dp wide, centred (153–1047 px); 234–1164 with the keyboard up, 492–1422 after Back |

Idle timer: not applicable. Location select is not watched by the inactivity timer (spec Edge Cases "Idle"; T027).

### Batch A — no code

**Forces:** nothing; the default MOCK data, the deep link and real taps.
**Change:** none.
**Manual steps (agent):** install `internalDebug` @ HEAD; sign in on MOCK (mock page, Acme Refining); open Location select with `isnkiosk://open?target=locationSelect`; taps with `adb shell input tap`, typing with `adb shell input text`; portrait with `settings put system accelerometer_rotation 0` and `user_rotation 1`, restored to `1` / `0` afterwards. A11 sets the lever with `isnkiosk://config?appVersion=android/1.0.0%2B1%2Bmock-nolocations` (the override replaces the whole header, `+` URL-encoded) and clears it with `appVersion=`.
**Tests:** A1–A11, R1.
**Revert:** nothing in code. Restore rotation settings and the app-version header.
**Approval:** not needed (no source change).
**Result:** A1–A11 and R1 pass (agent, landscape and portrait). Lever cleared, rotation restored to `1` / `0`.

### Batch B — 120 locations (second mock, no repo edit)

**Forces:** a location list long enough to scroll.
**Change:** no change to the app or the Mockoon repo. A copy of `mockoon-configs/kiosk/vms-kiosk.json` in the session scratchpad whose default `GET /v1/locations` response lists 120 locations ("Site 1" … "Site 120"), served by `npx @mockoon/cli start --port 3003`. The app points at it with `isnkiosk://config?baseUrl=http://10.0.2.2:3003/v1`.
**Manual steps (agent):** start the copy on port 3003; set the base URL; sign in; open Location select.
**Tests:** B1–B3 (landscape and portrait).
**Revert:** `isnkiosk://config?baseUrl=http://10.0.2.2:3002/v1`; stop the port-3003 mock (only the process this run started).
**Approval:** given in chat ("Drive both batches"), 2026-12-17.
**Result:** First run at `96e7a641`: B2, B3 pass; B1 ❌ in landscape (fixed by T048, `/speckit-addition android`). Re-run at `ddf44866` (`/speckit-smoke-tests android drive`): B1–B3 pass in landscape and portrait; SNAP-07 re-captured (keyboard up). Reverted after each run: base URL back to `http://10.0.2.2:3002/v1`, the port-3003 mock stopped, rotation `1` / `0`. Set Location was never tapped (these ids 404 on `GET /locations/{id}`).

### Screenshots (android, landscape and portrait)

Folder: `smoke-tests-screenshots/`. Names: `snapNN-android-<screen>-<state>-<landscape|portrait>.png`.

| ID | Batch / test | Screen and state | Figma frame | Required |
|---|---|---|---|---|
| SNAP-01 | A6 | Location select on open, placeholder, nothing picked | 01 | required |
| SNAP-02 | A6 | Picker open, nothing picked, keyboard hidden | 02 | required |
| SNAP-03 | A2 | Search "gate" with the keyboard up | 03 | required |
| SNAP-04 | A3 | No match "xyz" with the keyboard up | 04 | required |
| SNAP-05 | A9 | Reopened after a pick, ✓ visible, keyboard hidden | 05 | required |
| SNAP-06 | A7 | Location select after the pick, Set Location enabled | 06 | required |
| SNAP-07 | B1 | 120 locations, reopened scrolled to "Site 117" | — | required |
| SNAP-08 | A11 | No locations configured | — | extra |
| SNAP-09 | A11 | Load failed banner | — | extra |

### Evidence — android — 2026-12-17

**Device**: `emulator-5554`, Android 17 (1280 × 800 dp) · **Build**: `internalDebug` @ `96e7a641` (Batch A, first Batch B); `ddf44866` (Batch B re-run, after T048) · **Mock**: Mockoon `feature/ADO-428507-isn-id-error-sheet-mock` @ `25e7c04` (desktop app), port 3002; Batch B on a scratchpad copy at port 3003 · **Levers**: `+mock-nolocations`, `+mock-server-error`

| Check | Result | Evidence |
|---|---|---|
| Unit tests | Pass (379 + 3052) | `./gradlew :composeApp:testInternalDebugUnitTest --rerun :shared:testAndroidHostTest --rerun` at `ddf44866`, exit 0: composeApp 379 run, 0 failed (5 new in `SearchPickerSelectionVisibilityTest`); shared 3052 run, 0 failed, 7 skipped. At `96e7a641`: 374 / 3052, 0 failed |
| Screenshots landscape | Captured (9/9) | `snap01`–`snap09-…-landscape.png` |
| Screenshots portrait | Captured (9/9) | `snap01`–`snap09-…-portrait.png` |
| Keyboard | Pass (T027) | Fields, Close and list stay above the keyboard in both orientations (A6, B3, R1); the list scrolls and grows back on hide; the Search key only hides it (A5). Since T048 the picked row stays in view as the keyboard opens (B1) |
| Idle timers | N/A | Location select is not watched by the inactivity timer |
| Acceptance scenarios | US1 ✅ · US2-AS1 ✅ (2 rows; 120 rows after T048) · US2-AS2–AS7 ✅ · US3-AS1–AS3 ✅ · SC-005 ✅ | Agent on the emulator, real taps; ids from `uiautomator`, actions from `MviLogger` |
| Tree | Clean | `git status` empty at `ddf44866`; no `SMOKE-TEST-SETUP` markers |

#### Manual follow-ups

- TalkBack on the picker field: expect "Select a Visitor Location, North Gate, drop-down list".
- Design conformance ran at `96e7a641`; T048 changes only the scroll position on open, so frames 01–06 are unaffected.

### Not covered

| What | Why |
|---|---|
| Accent and multi-word matching on the device | MOCK names have no accents and no lever adds locations; covered by `SearchPickerMatchTest`, `SearchPickerFoldTest` |
| STG example "Mobe" (`location.feature`) | STG only; smoke tests run on MOCK |
| iPad swipe-down, iPad hardware keyboard (EM-15) | ios lane |
| TalkBack reading of the field (label + picked value) | `uiautomator` shows `content-desc` only; the picked value rides `stateDescription`. Manual follow-up |
| Focus back to the field after close (design.md §6) | Deferred by decision (T045): the app shell clears focus when the keyboard hides |
| Android vs iPad table | Written by the second UI lane's run |

### Re-run — android — 2026-12-18 (after Addition 2, T062–T067)

**Build**: `internalDebug` @ `c8d424f4` · **Device**: `emulator-5554`, Android 17, now 2560 × 1600 px at 320 dpi (same
1280 × 800 dp) · **Mock**: port 3002 (Batch A); scratchpad copy with 120 locations on port 3003 (Batch B) · landscape
only (ADR-0002), rotation locked and restored to `1` / `0`.

| ID | Result (agent) |
|---|---|
| A1, A6 | ✅ open: focus on `sessionLocation.filter`, `mInputShown=true`, both rows; Back hides the keyboard |
| A2 | ✅ "gate" lists only North Gate |
| A3 | ✅ "xyz" shows `sessionLocation.noMatches` |
| A4 | ✅ ✕ with the keyboard up keeps focus and keyboard; ✕ after the Search key now brings the keyboard back (`mInputShown=true`, T062; was hidden at 42ac9b8d) |
| A5 | ✅ Search key hides the keyboard, modal stays |
| A7 | ✅ `LocationTapped {"locationId":"…0001"}`, field "North Gate" |
| A8 | ✅ Close and Back ×2 close the modal with "ref" typed; one `LocationTapped` in the whole run |
| A9 | ✅ reopen: ✓ `sessionLocation.option0.selected`, keyboard up |
| A10 | ✅ Set Location → `sessionHome.locationName` "North Gate" |
| B1 | ✅ reopen with the keyboard up shows Site 113–118, ✓ on Site 117 (`option116.selected`) |
| B2 | ✅ "117" lists only Site 117 |
| B3 | ✅ keyboard up: Site 120 at 701–739 px, inside the modal (bottom 800) |
| B4 (new, T063) | ✅ after dragging to Site 93–98, typing "11" opens on Site 11 (was Site 114–119 at 42ac9b8d); ✕ then opens on Site 1 |
| Layout (T064, T065) | ✅ row label 40 dp from the modal edge (was 32), Close 61 dp wide (was 52.5); the search field carries "Filter locations" (was empty) |

A11 (levers) not re-run: Addition 2 does not touch the empty or failure states. Screenshots re-taken in landscape:
SNAP-01 to SNAP-07 (same file names). Unit tests at `c8d424f4`: composeApp 386 run, 0 failed; shared 3052 run, 0
failed, 7 skipped (`--rerun`, exit 0). Tree clean, no `SMOKE-TEST-SETUP` markers, the port-3003 mock stopped, base
URL back to `http://10.0.2.2:3002/v1`. Design conformance not re-run for Android: differences 1–2 of the 2026-12-17
table are fixed and measured above; difference 3 (search and ✓ icons about 11 dp instead of 16) stays open under T025.

## Lane ios — 2026-12-17

**Build**: `Debug` (MOCK) @ `5cc6e5e8` (branch `feature/ADO-429044-shared-components-search-picker`, installed with `scripts/review-pr-ios-install.sh`) · **Device**: iPad (A16) simulator `81B8016E-6EB3-4446-96B2-1EFE0F85E395`, iPadOS 26.5, 1180 × 820 pt landscape (the hub's primary iPad reference) · **Mock**: Batch A: the Mockoon desktop app on port 3002 (kiosk environment, Mockoon `feature/ADO-428507-isn-id-error-sheet-mock` @ `25e7c04`), app at `http://localhost:3002/v1` · **Driver**: AXe 2.3.0 (`axe tap`, `axe type`, `axe key`, `axe describe-ui`): real HID touches and keys on the simulator, ids read from the accessibility tree.

Sources: spec US1–US3, FR-001–FR-015, SC-001, SC-005, Parity Notes; quickstart Evidence Matrix rows EM-3 to EM-13 and #15; tasks T037–T039; design.md frames 01–06 and crops 29:31137, 29:31007. Landscape only (ADR-0002). Same steps and MOCK data as the Android lane, so the two can sit side by side.

### Tests

| ID | Source | Steps | Expected | Result |
|---|---|---|---|---|
| A1 | US2-AS1, EM-3, FR-007 | With a location picked, tap the location field | Modal opens, search field focused, keyboard up, both rows listed, ✓ on the picked row |  ✅ agent: reopened with North Gate picked: on-screen keyboard up, focus in `sessionLocation.filter`, search empty, both rows, `sessionLocation.option0.selected` shown |
| A2 | US2-AS2, EM-4, EM-11, FR-005 | Type "gate"; clear; type "north g" | Placeholder "Filter locations" before typing; only North Gate listed after each; ✕ shown while there is text |  ✅ agent: placeholder "Filter locations" before typing; "gate" and "north g" list only North Gate; ✕ (`sessionLocation.filter.clear`) shown while there is text (SNAP-03) |
| A3 | US2-AS3, EM-5, EM-11, FR-009 | Type "xyz" | List replaced by the search icon and "No locations match your filter." |  ✅ agent: `sessionLocation.noMatches` with the search icon and "No locations match your filter."; keyboard stays up (SNAP-04) |
| A4 | US2-AS4, EM-6, FR-008 | Type "ref", tap ✕; type "ref", delete every letter | Both rows listed again; focus and keyboard stay in the search field |  ✅ agent, keyboard up: ✕ and deleting "ref" both bring back both rows; focus and keyboard stay. ❌ agent, keyboard hidden (after Search): the first tap on ✕ only focuses the field and brings the keyboard back; "ref" and the filtered list stay. A second tap clears. Reproduced 3× (`finding-ios-clear-unfocused-*.png`) |
| A5 | US3-AS3, EM-12, EM-15, FR-015 | Type "ref", press Search on the on-screen keyboard; repeat with Return on the hardware keyboard | Keyboard hides (on-screen case); modal stays open with "ref" and the filtered list; selection unchanged |  ✅ agent: on-screen Search key: keyboard hides, modal stays (580 × 620) with "ref" and only Refinery Main Entrance, field still "North Gate". AXe HID Return: same (the field read "re": AXe sends a key every ~6 ms and the field drops some at that speed, see Observations) |
| A6 | US3-AS1, US3-AS2, EM-10, FR-012 | Open with the on-screen keyboard up; then hide it | Search field, Close and the list fully visible above the keyboard; after hiding, the sheet grows back |  ✅ agent: keyboard up: modal 580 × 282 at y 116, search field, Close and rows above the keyboard top (y 398); after hiding: 580 × 620 (SNAP-02) |
| A7 | US2-AS5, EM-7, FR-010 | Tap North Gate | Modal closes; field shows "North Gate"; Set Location enabled |  ✅ agent: modal closes; field value "North Gate"; Set Location enabled (SNAP-06) |
| A8 | US2-AS6, EM-8, FR-011 | With North Gate picked: reopen, type "ref" (North Gate filtered out), close with Close; repeat closing with a swipe down; repeat with a tap outside the sheet | Each time the modal closes and the field still shows "North Gate" |  ✅ agent: Close, a swipe down and a tap outside (1030, 300) each closed it with "ref" typed; field still "North Gate" |
| A9 | US2-AS7, EM-9 | Reopen after a pick | Search empty, both rows listed, ✓ on the picked row |  ✅ agent: search empty, both rows, ✓ on North Gate (SNAP-05, keyboard hidden) |
| A10 | US1, FR-013 | Pick a location, tap Set Location | Home shows the picked location, as before this change |  ✅ agent: Set Location → `sessionHome.locationName` "North Gate", company "Acme Refining" |
| A11 | EM-13 | Lever `+mock-nolocations`, then `+mock-server-error`, open Location select | No locations: the screen's empty message, no field. Server error: the load-failed banner with Refresh Page. Same as before this change |  ✅ agent: no locations: `sessionLocation.empty`, no field. Server error: `sessionLocation.errorBanner` with Refresh Page; the field shows disabled and a tap opens nothing (SNAP-08, SNAP-09) |
| A12 | FR-001, a11y (T053) | Read the accessibility tree: field, search field, rows, ✕, Close | Field: label "Select a Visitor Location", value = the picked name; search field labelled "Filter locations"; row = one button named after the location, `selected` trait on the pick; ✕ "Clear search"; Close ≥ 44 pt tall |  ✅ agent (tree only): field label "Select a Visitor Location", value "North Gate"; search "Filter locations"; each row one button named after the location; ✕ "Clear search" 40 × 40; Close 52.5 × 44. The `selected` trait is not readable with AXe (set in `SearchableListSheet.swift`, `.accessibilityAddTraits`): manual VoiceOver follow-up |
| A13 | design.md §1–§2, T031 | Measure the open sheet | Centred form sheet, radius 24, padding 16, search row then list; size recorded against Figma's 500 × 620 |  ✅ agent: 580 × 620 at (300, 116) on 1180 × 820, centred on both axes; search row at x 316 (padding 16); radius 24 seen in SNAP-02. Figma 500 × 620 (width deviation already listed for the PR). With 46 STG rows it measured 580 × 640 at y 90 |
| B1 | SC-005, EM-3, T051 | 46 STG locations; pick "WackOT"; reopen; then search "loc" ("WackOT" hidden), Close, reopen | Each reopen shows "WackOT" and its ✓ |  ❌ agent: reopen with the on-screen keyboard up shows QA-Demo … QA-Test (rows 35–39); "WackOT" (row 43) and its ✓ are below the keyboard (`finding-b1-ios-stg-wackot-reopen-keyboard-hides-selection-landscape.png`). After hiding the keyboard, "WackOT" ✓ is in view (SNAP-07). Same after "loc" ("WackOT" filtered out), Close, reopen. T051 was proved with no on-screen keyboard; this is the case Android fixed with T048 |
| B2 | SC-005, FR-004 | Type "wack" | Only "WackOT" and "WackOT2" listed (word start), found without scrolling |  ✅ agent: "wack" lists only "WackOT" (✓) and "WackOT2", at the top |
| B3 | US3-AS1, FR-012 | On-screen keyboard up, scroll the list to the end | The last row can be reached above the keyboard |  ✅ agent: keyboard up (modal y 52–398): the last row "YesterdayVisit" reaches y 331–379, above the keyboard |

Idle timer: not applicable. Location select is not watched by the inactivity timer (spec Edge Cases "Idle"; T039).

### Batch A — no code

**Forces:** nothing; the default MOCK data, the launch target and real taps.
**Change:** none.
**Manual steps (agent):** install `Debug` @ HEAD; launch with `SIMCTL_CHILD_KIOSK_OPEN_TARGET=locationSelect`; drive with AXe. A11 sets the lever with `isnkiosk://config?appVersion=ios/1.0.0%2B1%2Bmock-nolocations` and clears it with `isnkiosk://config?reset=true`. A5 (on-screen part), A6 and B3 need the simulator's hardware keyboard disconnected (Simulator → I/O → Keyboard → Connect Hardware Keyboard, ⇧⌘K); it is reconnected afterwards.
**Tests:** A1–A13.
**Revert:** nothing in code. Clear the app-version override; reconnect the hardware keyboard.
**Approval:** not needed (no source change).
**Result:** A1–A3, A5–A13 pass; A4 ❌ for the keyboard-hidden case (✕ does not clear on the first tap) — fixed by T055, see Re-run after T054, T055. The hardware keyboard was already disconnected (the on-screen keyboard showed), so nothing was toggled. Lever cleared with `isnkiosk://config?reset=true`.

### Batch B — real STG locations through the dev proxy (no repo edit)

**Forces:** a location list long enough to scroll, with real names.
**Change:** none to the app or the Mockoon repo. The user asked for STG data in place of the planned 120-row scratchpad mock (an exception to "MOCK only", approved in chat). The dev proxy `scripts/vms_dev_proxy.py` (read from `origin/chore/stg-apis-temporary-proxy` @ `be772882` into the session scratchpad, not checked out) runs on port 3003 with the user's STG session cookie, which sits in the scratchpad and never in the repo, with `--lenient` (STG locations carry no time zone) and `--no-capture`. In front of it the hub's `fault_proxy.py` runs on port 3004 and blocks every `POST`, `PUT`, `PATCH` and `DELETE`, so nothing can write to STG. Sign-in and accounts still come from Mockoon (3002). The app points at `isnkiosk://config?baseUrl=http://localhost:3004/v1`. STG returns 46 locations; the test pick is "WackOT", fourth from the end.
**Manual steps (agent):** start both proxies; set the base URL (confirm the system "Open in VMS Kiosk?" prompt); relaunch on Location select.
**Tests:** B1–B3, with "WackOT" in place of "Site 117" and the query "wack" in place of "117".
**Revert:** `isnkiosk://config?reset=true`; stop both proxies (only the processes this run started); delete the scratchpad cookie.
**Approval:** 2026-12-17, user in chat: use the dev proxy and STG data instead of the 120-location mock.
**Result:** B2, B3 pass; B1 ❌ (the selection is hidden by the on-screen keyboard on reopen) — fixed by T054, see Re-run after T054, T055 (120-location mock, iPadOS 27.2). The base URL was set with `kiosk_mock_url.py set --ios --port 3004` and cleared by `isnkiosk://config?reset=true` (`get` → build default). Both proxies stopped, cookie deleted. The proxy saw only `GET /v1/locations` (3×) and `GET /v1/locations/<North Gate id>` (404 on STG); the one `POST` in its log was the guard check before the run, blocked. Set Location was not tapped on STG.

### Screenshots (ipad, landscape)

Folder: `smoke-tests-screenshots/`. Names: `snapNN-ipad-<screen>-<state>.png`.

| ID | Batch / test | Screen and state | Figma frame | Required |
|---|---|---|---|---|
| SNAP-01 | A1 | Location select on open, placeholder, nothing picked | 01 | required |
| SNAP-02 | A6 | Picker open, nothing picked, keyboard hidden | 02 | required |
| SNAP-03 | A2 | Search "gate" with the keyboard up | 03 | required |
| SNAP-04 | A3 | No match "xyz" with the keyboard up | 04 | required |
| SNAP-05 | A9 | Reopened after a pick, ✓ visible, keyboard hidden | 05 | required |
| SNAP-06 | A7 | Location select after the pick, Set Location enabled | 06 | required |
| SNAP-07 | B1 | 46 STG locations, reopened scrolled to "WackOT" | — | required |
| SNAP-08 | A11 | No locations configured | — | extra |
| SNAP-09 | A11 | Load failed banner | — | extra |

### Observations (not findings)

- **Fast key streams.** `axe type` sends a key every ~6 ms; at that speed the search field drops characters ("northgate" → "north"); Safari's address bar on the same simulator got all of them. Typed one key at a time with 40–80 ms between keys (faster than a person) nothing was lost, 4 of 4. The field is bound to the ViewModel's `query`, as the old `.searchable` picker on `origin/native` was.
- **One sheet close.** The first `axe type gate` closed the sheet once; 3 later tries did not, so it is not counted.
- **Accessibility tree.** The ✓ (`…selected`) and the field's chevron show as child images in AXe's tree although `KioskFieldIcon` is `accessibilityHidden`; the row's own label stays the location name only.

### Re-run after T054, T055 — 2026-12-18

**Device**: iPad (A16), iPadOS 27.2 (`8DD27F9C…`; the iPadOS 26.5 simulator of the first run was removed by the Xcode 27.3 update), landscape, on-screen keyboard · **Build**: Debug @ `5cc6e5e8` without and with the uncommitted `SearchableListSheet.swift` change · **Mock**: copy of the kiosk Mockoon with 120 locations ("Site 1"–"Site 120") on port 3003, as in Android Batch B; base URL set with `kiosk_mock_url.py set --ios --port 3003`, cleared with `isnkiosk://config?reset=true` (`get` → build default), mock stopped. Observed by the agent (AXe HID taps, accessibility tree, screenshots).

| Check | HEAD `5cc6e5e8` on 27.2 | With the fix |
|---|---|---|
| A4: type "11", Search (keyboard hides), ✕ once | ❌ keyboard comes back, "11" stays | ✅ cleared, keyboard up, list back (`fix-a4-ios-clear-unfocused-clears-first-tap-landscape.png`); ✕ with the keyboard up and deleting every letter still clear |
| B1: "Site 117" picked, reopen, keyboard up | ✅ by chance (row at y 249) | ✅ ✓ row at y 221, 3 of 3 reopens (`fix-b1-ios-120-site117-reopened-keyboard-up-landscape.png`); keyboard hidden: y 527, inside the sheet |
| "Site 60" (mid-list) picked, reopen, keyboard up | ❌ list opens at "Site 1", ✓ out of view | ✅ ✓ row at y 221, 2 of 2; keyboard hidden: y 259 |
| Reopen after picking from a search ("117", "60", "12") (FR-007, US2-AS7) | ❌ the search comes back with the old text, 3 of 3 | ✅ search empty |
| Type "3" with the list scrolled far down | ❌ empty list until the next drag (also after scrolling by hand) | ✅ 11 rows, "Site 3" at the top |
| A9: pick a visible row ("Site 11") with the search empty, reopen | — | ✅ search empty, ✓ on "Site 11" (y 221; 259 with the keyboard hidden) |
| No match "zzz" | — | ✅ "No locations match your filter." |
| Drag the list, then hide the keyboard | — | ✅ the list stays where it was dragged |

**Cause** (a temporary `NSLog`, removed before the final build): a text field that gains focus writes its text back through the binding, and the sheet took that write as typing. That turned off "follow the selection" before the keyboard shrank the list (576 → 234 pt), and on reopen it sent the old search back after the screen had cleared it. On iPadOS 27.2 the keyboard is also an inset under a list that keeps its full frame, so re-scrolling on every height change parked a row near the end under the keyboard; the list now re-scrolls only when it shrinks. A shorter search result kept the old scroll offset (empty list); typing now starts the list at the top.

**Unit tests** with the fix: `xcodebuild test -scheme iosApp -destination 'id=1C12A127…' (iPad Pro 11-inch (M5), iPadOS 27.2) -only-testing:iosAppTests/SessionLocationViewTests`, exit 0: "Test run with 14 tests in 1 suite passed", `** TEST SUCCEEDED **`. SwiftLint not run (not installed).

### Re-run after T057–T061 — 2026-12-18

**Device**: iPad (A16) simulator `8DD27F9C…`, iPadOS 27.2, 1180 × 820 pt landscape · **Build**: `Debug` (MOCK) @ `b4fcba86` (T057–T060), then `6aab75fa` + T061 (uncommitted at the time of the run) · **Mock**: Mockoon desktop app, port 3002 (default 2 locations); the 120-location scratchpad mock on port 3003 for B1/B3 (base URL reset to the build default and the mock stopped afterwards). Observed by the agent (AXe taps and the accessibility tree).

| Test | Result | Evidence |
|---|---|---|
| T057 row label inset | ✅ label 40 from the modal edge (Figma 16 + 16 + 8); design-sensor measures text start 41.5 vs Figma 41.0 | `fix-t057-ios-picker-row-inset-close-61-keyboard-up-landscape.png` |
| T058 Close slot | ✅ `sessionLocation.picker.close` 61 wide | AXe tree |
| T059 field hit area | ✅ field reports 44 pt (y 297–341) on a 40 pt box; a tap at y 298 opens the picker | AXe tree + tap |
| T059 ✕ hit area | ✅ ✕ reports 44 × 44; a tap 1 pt above its 40 pt box clears "ref", keyboard kept | AXe tree + tap |
| T059 non-picker consumer of `KioskFieldClearButton` | ✅ Register · visitor info: field layout unchanged | screenshot (scratchpad) |
| T061 search row height | ✅ Close laid out 40 tall (y 96–136, hit frame 94–138); list top at 64 from the modal edge (Figma 64); a tap at y 95, inside the modal and outside the 40 pt box, closes it | `fix-t061-ios-picker-search-row-40-landscape.png` |
| A6 keyboard | ✅ keyboard up: modal 580 × 356 at y 42, search, Close and rows above the keyboard; hidden: 580 × 660 | AXe tree |
| A8 close keeps the pick | ✅ Close, swipe down and tap outside (1030, 300), each with "nor" typed: modal closed, field still "Refinery Main Entrance" | AXe tree |
| FR-007 / A9 reopen | ✅ search empty, keyboard up, ✓ on Refinery Main Entrance | `fix-fr007-ios-reopen-search-empty-selection-kept-landscape.png` |
| Reused "Choose a location and open the home screen" (Refinery Main Entrance) | ✅ Set Location → `sessionHome.locationName` "Refinery Main Entrance" | `fix-refinery-ios-home-refinery-main-entrance-landscape.png` |
| B1 Site 60 (120 locations) | ✅ reopen with the keyboard up: Site 60 ✓ at y 221, above the keyboard | `fix-b1-ios-120-site60-reopened-keyboard-up-landscape.png` |
| B3 last row (120 locations) | ✅ keyboard up, list scrolled to the end: Site 120 at y 332–380, above the keyboard top (398) | AXe tree |
| Unit tests | Pass (14) | `xcodebuild test … -only-testing:iosAppTests/SessionLocationViewTests` on iPad Pro 11 (M5): "Test run with 14 tests in 1 suite passed", `** TEST SUCCEEDED **` (after T059 and after T061) |
| SwiftLint (changed files) | Pass | `swiftlint lint --quiet` on the three files, exit 0 |

### Evidence — ios — 2026-12-18

**Device**: iPad (A16) simulator, iPadOS 26.5, 1180 × 820 pt landscape · **Build**: `Debug` (MOCK) @ `5cc6e5e8` · **Mock**: Batch A Mockoon desktop app, port 3002 (`feature/ADO-428507-isn-id-error-sheet-mock` @ `25e7c04`); Batch B STG through the dev proxy (3003) behind the write guard (3004) · **Levers**: `+mock-nolocations`, `+mock-server-error` (A11)

| Check | Result | Evidence |
|---|---|---|
| Unit tests | Pass (14) | `xcodebuild test -scheme iosApp -destination 'id=81B8016E…' -only-testing:iosAppTests/SessionLocationViewTests` at `5cc6e5e8`, exit 0: "Test run with 14 tests in 1 suite passed", `** TEST SUCCEEDED **` |
| Screenshots | Captured (7/7 required + 2 extra) | `snap01`–`snap09-ipad-*.png`; findings `finding-ios-clear-unfocused-*.png`, `finding-b1-ios-stg-*.png` |
| Keyboard | ✅ Pass after T054, T055 (first run ❌ B1, A4) | Search field, Close and list stay above the keyboard and the sheet grows back on hide (A6, B3); Search and Return only hide it (A5). Fails: the selection opens below the on-screen keyboard (B1); ✕ with the keyboard hidden only refocuses (A4). Re-run after T054, T055 on iPadOS 27.2: B1, A4 and the reopen search pass (Re-run after T054, T055) |
| Idle timers | Not applicable | Location select is not watched by the inactivity timer (spec Edge Cases "Idle") |
| Acceptance scenarios | US2-AS1 ✅ after T054 (❌ B1 on the first run) · US2-AS2 ✅ · US2-AS3 ✅ · US2-AS4 ✅ after T055 (❌ keyboard hidden on the first run) · US2-AS5 ✅ · US2-AS6 ✅ · US2-AS7 ✅ (❌ on iPadOS 27.2 at `5cc6e5e8` after a search; ✅ after T054) · US3-AS1 ✅ · US3-AS2 ✅ · US3-AS3 ✅ · US1 ✅ · EM-13 ✅ | agent, AXe HID taps on the simulator, read back from the accessibility tree and screenshots |

#### Manual follow-ups

- VoiceOver on an iPad: the picked row reads "selected" (A12).
- A physical hardware keyboard (EM-15): Return keeps the modal open with the query, and the selection is in view on reopen.

### Not covered

| Item | Why |
|---|---|
| Accent and multi-word matching on the device | MOCK names have no accents; covered by `SearchPickerMatchTest`, `SearchPickerFoldTest` (shared lane) |
| Hardware keyboard on a physical iPad (EM-15) | No device; the simulator's hardware keyboard stands in (A5) |
| VoiceOver speech | The simulator has no VoiceOver; A12 checks the accessibility tree VoiceOver reads |
| Portrait | Not checked (ADR-0002) |

## Android vs iPad — 2026-12-18

Android: `emulator-5554` (1280 × 800 dp), `internalDebug`. iPad: iPad (A16) simulator (1180 × 820 pt), `Debug`. Both landscape, Mockoon default data unless the row says otherwise.

| Step | Lever / mock data | Android | iPad | Same? |
|---|---|---|---|---|
| Location select on open, nothing picked | Mockoon, 2 locations | SNAP-01: placeholder, Set Location disabled | SNAP-01: same | Yes |
| Open the picker | same | Modal centred, search focused, keyboard up, both rows | Same; modal 580 × 282 above the keyboard | Yes |
| Search "gate" | same | Only North Gate, ✕ shown (SNAP-03) | Same (SNAP-03) | Yes |
| Search "xyz" | same | Icon + "No locations match your filter." (SNAP-04) | Same (SNAP-04) | Yes |
| ✕ with the keyboard up | same | Both rows back, focus stays (A4) | Same (A4) | Yes |
| ✕ after Search hid the keyboard | same | ✅ after T062 (`c8d424f4`): clears, focus stays, keyboard comes back (A4 re-run 2026-12-18) | ✅ after T055: first tap clears, keyboard comes back (A4) | Yes |
| Search key / Return | same | Keyboard hides, modal stays (A5) | Same (A5) | Yes |
| Pick North Gate | same | Field "North Gate", Set Location enabled (SNAP-06) | Same (SNAP-06) | Yes |
| Close without picking | same | Close, Back, tap outside | Close, swipe down, tap outside | Yes (Back vs swipe is the platform convention) |
| Reopen after a pick | same | Search empty, ✓ on North Gate (SNAP-05) | Same (SNAP-05) | Yes |
| Long list, reopen with the keyboard up | 120-location scratchpad mock (iPad first run: 46 STG locations) | ✅ after T048: ✓ on Site 117 in view | ✅ after T054, 120-location mock: ✓ on Site 117 and Site 60 above the keyboard | Yes (same data since the re-run) |
| No locations / server error | `+mock-nolocations`, `+mock-server-error` | Empty message; banner with Refresh Page, field disabled | Same (SNAP-08, SNAP-09) | Yes |
| Modal size | Mockoon | 596 dp wide, centred | 580 × 620–660 pt form sheet, centred | Platform sizing per ADR-0003 (Accepted); both differ from Figma's 500 (PR deviation) |

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| A lever has no effect | The header isn't on the running build, or the app isn't on the local mock | Check DevOptions → Custom Headers and the mock URL (emulator `10.0.2.2:3002`) |
| The target screen is unreachable | The forced state also blocks the screen that leads there | Open it with `isnkiosk://open?target=locationSelect` |
| The wrong state shows | Another branch of the state logic wins | Re-read the state switch; force the exact case |
| Another batch's state shows | Batches overlapped | Reset the base URL and app version, sign in again |
| Taps land on the wrong control | Someone else is using the emulator | Stop, and resume once it is free |

## Design conformance — 2026-12-17

**Lane**: android · **Device**: `emulator-5554` (1920 × 1200 px, 1280 × 800 dp, 16:10 = 1.60) against the 1194 × 834 Figma canvas (1.43): every full-frame result is `advisory` (aspect mismatch); judge layout, not the %. · **Build**: `internalDebug` @ `96e7a641`, MOCK (North Gate, Refinery Main Entrance; Figma rows are placeholder data, so row copy always differs) · **Captures**: fresh, landscape, `refinement/design-sensor/<slug>/android.png`; manifest `refinement/design-validation.json` · **Script**: `pixel_diff.py`, tolerance 40, threshold 98 %.

Section baselines carry a transparent drop-shadow margin (modal box at 81, 15 inside the crop). On the device that margin is scrim, keyboard or off-screen, so each modal was also diffed tight to its own box (`android-tight/`) to isolate the component.

| Target | iPad % | Verdict | Android | Main deviations |
|---|---|---|---|---|
| 01 Inicial (26:27720) | Not run (android lane) | Advisory | 95.86 % · advisory (aspect) | Picker field matches (648 × 40 dp, placeholder, chevron). Out of picker scope: Set Location sits right-aligned under the field instead of the screen's bottom-right corner, the header has a menu icon Figma doesn't draw, and the clock/date are live. Developer Options ✕ overlay at the left edge (not app UI) |
| 02 Lista aberta (29:31436) | Not run | Advisory | 35.87 % · advisory (aspect) | % dominated by the scrim: device ≈ #85888B vs Figma `Surface/modal-scrim` #BFBFBF on white (kit `scrim`, decided deviation in design.md §2). Modal 596 × 620 dp at y 88 dp (Figma 596 × 620 at y 107 on an 834-tall canvas, centred in both). Row label inset 33 dp vs 41 dp (see 05 modal) |
| 03 Busca com resultado (29:31732) | Not run | Advisory | 62.62 % · advisory (aspect) | Scrim and keyboard (Gboard 376 dp tall vs Figma's 350 reference) dominate. Modal shrinks and moves up as designed: 596 × 348 dp at y 52 vs 596 × 360 at y 48; search, ✕, Close and result stay above the keyboard (FR-012) |
| 04 Sem resultados (29:32009) | Not run | Advisory | 62.45 % · advisory (aspect) | Same as 03; empty state (search icon + "No locations match your filter.") centred, 2–5 dp higher than Figma because the modal is 12 dp shorter |
| 04 modal, no match (29:32076, section) | Not run | Advisory | Section crop 81.53 % · fail (the shadow margin compares Figma white with device scrim and keyboard); modal box 98.90 % · advisory (box 596 × 348 vs 596 × 360) | Inside the modal: search glyph about 11 dp (Material) vs 16 dp; clear ✕ about 15 dp, 7–11 dp further right because the search pill is 9 dp wider (ends at 519 vs 510 dp); Close text 4–5 dp right (Close slot about 53 vs 61 dp). Font hinting on the empty-state text |
| 05 Seleção preservada (29:32132) | Not run | Advisory | 35.85 % · advisory (aspect) | Scrim as in 02. ✓ on the picked row (North Gate) after reopen; keyboard hidden |
| 05 modal, ✓ (29:32202, section) | Not run | Pass (modal box) | Section crop 66.62 % · advisory (the crop runs off the 800 dp screen, clipped to 1137 × 1091 px); modal box 99.36 % · pass | Row label starts 33 dp from the modal edge vs 41 dp in Figma (16 padding + 16 row + 8 label box: one 8 dp inset is missing). ✓ glyph about 11 dp wide vs 16, same centre (Material check, icon pending in design.md §5). Search glyph and Close offset as in 04. Rest is row copy (MOCK vs placeholder) |
| 06 Localização definida (29:32431) | Not run | Advisory | 95.87 % · advisory (aspect) | Same as 01; field shows "North Gate", Set Location enabled |
| Field with selection (29:31394, iOS node; design.md §1 says same on Android) | Not run | Fail (data + glyph, not a regression) | 95.86 % · fail; 97.29 % excluding the value text | Position and size exact (648 × 40 dp, value at 12 dp). Residue: value copy "North Gate" vs "Houston" (MOCK), chevron drawn about 16 × 8 dp vs Figma's 10 × 5 dp, and a 1 px border row from the 1.5× density rounding |

**Not run**: iPad column (android lane only; no iPad simulator in this run); iOS-only frames and sections 29:29975, 29:30640, 29:30940, 29:31063, 29:31385, 29:31137, 29:31007 (ios lane).

**Main deviations to raise** (none blocks the flow; these are layout-level, not pixel noise): (1) row label inset 8 dp short; (2) search pill 9 dp wider, so Close is narrower and shifted right, with ✕ following the pill; (3) icon glyph sizes (search 11 vs 16 dp, ✓ 11 vs 16 dp, field chevron larger) while the icons are still 🟡 pending in design.md §5; (4) scrim darker than Figma, already a recorded design-system deviation. A ≥ 98 % modal box does not replace the `tablet-ux-reviewer` and `parity-reviewer` reviews.

## Design conformance — 2026-12-18

**Lane**: ios · **Device**: iPad (A16) simulator `8DD27F9C-5FAB-46E6-BAEF-423B60C11A32`, iPadOS 27.2, 1180 × 820 pt landscape (2360 × 1640 px, 1.439) against the 1194 × 834 Figma canvas (1.432). The iPadOS 26.5 simulator used for the smoke run no longer exists after an Xcode update. Aspect is within 2 %, so full frames get pass/fail. The canvas is 14 pt wider and taller than the device, so scaling moves edges by up to about 1 %. · **Build**: Debug `com.isn.vms.kiosk` @ `5cc6e5e8`, MOCK (Mockoon :3002, North Gate / Refinery Main Entrance; Figma rows are placeholder data, so row copy always differs) · **Captures**: fresh, landscape, `refinement/design-sensor/ipad-<slug>/ios.png` (driven with AXe 2.3.0); manifest `refinement/design-validation.json` (iPad targets appended) · **Script**: `pixel_diff.py`, tolerance 40, threshold 98 %.

This simulator showed **no on-screen keyboard** when the search field was focused (typing went in as hardware keyboard input). So the keyboard-up layout in 03 and 04 (modal moves up and shrinks, FR-012) could not be reproduced. Those frames compare a keyboard-hidden modal against a keyboard-up design. The keyboard-up iPad layout is covered only by the smoke run's SNAP-03 and SNAP-04 (iPadOS 26.5). Modals were also diffed tight to their own box (`ios-tight/`, Figma box 81, 15 inside the crop). The device form sheet is 580 × 660 pt against Figma's 500 × 620 / 500 × 340, so those results are `advisory` (aspect).

| Target | iPad % | Verdict | Android | Main deviations |
|---|---|---|---|---|
| 01 Inicial (26:27717) | 95.82 % | Fail (screen-level, outside the picker; not a regression) | See 2026-12-17 table | The picker field matches: 648 × 40 pt, placeholder, chevron. Outside picker scope: content is top-aligned (field at y 299 pt vs 476), Set Location sits under the field instead of the bottom-right corner, the toolbar (menu + Set Location) replaces Figma's header (English, ISN logo), and the clock/date are live. Developer Options ✕ overlay at the left edge (not app UI) |
| 02 Lista aberta (29:29975) | 88.93 % | Fail | See 2026-12-17 table | The modal is a centred form sheet, 580 × 660 pt at (300, 80), vs 500 × 620 at (347, 107). Inside it, the search pill takes the extra 80 pt (486 vs 399 wide) and the Close slot is 52.5 vs 61 pt. Scrim #CCCCCC vs `Surface/modal-scrim` #BFBFBF (within tolerance, lighter than Figma). Rest is the 01 screen-level residue |
| 03 Busca com resultado (29:30640) | 69.80 % | Fail (keyboard not reproducible) | See 2026-12-17 table | Figma's keyboard (432 pt) and the moved-up 500 × 340 modal account for most of the red. On the device, "gate" filters to North Gate, ✕ appears and the modal stays 580 × 660. Layout otherwise as 02 |
| 04 Sem resultados (29:30940) | 69.64 % | Fail (keyboard not reproducible) | See 2026-12-17 table | Same as 03. Empty state (search icon + "No locations match your filter.") is centred in the list area, as designed |
| 04 modal, no match (29:31007, section) | Section 75.59 % · modal box 98.63 % | Advisory (aspect: 580 × 660 sheet vs 500 × 340 box) | See 2026-12-17 table | Search glyph about 11 pt vs 16. The clear ✕ is the right size and position (centre 20 pt from the pill end, same as Figma) but drawn black and heavier than Figma's grey. Close text is about 4 pt right because its slot is narrower. Empty state centred, as designed |
| 05 Seleção preservada (29:31063) | 88.91 % | Fail | See 2026-12-17 table | Same as 02, with the ✓ on the picked row after reopen, empty search and no keyboard. Capture shows ✓ on Refinery Main Entrance (row 2, where Figma has Houston) |
| 05 modal, ✓ (29:31137, section) | Section 67.70 % (crop clipped at the screen bottom) · modal box 99.12 % | Advisory (aspect) | See 2026-12-17 table | **Row label starts 32 pt from the modal edge vs 40 in Figma** (16 padding + 16 row + 8 label box; one 8 pt inset is missing, same as Android). ✓ at the right place (right edge 32 pt from the modal edge, as in Figma), glyph 16 × 11. Search pill top at 18 pt vs 16 and list at 68 vs 64: the 44 pt Close touch target sets the search row height. Rest is row copy (MOCK vs placeholder) |
| 06 Localização definida (29:31385) | 95.85 % | Fail (screen-level, as 01) | See 2026-12-17 table | Same as 01. Field shows "North Gate" and Set Location is enabled. After the pick the in-screen clock showed the location's time (6:17 vs 9:17 device time): live data |
| Field with selection (29:31394, section) | 98.57 % | Pass | See 2026-12-17 table | Position and size match (648 × 40 pt). Residue is the value copy ("North Gate" vs "Houston") and the chevron glyph |

**Not run**: keyboard-up layout of 03 and 04 on iPad (this simulator raised no software keyboard); Android column (ios lane; Android results are in the 2026-12-17 table). **Run note**: while reopening the field for 05, Refinery Main Entrance was selected without a matching tap from this run (source unknown). The 05 capture shows that state, which is still valid: selection kept, empty search, no keyboard. A later recapture attempt landed on Account selection. After that the iOS 27.2 runtime became unavailable (`simctl list runtimes` empty, device Shutdown/unavailable), so no capture could be retaken. Every target above had already been captured on the live device.

**Main deviations to raise** (iPad; none blocks the flow): (1) row label inset 8 pt short, same as Android; (2) sheet sizing 580 × 660 pt vs 500 × 620, with the extra width going to the search pill and the Close slot 8.5 pt narrower (already a recorded PR deviation for the form sheet); (3) search glyph 11 vs 16 pt, and the clear ✕ black and heavier than Figma's grey (icons still 🟡 pending in design.md §5); (4) search row 44 pt tall (Close touch target), so the pill and list sit 2–4 pt lower. A ≥ 98 % field or modal box does not replace the `tablet-ux-reviewer` and `parity-reviewer` reviews.

## Design conformance — 2026-12-18 (re-run after T057–T059)

**Lane**: ios · **Device**: iPad (A16) simulator `8DD27F9C-5FAB-46E6-BAEF-423B60C11A32`, iPadOS 27.2, 1180 × 820 pt landscape (2360 × 1640 px, 1.439) against the 1194 × 834 Figma canvas (1.432). Full frames get pass/fail. · **Build**: Debug `com.isn.vms.kiosk` with T057–T059, installed by the caller and not rebuilt (app repo at `b4fcba86`, working tree clean at capture time), MOCK (Mockoon :3002: North Gate / Refinery Main Entrance; Figma rows are placeholder data) · **Captures**: fresh, landscape, `refinement/design-sensor/ipad-<slug>/ios.png` + `ui.json` (AXe 2.3.0); 03 and 04 **with the on-screen keyboard up** this time · **Script**: `pixel_diff.py`, tolerance 40, threshold 98 %. Modals were also diffed tight to their own box (`ios-tight/`). Device box 580 × 660 pt at (300, 80) with the keyboard hidden, 580 × 356 at (300, 42) with it up. Figma boxes are 500 × 620 and 500 × 340.

Classification: **(a)** ADR-0003 presentation: an iPad `.form` sheet about 580 pt wide vs Figma's 500, sized and placed by the system. This is an accepted platform difference (spec Parity Notes). **(b)** Live data, font rendering or environment: clock, MOCK row copy, query copy, and the simulator keyboard (11" layout with no number row, pt-BR suggestions). **(c)** A real in-picker layout, token or copy difference.

| Target | iPad % | Verdict | Android | Main deviations |
|---|---|---|---|---|
| 02 Lista aberta (29:29975) | 88.91 % | Fail: (a) + screen-level residue | See 2026-12-17 table | (a) Sheet 580 × 660 at (300, 80) vs 500 × 620 at (347, 107). This accounts for almost all the red. Inside the sheet, the extra 80 pt goes to the search pill (479 vs 399 wide). (b) Clock/date, MOCK rows. Screen behind the scrim as in 01 (toolbar vs Figma header, content top-aligned). (c) Search row +4 pt (see measurements) |
| 03 Busca com resultado (29:30640) | 91.30 % (was 69.80 without keyboard) | Fail: (a) + (b) | See 2026-12-17 table | Keyboard now up, and the sheet moves up and shrinks as designed (FR-012): 580 × 356 at y 42 vs 500 × 340 at y 32. (a) The system places the sheet flush on the keyboard (0 pt gap vs 30 in Figma, bottom corners hidden). (b) The keyboard is 422 pt tall with no number row and pt-BR suggestions, vs Figma's 432 pt layout with a number row. Query "gate" → North Gate vs Figma "Hou" → Houston. (c) Clear ✕ glyph 16 vs 12 pt, and search glyph 12 vs 16 pt (see measurements) |
| 04 Sem resultados (29:30940) | 91.15 % (was 69.64) | Fail: (a) + (b) | See 2026-12-17 table | Same as 03 for the sheet and keyboard. The empty state (search icon + "No locations match your filter.") is centred in the list area as designed. (c) Empty-state icon 18 vs 24 pt |
| 04 modal, no match (29:31007, section) | Section 84.45 % · modal box 98.64 % | Advisory (aspect: 580 × 356 vs 500 × 340) | See 2026-12-17 table | Box residue is (c) icon glyph sizes (search 12 vs 16, ✕ 16 vs 12, empty icon 18 vs 24). Copy matches. The section crop now compares keyboard and scrim on both sides, which is why it is up from 75.59 % |
| 05 Seleção preservada (29:31063) | 88.88 % | Fail: (a) + screen-level residue | See 2026-12-17 table | As 02, with the ✓ on North Gate after reopen, empty search and the keyboard hidden. The ✓ is 16 × 11 pt, trailing edge 32.5 pt from the sheet edge |
| 05 modal, ✓ (29:31137, section) | Section 67.71 % (crop clipped at the screen bottom) · modal box 99.11 % | Advisory (aspect) | See 2026-12-17 table | **Row label inset fixed (T057)**: label ink at 41.5 pt from the sheet edge vs 41.0 in Figma (box 40 = 16 + 16 + 8). **Close slot fixed (T058)**: 61 pt wide, Close text right edge 29.5 pt from the sheet edge vs 30. Remaining: (c) search row 44 vs 40 pt; (b) MOCK row copy; (a) sheet height |
| 06 Localização definida (29:31385) | 95.83 % | Fail: screen-level, outside the picker | See 2026-12-17 table | Field shows "North Gate" and Set Location is enabled. (b) In-screen clock shows the location's time (8:04 vs 11:04 device time). Screen-level residue as in 01. Developer Options ✕ overlay at the left edge (not app UI) |
| Field with selection (29:31394, section) | 98.57 % | Pass | See 2026-12-17 table | 648 × 40 pt, unchanged by T059 (the 44 pt hit area adds no layout). Residue: (b) value copy and the chevron glyph |

**Measurements** (sheet-local pt, from the @2x captures; Figma from the 1× baselines):

| Item | Figma | iPad now | Δ | Class |
|---|---|---|---|---|
| Row label x offset from the sheet edge (ink; box = ink − ~1) | 41.0 (box 40) | 41.5 (box 40) | 0 | Fixed by T057 |
| Close slot width | 61 | 61 (AX frame 803–864 pt, 8 pt gap after the pill) | 0 | Fixed by T058 |
| Close text right edge to sheet edge | 30 | 29.5 | −0.5 | Font rendering (b) |
| Search row height | 40 (pill 16–56) | 44 (Close frame 16–60; pill 40 tall at 18–58) | +4 (pill +2, list +4) | (c): the Close button's 44 pt frame sets the row. Figma has Close 61 × 40 |
| List top | 64 | 68 | +4 | (c), follows the search row |
| Row height / pitch | 48 / 49 (row + 1 px divider) | 48 / 49 | 0 | Match |
| Search pill | 399 × 40 | 479 × 40 | +80 wide | (a): the sheet is 80 pt wider |
| Clear ✕ glyph (ink) | 12 × 12, centre 20.5 from pill end | 16 × 16, centre 20.2 from pill end | +4 | (c): placed right, drawn larger (design.md §5 icon 🟡 pending). Same tint #0B1118 |
| Search prefix glyph (ink) | 16 × 16 | 12 × 12 | −4 | (c): icon 🟡 pending in design.md §5 |
| Empty-state search glyph (ink) | 24 × 24 | 18 × 18 | −6 | (c): same glyph as the prefix, same 75 % ratio |
| Sheet, keyboard up | 500 × 340 at y 32, 30 pt above the keyboard | 580 × 356 at y 42, flush on the keyboard | | (a): system form-sheet keyboard avoidance |

**Not run**: 01 (not requested in this re-run; 2026-12-18 result 95.82 % stands); Android column (ios lane). **Main deviations still open** (iPad; none blocks the flow): (1) search row 44 pt tall because of the Close hit area, so the pill sits 2 pt lower and the list 4 pt lower. A 44 pt hit area with a 40 pt layout box, as T059 did for the field and ✕, would close this. (2) Magnifier glyphs drawn at 75 % of Figma (12 vs 16, 18 vs 24) and the clear ✕ at 133 % (16 vs 12), with icons still 🟡 pending in design.md §5. T057 and T058 are confirmed on device. A ≥ 98 % field or modal box does not replace the `tablet-ux-reviewer` and `parity-reviewer` reviews.

## Design conformance — android — 2026-12-18 (re-run after T068, 7187407e)

**Lane**: android · **Purpose**: T069, check that T025 difference 3 is closed (search and ✓ glyphs were about 11 dp vs Figma 16 dp) and that nothing else in the picker modal regressed · **Device**: `emulator-5554`, 2560 × 1600 px at 320 dpi (1280 × 800 dp, 2 px per dp, 16:10 = 1.60) against the 1194 × 834 Figma canvas (1.43). Every full frame is `advisory` (aspect mismatch): judge layout and glyph sizes, not the %. · **Build**: `internalDebug` @ `7187407e` (HEAD, installed by the caller, working tree clean), MOCK `http://10.0.2.2:3002/v1` (North Gate, Refinery Main Entrance; Figma rows are placeholder data, so row copy always differs) · **Captures**: fresh, landscape locked, `refinement/design-sensor/android-<slug>/android.png`; manifest `refinement/design-validation.json` · **Script**: `pixel_diff.py`, tolerance 40, threshold 98 %. Modal crops are taken from the device's `sessionLocation.picker.modal` bounds (`--region`, device px). Each modal is diffed two ways: as the section crop (Figma's 81, 15 shadow margin × 2), and tight to its own box against `baseline-modal-box.png` (the script scales 2× down to 1× by nearest neighbour). Glyph sizes are ink bounding boxes on the captures, ÷ 2, compared with the same measurement on the 1× baselines.

| Target | iPad % | Verdict | Android | Main deviations |
|---|---|---|---|---|
| 02 Lista aberta (29:31436) | Not run (android lane) | Advisory | 35.98 % · advisory (aspect) | Was 35.87 %. Scrim (kit `scrim` vs `Surface/modal-scrim`, recorded deviation) dominates the %. Modal 596 × 620 dp at y 86, centred. Search pill, Close and row inset as in the 05 modal row. Search glyph 16 × 16 dp |
| 03 Busca com resultado (29:31732) | Not run | Advisory | 62.88 % · advisory (aspect) | Was 62.62 %. The keyboard is up, and the modal moves up and shrinks as designed: 596 × 352 dp at y 48 vs 596 × 360 at y 48. The keyboard is Gboard 2× (environment). The clear ✕ appears, Close stays visible, and the result is North Gate (query "gate"; Figma shows "Hou" → Houston) |
| 04 Sem resultados (29:32009) | Not run | Advisory | 62.71 % · advisory (aspect) | Was 62.45 %. Same as 03, with the empty state centred |
| 04 modal, no match (29:32076, section) | Not run | Advisory | Section crop 81.65 % · fail (shadow margin: Figma white vs device scrim and keyboard; was 81.53 %). Modal box 99.10 % · advisory (box 596 × 352 vs 596 × 360; was 98.90 %) | **Difference 3 closed here**: search glyph 16 × 16 dp at (28, 28) from the modal edge, matching Figma; empty-state glyph 24 × 24 dp centred at x 298, matching Figma. Both are tinted #0B1118, as in Figma. The empty state sits 2.5–3.5 dp higher because the box is 8 dp shorter with this keyboard. **Remaining**: the clear ✕ glyph is 16 × 16 dp vs Figma's 12 × 12, with the same centre (491, 36) and the same #0B1118 tint |
| 05 Seleção preservada (29:32132) | Not run | Advisory | 35.97 % · advisory (aspect) | Was 35.85 %. Scrim as in 02. After reopen, the ✓ is on the picked row (North Gate), the search is empty and the keyboard is hidden. The in-screen clock shows the location's time (11:16 vs 2:16 device time): live data |
| 05 modal, ✓ (29:32202, section) | Not run | Pass (modal box) | Section crop 66.41 % · fail (the crop runs off the 800 dp screen, clipped to 1516 × 1458 px, with scrim in the shadow margin; was 66.62 %). Modal box 99.38 % · pass (was 99.36 %) | **Difference 3 closed here**: ✓ is 16 × 11 dp, right edge 32 dp from the modal edge and centred on its row, the same as Figma (#2355E7 on both). The search glyph is 16 × 16 at (28, 28). Remaining red is row copy (MOCK vs placeholder): Figma ticks row 2 (Houston), the device ticks row 1 (North Gate). Font hinting on Close and the placeholder |
| 06 Localização definida (29:32431) | Not run | Advisory | 96.03 % · advisory (aspect) | Was 95.87 %. Field shows "North Gate" and Set Location is enabled. Screen-level residue is outside the picker, as on 2026-12-17: header, Set Location placement, live clock and the Developer Options overlay |

**Glyph and layout measurements** (modal-local dp; device px ÷ 2, Figma 1× px minus the 81, 15 box offset):

| Item | Figma | Android now | T025 run (96e7a641) | Result |
|---|---|---|---|---|
| Search glyph in the search row | 16 × 16 at (28, 28) | 16 × 16 at (28, 28) | about 11 dp | **Closed** (T068) |
| ✓ on the selected row | 16 × 11, right edge 32 from the modal edge | 16 × 11, right edge 32 | about 11 dp wide | **Closed** (T068) |
| Empty-state search glyph | 24 × 24, x 286–310 | 24 × 24, x 286–310 | not measured | **Closed** (T068) |
| Glyph tints | #0B1118 (search, empty, ✕), #2355E7 (✓) | Same | | Match |
| Clear ✕ glyph | 12 × 12, centre (491, 36) | 16 × 16, centre (491, 36) | about 15 dp, 7–11 dp to the right | Position fixed, size still +4 dp. Real icon gap; iPad has the same (16 vs 12) |
| Search pill | x 16–511 (495 wide), y 16–56 (40 tall) | x 16–511, y 16–56 | 9 dp wider | Match (T064) |
| Close slot | 519–580 (61 wide), text right edge 29 from the modal edge | 519–580 (61 wide), text right edge 28.5 | about 53 wide | Match (T064); 0.5 dp is font rendering |
| Row label ink x | 41 | 41.5 | 33 | Match (T064) |
| List top / row height | 64 / 48 | 64 / 48 | | Match |
| Modal with keyboard up | 596 × 360 at y 48 | 596 × 352 at y 48 | 596 × 348 at y 52 | Environment: emulator keyboard height |

**Run note**: the first `adb shell input text` collapsed Gboard to its floating hardware-keyboard toolbar. Tapping the toolbar's keyboard key brought the full keyboard back, and "xyz" was typed with on-screen key taps, so 03 and 04 are keyboard-up captures. Rotation was locked to landscape for the run and restored afterwards (`accelerometer_rotation 1`, `user_rotation 0`).

**Verdict for T069**: difference 3 from T025 is **closed**. The search-row magnifier, the ✓ and the empty-state magnifier now draw at Figma's 16 × 16, 16 × 11 and 24 × 24 dp, in the right place and tint, and no other in-picker measurement regressed: pill, Close slot, row inset, list top and row height all match. Still open in the picker, not caused by font or data: (1) clear ✕ glyph 16 dp vs Figma 12 dp (same centre and tint); this was never part of difference 3, and iPad has the same gap. Recorded deviations that stay: the scrim colour (kit `scrim`) and the modal height with the keyboard up (keyboard height, environment). A ≥ 98 % modal box does not replace the `tablet-ux-reviewer` and `parity-reviewer` reviews.

### Re-run — android — 2026-12-18 (at 7187407e, during `/speckit-finish app`)

Emulator `emulator-5554`, 1280×800 dp, landscape, `internalDebug` at 7187407e, MOCK. Real `adb` taps.

| Check | Result | Evidence |
|---|---|---|
| T068 glyphs: search row, ✓, empty state | ✅ 16×16, 16×11, 24×24 dp (measured on the screenshot, 2 px per dp) | `fix-a3-android-picker-icons-selected.png`, `fix-a3-android-picker-icons-empty.png` |
| Reused "Choose a location and open the home screen", Refinery Main Entrance (port 3002) | ✅ typed "refinery" in the picker, tapped the row, field shows "Refinery Main Entrance", Set Location → home "Welcome to / Refinery Main Entrance / Acme Refining" | `fix-refinery-android-picked-landscape.png`, `fix-refinery-android-home-landscape.png` |
| Finding: a result after a no-match starts at the top (120-location mock, port 3003) | ❌ dragged to Site 69, typed "x" (no matches), tapped ✕: the full list came back at Site 69–70, not Site 1 | `finding-android-clear-after-nomatch-1-scrolled-landscape.png`, `finding-android-clear-after-nomatch-2-after-clear-landscape.png` |

The finding confirms the code-review prediction: `pickerScrollTarget` treats an empty previous result as a prefix of
every list, so the first rows after "No matches" count as an appended page. Not checked on the iPad (code reading says
its list is rebuilt at the top). Environment restored: base URL 3002, rotation 1/0, the 3003 mock stopped.
| Re-check after T070 (working tree on 7187407e): a result after a no-match starts at the top | ✅ dragged to Site 70, typed "x", tapped ✕: the list starts at Site 1 | `fix-a4-android-clear-after-nomatch-top-landscape.png` |
