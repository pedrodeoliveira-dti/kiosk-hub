# Quickstart — verify ADO-429062

## Prerequisites

- **No external prerequisite.** The catch-up regeneration of the generated services is done in this branch, as its own commit before the `LocationSummary` one (research R2).
- Kiosk Mockoon from the work item branch (`../empower-hub/repos/Mockoon`, `feature/ADO-429062-local-time-home-buttons-set-location`):
  `npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002`. Android emulator `http://10.0.2.2:3002/v1`; iPad simulator `http://localhost:3002/v1`. The deployed dev mock follows Mockoon `master`, so it doesn't have this change until merge.
- An Android tablet AVD and an iPad simulator (`create-emulator`), both in **landscape**: the app is never used in portrait (user, 2026-12-21), so there is no portrait evidence. Variants: Android `internalDebug`, iOS `Debug`, both on MOCK.
- Note each device's time zone in the evidence. To prove the "other zone", set the device to a zone that differs from the location's (e.g. São Paulo, or Central for Refinery's Pacific).
- Network inspector (`docs/network-inspector.md` in the app repo) for SC-004.

## Commands (the agent runs them; real output only, `Not run` with the reason otherwise)

**mockoon** (from the Mockoon root):
```bash
python3 -m json.tool mockoon-configs/kiosk/vms-kiosk.json > /dev/null
node scripts/merge-configs.js --input ./mockoon-configs --output <scratchpad>/merged.json
diff specs/VMS-Kiosk/VmsKiosk_v1.yaml mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml
npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002
curl -s localhost:3002/v1/locations -H 'X-ISN-Account: <lever value from docs/kiosk-levers.md>'      # 3 items with setup
curl -s localhost:3002/v1/locations/11111111-0000-4000-8000-000000000003 -H '…'                       # 200, zone "UTC"
curl -s localhost:3002/v1/locations/11111111-0000-4000-8000-000000000009 -H '…'                       # 404 unchanged
```

**shared** (from the app root):
```bash
python3 shared/src/commonMain/kotlin/com/isn/vms/kiosk/services/codegen/generate_services.py --spec <Mockoon>/specs/VMS-Kiosk/VmsKiosk_v1.yaml
python3 shared/src/commonMain/kotlin/com/isn/vms/kiosk/services/codegen/generate_services.py --spec <…> --check
./gradlew :shared:allTests
./gradlew ktlintCheck detekt --continue
./gradlew :composeApp:assembleInternalDebug
./gradlew :shared:linkDebugFrameworkIosSimulatorArm64
./gradlew :composeApp:koverVerifyMain :shared:koverVerifyMain --continue
```
The generator needs PyYAML; macOS's Ruby fallback can't parse the spec. A venv in the scratchpad works.

**android**: `./gradlew :composeApp:testInternalDebugUnitTest :composeApp:assembleInternalDebug` and `./gradlew ktlintCheck detekt --continue`.

**ios**: `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64`, then the iOS app build exactly as the repo's `pre-flight-check` step 5 writes it (from `iosApp/`), then `cd iosApp && swiftlint lint`.

**Pre-PR**: the repo's `pre-flight-check` plus `:composeApp:testInternalDebugUnitTest`.

## Targeted checks

| Check | Maps to |
|---|---|
| Shared formatter returns "9:18 AM" / "Tuesday, April 19" for a fixed instant; "12:05 PM", "12:00 AM" edge hours; same text with a pt-BR or de-DE default locale | FR-003, SC-002 |
| Clock at a fixed instant in Central and Pacific; across the March and November daylight saving instants | FR-001, SC-001 |
| Unknown zone ("UTC", "", a VMS label) → device zone, one log per location id, none per tick | FR-005a |
| Location select before a pick → device zone | FR-002 |
| `LocationSummary.toKioskLocation()` with every field, and with the four optional fields missing (STG shape) | FR-008a, R1 |
| Set Location: `FakeLocationsApiService.getLocation` never called; `session.location` equals the listed location; `PopTo(Home)`; a second tap is ignored | FR-008, SC-004 |
| Restart re-check still calls `getLocation` and still drops a 404 | spec Assumptions |
| Home tiles: four, in order, at North Gate (badging off) and Refinery | FR-010, FR-013, SC-005 |
| `SessionHomeState` has no account name | FR-009 |
| Register Details visit time unchanged at North Gate and Harbor Office | R5 regression guard |

## Evidence Matrix

High-risk triggers: BFF contract and Mockoon lever change; shared infrastructure (`KioskSession` input, design kit); contractor identity and QuickCheck (ISN Contractor now reachable at badging-off locations); a service regeneration that touches the contractor and check-out models (R2).

| # | Acceptance scenario / risk | Lane | Evidence type | How to run | Pass signal | Who runs |
|---|---|---|---|---|---|---|
| 1 | US1 S2: clock shows the location's local time | shared | automated test | clock tests, Central and Pacific at fixed instants | time matches the zone | agent |
| 2 | US1 S2: Home clock on device | android, ios | tablet smoke | device in São Paulo (or Central); Set Location "Refinery Main Entrance" (landscape) | Home time = Pacific local time to the minute, on both tablets | agent |
| 3 | US1 S2: daylight saving | shared | automated test | instants just before and after the US transitions | hour shifts at the boundary | agent |
| 4 | US1 S3: 24 h / day-first region | shared + android, ios | automated test + tablet smoke | formatter test under other locales; device region pt-BR with 24 h on | "h:mm AM/PM" and "Weekday, Month d", identical on both tablets | agent |
| 5 | US1 S4: no zone label | android, ios | tablet smoke + design-sensor | Home and Location select (landscape) | no "· CST" / "· UTC" | agent |
| 6 | US1 S5 / FR-005a: unresolved zone | shared + android, ios | automated test + tablet smoke | Set Location "Harbor Office" (`…0003`) | Home shows the device time; logcat / Xcode console shows one `[Clock] Location zone unresolved` line with zone and id only, no location name | agent |
| 7 | US1 S1: Location select before a pick | android, ios | tablet smoke | open Location select | device time, fixed format | agent |
| 8 | US2 S1–S2, FR-012/015: welcome and column | android, ios | tablet smoke + design-sensor | Home at North Gate (landscape); targets `1:19148`, `1:19158`, `1:19155`, `1:19151` | no account name; 4 text buttons 500 × 64, 32 apart, centred; iPad diff ≥ 98 % on `1:19158` | agent |
| 9 | US2 S3, FR-014: each button opens its flow | android, ios | tablet smoke | tap each button, then Back | Register a New Visit / Check In / contractor scan / Check Out | agent |
| 10 | US3 S1: ISN Contractor at a badging-off location (**contractor high-risk**) | shared + android, ios | automated test + tablet smoke | North Gate → ISN Contractor → scan → QuickCheck path with the contractor levers in `docs/kiosk-levers.md` | button shown 3rd; scan opens; QuickCheck follows the location's setting with no crash; unhappy path: scan lookup `+mock-server-error` shows the flow's usual error | agent |
| 11 | US4 S1: Set Location disabled until a pick | android, ios | tablet smoke + design-sensor | targets `1:19120`, `1:19145` | disabled, then enabled after a pick; bottom right | agent |
| 12 | US4 S2 / SC-004: no detail request | shared + android, ios | automated test + tablet smoke | network inspector open; pick North Gate; Set Location | no `GET /locations/{id}` before Home appears | agent |
| 13 | US4 S3: one Set Location on iPad | ios | tablet smoke + automated (`SessionLocationViewTests`) | Location select (landscape) | no navigation-bar Set Location | agent |
| 14 | Restart re-check (unchanged) | shared + android, ios | automated (`SessionShellKeeperTest`) + tablet smoke | set Harbor Office; force stop; sign in | Home for Harbor Office, not dropped (detail `…0003` exists) | agent |
| 15 | Location removed after the list loaded | shared | automated test + Mockoon-backed check | temporary edit: drop `…0003`'s detail rule (record it, restore with `git restore`); set it; restart | Home opens at Set Location; after the restart "Invalid location" and Location select | agent |
| 16 | List load failure / offline (unchanged) | android, ios | Mockoon-backed check | `+mock-server-error`; airplane mode | "Some data may have failed to load…" + Refresh Page | agent |
| 17 | 401 on the list (session high-risk) | android, ios | Mockoon-backed check | `X-ISN-Account` lever `unknown` | central handling, no Location select toast | agent |
| 18 | Installed build vs new mock (contract additive) | mockoon | Mockoon-backed check | install the current `native` build against the branch mock; Set Location | the old build still calls the detail and opens Home; the list still decodes | agent |
| 19 | New app vs list without setup (STG shape) | shared | automated test | decode a sample list item with only the four required fields | decodes; Home opens; `visitorTypes` empty | agent |
| 20 | Mock mirrors the contract | mockoon | Mockoon-backed check | the commands above, plus every list item checked against `LocationSummary` | gates 1–6 pass | agent |
| 21 | Kit change keeps the other buttons | android, ios | tablet smoke | kit demo (`KitDemoButtons`), Check Out success, any `OutlinedWide` caller | existing variants unchanged (before/after captures, design-system §5) | agent |
| 22 | STG end to end | android, ios | not automatable | — | needs the BFF or proxy with setup and real zones (External Dependencies) | — |
| 23 | Contractor and Check Out unchanged after the catch-up regeneration | shared, android, ios | automated test + tablet smoke | the existing contractor identity, gate and check-out test classes, untouched; on a tablet, an ISN Contractor lookup and a Check Out against the default Mockoon | tests pass without edits; both flows give the same outcomes and screens as before; no new field is read or shown | agent |

Timers are not involved: Location select and Home aren't watched by the inactivity timer, so `+mock-fast-timers` is not needed.
