# Specification: ADO-429062 Show the location's local time, fix the Home buttons layout and simplify Set Location

**Work Item**: [ADO-429062](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429062) · Mobile Engineering PBI
**Lanes**: mockoon, shared, android, ios · **Branch**: `feature/ADO-429062-local-time-home-buttons-set-location` (VMS.Kiosk.Mobile)
**Source**: [pbi.md](pbi.md) (fetched 2026-12-17)
**Created**: 2026-12-17 · **Status**: Draft

## Clarifications

### Session 2026-12-17

- Q: When Set Location filters the chosen location from the already-loaded list, how should the later flows get the visitor types, requirements, contractor badging and automatic checkout rule that list items don't carry today? → A: Each location in the list carries its full kiosk setup, as VMS does for the web kiosk; the kiosk fetches locations once and Set Location makes no further request.
- Q: What should `/speckit-design` use as the visual reference for Home and Location select? → A: The CheckPoint App Figma file, section *Start Point* (`1:19109`): Home `1:19148` and Location select `1:19111`, `1:19123`, `1:19136`. It already draws the four-button Home with the repo labels and the dark grey ISN Contractor; the Kiosk 2.0 file in `docs/product/design-reference.md` is not the reference for this work item.
- Q: ADO-429062 says the single Set Location sits "under the location dropdown", but the CheckPoint App Figma frames put it at the bottom right of the screen. Which placement should both tablets use? → A: Bottom right of the screen, as the Figma frames show.
- Q: If the picked location was deleted or disabled in the portal after the list loaded, what should Set Location do? → A: Home opens anyway; the re-check after a restart still drops it with "Invalid location", and the flows show their usual errors.

### Session 2026-12-18

- Q: When the server sends no usable zone for the location, what should the clock show? → A: The tablet's own time (option A), and the app logs the problem. This is a fallback only: the server must send the zone in the format the app expects, and today's STG "UTC" comes from the proxy. (PO)
- Q: Who makes the real zone and the full location setup available for testing, given the BFF isn't ready? → A: Mockoon. This work item updates the kiosk Mockoon location list to carry each location's full setup with real zones; the BFF and the STG proxy are not awaited. (user)
- Q: Is the load time of a location list carrying every location's setup acceptable, or must the list be limited? → A: One call with identification and setup for every location, as the web kiosk does, whatever the list size or load time; the contract can change later if needed. (user)

### Session 2026-12-21

- Q: Must Location select and Home support portrait? → A: No. The app is always used in landscape, never in portrait: no portrait layout, preview or evidence. ADO-429062's description still says "in landscape and portrait"; the PO is told, and the work item is not edited from here. (user)

## Summary

Spike 429071 found that the CheckPoint App's Location select and Home screens still differ from the web kiosk: the clock shows UTC (or a 24-hour, day-first clock on iPad) with a time zone label, Home shows three icon tiles plus the account name, ISN Contractor disappears at locations with contractor badging off, Set Location waits for an extra server call, and the iPad shows Set Location twice. This work item makes both tablets show the site's local time in one fixed format, lays Home out as the web kiosk's single centered column of four text buttons, always offers ISN Contractor, and lets Set Location go straight to Home. [Source: ADO-429062 — Description]

## Scope *(mandatory)*

| Lane | In scope | Impact (behaviour terms) | Source |
|---|---|---|---|
| mockoon | yes | The location list returns each location's full kiosk setup (as the location detail does today), so Home and every later flow work from the list alone; the mock locations carry real zones, one of them in a time zone other than the tablet's, plus a location whose zone the app can't resolve. Mockoon is where this work item is verified; the BFF and the STG proxy are not awaited. | description ("no extra GET /locations/{id}"); user, 2026-12-17 and 2026-12-18 (Clarification) |
| shared | yes | Clock time zone and fixed format; Set Location takes the picked location's full setup from the loaded list and opens Home without a location detail request; ISN Contractor shown at every location; the welcome block drops the account name. | description (General Rules); user |
| android | yes | Clock without zone label; Home as one centered column of four text buttons; welcome block without account name. | description ("Both platforms (Android and iOS)"); user |
| ios | yes | Same as android, plus a fixed 12-hour clock regardless of device region, and the second Set Location removed from the navigation bar. | description ("Both platforms", "Set Location appears twice on iOS"); user |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Home shows the site's local time (Priority: P1)

The guard sets the kiosk to a location in a different time zone from the tablet. Every visitor who walks up then sees the site's current local time, in the same 12-hour format on Android and iPad, with no time zone label.

**Why this priority**: Home is the first screen every visitor sees; a clock that shows UTC is visibly wrong at every site outside UTC. [Source: ADO-429062 — Description, "Clock shows UTC"]

**Independent Test**: On each tablet, with the device in one zone, sign in, set a location in another zone, and compare the Home clock with that zone's local time; then change the device to a 24-hour, day-first region and reload.

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/location.feature` — "Set Location is disabled until a location is chosen" (header shows the current time and date)
- `acceptance/location.feature` — "The header clock follows the location's time zone"

*New*
1. **Given** the admin is on Location select and no location is set, **When** the screen loads, **Then** the clock shows the device's current time and date, **And** it uses the 12-hour format, e.g. "9:18 AM" / "Tuesday, April 19". [Source: ADO-429062 — Acceptance Criteria, Scenario 1]
2. **Given** the device is in one time zone and the selected location is in another, **When** the admin taps "Set Location", **Then** Home shows the current time in the location's time zone, **And** the time follows daylight saving for that zone. [Source: ADO-429062 — Acceptance Criteria, Scenario 2]
3. **Given** the device's region uses a 24-hour clock or day-first dates, **When** Location select or Home loads, **Then** the clock still shows 12-hour time with AM/PM and the date as weekday, month and day. [Source: ADO-429062 — Acceptance Criteria, Scenario 3]
4. **Given** a location is set, **When** Home loads, **Then** the clock shows the time and the date only, **And** no time zone label (such as "· UTC" or "· CST") appears next to the time. [Source: ADO-429062 — Acceptance Criteria, Scenario 4]
5. **Given** the server sends no usable zone for the selected location (missing, or not one of the zones the app knows), **When** the admin taps "Set Location", **Then** Home shows the device's current time and date in the same 12-hour format, **And** the app logs that the location's zone could not be resolved. [Source: Clarification 2026-12-18, PO]

---

### User Story 2 - Home entry points in one centered column (Priority: P1)

A visitor arriving at the kiosk sees "Welcome to" and the site name, then four clearly different buttons stacked in one centered column, and taps the one that matches why they came.

**Why this priority**: Home is the entry to every flow; the layout must match the web kiosk visitors already know and make the entry points easy to tell apart. [Source: ADO-429062 — Description, Scenario]

**Independent Test**: On each tablet, set a location and check the welcome block, button order, styles and widths in landscape; tap each button and check the flow it opens.

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/home-and-chrome.feature` — "The home shows the four actions" (the four labels; the top bar is out of scope here)
- `acceptance/location.feature` — "Choose a location and open the home screen" (the home shows "Welcome to" and the location)

*New*
1. **Given** a location is set, **When** Home loads, **Then** it shows "Welcome to" and the location name, **And** it does not show the account (hiring client) name. [Source: ADO-429062 — Acceptance Criteria, Scenario 8]
2. **Given** a location is set, **When** Home loads, **Then** it shows four text buttons in one centered column, in this order: "New Visitor", "Prescheduled or Returning Visitor", "ISN Contractor", "Check Out", **And** "New Visitor" and "Prescheduled or Returning Visitor" are filled blue, "ISN Contractor" is filled dark grey and "Check Out" is an outline button, **And** the buttons have no icons and the same width. [Source: ADO-429062 — Acceptance Criteria, Scenario 9]
3. **Given** the visitor is on Home, **When** they tap one of the buttons, **Then** "New Visitor" opens Register a New Visit, "Prescheduled or Returning Visitor" opens Check In, "ISN Contractor" opens the contractor scan and "Check Out" opens Check Out. [Source: ADO-429062 — Acceptance Criteria, Scenario 11]

---

### User Story 3 - ISN Contractor at every location (Priority: P2)

An ISN contractor arrives at a site whose contractor badging setting is off. They still find ISN Contractor on Home, as on the web kiosk; the setting only affects QuickCheck later in the flow.

**Why this priority**: Today the native app hides an entry point the web kiosk offers everywhere, so contractors at those sites lose their path. Settled by the PO on 2026-12-16 after the open question of 2026-12-15. [Source: ADO-429062 — Rev 18 Description; comment by Clara Cordeiro Mariano, 2026-12-15]

**Independent Test**: Set a location with contractor badging off (mock North Gate; STG Demo Location 2) and check that Home shows ISN Contractor in third place and that tapping it opens the contractor scan.

**Acceptance Scenarios**:

*Reused from the repo*
- None. `acceptance/home-and-chrome.feature` — "ISN Contractor is hidden when contractor badging is off" (`@native-change @D34`) states the opposite and is **superseded** by this work item; it must be rewritten to the scenario below (see Assumptions).

*New*
1. **Given** the location has contractor badging turned off, **When** Home loads, **Then** "ISN Contractor" is shown in its usual place, with the other three buttons. [Source: ADO-429062 — Acceptance Criteria, Scenario 10]

---

### User Story 4 - Set Location takes the guard to Home in one step (Priority: P2)

The guard picks the site and taps the only Set Location button, at the bottom right of the screen. Home opens at once, with no wait for another server call and no second Set Location in the iPad navigation bar.

**Why this priority**: It removes a wait and a failure point from kiosk setup and a duplicated control on iPad; the outcome (Home) is the same today. [Source: ADO-429062 — Description, "Set Location makes an extra request", "Set Location appears twice on iOS"]

**Independent Test**: On each tablet, check the single Set Location and its enable rule; tap it with the network inspector open and check that Home opens with no location detail request.

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/location.feature` — "Set Location is disabled until a location is chosen"
- `acceptance/location.feature` — "Choose a location and open the home screen"

*New*
1. **Given** the admin is on Location select, **And** no location is picked, **When** the screen loads, **Then** "Set Location" is disabled, **And** it becomes enabled once a location is picked. [Source: ADO-429062 — Acceptance Criteria, Scenario 5]
2. **Given** the admin picked a location, **When** they tap "Set Location", **Then** Home opens with that location, **And** the app does not request that location's details from the server. [Source: ADO-429062 — Acceptance Criteria, Scenario 6]
3. **Given** the admin is on Location select on the iPad, **When** the screen loads, **Then** "Set Location" appears only once, at the bottom right of the screen, **And** the navigation bar has no "Set Location". [Source: ADO-429062 — Acceptance Criteria, Scenario 7; placement: Clarification 2026-12-17, Figma `1:19111`]

### Edge Cases

- **Location's zone unknown or missing.** When the zone is missing or isn't one the app can translate into a real zone (today every STG location, whose zone arrives as the proxy's "UTC" placeholder), the clock shows the device's time instead of a fixed server offset, and the app logs the problem. This is a fallback; the fix is the server sending a real zone. [Source: Clarification 2026-12-18, PO; ADO-429062 — Description]
- **Daylight saving change while Home is on screen.** The clock follows the zone's rule for the current instant, not the offset in force when the location was set. [Source: ADO-429062 — General Rules, Clock; `docs/product/features/location-and-home.md` — Clock]
- **Location removed between list load and Set Location.** Home opens anyway; nothing new is built for it. The re-check after a restart still drops a location the server no longer has, with the "Invalid location" toast, and a flow started there shows its usual error. Today's "Invalid location" and "The location could not be set. Please try again." toasts at Set Location no longer occur. [Source: Clarification 2026-12-17, PO + native team; `docs/product/features/location-and-home.md` — Re-check of a restored location]
- **Flows after Home** need the location's visitor types, arrival instructions, contractor badging setup and automatic checkout rule; they take them from the location as listed, with no further request. [Source: Clarification 2026-12-17]
- **Setup read when the list loaded.** A portal change to a location's setup after the list loaded is not seen until the list is loaded again (Refresh Page or the next Location select); today the same holds from Set Location on. [Source: `docs/product/features/location-and-home.md` — ISN Contractor tile, Gaps "Badging toggle is not live"]
- **Language switch** (planned, P1): the date's weekday and month follow the kiosk language, not the device region. [Source: `acceptance/home-and-chrome.feature` — "Switch the language"] **Known follow-up**: this work item's shared clock text uses English weekday and month names (English is the only language today); the language-switch work item must make them follow the kiosk language. [Source: `/speckit-analyze` C4, user, 2026-12-21]
- Idle: Location select and Home are not watched by the inactivity timer; nothing changes here. [Source: `docs/product/features/inactivity-timeout.md`]

## Requirements *(mandatory)*

### Functional Requirements

**Clock**
- **FR-001**: After Set Location, the clock MUST show the current time in the selected location's time zone, with daylight saving, on every screen that shows the clock. [Source: ADO-429062 — General Rules, Clock]
- **FR-002**: Before a location is set, Location select MUST show the device time, as today. [Source: ADO-429062 — General Rules, Clock]
- **FR-003**: The clock MUST show 12-hour time with AM/PM and the date as weekday, month and day (e.g. "9:18 AM" / "Tuesday, April 19"), identical on Android and iPad, whatever the device's region or 24-hour setting. [Source: ADO-429062 — General Rules, Clock]
- **FR-004**: The clock MUST NOT show a time zone label next to the time. [Source: ADO-429062 — General Rules, Clock]
- **FR-005**: The location's time zone MUST come from the server; the kiosk MUST NOT hard-code or guess a location's time zone. [Source: ADO-429062 — General Rules, Clock] Translating the zone name the server sends into a real zone (the app's existing list of the 13 VMS zones) is not a guess and stays; a wrong zone is fixed in the server data, not in the app. [Source: user, 2026-12-17, `/speckit-specify`]
- **FR-005a**: When the location's zone is missing or isn't one the app can translate into a real zone, the clock MUST show the device's time (same format as FR-003) instead of the server's fixed offset, and the app MUST log that the zone could not be resolved (zone name and location id only, no visitor data). [Source: Clarification 2026-12-18, PO]

**Set Location**
- **FR-006**: Location select MUST have exactly one Set Location button, at the bottom right of the screen as in Figma `1:19111` / `1:19136`, on both platforms; the iPad navigation bar MUST NOT show one. [Source: ADO-429062 — General Rules, Set Location; placement: Clarification 2026-12-17, PO + design]
- **FR-007**: Set Location MUST stay disabled until a location is picked. [Source: ADO-429062 — General Rules, Set Location; `acceptance/location.feature`]
- **FR-008**: Tapping Set Location MUST open Home for the picked location using what the location list already loaded, without requesting that location's details from the server. [Source: ADO-429062 — General Rules, Set Location]
- **FR-008a**: The location list MUST give the kiosk each location's full setup (time zone, visitor types with their requirements, arrival instructions, contractor badging setup, automatic checkout rule), so every flow after Home works with no further location request. [Source: Clarification 2026-12-17; web kiosk precedent: VMS `GET /locations`, `docs/research/kiosk-api-layer/report.md` on `chore/stg-apis-temporary-proxy`]

**Welcome block**
- **FR-009**: Home MUST show "Welcome to" and the location name only; the account (hiring client) name MUST NOT be shown. [Source: ADO-429062 — General Rules, Welcome block]

**Action buttons**
- **FR-010**: Home MUST show four text buttons, without icons, in one centered column of equal width, in this order: "New Visitor", "Prescheduled or Returning Visitor", "ISN Contractor", "Check Out". [Source: ADO-429062 — General Rules, Action buttons]
- **FR-011**: "New Visitor" and "Prescheduled or Returning Visitor" MUST be filled primary blue; "ISN Contractor" MUST be filled dark grey; "Check Out" MUST be an outline button (white, blue border, blue text). [Source: ADO-429062 — General Rules, Action buttons]
- **FR-012**: Each button MUST be 500 wide and 64 tall (pt / dp), 32 apart. [Source: ADO-429062 — General Rules, Action buttons]
- **FR-013**: "ISN Contractor" MUST be shown at every location, whatever the location's contractor badging setting; that setting only affects QuickCheck later in the flow. [Source: ADO-429062 — General Rules, Action buttons; Rev 18]
- **FR-014**: Each button MUST open the same flow as today (Register a New Visit, Check In, contractor scan, Check Out). [Source: ADO-429062 — Acceptance Criteria, Scenario 11]
- **FR-015**: The column MUST stay centered on screen in landscape. The app is used in landscape only; portrait is not supported. [Source: ADO-429062 — General Rules, Action buttons; landscape only: Clarification 2026-12-21, user]

### Key Entities

- **Location (as listed)**: one site of the signed-in account, as shown in the Location select list, now with its full kiosk setup: name, time zone, visitor types with their requirements, arrival instructions, contractor badging setup and automatic checkout rule. It is everything Home and the later flows need.
- **Location time zone**: the site's real time zone, from which the local time and daylight saving are computed; never inferred by the kiosk.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On both tablets, for a location whose zone differs from the device's, the Home clock matches the location's local time to the minute, including across a daylight saving boundary, in 100% of checks.
- **SC-002**: With the device set to a 24-hour, day-first region, the clock text on Android and iPad is identical for the same instant and location.
- **SC-003**: Neither Home nor Location select shows a time zone label next to the clock.
- **SC-004**: Set Location to Home makes no location detail request (network inspector), and the iPad Location select shows exactly one Set Location.
- **SC-005**: Home shows ISN Contractor at 100% of tested locations, including those with contractor badging off, and each of the four buttons opens its flow.

## Figma User Flow

**Figma**: CheckPoint App file, section *Start Point* — [section](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19109&m=dev) (`1:19109`); Home *Visitor Home Screen* `1:19148`; Location select *Visitor Home Screen* `1:19111` (nothing picked), `1:19123`, `1:19136` (location picked, Set Location enabled). Canvas 1194 × 834 (landscape). [Source: Clarification 2026-12-17, user]
**Screen Flow**: Location select shows the clock (time over date) at the top left, "Please Select a Location" with the "Select a Visitor Location" dropdown centered, and one "Set Location" button at the bottom right, disabled until a location is picked. Home shows the top bar (menu, language, ISN mark), the clock at the top left, then, centered, "Welcome to" and the location name, and a 500-wide column of four 64-tall buttons, 32 apart: "New Visitor" and "Prescheduled or Returning Visitor" filled blue, "ISN Contractor" filled dark grey, "Check Out" outline. No account name, no time zone label, no icons.

> **Design Scope** — Home
> - Clock (reason: modified — 12-hour time with AM/PM and weekday, month, day on both platforms; no time zone label; location's zone)
> - Welcome block (reason: modified — account (hiring client) name removed)
> - Action buttons (reason: modified — three icon tiles side by side plus Check Out below become four text buttons in one centered column, 500 × 64, 32 apart)
> - ISN Contractor button (reason: modified — dark grey filled, always shown)
> - Check Out button (reason: modified — outline style)

> **Design Scope** — Location select
> - Clock (reason: modified — fixed 12-hour format on both platforms; no time zone label)
> - Set Location in the iPad navigation bar (reason: modified — removed)
> - Set Location (reason: modified — the only one, at the bottom right of the screen; opens Home without a wait or a loading lock)

## Tablet & Kiosk Behaviour *(mandatory)*

- **Orientation**: landscape only, as in Figma; the app is never used in portrait, so neither screen gets a portrait layout. This departs from the hub's "portrait must fill" rule (hub constitution §12, ADR-0002 Proposed) by the user's decision. [Source: Clarification 2026-12-21, user]
- **Keyboard**: unchanged; only the Location select filter field opens it.
- **Idle / timeout**: Location select and Home are not watched by the inactivity timer; Home is where a flow returns after a timeout. No change. [Source: `docs/product/features/inactivity-timeout.md`]
- **Visitor data**: none on these screens. Removing the account name reduces what an unattended Home shows.

## Contract Impact

- **Endpoint(s)**: the location list (`GET /locations`) and the location detail (`GET /locations/{id}`) of the kiosk BFF; the VMS time zone lookup the web kiosk uses (`GET /time-zones`) on the BFF side.
- **Change**: **Additive.** (1) Each location in the list gains the kiosk setup the location detail returns today (visitor types with requirements, arrival instructions, contractor badging setup, automatic checkout rule); nothing is removed, and the location detail stays for installed builds and the re-check after a restart. [Source: Clarification 2026-12-17] (2) The location's zone must reach the app as a real zone that follows daylight saving: today VMS sends only a numeric zone id and the STG proxy fills a "UTC" placeholder; this is fixed in the server data, not the app. The BFF (and the STG proxy until then) must resolve VMS's numeric zone id through VMS's time zone lookup, as the web kiosk does, and send the zone in the format the contract defines. The device-time fallback (FR-005a) covers a failure, not this. [Source: user, 2026-12-17; Clarification 2026-12-18, PO]
- **Consumers**: native app (both platforms); the kiosk Mockoon files (changed by this work item). The kiosk BFF and the STG proxy must build the same list later; that change is a separate work item for the BFF team and is not awaited here. [Source: Clarification 2026-12-18, user] The web kiosk calls VMS directly and is not affected.
- **Installed builds**: a build that hasn't updated ignores the new list fields and keeps calling the location detail at Set Location; the detail must keep working.
- **Levers**: the list's North Gate and Refinery Main Entrance must carry the same setup their detail responses carry today; a mock location in a zone other than the tablet's; a location whose zone the app can't resolve, to prove the device-time fallback (FR-005a). Existing: North Gate (contractor badging off), Refinery Main Entrance (on).

## Android / iPad Parity Notes

- **Must be identical**: clock text and format for the same instant and location, no zone label, welcome block, button order, labels, styles, size and spacing, ISN Contractor always shown, one Set Location, what each button opens.
- **Accepted platform-convention differences**: none for these screens; today's iPad device-locale clock is the difference this work item removes.

## Assumptions

- The clock on Location select keeps switching to the picked location's zone as soon as a location is picked (before Set Location), as today; the PBI calls the current logic correct. [Source: `acceptance/location.feature` — "The header clock follows the location's time zone" (`@verified-web`); ADO-429062 — Description, "The app logic is correct"]
- The repo scenario `acceptance/home-and-chrome.feature` — "ISN Contractor is hidden when contractor badging is off" (`@D34`) is replaced by User Story 3, scenario 1. [Source: ADO-429062 — Rev 18 Description]
- Button labels are "New Visitor", "Prescheduled or Returning Visitor", "ISN Contractor", "Check Out", the same in the CheckPoint App Figma, the work item and the repo. [Source: Figma `1:19148`; ADO-429062 — General Rules, Action buttons; `acceptance/home-and-chrome.feature` — "The home shows the four actions"]
- The app keeps its list that translates the 13 VMS zone names into real zones; the UTC clock on STG is a data problem (the STG proxy's placeholder), fixed on the server side. [Source: user, 2026-12-17; ADO-429062 — Description, "The app logic is correct"]
- The once-per-restart re-check of a restored location is unchanged; this work item only changes what Set Location does. [Source: ADO-429062 — Scope ("Set Location button and what happens when it is tapped"), Scenario 6]
- The contractor badging setting still drives QuickCheck later in the contractor flow. [Source: ADO-429062 — General Rules, Action buttons]
- This work item is verified against Mockoon. On STG, until the BFF or proxy sends the full setup and real zones, the clock shows the tablet's time (FR-005a) and the flows after Home lack the location setup; that is expected and not a defect of this work item. [Source: Clarification 2026-12-18, user]
- The location list is fetched in one call with every location's setup, whatever its size or load time; no paging or trimming is added. [Source: Clarification 2026-12-18, user; web kiosk precedent: VMS `GET /locations`]

## Out of Scope

- Language control and the top bar menu. [Source: ADO-429062 — Scope]
- The web kiosk, the wrapper and other ISN apps.
- The kiosk BFF and the STG proxy changes (full setup in the list, real zones): a separate work item for the BFF team. [Source: Clarification 2026-12-18, user]
- Limiting, paging or measuring the size of the location list. [Source: Clarification 2026-12-18, user]
- Portrait orientation: the app is used in landscape only. [Source: Clarification 2026-12-21, user]

## Open Questions

None.
