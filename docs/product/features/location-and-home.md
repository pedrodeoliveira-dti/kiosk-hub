# Location selection and Home

> Functional documentation, grounded in `VMS.Kiosk.Mobile` @ `origin/native` (`b3b9fcaa`), 2026-12-10. The location picker is updated to the Search Picker of ADO-429044 (branch `feature/ADO-429044-shared-components-search-picker` @ `26b52bfe`, 2026-12-18; not on `native` until its PR merges).
> **Status:** Implemented on both platforms against the draft BFF contract (`MOCK` environment). Includes the saved-location restore across restarts, which the web kiosk does not have. The ISN Contractor tile reads the location's badging flag only when the location is fetched.
> Strings: [`docs/translations/location-and-home.xlsx`](../../translations/location-and-home.xlsx) (27 strings)

Path shorthand: `shared/…` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`, `composeApp/…` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`, `iosApp/…` = `iosApp/iosApp/Screens/`.

## Purpose

The guard binds the tablet to one site (**Location select**) and leaves it on the **Home** screen, from which visitors start every flow: New Visitor, Prescheduled or Returning Visitor, ISN Contractor (only where badging is on) and Check Out. The visitor cannot change the location; only a sign-out can.

## Screens and where they live

| Screen | Shared logic (`shared/…`) | Android (`composeApp/…`) | iPad (`iosApp/…`) |
|---|---|---|---|
| Location select (S5) | `session/location/`; matching in `ui/components/SearchPickerMatch` | `session/location/` (`SessionLocationHost`, `SessionLocationScreen`) with the shared `ui/components/SearchableListSheet` | `Session/Location/` with the shared `iosApp/iosApp/Shared/Views/SearchableListSheet.swift` |
| Home (S6) | `session/home/` | `session/home/` (`SessionHomeHost`, `components/SessionHomeTiles`) | `Session/Home/` |
| Saved location and re-check | `session/shell/` (`SessionShellKeeper`, `SessionShellLocationCheck`, `SessionShellStore`) | `ui/nav/MainNavHost.kt` (`followMainRoot`) | `Session/Home/MainFlowStartModel.swift` |
| Kiosk session (account, location, policy) | `session/core/` | — | — |

## User journey

1. After Session open ([sign-in-and-session](sign-in-and-session.md)) the Main flow lands on **Location select** when the session has no location.
2. The screen loads `GET /locations`. The field "Select a Visitor Location" opens the **Search Picker**: a search field, Close and the list. Each time it opens, the search is empty and focused with the keyboard up, the full list shows, and the current location carries a ✓ and is scrolled into view. Typing filters on every keystroke: a location matches when one of its words starts with the typed text, ignoring case and accents, in the server's order; a blank search lists every location. ✕ or deleting every letter brings the full list back and keeps the focus; Return only hides the keyboard; Close, Android Back or dismissing the sheet closes it with the selection unchanged. ^[code: `shared/…/session/location/SessionLocationFilter.kt`, `shared/…/ui/components/SearchPickerMatch.kt`, `SessionLocationViewModel.kt:56` (`PickerOpened` empties the search)] Load failure shows "Some data may have failed to load. Please refresh." with **Refresh Page**; an empty account shows "No locations are configured for this account. Ask your ISNetworld administrator to add one."; a filter with no hit shows "No locations match your filter." Refresh is ignored while a load or Set Location is running; a failed refresh keeps the last list and the selection, and a successful one drops a selection that is no longer listed. ^[code: `shared/…/session/location/SessionLocationViewModel.kt:64,74,78`] The header clock shows the device's zone until a location is picked, then the picked location's zone. ^[code: `composeApp/…/session/location/SessionLocationClockFormat.kt:18-22`, `iosApp/…/Session/Location/Views/SessionLocationClockView.swift:13-18`]
3. Picking a row selects it and closes the picker; a search that filters the selection out keeps it. ^[code: `SessionLocationViewModel.kt:85-93`] **Set Location** loads `GET /locations/{id}`, stores it in the kiosk session and pops to Home. On `404` a toast says "Invalid location"; any other failure "The location could not be set. Please try again."; `401` and `426` add no toast (central handling). In every case the screen stays, so the guard can retry. ^[code: `shared/…/session/location/SessionLocationSetFailure.kt:14-27`]
4. **Home** shows "Welcome to", the location name, the company name, a clock on the location's time zone and the tiles in order: **New Visitor**, **Prescheduled or Returning Visitor**, **ISN Contractor** (only if the location has contractor badging), **Check Out**. Each tile pushes its flow; the first tap wins and a second tile is ignored until Home is back.
5. The top-bar menu has one item, **Sign Out** (see [sign-out](sign-out.md)). It exists on this screen and on Location select only.
6. After a restart, crash or force stop nothing is signed in (a process always starts logged out), so the guard signs in again; after Session open the kiosk goes **straight to Home for the saved location**, skipping Location select, and the location is re-checked once in the background (see rules). ^[code: `SessionShellKeeper.kt` KDoc; AGENTS.md "no lock, every re-entry is a login"]

## Business rules

- **Home gate:** Set Location is the only way to reach Home with a new location; the history above Home (account, session open, location select) is gone once it is set. ^[code: `SessionLocationViewModel.kt`, `NavCommand.PopTo(NavTarget.Home)`]
- **No location change by the visitor:** nothing on Home or in a flow calls `setLocation`; only Location select does, and a sign-out ends the session and removes the saved snapshot so the next sign-in starts at Location select. ^[code: `SessionShellKeeper.endSession`; web: product-overview §4.2]
- **ISN Contractor tile** is shown when `location.contractorBadging.isEnabled`; the tile list is computed from the stored `KioskLocation`. ^[code: `SessionHomeTile.shown`] The location is refreshed only when it is set and by the once-per-restore check, so a portal change to the badging toggle is **not** picked up while the kiosk keeps running. ^[code: `SessionHomeViewModel.kt:108` reads the stored location; `SessionShellLocationCheck.run` runs once per restore; the heartbeat refreshes only account and policy, `shared/…/session/open/SessionHeartbeatViewModel.kt:19`]
- **Clock:** the device clock shown in the location's zone (daylight saving applied for the instant); an unknown zone name falls back to the configured fixed offset and abbreviation; it ticks aimed at the next minute boundary and recomputes on every return to Home. ^[code: `SessionHomeClock.kt`, `SessionHomeViewModel.scheduleTick`]
- **Saved snapshot:** location, plus account and policy when the session had them, is kept encrypted and device-scoped (`DataCache`, key `session.shell.snapshot`) and rewritten on every change; it is removed when the session loses its location (sign-out, forced logout, a rejected location). A read that failed at launch leaves the session empty and never erases what is on disk. Restore runs once per process, before the first Main screen; account and policy are restored only together (both saved), the location always. Any logout removes the snapshot, even one this process never restored. ^[code: `SessionShellKeeper.kt:35-55`, `SessionShellSnapshot.kt:25-29`, `SessionShellStore.kt`]
- **Re-check of a restored location:** `GET /locations/{id}` once Home is up. A location the server still has comes back as it is now; a network or server failure keeps the restored one; a `404` is only recorded and applied while Home is on screen (never mid-visit), then the kiosk drops the location (account and policy stay) and shows Location select with the "Invalid location" toast once. An answer is discarded if a newer restore or session started meanwhile, or if the shown location changed. ^[code: `SessionShellLocationCheck.kt:31-33,46-69,78-79`]
- **Success screens return Home:** opening Register, Check In or Check Out success pops everything above Home (unless the command names its own pop target), so Back from a success screen goes Home. ^[code: `shared/…/session/shell/SessionShellCompletion.kt:6-15`]
- **Zones:** a location's Windows zone name maps to IANA through a fixed list of 13 zones (US, Canada, Mexico); a zone outside the list keeps only its fixed offset. Hawaii, Arizona, Mazatlan and Mexico City have no daylight variant. ^[code: `shared/…/session/home/SessionHomeZone.kt:25-58`]
- **Location data kept:** id, name, time zone, arrival instructions, visitor types with their requirement definitions, contractor badging, automatic checkout. Name and instructions are `@Redacted`. ^[code: `session/core/KioskLocationModels.kt`]
- **Web precedent:** web Location select also lists only the user's locations and cannot be changed without logging out; reload keeps only the location. Native restores account, policy and location after a restart, which web does not. ^[web: `Kiosk-Visitor-Management-Rules` §3.1; ace PBI list]

## State, actions and effects

| ViewModel | State | Actions | Effects / navigation | Telemetry |
|---|---|---|---|---|
| `SessionLocationViewModel` | `load` (Loading/Loaded/Failed), `locations`, `query` (`@Redacted`), `selectedId`, `isSettingLocation` | `RefreshTapped`, `QueryChanged`, `LocationTapped`, `SetLocationTapped`, `MenuTapped` | `SetLocationFailed(InvalidLocation or Failed)`; `PopTo(Home)` | typing `None`, taps breadcrumbs |
| `SessionHomeViewModel` | `locationName`, `companyName` (both `@Redacted`), `clock`, `tiles` | `ScreenAppeared`, `TileTapped(tile)`, `MenuTapped` | `To(Register / CheckIn / ContractorScan / CheckOut)` | `ScreenAppeared` `None`, taps breadcrumbs |

## Backend calls

| Call | Shared service | When | Mock lever |
|---|---|---|---|
| `GET /locations` | `LocationsApiService` | Location select opens, Refresh | suffix `+mock-nolocations` → empty list |
| `GET /locations/{id}` | `LocationsApiService` | Set Location; once per restore | `11111111-0000-4000-8000-000000000001` North Gate (no contractor badging); `…0002` Refinery Main Entrance (badging on); any other id `404 location_not_found` |

## Tablet and kiosk behaviour

- **Layout:** both platforms pick the location in the shared Search Picker: Android a centred modal over a scrim (596 dp wide), iPad a `.form` sheet (580 pt wide, against Figma's 500) ([ADR-0003](../../../constitution/hub/adr/hub-adr-0003-search-picker-centred-modal.md)). With the keyboard up the search field, Close and the list stay above it, the list scrolls to every row, and the selected row stays in view as the keyboard opens. The clock formats: Android patterns `h:mm a` and `EEEE, MMMM d` (string resources); iPad formats from the device locale (`SessionHomeClock+Format.swift`). Portrait fill is governed by ADR-0002; no Home-specific portrait handling was verified.
- **Idle:** Location select and Home are unwatched by the inactivity timer ([inactivity-timeout](inactivity-timeout.md)); Home is where a flow returns after a timeout.
- **Visitor data:** none on these screens. Location and company names are masked in logs.
- **Keep awake:** the screen stays on. Android sets `FLAG_KEEP_SCREEN_ON` on the activity window (app-wide since commit `7965ca66`, no longer per screen); iPad disables the idle timer while the app is active. ^[code: `composeApp/src/main/kotlin/com/isn/vms/kiosk/MainActivity.kt:49`; `iosApp/…/Session/Shell/SessionShellKeepAwake.swift:22-30`] See [sign-in-and-session](sign-in-and-session.md).

## Android vs iPad

- **Language label.** Android draws a static "English ▾" in the top bar of Home and Location select (`session_home_language`, `session_location_language`), copied from the Figma frame and "not tappable yet: the language switcher (P1) makes it a control". iPad has no such label. *Finding:* the two top bars differ; decide whether the iPad shows the label or Android hides it until the switcher exists. ^[code: `SessionHomeLanguageLabel.kt` KDoc]
- **Clock patterns** (`clock_time_pattern`, `clock_date_pattern`, Android only): the iPad formats natively, so no string. *Platform convention.*
- **Clear control:** both platforms draw the same ✕ with the general "Clear search" label (`clear_search` / `General.clearSearch`); the screen's own `filter_clear` (Android) and `pickerLabel` (iPad) are gone.
- **Keys differ, text equal:** `filterPrompt`/`filter_placeholder`, `invalidLocation`/`invalid`, `setLocationFailed`/`set_failed`, `clockTime`/`time_with_zone` (table marks them "keys differ").
- Tile and home labels are identical on both platforms.

## Test ids and tests

- `SessionLocationTestTags` (`sessionLocation.root`; picker: `sessionLocation.picker` for the field, `.picker.modal`, `.filter`, `.filter.clear`, `.picker.close`, `.option<i>`, `.option<i>.selected`, `.noMatches`), `SessionHomeTestTags` (`sessionHome.root`), each with a `…TestTagsTest`; Android adds `SessionLocationExtraTestTags`.
- Shared: `SessionLocationViewModelTest`, `SessionLocationFilterTest`, `SearchPickerMatchTest`, `SearchPickerFoldTest`, `SessionLocationSetFailureTest`, `LocationConfigurationMapperTest`, `SessionHomeViewModelTest`, `SessionHomeClockTest`, `SessionHomeZoneTest`, `SessionHomeTileTest`, redaction tests, `SessionShellKeeperTest`, `SessionShellCompletionTest`.
- Android: `SearchPickerSelectionVisibilityTest`, `SessionLocationControlsTest`, `SessionLocationLoaderTest`, `SessionLocationFailureToastTest`, `SessionLocationClockFormatTest`, `SessionHomeControlsTest`, `SessionHomeClockFormatTest`, `SessionHomeResumeObserverTest`, `SessionHomeSignoutTest`, `MainStartRouteTest`, `ShowHomeOnceLocatedTest`.
- iPad: `SessionLocationViewTests`, `SessionHomeViewTests`, `SessionHomeToolbarTests`, `SessionHomeSignoutTests`, `SessionHomeStatusBarTests`, `MainFlowStartModelTests`.
- Not found: a test that a changed badging flag reaches a running Home; a dedicated `SessionShellLocationCheckTest` (covered only through `SessionShellKeeperTest` and `SessionHomeViewModelTest`); an Android keep-awake test (iPad has `SessionShellKeepAwakeTests`).

## Gaps and open questions

- **Badging toggle is not live.** The wiki says the permission change "takes effect immediately without requiring a system restart" (Feature 341821); native reads it only at Set Location and at the once-per-restore re-check. Decide whether the heartbeat or Home's `ScreenAppeared` should re-fetch the location. ^[web: product-overview §4.4; inferred native behaviour]
- **Home copy differs from Figma Kiosk 2.0** ("New Visit", "Pre-Scheduled Visit", "Check-Out" in Figma; "New Visitor", "Prescheduled or Returning Visitor", "Check Out" in both apps). The repo's native copy follows the older requirements; confirm which the PO wants. ^[design-reference §Drift]
- **Language switcher:** the web kiosk and Figma have a language selector; the native label is inert on Android and absent on iPad. Planned as P1 together with ES/FR strings. ^[code KDoc]
- **Who may keep a saved location:** the snapshot is device-scoped, not user-scoped, so a different guard signing in after a restart gets the previous guard's location without seeing Location select. Confirm with the PO that this is intended (it matches "location is set by whoever sets up the kiosk"). ^[code: `SessionShellStore.kt` KDoc "Device-scoped"]
- **Dead strings in the table's `general` section:** `location_required_title/message` and `action_enter_location` are the ISN.Mobile "Toolbox Talk needs a location" alert; `AlertType.LOCATION_REQUIRED` is never raised. They are in the table only because their key starts with `location`.
- Orientation of Home in portrait is not designed (Figma has landscape only): ADR-0002.
