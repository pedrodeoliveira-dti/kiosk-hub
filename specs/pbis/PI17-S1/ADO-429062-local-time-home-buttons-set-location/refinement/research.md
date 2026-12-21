# Research — ADO-429062

Phase 0 of `/speckit-plan`, 2026-12-18. Refs: VMS.Kiosk.Mobile `origin/native` `dd70de02` (the work item branch has the same sha), Mockoon `origin/master` `269ee14`. Paths: `S` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk`, `A` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui`, `I` = `iosApp/iosApp`.

## Current state (verified in code, 2026-12-18)

### mockoon (`origin/master` `269ee14`)

- **Contract** `specs/VMS-Kiosk/VmsKiosk_v1.yaml`: OpenAPI 3.1, `info.version` 0.1.0, "draft contract for the POC" (`:1-14`), no changelog.
  - `GET /locations` (`:389-420`) returns `LocationsResponse`, examples `LocationsTwo` and `LocationsNone`; responses 401, 426, 500.
    - Its description reads: "Light payload; the kiosk configuration of the chosen location comes from `GET /locations/{locationId}`" (`:396-397`).
  - `GET /locations/{locationId}` (`:421-465`) returns `LocationConfigurationResponse`; 404 `location_not_found`.
- **Schemas** (`:2278-2330`):
  - `TimeZone {id:int, name, abbreviation, utcOffsetMinutes}`, all required; `name` is a Windows zone id, and there is no IANA field.
  - `LocationSummary {id, name, timeZone, isContractorBadgingEnabled}`, all required.
  - `LocationConfiguration {id, name, timeZone, visitorTypes, contractorBadging, automaticCheckout}` required, plus `visitorArrivalInstructions` optional.
- **Examples** (`:3354-3420`): every location uses `&tzCst {id: 10, "Central Standard Time", "CDT", -300}`, summer values frozen in a static file.
- The contract copy `mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` is byte-identical to the spec.
- **Mock** `mockoon-configs/kiosk/vms-kiosk.json`, inline bodies:
  - `v1/locations` (route `795bc2bb…`, `:779-935`): default 200 with North Gate `…0001` (badging off) and Refinery Main Entrance `…0002` (on), body at `:814`. `+mock-nolocations` returns an empty list. Also 401 (account blob), 426, and 500 `+mock-server-error`.
  - `v1/locations/:locationId` (route `49467abb…`, `:932-1115`):
    - `…0001` North Gate (Visitor, Employee, Truck Driver; badging off; checkout at 18:00; arrival instructions);
    - `…0002` Refinery (Visitor, Contractor; badging on with a licence-plate custom requirement; 12 h checkout);
    - any other id → 404 (default).
  - All four location bodies carry the same CDT / -300 zone.
- **Levers doc** `docs/kiosk-levers.md:73-80`: the list and detail levers above.
- `mockoon-configs/kiosk-qa/vms-kiosk-qa.json` has its own location routes. It is outside `kioskScope` and is not touched.

### shared (`origin/native` `dd70de02`)

- **Generated services.** `S/services/` is produced by `S/services/codegen/generate_services.py` (Python 3 + PyYAML, `--spec <Mockoon>/specs/VMS-Kiosk/VmsKiosk_v1.yaml`, `--check`) (`:1-22`). The app keeps no copy of the contract. No Gradle task or CI step calls the script.
  - All 37 generated files carry `// Source: VmsKiosk_v1.yaml, sha256 bc4c7284…`, the spec at Mockoon `e690e47` (2026-10-16). Mockoon master is four spec commits later.
  - A dry run on a scratch copy, 2026-12-18, changed 37 files and ≈2,650 lines. Among them: a new check-out request (`CheckOutsRequest`), `Company` → `ContractorCompany` in contractor search, new contractor fields (`suspendedUntil`, `isBlocked`, `isSubscriptionExpired`) and new requirement fields.
- **Models** (`S/services/KioskModels.kt`):
  - `LocationSummary` (`:369-381`): `id`, `name` (@Redacted), `timeZone: LocationTimeZone`, `isContractorBadgingEnabled`. No app code reads `isContractorBadgingEnabled`; only tests do.
  - `LocationConfiguration` (`:341-357`).
  - The decoder ignores unknown keys: `kioskJson = Json { ignoreUnknownKeys = true }` (`S/services/KioskApiSupport.kt:27`).
- **Domain.** `KioskLocation(id, name@Redacted, timeZone, visitorArrivalInstructions@Redacted?, visitorTypes, contractorBadging, automaticCheckout)` and `KioskTimeZone(id, name, abbreviation, utcOffsetMinutes)` (`S/session/core/KioskLocationModels.kt:13-24`). `KioskContractorBadging(isEnabled, allowTrainingsOnTablet, defaultHostId?, enableHostNotifications, customRequirements = [])` (`:85-91`). `KioskAutomaticCheckout(atTime?, afterCheckInDurationHours?)` (`:95`).
  - The mapper is `LocationConfiguration.toKioskLocation()`, `internal` (`S/session/location/LocationConfigurationMapper.kt:22-33`), with private helpers for zone `:35-36`, visitor type `:38-45`, requirement `:57-72` (drops `UNKNOWN`), custom requirement `:74-79` and badging `:81-87`.
- **Location select.**
  - `load()` (`S/session/location/SessionLocationViewModel.kt:63-81`) maps each summary with `SessionLocationOption.from`, which keeps `id`, `name`, `utcOffsetMinutes` and the IANA id or null (`SessionLocationOption.kt:19-35`).
  - `SessionLocationState(load, locations, query@Redacted, selectedId, isSettingLocation)`; `canSetLocation = selected && !isSettingLocation` (`SessionLocationState.kt:14-32`).
- **Set Location today** (`SessionLocationViewModel.kt:97-116`):
  1. sets `isSettingLocation = true`;
  2. calls `getLocation(id)` (`:103`);
  3. on success, `session.setLocation(result.data.toKioskLocation())` (`:105`), then `PopTo(NavTarget.Home)` (`:106`);
  4. on failure, `SessionLocationSetFailure.of` (404 → `InvalidLocation`, 401/426 → none, else `Failed`; `SessionLocationSetFailure.kt:6-29`) raises `SetLocationFailed`.

  The lock also gates `load`, `onQueryChanged` and `select` (`:64`, `:84`, `:93`). Telemetry: `SetLocationTapped` is a Breadcrumb, `QueryChanged` None (`:44-50`). Tests: `SessionLocationViewModelTest.kt:246-391` (8 Set Location tests), `SessionLocationSetFailureTest` (5), `LocationConfigurationMapperTest` (5).
- **Restart re-check, independent of Set Location.** `SessionShellLocationCheck.run()` calls `getLocation` (`S/session/shell/SessionShellLocationCheck.kt:51`), maps with the same mapper (`:54`) and uses `SessionLocationSetFailure.of` only to detect a 404 (`:55`). It is wired from `SessionShellKeeper.restore()` (`SessionShellKeeper.kt:38-41`) and run by Home (`SessionHomeModule.kt:15-16`, `SessionHomeViewModel.kt:60-63`). The only `getLocation`/`getLocations` callers are `SessionShellLocationCheck.kt:51`, `SessionLocationViewModel.kt:67` and `:103`.
- **Clock.** `SessionHomeClock.at(epochMillis, zone)` (`S/session/home/SessionHomeClock.kt:37-57`) uses the IANA zone from `SessionHomeZone.forName(zone.name)`. When the name is unknown it falls back to `UtcOffset(zone.utcOffsetMinutes)` plus `zone.abbreviation` (`:41-55`). It returns numbers plus `zoneAbbreviation` (@Redacted); each platform formats them "for the device locale" (`:16`). Nothing is logged on the fallback.
  - `SessionHomeZone` maps 13 Windows ids to IANA ids (`SessionHomeZone.kt:19-37`, `forName` matches `windowsId == name.trim()` at `:58`).
  - **Second consumer:** `RegisterVisitTime.format` (`S/register/details/RegisterVisitTime.kt:18-24`) calls `SessionHomeClock.at` and prints "9:18 AM CDT", used by `RegisterDetailsViewModel.kt:109`.
  - Tests: `SessionHomeClockTest` (13, incl. `an_unknown_zone_keeps_the_configured_offset_and_abbreviation` `:166`), `SessionHomeZoneTest` (5), `SessionLocationOptionTest` `:21`.
- **Home.** `SessionHomeTile.shown(contractorBadgingEnabled)` drops ISN Contractor when badging is off (`S/session/home/SessionHomeTile.kt:31-32`), called at `SessionHomeViewModel.kt:108`. `SessionHomeState(locationName@Redacted, companyName@Redacted, clock, tiles)` (`SessionHomeState.kt:15-20`); `companyName` comes from `account?.companyName` (`SessionHomeViewModel.kt:106`).
- **Logging.** `SharedLogger.info/debug/warn/error` (`S/logging/Logging.kt:157-190`); only `error` mirrors to `CrashReporter` as a breadcrumb. Production logs at ERROR only (`S/logging/LoggingPolicy.kt:14-15`). MVI events are never logged by hand (`.claude/architecture.md:70`); `telemetry(action)` is exhaustive (`:72`).
- **Other readers of the location setup**, all through `KioskSession.location`; none calls the server:
  - `visitorTypes`: `RegisterTypeViewModel.kt:44,150`, `RegisterDetailsViewModel.kt:131,209`;
  - `contractorBadging.isEnabled`: `RegisterTypeViewModel.kt:54,137`;
  - `defaultHostId`: `RegisterDetailsRules.kt:34`;
  - `allowTrainingsOnTablet`: `RequirementsCourseViewModel.kt:54`, `QuickcheckScreenViewModel.kt:220`;
  - `customRequirements`: `CustomRequirementInputs.kt:59`;
  - arrival instructions: `RegisterSuccessViewModel.kt:50`;
  - `timeZone`: `RegisterDetailsViewModel.kt:109`.

  The snapshot persists the whole `KioskLocation` (`S/session/shell/SessionShellSnapshot.kt:14-18`).
- **Kit.** There is no filled dark-grey `KioskButton`; `surfaceButtonSecondaryBold` exists in `SemanticColors` on all three sides but not in `KioskColors` (`S/ui/design/KioskColors.kt:41-42`). `KioskDimens`: `buttonLargeHeight` 64, `buttonOutlinedWideWidth` 496 and height 68, no 500 (`S/ui/design/KioskDimens.kt:37-52`). `KioskSpacing.xl` is 32.
- **Seams other tasks own** (`AGENTS.md`): `services/` (T2), `KioskSession` (T3), `NavTarget` and route tables (T4), UI kit (T5/T7).

### android (`dd70de02`)

- **Location select clock** (`A/session/location/RememberSessionLocationClock.kt:19-33`, `SessionLocationClockFormat.kt:18-42`): fixed patterns "h:mm a" and "EEEE, MMMM d" (`strings_session_location.xml:9-10`), formatted with the **device locale** (`LocalConfiguration.current.locales[0]`). The device zone applies until a pick; after a pick, the IANA zone, or else the fixed offset. No zone label.
- **Home clock** (`A/session/home/components/SessionHomeClockBlock.kt:25-57`): `DateFormat.getBestDateTimePattern(locale, "hm"|"Hm")` chosen by `is24HourFormat`, so it follows the device. It draws the zone label with `session_home_time_with_zone` (`:42-46`).
- **Home layout**: `SessionHomeScreen.kt:46-57` (40 gap); tiles row `components/SessionHomeTiles.kt:28-63` (kit `HomeTile` 399 × 165 with icons); Check Out `KioskButton(OutlinedWide)` (`components/SessionHomeActions.kt:20-39`); account name `components/SessionHomeWelcome.kt:50-57`.
- **Set Location**: one `KioskButton(Large)` aligned to the end of the centred content column, right under the picker (`A/session/location/SessionLocationScreen.kt:145-152`). The loader overlay is driven by `isSettingLocation` (`SessionLocationLoader.kt:16`); failure toasts in `SessionLocationFailureToast.kt:15-18`.

### ios (`dd70de02`)

- **Home clock** (`I/Screens/Session/Home/SessionHomeClock+Format.swift:10-30`): `.shortened` time and a wide weekday / month / day date with `@Environment(\.locale)`, so it follows the device. Zone label via `SessionHome.clockTime` (`:17-23`, used at `Views/SessionHomeClockView.swift:15`).
- **Location select clock** (`I/Screens/Session/Location/Views/SessionLocationClockView.swift:13-27`): `.shortened`, so it follows 12/24 h. This already differs from Android.
- **Home layout**: `SessionHomeView.swift:17-25` (flexible spacers), `Views/SessionHomeTilesView.swift:11-31` (`HomeTile` row, Check Out `.outlinedWide`, 40 gap); icons in `SessionHomeTile+Copy.swift:16-22`; account name in `Views/SessionHomeWelcomeView.swift:23-27`.
- **Set Location twice**:
  - `ToolbarItem(placement: .confirmationAction)` with tag `sessionLocation.setLocation.toolbar` (`Location/Views/SessionLocationToolbar.swift:32-40`), attached at `SessionLocationView.swift:39`;
  - and `KioskButton(.large)` trailing in the form (`Location/Views/SessionLocationForm.swift:46-52`).

  The toast's Try Again dispatches `SetLocationTapped` (`SessionLocationView.swift:63`). Tests: `SessionLocationViewTests:116-118` assert both tags.

### STG precedent (context, not product code)

- VMS's own location list already carries the full setup: `id, name, timeZoneId, visitorTypesConfiguration[], contractorScanningConfiguration{…}, automaticCheckoutConfiguration`. Source: `docs/research/kiosk-api-layer/report.md:59` on the app branch `chore/stg-apis-temporary-proxy`.
- VMS locations carry only a numeric `timeZoneId`; the dev proxy fills "UTC" when it can't resolve it (`docs/vms-dev-proxy.md:95`, `scripts/vms_dev_proxy.py:333-340` on that branch).
- STG `GET time-zones` (local capture, 2026-12-09) returns 13 rows `{id, name, abbreviation, ianaIdentifier, …}`. `name` is a **display label**, e.g. "(UTC-06:00) Central Time (US & Canada)", not a Windows id. 12 of the rows match a `SessionHomeZone` entry by IANA id. VMS id 9 is `America/Chihuahua`, where the app maps "Mountain Standard Time (Mexico)" to `America/Mazatlan`. VMS ids used below: Pacific 7, Central 12 (10 is Arizona, not Central as the mock says).

### Drift against hub docs (to report; rows added to `docs/engineering/sources-of-truth.md` only with the user's OK)

| Hub doc | Says | Code says |
|---|---|---|
| `docs/product/features/location-and-home.md:60` | Android clock patterns `h:mm a` / `EEEE, MMMM d` | Only Location select uses them; Home follows the device locale and 24 h setting |
| same, `:68-71` | Keys `clock_time_pattern`, `time_with_zone`, `set_failed`, `invalid` | Real keys carry the `session_location_` / `session_home_` prefix |
| same, `:72` | Tile labels and icons identical | Returning Visitor icon differs (`ic_assigned` vs `.icHistory`); tile-to-Check-Out gap 24 vs 40 |
| same | — | iPad navigation-bar Set Location not mentioned |
| same, `:36,40` | Unknown zone → fixed offset | Also drives Register Details' visit time (`RegisterVisitTime.kt:19`) |
| `docs/engineering/sources-of-truth.md` | No row on generated services staleness or zones | Services generated from Mockoon `e690e47`, four spec commits behind; VMS zone `name` is a display label; mock zone id 10 is Arizona in VMS |
| `docs/product/design-reference.md` | Kiosk 2.0 file as the reference | The CheckPoint App file (`8cgZA3fPtQo9b2EsF10fMx`) for this work item (memory note, Clarification 2026-12-17) |
| `workspace.config.json` | Mockoon `git: azure-devops` | The clone's origin is github.com (`ISN-Software-Corp/Mockoon`) |
| app `.claude/skills/add-api-call` | Kiosk API calls | Targets the ISN Mobile spec and `mockoon-configs/mobile/isn-mobile.json`; never mentions `generate_services.py` |

## R1 — The location list carries each location's setup as optional fields (FR-008, FR-008a, SC-004)

- **Decision**: In the contract, `LocationSummary` gains four **optional** properties with the same schemas `LocationConfiguration` uses: `visitorArrivalInstructions`, `visitorTypes`, `contractorBadging`, `automaticCheckout`. `id`, `name`, `timeZone` and `isContractorBadgingEnabled` stay required, and `GET /locations/{locationId}` is unchanged. The `GET /locations` description drops "Light payload…" and says the list carries the setup. The mock always sends the four fields.
- **Rationale**: Additive (hub constitution §7, §9). Installed builds ignore the new keys (`kioskJson` `ignoreUnknownKeys`) and keep calling the detail. Optional fields also keep the list decodable where the setup isn't sent yet (STG proxy, BFF before its own work item), which the spec accepts ("the flows after Home lack the location setup" on STG).
- **Alternatives considered**:
  - Required fields: the new app would fail to load the list on STG.
  - `items: $ref LocationConfiguration`: drops `isContractorBadgingEnabled`, which installed builds decode as required, so it's breaking.
  - `allOf` of both: makes the setup required, same STG problem.
- **Source**: user, 2026-12-18 (plan question "Contract": Optional); Clarification 2026-12-17 and 2026-12-18; web precedent VMS `GET /locations` (`report.md:59`).

## R2 — Generated services: the catch-up regeneration is done here, first, in its own commit (FR-008)

- **Decision (2026-12-21, reverses the 2026-12-18 choice)**: This work item's `shared` lane regenerates `S/services/` twice, each in its own commit:
  1. **Catch-up**, from the Mockoon `master` spec (`git show origin/master:specs/VMS-Kiosk/VmsKiosk_v1.yaml` into a scratch file). No behaviour change: the new check-out and contractor fields are not adopted.
  2. **R1**, from this branch's spec: the `LocationSummary` diff only.
- **Measured before deciding** (scratch copy of the services tree, generator run against `master` `222bf43`; nothing written to the repo):
  - 14 generated files change beyond the header hash (about 2,650 changed lines, tests included).
  - No type, enum or endpoint is removed.
  - Added: `CheckOutsRequest`, `ContractorCompany`, `postCheckOuts`, `postVisitInactivityTimeouts`, `suspendedUntil` on the contractor employee, `valueAllowlistRegexFlags` on two classes, and the error codes `CONTRACTOR_SUBSCRIPTION_EXPIRED` and `CONTRACTOR_VISIBILITY_BLOCKED`.
  - Changed: `ContractorSearchResult.company` goes from `Company` to `ContractorCompany` (adds `isBlocked`, `isSubscriptionExpired` and more). Hand-written code reads only `company.id` and `company.name`, which both types have.
  - The error-code `when` read (`QuickcheckScreenErrorRule`) has an `else`; nothing implements the service interfaces by hand; check-out still calls `visits.checkOut` once per visit. The real compile in the first regeneration task is the proof.
- **Rationale**: The user chose to keep the work in one work item rather than wait for another. The risk the 2026-12-18 decision avoided (a new check-out request shape and a contractor model change in flows this work item doesn't specify) stays contained because nothing adopts the new fields: `ContractorGateProfile` keeps reading blocked and expired as false, exactly as today, and check-out keeps its per-visit call.
- **Alternatives considered**:
  - A separate catch-up work item merged into `native` first (the 2026-12-18 decision): independent review, but it stalled the Set Location work on another team.
  - One regeneration from the branch spec: a single diff mixing the catch-up with `LocationSummary`, hard to review.
  - Scoped regeneration from the October spec plus R1: the header hash would match no real contract version, and the next person still faces the catch-up.
  - Also adopting the new fields and the batch check-out: changes high-risk flows; needs spec requirements and acceptance scenarios first. A later change.
- **Source**: user, 2026-12-18 (first decision, "Separate catch-up first"); user, 2026-12-21 ("This work item does not need to be created. Lets do it here"), with adoption out of scope as proposed and confirmed with "yes".

## R3 — Set Location uses the listed location; no request, no failure toasts (FR-006–FR-008, SC-004)

- **Decision**:
  - `SessionLocationOption` keeps the mapped `KioskLocation` of its list item, from a new `LocationSummary.toKioskLocation()` next to the existing mapper. It reuses the private helpers.
  - A missing optional field maps to the empty value: no visitor types, badging disabled with no custom requirements, no automatic checkout rule, no arrival instructions.
  - `SetLocationTapped` calls `session.setLocation(option.location)` and `PopTo(NavTarget.Home)` synchronously. It marks the screen as leaving so a second tap or input is ignored (today's `isSettingLocation` guard, set and never reset). Android's loader overlay stops following Set Location.
  - Set Location no longer posts `SetLocationFailed`. The effect stays: the restart re-check rejection posts `SetLocationFailed(InvalidLocation)` (`SessionLocationViewModel.kt:40`), so "Invalid location" stays. Only the `Failed` toast and its Try again become dead. `SessionLocationSetFailure` is unchanged.
- **Rationale**: FR-008 forbids the detail request at Set Location. The re-check after a restart keeps `GET /locations/{id}` (spec Assumptions).
- **Alternatives considered**: Keep the option light and look the location up in a second list kept in the ViewModel: two lists that can drift, for no gain.
- **Source**: spec FR-008, Clarification 2026-12-17 (removed location: Home opens anyway).

## R4 — ISN Contractor always shown; account name removed (FR-009, FR-013, SC-005)

- **Decision**: `SessionHomeTile` stops filtering on badging; the four tiles are always listed in the order of FR-010. `SessionHomeState.companyName` and `SessionHomeTestTags.COMPANY_NAME` are removed. The VM no longer needs the account for Home.
- **Rationale**: PO decision recorded in the spec (Rev 18). Contractor badging still drives QuickCheck later in the flow; the contractor flow at a badging-off location is checked in `quickstart.md` (high-risk flow).
- **Alternatives considered**: none; the spec is explicit.
- **Source**: ADO-429062 Rev 18; `acceptance/home-and-chrome.feature:20-31` (`@D34`) is superseded and is rewritten in the same PR.

## R5 — One clock rule and one clock text in shared (FR-001–FR-005a, SC-001–SC-003)

- **Decision**:
  - **Zone**: `shared` resolves a `KioskTimeZone` to a real zone through `SessionHomeZone` (13 Windows ids, unchanged). When the zone is missing or unresolved, the Home and Location select clocks use the **device zone** (`TimeZone.currentSystemDefault()`), not the fixed offset. The abbreviation is no longer shown.
  - **Text**: one shared formatter produces the time "h:mm AM/PM" and the date "Weekday, Month d" with kotlinx-datetime 0.7.1's format DSL and English names (`amPmHour`, `amPmMarker`, `DayOfWeekNames.ENGLISH_FULL`, `MonthNames.ENGLISH_FULL`). Both platforms display those strings: Home from its state, Location select by calling the shared function on each tick.
  - The Android clock pattern strings, the Android best-pattern / `is24HourFormat` logic and the iOS `Date.FormatStyle` clock code are removed.
  - **Register Details** keeps its current text through the existing fixed-offset path (`RegisterVisitTime` → `SessionHomeClock.at`). It is outside this work item; see Risks.
- **Rationale**: FR-003 demands identical text on both tablets whatever the device region or 24 h setting. One implementation makes parity structural instead of reviewed. The kiosk language is English only today (kmp profile `## Localization`). The planned language switch will pass translated names to the same formatter (spec Edge Cases).
- **Alternatives considered**:
  - Fixed patterns with `Locale.US` / `en_US_POSIX` on each platform: two implementations to keep in step.
  - Keep the fixed-offset fallback: contradicts FR-005a.
- **Source**: spec FR-003, FR-005a; Clarification 2026-12-18 (PO).

## R6 — Logging an unresolved zone (FR-005a)

- **Decision**: When the session's location changes (Set Location, or a restore) and its zone doesn't resolve, `shared` logs **once per location id**: `SharedLogger.error("[Clock] Location zone unresolved: zone=<name> location=<id>")`. It is never logged per clock tick. It is not an analytics event and not an MVI action.
- **Rationale**:
  - Production keeps ERROR only, so a `warn` would never leave a developer build. `error` also lands as a crash breadcrumb, which is where a site's wrong clock gets triaged.
  - The zone name and location id are site configuration, not on the never-log list (hub constitution §7). The location **name** is never logged.
- **Alternatives considered**:
  - `warn`: invisible in production.
  - An analytics event: needs a catalog entry and the Firebase limits for a data-quality signal nobody reports on.
- **Source**: spec FR-005a.

## R7 — Home buttons: extend the kit's KioskButton (FR-010–FR-012, FR-015)

- **Decision**: Extend `KioskButton` on both platforms (Android `A/kit/core/controls/KioskButton.kt`, iOS `I/DesignSystem/Core/Controls/KioskButton*.swift`), with the shared values in `S/ui/design/`:
  - a **secondary tone** for the filled `Large` look (`surfaceButtonSecondaryBold`, exposed through `KioskColors`);
  - a **64-tall outline look with 24-pt text** (`buttonLarge` type), stroked with a new `bordersButtonPrimary` token (design.md §2);
  - a `KioskDimens` entry for the 500 column width.

  Home lays the four buttons in a column capped at 500 and centred, 32 apart (`KioskSpacing.xl`). The rest of the app's buttons don't change. `docs/design-system.md` (registry row, token) is updated in the same PR, and the flags in design.md §2 go under *Design-system deviations*. The exact API (a `tone` parameter vs new variant cases) is left to the lane's tasks, but it must be identical on both platforms.
- **Rationale**: The design system says every kiosk button is a `KioskButton`. The kit is a seam owned by T5/T7, and the user confirmed touching it.
- **Alternatives considered**: Local Home-only buttons: breaks the design-system rule.
- **Source**: user, 2026-12-18 (plan question "UI kit": Extend KioskButton); Figma `1:19158`.

## R8 — One Set Location, bottom right, on both platforms (FR-006, FR-007, SC-004)

- **Decision**:
  - iPad: remove the `.confirmationAction` toolbar item and `SET_LOCATION_TOOLBAR`.
  - Both platforms: move Set Location out of the centred form to the bottom-trailing corner of the content area (design.md §1), still kit `Large`, disabled until a pick.
  - The Try again of the `Failed` toast, which re-dispatched Set Location, goes with that toast (R3).
- **Source**: Clarification 2026-12-17 (placement); Figma `1:19145`.

## R9 — Mock data: real zones and a third location (FR-005, FR-005a, levers)

- **Decision** (Mockoon branch created 2026-12-18):
  - North Gate `…0001`: `{id: 12, name: "Central Standard Time", abbreviation: "CST", utcOffsetMinutes: -360}`.
  - Refinery Main Entrance `…0002`: `{id: 7, name: "Pacific Standard Time", abbreviation: "PST", utcOffsetMinutes: -480}`. That is a zone other than a US Central tablet's; a tablet in Brazil differs from both.
  - **New** location `…0003` with `{id: 0, name: "UTC", abbreviation: "UTC", utcOffsetMinutes: 0}`, what the STG proxy sends today and a name the app can't resolve. It gets a list item **and** a detail response, so the restart re-check keeps it. It copies North Gate's setup with badging off.
    - Its display name is test data, proposed "Harbor Office"; it can be renamed at Gate 1.
    - Zone id 0 is a placeholder, since VMS has no UTC row.
  - The list's three items carry the same setup as their detail responses. Static abbreviations and offsets use standard time; the app no longer displays them when the zone resolves.
  - The contract examples are updated to match. The example key `LocationsTwo` is kept, so the generated samples' names don't churn; its summary text changes.
  - `docs/kiosk-levers.md` lists `…0003` and its purpose.
- **Rationale**: The spec's Contract Impact levers. Two real US zones make the "other zone" visible from either a US or a Brazil tablet.
- **Alternatives considered**: A header lever (`+mock-unknownzone`): less visible to QA, and the restart re-check would need its own lever.
- **Source**: user, 2026-12-18 (plan question "Mockoon": create branch + third location); VMS zone ids from the STG capture.

## R10 — Acceptance scenarios and repo docs

- **Decision**: Rewrite `acceptance/home-and-chrome.feature` "ISN Contractor is hidden when contractor badging is off" (`@D34`) to User Story 3's scenario. Add the spec's new scenarios to `home-and-chrome.feature` and `location.feature` in the repo's Gherkin style (`bdd-specification`). Update `docs/design-system.md` for R7. These are repo docs, in the `shared` lane's last phase.
- **Source**: spec Assumptions; requirements checklist Notes.

## Technical Context unknowns

| Unknown | Resolution |
|---|---|
| How list items get the setup | R1 |
| How to regenerate without unrelated changes | R2: two commits in this work item, catch-up from the Mockoon `master` spec first, then `LocationSummary` (decided 2026-12-21) |
| Where to format the clock so both platforms match | R5 |
| Log level that reaches production | R6 (`error`) |
| Kit gap for dark-grey and 64-tall outline buttons | R7 |
| Mock zone values and the unresolved-zone location | R9 |
| What the real BFF will put in `timeZone.name` (Windows id vs VMS label) | **Not resolvable here** → Risks / External Dependencies |
