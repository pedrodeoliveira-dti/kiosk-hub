# Contract — Location select and Home (State / Action / Effect, shared by both UIs)

Shared MVI surface consumed by Compose and, through SKIE, by SwiftUI. Any change here breaks Swift call sites: those fixes belong to the `ios` lane (hub constitution §11). No `NavTarget` / `NavCommand` change and no deep-link change.

## SessionLocationViewModel (`S/session/location/`)

| Item | Before | After |
|---|---|---|
| `SessionLocationOption` | `id`, `name`, `utcOffsetMinutes`, `timeZoneId` | `id`, `name` (@Redacted), `location: KioskLocation` |
| `SessionLocationState.isSettingLocation` | true while `GET /locations/{id}` runs; reset on failure | set when Set Location commits; never reset (the screen is leaving). Still gates load, query and select |
| `canSetLocation` | selected && !isSettingLocation | unchanged |
| `SetLocationTapped` | async `getLocation` → `setLocation` → `PopTo(Home)`, or `SetLocationFailed` | sync `session.setLocation(option.location)` → `PopTo(Home)`. Telemetry Breadcrumb (unchanged) |
| Effect `SetLocationFailed` | posted by Set Location (`InvalidLocation` or `Failed`) and by the re-check rejection (`InvalidLocation`, `SessionLocationViewModel.kt:40`) | posted only by the re-check rejection. `Failed` is no longer produced on this screen, so its toast and Try again go on both platforms |
| Clock | platforms compute it from the option's offset / IANA id | platforms call the shared clock text with the picked option's `location.timeZone` or none |

## SessionHomeViewModel (`S/session/home/`)

| Item | Before | After |
|---|---|---|
| `SessionHomeState.companyName` | from `account?.companyName` | **removed** |
| `SessionHomeState.clock` | `SessionHomeClock` numbers + `zoneAbbreviation` | the shared clock text (time, date) for the location zone or the device zone (R5) |
| `SessionHomeState.tiles` | ISN Contractor only when badging is on | always the four tiles |
| Zone unresolved | silent fixed offset | one `SharedLogger.error` per location id (R6) |
| `TileTapped(ISN_CONTRACTOR)` | no-op at a badging-off location (test `isn_contractor_does_nothing_at_north_gate`) | opens the contractor scan everywhere (`NavTarget` unchanged) |

## Test tags

| Tag | Change |
|---|---|
| `SessionHomeTestTags.COMPANY_NAME` | removed |
| `SessionLocationTestTags.SET_LOCATION_TOOLBAR` | removed (`SessionLocationTestTagsTest` updated) |
| everything else | unchanged (design.md §8) |

## Kit (UI seam, both platforms)

`KioskButton` gains a secondary filled tone and a 64-tall, 24-pt outline look; `KioskColors` exposes `surfaceButtonSecondaryBold`; a new semantic `bordersButtonPrimary`; a `KioskDimens` 500 width (R7). It is additive: existing variants keep their look.
