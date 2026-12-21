# Plan: ADO-429062 Show the location's local time, fix the Home buttons layout and simplify Set Location

**Approval Status**: Approved
**Approved By**: Wagner Duarte
**Approved At**: 2026-12-21
**Approval Notes**:
- 2026-12-21 — Approved in chat: "Plan phase aproved". Covers this plan as it stands, landscape-only update included. `/speckit-checklist` was not run.
- 2026-12-18 — Confirmed by the user in `/speckit-plan`, before the plan was written:
  - **UI kit seam** (T5/T7): "Extend KioskButton". The kit gains a secondary filled tone, a 64-tall outline look, a token and a dimension (R7).
  - **Contract**: the new list fields are "Optional", an additive change (R1).
  - **Mockoon**: "Create branch + 3rd location". Branch created from `origin/master` `269ee14`; location `…0003` with zone "UTC" (R9).
  - **Generated services** (T2 seam): "Separate catch-up first". A separate work item regenerates from the current contract; this work item's list mapping waits for it (R2). **Superseded 2026-12-21, see the next-but-one note.**
- 2026-12-21 — User decision, reverses the "Separate catch-up first" choice (R2): "This work item does not need to be created. Lets do it here". The catch-up regeneration is done in this work item, in the `shared` lane, as the first of two commits: regenerate from the Mockoon `master` spec, then from this branch's spec (the `LocationSummary` change only). Adopting the new check-out and contractor fields (`ContractorCompany.isBlocked` and `isSubscriptionExpired`, `postCheckOuts`, the new error codes) stays out of scope; behaviour of those flows does not change. Measured before the decision (scratch copy, generator output against `master` `222bf43`): 14 generated files change beyond the header hash, nothing is removed, `ContractorSearchResult.company` changes type from `Company` to `ContractorCompany`. The PR must say it includes a service regeneration that touches contractor and check-out models. Re-approved in chat ("yes"); no Phase 0 work item and no rebase wait.
- 2026-12-21 — User decision: the app is always used in landscape, never in portrait. Portrait layouts, previews and evidence were removed from this plan. This deviates from hub constitution §12 (see Complexity Tracking). The plan was Pending, so the status is unchanged.
- 2026-12-21 — `/speckit-analyze` wording fix (F2): the android lane updates `SessionLocationFailureToastTest` instead of removing it, as tasks T058 does. Not material; status unchanged.
- No dependency or lockfile change. No breaking contract change. `KioskSession`'s API, navigation tables and DevOptions are untouched.

**Work Item**: [ADO-429062](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429062) · **Lanes**: mockoon, shared, android, ios · **Branch**: `feature/ADO-429062-local-time-home-buttons-set-location`
**Spec**: [../description/spec.md](../description/spec.md) · **Design**: [design.md](design.md) · **Date**: 2026-12-18
**Profiles**: `constitution/kmp/kmp-speckit-profile.md` · `constitution/mockoon/mockoon-speckit-profile.md`

## Summary

Both tablets will show the site's local time, worked out from the location's real zone and formatted once in `shared` as "9:18 AM" / "Tuesday, April 19". There is no zone label, and the clock falls back to the tablet's own time (with one error log) when the zone can't be resolved.

Home becomes the CheckPoint App Figma column of four text buttons, with ISN Contractor always shown and no account name. The kiosk kit's `KioskButton` gains the dark-grey filled and 64-tall outline looks it lacks.

Set Location takes the picked location's full setup from the location list, so it opens Home with no server call. The iPad keeps a single Set Location at the bottom right. For this, the kiosk contract and Mockoon add the setup to each list item as optional fields (additive), with real zones and a third location whose zone ("UTC") the app can't resolve.

The app's generated services are four contract commits stale. This work item **regenerates them in two commits** before the list mapping is built: first from the Mockoon `master` spec (the catch-up, no behaviour change), then from this branch's spec (the `LocationSummary` change). Research R2.

## Technical Context

**Repos and lanes**: VMS.Kiosk.Mobile: `shared`, `android`, `ios` · Mockoon (`../empower-hub/repos/Mockoon`): `mockoon` (`workspace.config.json`)
**Platforms**: Android tablets (smallest width ≥ 600 dp) and iPad (hub constitution §12)
**Languages and frameworks**: Kotlin Multiplatform (MVI `BaseViewModel`, Koin, Ktor, kotlinx-serialization, kotlinx-datetime **0.7.1** `gradle/libs.versions.toml:54`), Compose, SwiftUI via SKIE (kmp profile `## Architecture and layer order`); Mockoon JSON and OpenAPI 3.1 (mockoon profile)
**Packages / folders touched**: `shared/…/services/` (regenerated only), `shared/…/session/location/`, `shared/…/session/home/`, `shared/…/ui/design/`; `composeApp/…/ui/session/{location,home}/`, `composeApp/…/ui/kit/core/controls/`; `iosApp/iosApp/Screens/Session/{Location,Home}/`, `iosApp/iosApp/DesignSystem/`; Mockoon `specs/VMS-Kiosk/`, `mockoon-configs/kiosk/`, `docs/kiosk-levers.md`
**Dependencies touched**: none. PyYAML is needed to run the generator locally (scratchpad venv); it is not a project dependency.
**Testing**: `kotlin.test` in `shared/src/commonTest`, `composeApp/src/test`, Swift tests in `iosApp/iosAppTests`; commands in [quickstart.md](quickstart.md) (kmp and mockoon profiles `## Build, lint and test`); the agent runs them
**Constraints**: tablet only, **landscape only**, never portrait (user, 2026-12-21; deviates from hub §12, see Complexity Tracking); installed builds keep calling `GET /locations/{id}`; English only today; no timers involved

## Rules Check

*Before design, and again after the Phase 1 design.*

| Rule | Source | Status | How this plan complies |
|---|---|---|---|
| kmp 1–2: lint and tests pass | kmp `## Quality gates` | ✅ | Commands in quickstart; tests before code in tasks |
| kmp 3: coverage gate | kmp | ✅ | New mapper, formatter and log paths get `commonTest` coverage |
| kmp 4: Android builds and iOS links for any `shared` change | kmp | ✅ | Both in every shared phase's validation |
| kmp 5: folder scheme, one declaration per file | kmp | ✅ | New files stay under `session/location/`, `session/home/` and the kit folders |
| kmp 6: MVI (`@Serializable`, `AgentContracts.kt`, `startTimer`) | kmp | ✅ | No new ViewModel or timer; State changes stay serializable |
| kmp 7: telemetry on the dispatch seam | kmp | ✅ | Actions unchanged; one `SharedLogger.error` for a data problem, not an MVI log (R6) |
| kmp 8: analytics within Firebase limits | kmp | ✅ | No new event |
| kmp 9: `@Redacted`, never-log list | kmp, hub §7 | ✅ | Option `name` stays @Redacted; the log carries zone name and location id only |
| kmp 10: generated services never hand-edited | kmp, hub §7 | ✅ | Regenerated by script after the catch-up (R2) |
| kmp 11: strings, same keys on both platforms | kmp | ✅ | No new strings; removals on both (design.md §7) |
| kmp 12: tokens and components; `design-system.md` updated | kmp | ✅ | Kit extended (R7), new token and dimension documented; raw-hex flags listed in the PR |
| kmp 13: feature-flag docs | kmp | ✅ | No flag |
| kmp 14: no dependency or lockfile change | kmp | ✅ | None |
| kmp 15: tablet rules | kmp, hub §12 | ⚠️ justified | Window-size layout in landscape, column capped at 500, touch targets 64 high, no phone layouts. **Portrait not supported** (user, 2026-12-21; Complexity Tracking) |
| kmp 16: no secrets, `project.pbxproj` or pipelines | kmp | ✅ | Synchronized groups; no pipeline change |
| mockoon 1–3: valid JSON, merge, CLI starts | mockoon `## Quality gates` | ✅ | quickstart commands |
| mockoon 4: the mock answers only contract shapes | mockoon, hub §7/§9 | ✅ | Contract updated first; every list item matches `LocationSummary` |
| mockoon 5: additive or breaking; contract copy in sync | mockoon | ✅ | Additive; copy byte-identical |
| mockoon 6: new lever documented | mockoon | ✅ | `…0003` in `docs/kiosk-levers.md` |
| mockoon 7: nothing outside the kiosk scope | mockoon | ✅ | `kiosk-qa/` untouched |
| Never-log list and telemetry seam | hub §7, app `AGENTS.md` | ✅ | As kmp 7 and 9 |
| Contract additive, consumers, installed builds | hub §7, §9 | ✅ | [contracts/locations-list.md](contracts/locations-list.md) |
| Security and privacy on an unattended shared device | hub §10 | ✅ | Account name leaves Home; no new PII, storage or log of names. The snapshot holds the same `KioskLocation` shape |
| One UI lane per session; Swift call sites in the ios lane | hub §11 | ✅ | android and ios in separate sessions; `SessionLocationOption` / `SessionHomeState` call-site fixes listed under ios |
| Tablet rules | hub §12, tablet-guidelines | ⚠️ justified | Tablet & Kiosk below; evidence on both tablets in landscape only, none in portrait (Complexity Tracking) |
| Timers from the session policy; no invented limits | hub §5, ADR-0001 | ✅ | No timer; no invented number (500 / 64 / 32 are Figma measurements) |
| ADRs on the area | `constitution/hub/adr/` | ⚠️ justified | ADR-0002 (orientation) is Proposed; per the user (2026-12-21) this work item follows its option A, landscape only (Risks) |
| Product code never references the hub | hub §4 | ✅ | No hub paths in product code or repo docs |

**Post-design re-check**: ✅ still passes. The design added the kit extension (confirmed), the shared clock text and the third mock location; none breaks a rule. Re-checked 2026-12-21 after the landscape-only decision: the two tablet rows became ⚠️ justified (Complexity Tracking).

## Project Structure

### Work item artifacts

```text
specs/pbis/PI17-S1/ADO-429062-local-time-home-buttons-set-location/refinement/
├── plan.md                 # this file
├── design.md               # /speckit-design, 2026-12-18
├── screenshots/            # 9 Figma baselines (1×)
├── research.md             # current state, drift, R1–R10
├── data-model.md           # listed location, option, clock, tiles, transitions
├── contracts/
│   ├── locations-list.md          # BFF contract + Mockoon
│   └── session-location-home.md   # shared State / Action / Effect, test tags, kit
├── quickstart.md           # commands, targeted checks, Evidence Matrix
└── checklists/requirements.md
```

### Source files (per lane)

`S` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk`, `T` = `shared/src/commonTest/kotlin/com/isn/vms/kiosk`, `A` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui`, `I` = `iosApp/iosApp`. File names marked *new* are proposals; tasks fix them.

```text
mockoon  specs/VMS-Kiosk/VmsKiosk_v1.yaml                              # modified — LocationSummary optional setup; GET /locations text; examples (zones, …0003)
mockoon  mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml           # modified — byte copy of the spec
mockoon  mockoon-configs/kiosk/vms-kiosk.json                          # modified — list 200 default (3 items + setup); detail zones; new …0003 rule
mockoon  docs/kiosk-levers.md                                          # modified — …0003 row; zones

shared   S/services/**  (+ T/services/**)                              # regenerated — LocationSummary + samples/fakes/tests; never by hand (after R2)
shared   S/session/location/LocationSummaryMapper.kt                   # new — LocationSummary.toKioskLocation() with defaults
shared   S/session/location/LocationConfigurationMapper.kt             # modified — share the private helpers
shared   S/session/location/SessionLocationOption.kt                   # modified — carries KioskLocation
shared   S/session/location/SessionLocationViewModel.kt                # modified — sync Set Location; no getLocation; Set Location no longer posts SetLocationFailed (the re-check rejection still does, :40)
shared   S/session/location/SessionLocationTestTags.kt                 # modified — SET_LOCATION_TOOLBAR removed
shared   S/session/home/SessionHomeClock.kt                            # modified — device-zone fallback for display; fixed-offset path kept for RegisterVisitTime
shared   S/session/home/SessionClockText.kt                            # new — shared 12-hour time and date text (kotlinx-datetime format DSL)
shared   S/session/home/SessionHomeViewModel.kt                        # modified — clock text, unresolved-zone log, no companyName
shared   S/session/home/SessionHomeState.kt                            # modified — companyName removed, clock text
shared   S/session/home/SessionHomeTile.kt                             # modified — ISN Contractor always shown
shared   S/session/home/SessionHomeTestTags.kt                         # modified — COMPANY_NAME removed
shared   S/ui/design/KioskColors.kt, KioskDimens.kt                    # modified — surfaceButtonSecondaryBold, bordersButtonPrimary, 500 width (kit seam)
shared   S/designsystem/tokens/SemanticColors.kt                       # modified — bordersButtonPrimary (after confirming it in Odyssey)
shared   T/session/location/*, T/session/home/*                        # modified/new — tests per quickstart
shared   docs/plans/kiosk-native-rewrite/acceptance/home-and-chrome.feature, location.feature   # modified — @D34 rewritten; new scenarios
shared   docs/design-system.md                                         # modified — kit registry row, new token

android  A/kit/core/controls/KioskButton.kt (+ KitDemoButtons.kt)      # modified — secondary tone, 64-tall outline (kit seam)
android  A/designsystem/tokens/SemanticColors.kt                       # modified — bordersButtonPrimary
android  A/session/home/SessionHomeScreen.kt                           # modified — Figma stack and spacing
android  A/session/home/components/SessionHomeActions.kt, SessionHomeTiles.kt   # modified/removed — one centred column of KioskButton
android  A/session/home/components/SessionHomeWelcome.kt               # modified — no account name
android  A/session/home/components/SessionHomeClockBlock.kt, A/session/home/SessionHomeClockFormat.kt   # modified/removed — show the shared text
android  A/session/location/SessionLocationScreen.kt                   # modified — Set Location bottom right
android  A/session/location/RememberSessionLocationClock.kt, SessionLocationClockFormat.kt, SessionLocationClockText.kt, components/SessionLocationClock.kt   # modified/removed — shared text
android  A/session/location/SessionLocationLoader.kt                   # modified — loader only for the list load
android  A/session/location/SessionLocationFailureToast.kt             # modified — keeps "Invalid location" (re-check); the Failed toast and Try again go
android  composeApp/src/main/res/values/strings_session_home.xml, strings_session_location.xml   # modified — dead keys removed
android  composeApp/src/test/kotlin/…                                  # modified — clock-format, toast and controls tests

ios      I/DesignSystem/Core/Controls/KioskButton.swift, KioskButtonVariant.swift, KioskButtonStyle.swift (+ Demo/KitDemoButtons.swift)   # modified — same kit API as Android
ios      I/DesignSystem/Tokens/SemanticColors.swift                    # modified — bordersButtonPrimary
ios      I/Screens/Session/Home/SessionHomeView.swift, Views/SessionHomeTilesView.swift, SessionHomeTile+Copy.swift   # modified — column, no icons
ios      I/Screens/Session/Home/Views/SessionHomeWelcomeView.swift     # modified — no account name
ios      I/Screens/Session/Home/SessionHomeClock+Format.swift, Views/SessionHomeClockView.swift   # modified/removed — shared text
ios      I/Screens/Session/Location/Views/SessionLocationToolbar.swift # modified — no Set Location item
ios      I/Screens/Session/Location/Views/SessionLocationForm.swift, SessionLocationView.swift   # modified — Set Location bottom right; no toast retry
ios      I/Screens/Session/Location/Views/SessionLocationClockView.swift # modified — shared text
ios      I/Screens/Session/Location/SessionLocationFailureToast.swift  # modified — keeps "Invalid location"; the Failed toast and Try again go
ios      I/Resources/Strings/SessionHome.xcstrings, SessionLocation.xcstrings   # modified — dead keys removed
ios      iosApp/iosAppTests/…                                          # modified — SessionHomeViewTests, SessionLocationViewTests
```

## Branches

| Repo | Branch | Base | Status |
|---|---|---|---|
| VMS.Kiosk.Mobile | `feature/ADO-429062-local-time-home-buttons-set-location` | `origin/native` | created by /speckit-specify; no rebase wait, the catch-up regeneration is in this branch (R2) |
| Mockoon | `feature/ADO-429062-local-time-home-buttons-set-location` | `origin/master` (`269ee14`) | created 2026-12-18 by /speckit-plan, after the user's confirmation |
| kiosk-hub | `feature/ADO-429062-local-time-home-buttons-set-location` | `origin/main` | created by /speckit-specify |

## Lane Plans

### mockoon

- **Contract** `specs/VMS-Kiosk/VmsKiosk_v1.yaml` (additive):
  - `LocationSummary` gains optional `visitorArrivalInstructions`, `visitorTypes`, `contractorBadging` and `automaticCheckout`, with the same schemas `LocationConfiguration` uses;
  - the `GET /locations` description is rewritten;
  - examples: North Gate Central (12, CST, -360), Refinery Pacific (7, PST, -480), new Harbor Office `…0003` ("UTC", 0) in the list and in a new detail example. The example key `LocationsTwo` is kept.
- **Copy**: `mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` byte-identical.
- **Mock** `vms-kiosk.json`: list default response with three items, each carrying the same setup as its detail; detail zones updated; a new detail response for `…0003` with fresh UUIDs.
- **Levers**: `docs/kiosk-levers.md` row for `…0003` and the zones.
- Delivers FR-005, FR-005a (lever), FR-008a, and the spec's Contract Impact levers.

### shared

Two phases: 2a needs nothing, 2b starts with the two regenerations (R2).

**Phase 2a, can start now:**
- Clock (R5, R6): device-zone fallback for display; a new shared clock text; the unresolved-zone log once per location id.
- Home (R4): ISN Contractor always shown; `companyName` and `COMPANY_NAME` removed.
- `SET_LOCATION_TOOLBAR` removed.
- Kit shared values (R7): `KioskColors.surfaceButtonSecondaryBold`, `bordersButtonPrimary`, the `KioskDimens` 500 width.
- Tests first: formatter, DST, fallback and log, tiles.
- `RegisterVisitTime` keeps the fixed-offset path, with a regression test.

**Phase 2b, starts now (no external prerequisite):**
- Catch-up: regenerate services from the Mockoon `master` spec (`generate_services.py`, then `--check`) and commit it alone. Expected: no removed type or endpoint, `ContractorSearchResult.company` becomes `ContractorCompany`; hand-written code reads only `company.id` and `company.name`. No adoption of the new fields.
- Then regenerate from the Mockoon branch spec (`generate_services.py`, then `--check`): the `LocationSummary` diff only.
- `LocationSummary.toKioskLocation()` with defaults (data-model.md).
- `SessionLocationOption` carries `KioskLocation`.
- Synchronous Set Location; Set Location no longer posts `SetLocationFailed` (the re-check rejection keeps posting `InvalidLocation`).
- Tests: no `getLocation` at Set Location; the re-check still uses it; STG-shape decode.

**Repo docs**: acceptance features (R10) and `docs/design-system.md` (R7).

Seams: `services/` (regenerated only) and the UI kit, both confirmed; `KioskSession` is used through its existing `setLocation`. No `NavTarget` change, no `AgentContracts.kt` change (no new ViewModel), no new analytics.

### android

Kit (one session, `shared+android` possible for 2a):
- `KioskButton` secondary tone and the 64-tall outline (R7), plus kit demo previews;
- `bordersButtonPrimary` token.

Home:
- the Figma stack (design.md §1);
- one centred column of four `KioskButton`s, max 500, 32 apart;
- no icons and no account name;
- the clock shows the shared text, with no zone label.

Location select:
- Set Location bottom right;
- no Set Location loader; the "could not be set" toast and Try again go ("Invalid location" stays for the re-check);
- the clock shows the shared text.

Also: remove dead strings (design.md §7); previews at tablet size in landscape (`generate-previews`); `SessionHomeClockFormatTest` and `SessionLocationClockFormatTest` reworked or removed; `SessionLocationFailureToastTest` updated (the `Failed` case gives no toast; "Invalid location" keeps its toast). Implements design.md §1–§4, §7, §8.

### ios

Kit (separate session from android):
- the same `KioskButton` API as Android (`KioskButtonVariant.swift`, `KioskButton.swift`);
- `bordersButtonPrimary` in `SemanticColors.swift`.

Home: column view replacing the tile row; no icons and no account name; the clock reads the shared text.

Location select:
- remove the `.confirmationAction` Set Location;
- Set Location bottom right;
- remove the "could not be set" toast and its Try again ("Invalid location" stays);
- the clock reads the shared text.

Also:
- **Swift call sites** broken by `shared`: `SessionLocationOption` fields, `SessionHomeState.companyName`, the clock type.
- Dead strings removed from the String Catalogs; previews in landscape.
- `SessionHomeViewTests` and `SessionLocationViewTests` updated (one Set Location tag).
- No `project.pbxproj` edits.

## Tablet & Kiosk

- **Orientation**: landscape only; the app is never used in portrait (user, 2026-12-21). Layouts follow the landscape window size: the Home column stays centred and capped at 500, the clock top left, Set Location at the bottom right (design.md §1). No portrait layout, preview or evidence. Evidence on both tablets in landscape (quickstart rows 2, 5, 8, 11, 13).
- **Keyboard**: unchanged; only the filter field opens it.
- **Idle / timeout**: Location select and Home are unwatched; nothing changes, no timer is added.
- **Visitor data**: none on these screens. Removing the account name reduces what an unattended Home shows. The unresolved-zone log carries no name.
- **Camera / scanner**: not touched here. ISN Contractor now opens the existing scan at every location (quickstart row 10).

## Contract & Mock

`GET /locations`: **additive**. `LocationSummary` gains four optional setup fields; the examples get real zones and a third location. `GET /locations/{id}` is unchanged (new example `…0003`). Installed builds ignore the new keys and keep using the detail. The real BFF and the STG proxy must send the setup and a Windows zone id later (External Dependencies). Full before → after, levers and consumers: [contracts/locations-list.md](contracts/locations-list.md).

## Observability

- One `SharedLogger.error("[Clock] Location zone unresolved: zone=<name> location=<id>")` per location id when the zone doesn't resolve (R6). It reaches production logs and a crash breadcrumb, with no name or visitor data.
- Telemetry classification is unchanged (`SetLocationTapped` Breadcrumb, `QueryChanged` None). The `SetLocationFailed` effect stays for the re-check rejection only.
- No analytics event, so no `analyticsCatalogSamples` change.

## Feature Flags

None.

## Validation

- Per-lane commands, the repo's `pre-flight-check` and `:composeApp:testInternalDebugUnitTest`: [quickstart.md](quickstart.md).
- Devices: Android tablet AVD and iPad simulator (`docs/engineering/tablet-guidelines.md` §2), landscape only, same step and mock data.
- Design-sensor targets: `1:19148`, `1:19151`, `1:19155`, `1:19158`, `1:19111`, `1:19120`, `1:19136`, `1:19145`. The crops are the reliable ones; full frames carry sample text.
- Levers: `…0001`, `…0002`, `…0003`, `+mock-nolocations`, `+mock-server-error`, the `X-ISN-Account` 401 lever.
- High-risk flows: the Evidence Matrix in quickstart.md (22 rows, incl. contractor, 401, offline, installed build).

## Order

| Phase | Lane | What | Requirements |
|---|---|---|---|
| 0 | shared (this work item, first commit of 2b) | Catch-up regeneration of `S/services/` from the Mockoon `master` spec; no behaviour change | prerequisite of FR-008, FR-008a |
| 1 | mockoon | Contract (additive), copy, mock list + detail zones + `…0003`, levers doc | FR-005, FR-005a, FR-008a |
| 2a | shared | Clock zone and fallback, shared clock text, log; ISN Contractor always; no account name; kit values; tests | FR-001–FR-005a, FR-009, FR-013, SC-001–SC-003 |
| 2b | shared | Regenerate from the branch spec (after 0 and 1); list mapper; sync Set Location; tests; acceptance features; design-system doc | FR-006–FR-008a, SC-004 |
| 3 | android (session A) | Kit buttons; Home column; clock text; Set Location placement; strings; previews | FR-003, FR-004, FR-006, FR-010–FR-015, SC-002, SC-003, SC-005 |
| 3 | ios (session B) | Kit buttons; Home column; clock text; single Set Location; Swift call sites; strings; previews | FR-003, FR-004, FR-006, FR-010–FR-015, SC-002–SC-005 |

Phases 1 and 2a can run in parallel now. Phase 3 can begin on the 2a surface, but its Location select work needs 2b.

## External Dependencies

| Who | What it needs | Why | Work item |
|---|---|---|---|
| Kiosk BFF team | `GET /locations` returns each location's setup; `timeZone.name` sent as the Windows zone id the contract defines, mapped from VMS's `timeZoneId` / `ianaIdentifier` (VMS `name` is a display label) | Without it, real environments show the tablet's time and the flows after Home lack the setup | to create |
| STG dev proxy owner (app branch `chore/stg-apis-temporary-proxy`, dev tool) | Optionally pass the setup through and map zones like the BFF | Lets STG exercise the change before the BFF | optional; no work item needed |

## Risks

| Risk / open question | Impact | Mitigation or owner |
|---|---|---|
| The catch-up regeneration changes check-out or contractor behaviour (R2, decided 2026-12-21 to do it here) | Both are high-risk flows this work item doesn't specify | Two separate commits (catch-up, then `LocationSummary`); no adoption of the new fields, so hand-written code is unchanged except a compile fix if one is needed (reported); the existing contractor and check-out tests plus the Android and iOS builds must pass; one smoke-test row for both flows; the PR says so |
| The BFF sends VMS display labels (or IANA ids) in `timeZone.name` | Every real location falls back to device time | BFF work item states the Windows id; FR-005a logs make it visible. A contract change to send IANA would be a later decision (possible ADR) |
| VMS zone id 9 is `America/Chihuahua`; the app maps "Mountain Standard Time (Mexico)" to `America/Mazatlan` | Possible hour difference for Chihuahua sites in some periods | Flag to the BFF work item; app list unchanged (spec FR-005) |
| Register Details' visit time still uses the fixed offset + abbreviation (`RegisterVisitTime.kt:18-24`) | On STG it shows "UTC"-based times; differs from the Home rule | Out of scope; propose a follow-up work item to PO |
| On STG, the list lacks the setup until the proxy or BFF changes | The flows after Home have no visitor types or badging config on STG | Accepted in the spec (Assumptions); verify on Mockoon |
| ISN Contractor is now reachable at badging-off locations | The contractor flow at such sites was never exercised natively | Evidence Matrix row 10; QA plan covers QuickCheck |
| Kit change (T5/T7 seam) affects other buttons | Visual regressions elsewhere | Additive API; before/after captures (row 21); design review |
| Design flags: raw hex values and the near-white ISN Contractor border | Small visual differences | Listed in design.md §2; design confirms at Design Review |
| A third mock location may break scripts that expect two (Appium, QA) | Flaky QA runs | Search the repo's Appium suite during tasks; `kiosk-qa` mock untouched |
| Landscape only deviates from hub §12; ADR-0002 is still Proposed, and iPadOS 26 / Android 16 may ignore an app's orientation lock on large screens | If a tablet does rotate, these screens are untested in portrait. `/speckit-finish`'s tablet reviewer still expects portrait evidence | Tablets kept in landscape outside the app (fixed stand, MDM or Guided Access). The deviation is recorded here so Gate 3 reviews against it. ADR-0002 acceptance (native lead + design) and the hub rule update are separate from this work item |
| ADO-429062's description still says "in landscape and portrait" | The work item and the spec disagree | PO updates the work item (spec Clarification 2026-12-21) |
| Spec Open Questions | — | None remain |

Status per `docs/product/features/location-and-home.md`: drift found (research.md → Drift). The feature doc is refreshed after the change merges.

## Complexity Tracking

| Deviation | Why needed | Simpler alternative rejected because |
|---|---|---|
| No portrait layout, preview or evidence for Location select and Home (hub constitution §12 "portrait must fill", kmp quality gate 15, `docs/engineering/tablet-guidelines.md`) | User decision, 2026-12-21: the app is always used in landscape, never in portrait | Following §12 would mean building, previewing and testing layouts that are never used. The OS-lock risk is in Risks |
