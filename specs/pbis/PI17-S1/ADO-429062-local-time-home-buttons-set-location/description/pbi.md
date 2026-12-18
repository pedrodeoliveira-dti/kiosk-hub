# ADO-429062: CheckPoint App - Show the location's local time, fix the Home buttons layout and simplify Set Location

> Verbatim copy of Azure DevOps work item 429062, fetched 2026-12-17T14:05:00Z by `/speckit-specify`.
> Source language preserved. Email addresses omitted; secrets redacted as `[REDACTED: <kind>]` (0 redactions).

| Field | Value |
|---|---|
| Link | https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429062 |
| Type / State / Reason | Mobile Engineering PBI / Committed / Moved to state Committed |
| Area / Iteration | `ISN\Ninja Storm` / `ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4)` |
| Story Points / Effort | 8 / 8 |
| Tags | New Commit |
| Assigned To / Created By / Changed By | Clara Cordeiro Mariano (External) / Clara Cordeiro Mariano (External) / Wagner de Oliveira Ferreira Duarte (External) |
| Created / Changed | 2026-11-26T18:53:57.89Z / 2026-12-17T13:57:50.173Z |
| Parent | 429068 |

## Description

Spike 429071 compared the CheckPoint App (Android and iPad) with the web kiosk in the wrapper, from login to Home. On Location selection and Home, these differences are still open:

- **Clock shows UTC.** Android shows "5:38 PM · UTC" and iPad "15:59 · UTC" where the web shows "07:59 AM" for a Pacific location.
  - The app logic is correct: before a location is set the clock uses the device's zone, and after Set Location it switches to the location's zone.
  - The data is missing. VMS sends the location's zone only as a numeric `timeZoneId`; the web resolves it with `GET /time-zones` (`ianaIdentifier`) and applies daylight saving. The STG proxy doesn't make that call and fills `timeZone` with a "UTC" placeholder, so the clock jumps from 9:16 AM to 12:16 PM · UTC when the location is set.
  - On the mock, which sends a full time zone, the iPad shows the right time (8:05 · CST).
  - The iPad also uses a 24-hour clock with the day first ("15:59", "Wednesday, 2 December"), and both platforms add a time zone label that the web doesn't show.
- **Action buttons use a different layout.** The app shows New Visitor, Prescheduled or Returning Visitor and ISN Contractor as three blue tiles with icons side by side, with Check Out below. The web shows four buttons stacked in one centered column, with ISN Contractor in dark grey and Check Out as an outline button.
- **ISN Contractor visibility.** The web shows ISN Contractor at every location; the location's contractor scanning setting only turns QuickCheck on later. The app hides it when contractor scanning is off (seen on the mock at North Gate). This needs a product decision.
- **Account name under the location.** The app shows the account (hiring client) name under the location name, e.g. "RAVS Owner Client 6 (ISN Test)" or "Acme Refining". The web shows only "Welcome to" and the location name.
- **Set Location makes an extra request.** The web goes straight to Home with the location already loaded. The app calls `GET /locations/{id}`, locks the inputs while it runs, and on failure shows an error and stays on Location. Both end on Home; the spike calls it an API detail, not a bug.
- **Set Location appears twice on iOS.** The iPad shows a second Set Location in the navigation bar, with the same action and enable rule as the one under the dropdown. Android and the web have one.

### Scenario

An admin sets the kiosk up for a location, and then visitors and contractors use it. Location selection should take the admin to Home in one step. Home is the first screen every visitor sees, so it should show the local time at that site and make the entry points easy to tell apart.

### Scope

- Location selection: clock, Set Location button and what happens when it is tapped.
- Home: clock, welcome block, action buttons and when ISN Contractor is shown.
- Both platforms (Android and iOS).
- Not included: language control and top bar menu.

### General Rules

**Clock**

- After Set Location, the clock shows the current time in the selected location's time zone, with daylight saving, on every screen that shows the clock.
- Before a location is set, Location selection shows the device time, as today.
- Format: 12-hour time with AM/PM, and the date as weekday, month and day, e.g. "9:18 AM" / "Tuesday, April 19".
- The format is the same on both platforms, whatever the device's region or 24-hour setting.
- No time zone label next to the time (today "· UTC", "· CST").
- The app reads the location's time zone from the API (timeZone, ideally with the IANA id). No time zone is hard-coded or guessed in the app.

**Set Location**

- One Set Location button, under the location dropdown, on both platforms. The second one in the iOS navigation bar is removed.
- Set Location stays disabled until a location is picked, as today.
- Set Location opens Home with the data already loaded by the location list, with no extra GET /locations/{id}, as the web does.

**Welcome block**

- "Welcome to" and the location name only. The account (hiring client) name is removed.

**Action buttons**

- Four buttons in one centered column, all the same width, in this order: New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out.
- New Visitor and Prescheduled or Returning Visitor are filled blue (primary). ISN Contractor is filled dark grey. Check Out is an outline button: white with a blue border and blue text.
- Text only, no icons. Buttons are 500 wide and 64 tall (pt / dp), 32 apart.
- ISN Contractor is shown at every location, whatever the location's contractor scanning setting. That setting only affects QuickCheck later in the flow.
- Each button opens the same flow as today.
- The column stays centered in landscape and portrait.

## Acceptance Criteria

### Clock

**Scenario 1: Clock before a location is set**

**Given** the admin is on Location selection and no location is set

**When** the screen loads

**Then** the clock shows the device's current time and date

**And** it uses the 12-hour format, e.g. "9:18 AM" / "Tuesday, April 19"

**Scenario 2: Clock after Set Location**

**Given** the device is in one time zone and the selected location is in another

**When** the admin taps Set Location

**Then** Home shows the current time in the location's time zone

**And** the time follows daylight saving for that zone

**Scenario 3: Same format on every device**

**Given** the device's region uses a 24-hour clock or day-first dates

**When** Location selection or Home loads

**Then** the clock still shows 12-hour time with AM/PM and the date as weekday, month and day

**Scenario 4: No time zone label**

**Given** a location is set

**When** Home loads

**Then** the clock shows the time and the date only

**And** no time zone label (such as "· UTC" or "· CST") appears next to the time

### Set Location

**Scenario 5: Set Location needs a location**

**Given** the admin is on Location selection

**And** no location is picked

**When** the screen loads

**Then** Set Location is disabled

**And** it becomes enabled once a location is picked

**Scenario 6: Set Location goes straight to Home**

**Given** the admin picked a location

**When** they tap Set Location

**Then** Home opens with that location

**And** the app does not call GET /locations/{id}

**Scenario 7: One Set Location on iOS**

**Given** the admin is on Location selection on the iPad

**When** the screen loads

**Then** Set Location appears only under the location dropdown

**And** the navigation bar has no Set Location

### Home

**Scenario 8: Welcome block**

**Given** a location is set

**When** Home loads

**Then** it shows "Welcome to" and the location name

**And** it does not show the account (hiring client) name

**Scenario 9: Action buttons**

**Given** a location is set

**When** Home loads

**Then** it shows four text buttons in one centered column, in this order: New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out

**And** New Visitor and Prescheduled or Returning Visitor are filled blue, ISN Contractor is filled dark grey and Check Out is an outline button

**And** the buttons have no icons and the same width

**Scenario 10: ISN Contractor with contractor scanning off**

**Given** the location has contractor scanning turned off

**When** Home loads

**Then** ISN Contractor is shown in its usual place, with the other three buttons

**Scenario 11: Each button opens its flow**

**Given** the visitor is on Home

**When** they tap one of the buttons

**Then** New Visitor opens Register a New Visit, Prescheduled or Returning Visitor opens Check In, ISN Contractor opens the contractor scan and Check Out opens Check Out

## Other Fields

| Field | Value |
|---|---|
| TEST-ISNScrum.ISNetworldProduct | CheckPoint |
| Custom.Prioritization | 2 - Quarterly Roadmap Items |
| Custom.QAAutomation | Automatable |
| Custom.ExcludefromTAT | No |
| Microsoft.VSTS.Common.BacklogPriority | 1450336 |
| System.BoardColumn | Committed |
| Custom.CommittedDate | 2026-12-17T13:30:52.097Z |
| Microsoft.VSTS.Common.ActivatedDate | 2026-12-17T13:31:03.51Z |
| Microsoft.VSTS.Common.ActivatedBy | Clara Cordeiro Mariano (External) |
| Microsoft.VSTS.Common.StateChangeDate | 2026-12-17T13:31:03.51Z |
| System.CommentCount | 2 |
| Custom.ProjectSMEsandParticipants | URL with Spreadsheet: https://isnetworld.sharepoint.com/:x:/r/Shared%20Documents/Products/Administrative/R%20%26%20D%20Tax%20Credit%20Template%20and%20QRGs/Time%20and%20Effort%20Summary%20-%20Template%20-%20Level%204%20-%20Internal%20Use%20Only.xlsx?d=w10 |
| Custom.TestingProcessandReminders | https://knowledge.isnetworld.com/s/article/Azure-DevOps-Testing-Publishing-Process2 |

## Relations

| Relation | ID | Type | Title | State |
|---|---|---|---|---|
| Parent | [429068](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429068) | Feature | CheckPoint App - Functional Validation & UI/UX Improvements | New |
| Child | [429263](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429263) | Task | Development | In Progress |
| Child | [429264](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429264) | Task | Code Review | To Do |
| Child | [429275](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429275) | Task | Code Review | To Do |
| Child | [429276](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429276) | Task | Create Test Plan | To Do |
| Child | [429277](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429277) | Task | Design Review | To Do |
| Child | [429278](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429278) | Task | QA Test | To Do |
| Related | [429009](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429009) | Mobile Engineering PBI | CheckPoint App - Shared Components: Keyboard and Scroll Behavior | Approved |
| Related | [429020](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429020) | Mobile Engineering PBI | CheckPoint App - Is This You? dialog | New |
| Related | [429113](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429113) | Mobile Engineering PBI | CheckPoint App - QA Test Case Creation: Home & Location Selection | Approved |
| Related | [429114](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429114) | Mobile Engineering PBI | CheckPoint App - QA Test Case Creation: Check- In | New |
| Related | [429185](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429185) | Mobile Engineering PBI | CheckPoint App - E2E Validation: Home, Location Selection & Log Out | New |
| Related | [429188](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429188) | Mobile Engineering PBI | CheckPoint App - E2E Validation: Check- In | New |
| Tested By | [434361](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434361) | Test Case | Validate clock behavior before a location is set | Design |
| Tested By | [434362](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434362) | Test Case | Validate clock behavior after a location is set | Design |
| Tested By | [434363](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434363) | Test Case | Validate same clock format on all devices | Design |
| Tested By | [434365](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434365) | Test Case | Validate no time zone label | Design |
| Tested By | [434366](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434366) | Test Case | Validate Set Location requires that a location is set | Design |
| Tested By | [434373](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434373) | Test Case | Validate setting location navigates the user straight to home | Design |
| Tested By | [434385](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434385) | Test Case | Validate one Set Location on iOS | Design |
| Tested By | [434386](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434386) | Test Case | Validate Welcome To block behavior | Design |
| Tested By | [434469](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434469) | Test Case | Validate action buttons | Design |
| Tested By | [434470](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434470) | Test Case | Validate ISN Contractor is present with contractor scanning off | Design |
| Tested By | [434472](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/434472) | Test Case | Validate each button on home opens its own flow | Design |

## Comments

### Clara Cordeiro Mariano (External) — 2026-11-26T18:53:57.890Z

Copied with all links from #429009

### Clara Cordeiro Mariano (External) — 2026-12-15T19:06:06.673Z

**Open question:**
- **ISN Contractor visibility** — At a location with contractor scanning off, should Home hide ISN Contractor (app today) or always show it (web)? The ISN Contractor display logic is being checked.

## History

| Rev | Date | Changed By | Changed fields |
|---|---|---|---|
| 1 | 2026-11-26T18:53:57.89Z | Clara Cordeiro Mariano (External) | Custom.ExcludefromTAT: — → No<br>Custom.Prioritization: — → 2 - Quarterly Roadmap Items<br>Custom.ProjectSMEsandParticipants: changed<br>Custom.TestingProcessandReminders: changed<br>Microsoft.VSTS.Common.AcceptanceCriteria: changed<br>Microsoft.VSTS.Common.StateChangeDate: — → 2026-11-26T18:53:57.89Z<br>System.AreaPath: — → ISN\Ninja Storm<br>System.AssignedTo: — → Clara Cordeiro Mariano (External)<br>System.BoardColumn: — → New<br>System.BoardColumnDone: — → False<br>System.CommentCount: — → 1<br>System.CreatedBy: — → Clara Cordeiro Mariano (External)<br>System.CreatedDate: — → 2026-11-26T18:53:57.89Z<br>System.Description: changed<br>System.History: changed<br>System.IterationPath: — → ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4)<br>System.Reason: — → Moved to state New<br>System.State: — → New<br>System.Tags: — → —<br>System.TeamProject: — → ISN<br>System.Title: — → CheckPoint App - UI/UX Improvements: Home & Location Selection<br>System.WorkItemType: — → Mobile Engineering PBI<br>TEST-ISNScrum.ISNetworldProduct: — → Visitor Management<br>WEF_05E16A2D87974507BB7EB28D6DE44431_Kanban.Column: — → New<br>WEF_05E16A2D87974507BB7EB28D6DE44431_Kanban.Column.Done: — → False<br>WEF_7CB4C0468E724FECBD58068B27F15AFE_Kanban.Column: — → New<br>WEF_7CB4C0468E724FECBD58068B27F15AFE_Kanban.Column.Done: — → False<br>WEF_B75B20A613A5413BA7B82E6589D16A19_Kanban.Column: — → New<br>WEF_B75B20A613A5413BA7B82E6589D16A19_Kanban.Column.Done: — → False |
| 2 | 2026-11-26T18:59:49.783Z | Clara Cordeiro Mariano (External) | System.Title: CheckPoint App - UI/UX Improvements: Home & Location Selection → CheckPoint App - Functional Improvements: Home & Location Selection |
| 3 | 2026-11-27T11:49:05.933Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: — → 1450372 |
| 4 | 2026-11-27T18:45:26.453Z | Clara Cordeiro Mariano (External) | System.Title: CheckPoint App - Functional Improvements: Home & Location Selection → CheckPoint App - Functional Improvements: Log In, Home, Location Selection & Log Out |
| 5 | 2026-11-30T13:56:23.9Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Scheduling.Effort: — → 8<br>Microsoft.VSTS.Scheduling.StoryPoints: — → 8 |
| 6 | 2026-12-01T12:16:16.437Z | Clara Cordeiro Mariano (External) | System.Title: CheckPoint App - Functional Improvements: Log In, Home, Location Selection & Log Out → CheckPoint App - Functional Improvements: Home, Location Selection & Log Out |
| 7 | 2026-12-01T17:48:18.28Z | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4) → ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) |
| 8 | 2026-12-01T18:00:52.65Z | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) → ISN\Ninja Storm\PI17 S3 (Jan 19 - Feb 1) |
| 9 | 2026-12-01T18:48:43.347Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.StateChangeDate: 2026-11-26T18:53:57.89Z → 2026-12-01T18:48:43.347Z<br>System.BoardColumn: New → Approved<br>System.Reason: Moved to state New → Moved to state Approved<br>System.State: New → Approved<br>WEF_05E16A2D87974507BB7EB28D6DE44431_Kanban.Column: New → Approved<br>WEF_7CB4C0468E724FECBD58068B27F15AFE_Kanban.Column: New → Approved<br>WEF_B75B20A613A5413BA7B82E6589D16A19_Kanban.Column: New → — |
| 10 | 2026-12-02T17:17:18.387Z | Clara Cordeiro Mariano (External) | System.Title: CheckPoint App - Functional Improvements: Home, Location Selection & Log Out → CheckPoint App - Functional Improvements: Home & Location Selection |
| 11 | 2026-12-14T21:35:54.483Z | Sohaila Herman | TEST-ISNScrum.ISNetworldProduct: Visitor Management → CheckPoint |
| 12 | 2026-12-15T17:46:55.697Z | Clara Cordeiro Mariano (External) | System.Description: changed<br>System.Title: CheckPoint App - Functional Improvements: Home & Location Selection → CheckPoint App - Show the location's local time, fix the Home buttons layout and simplify Set Location |
| 13 | 2026-12-15T17:47:02.897Z | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S3 (Jan 19 - Feb 1) → ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) |
| 14 | 2026-12-15T18:56:50.967Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: 1450372 → 1450336 |
| 15 | 2026-12-15T18:58:25.023Z | Clara Cordeiro Mariano (External) | System.Description: changed |
| 16 | 2026-12-15T19:04:51.987Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed |
| 17 | 2026-12-15T19:06:06.673Z | Clara Cordeiro Mariano (External) | System.CommentCount: 1 → 2<br>System.History: changed |
| 18 | 2026-12-16T12:26:34.393Z | Clara Cordeiro Mariano (External) | System.Description: changed |
| 19 | 2026-12-16T12:27:51.92Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed |
| 20 | 2026-12-16T12:28:22.057Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed |
| 21 | 2026-12-17T13:30:06.943Z | Clara Cordeiro Mariano (External) | System.Tags: — → New Commit |
| 22 | 2026-12-17T13:30:19.583Z | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) → ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4) |
| 23 | 2026-12-17T13:31:03.51Z | Clara Cordeiro Mariano (External) | Custom.CommittedDate: — → 2026-12-17T13:30:52.097Z<br>Custom.QAAutomation: — → Automatable<br>Microsoft.VSTS.Common.ActivatedBy: — → Clara Cordeiro Mariano (External)<br>Microsoft.VSTS.Common.ActivatedDate: — → 2026-12-17T13:31:03.51Z<br>Microsoft.VSTS.Common.StateChangeDate: 2026-12-01T18:48:43.347Z → 2026-12-17T13:31:03.51Z<br>System.BoardColumn: Approved → Committed<br>System.Reason: Moved to state Approved → Moved to state Committed<br>System.State: Approved → Committed<br>WEF_05E16A2D87974507BB7EB28D6DE44431_Kanban.Column: Approved → Committed<br>WEF_7CB4C0468E724FECBD58068B27F15AFE_Kanban.Column: Approved → Committed |
| 24 | 2026-12-17T13:57:50.173Z | Wagner de Oliveira Ferreira Duarte (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed |

<details><summary>Rev 1 — Custom.ProjectSMEsandParticipants</summary>

URL with Spreadsheet: https://isnetworld.sharepoint.com/:x:/r/Shared%20Documents/Products/Administrative/R%20%26%20D%20Tax%20Credit%20Template%20and%20QRGs/Time%20and%20Effort%20Summary%20-%20Template%20-%20Level%204%20-%20Internal%20Use%20Only.xlsx?d=w10

</details>

<details><summary>Rev 1 — Custom.TestingProcessandReminders</summary>

https://knowledge.isnetworld.com/s/article/Azure-DevOps-Testing-Publishing-Process2

</details>

<details><summary>Rev 1 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

**Design Reference:** [Checkpoint App – Figma](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15707-16324&m=dev)

</details>

<details><summary>Rev 1 — System.Description</summary>

Home, location picker, top bar, language selector, general navigation

</details>

<details><summary>Rev 1 — System.History</summary>

Copied with all links from #429009

</details>

<details><summary>Rev 12 — System.Description</summary>

Spike 429071 compared the CheckPoint App (Android and iPad) with the web kiosk in the wrapper, from login to Home. On Location selection and Home, these differences are still open:

- **Clock shows UTC.** Android shows "5:38 PM · UTC" and iPad "15:59 · UTC" where the web shows "07:59 AM" for a Pacific location.
  - The app logic is correct: before a location is set the clock uses the device's zone, and after Set Location it switches to the location's zone.
  - The data is missing. VMS sends the location's zone only as a numeric `timeZoneId`; the web resolves it with `GET /time-zones` (`ianaIdentifier`) and applies daylight saving. The STG proxy doesn't make that call and fills `timeZone` with a "UTC" placeholder, so the clock jumps from 9:16 AM to 12:16 PM · UTC when the location is set.
  - On the mock, which sends a full time zone, the iPad shows the right time (8:05 · CST).
  - The iPad also uses a 24-hour clock with the day first ("15:59", "Wednesday, 2 December"), and both platforms add a time zone label that the web doesn't show.
- **Action buttons use a different layout.** The app shows New Visitor, Prescheduled or Returning Visitor and ISN Contractor as three blue tiles with icons side by side, with Check Out below. The web shows four buttons stacked in one centered column, with ISN Contractor in dark grey and Check Out as an outline button.
- **ISN Contractor visibility.** The web shows ISN Contractor at every location; the location's contractor scanning setting only turns QuickCheck on later. The app hides it when contractor scanning is off (seen on the mock at North Gate). This needs a product decision.
- **Account name under the location.** The app shows the account (hiring client) name under the location name, e.g. "RAVS Owner Client 6 (ISN Test)" or "Acme Refining". The web shows only "Welcome to" and the location name.
- **Set Location makes an extra request.** The web goes straight to Home with the location already loaded. The app calls `GET /locations/{id}`, locks the inputs while it runs, and on failure shows an error and stays on Location. Both end on Home; the spike calls it an API detail, not a bug.
- **Set Location appears twice on iOS.** The iPad shows a second Set Location in the navigation bar, with the same action and enable rule as the one under the dropdown. Android and the web have one.

### Scenario

An admin sets the kiosk up for a location, and then visitors and contractors use it. Location selection should take the admin to Home in one step. Home is the first screen every visitor sees, so it should show the local time at that site and make the entry points easy to tell apart.

### Scope

- Location selection: clock, Set Location button and what happens when it is tapped.
- Home: clock, welcome block, action buttons and when ISN Contractor is shown.
- Both platforms (Android and iOS).
- Not included: language control and top bar menu.

### General Rules

**Clock**

- After Set Location, the clock shows the current time in the selected location's time zone, with daylight saving, on every screen that shows the clock.
- Before a location is set, Location selection shows the device time. This is today's behavior and stays.
- Format: 12-hour time with AM/PM, and the date as weekday, month and day, e.g. "9:18 AM" / "Tuesday, April 19".
- The format is the same on both platforms whatever the device's region or 24-hour setting.
- No time zone label next to the time (today "· UTC", "· CST").
- The app reads the location's time zone from the API (`timeZone`, ideally with the IANA id). No time zone is hard-coded or guessed in the app.

**Set Location**

- One Set Location button, under the location dropdown, on both platforms. The second one in the iOS navigation bar is removed.
- Set Location stays disabled until a location is picked, as today.
- [CONFIRM] Set Location opens Home with the data already loaded by the location list, with no extra `GET /locations/{id}`, as the web does. If the list doesn't carry everything Home needs.

**Welcome block**

- "Welcome to" and the location name only. The account (hiring client) name is removed.

**Action buttons**

- Four buttons in one centered column, all the same width, in this order: New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out.
- New Visitor and Prescheduled or Returning Visitor are filled blue (primary). ISN Contractor is filled dark grey. Check Out is an outline button: white with a blue border and blue text.
- Text only, no icons. Buttons are 500 wide and 64 tall, 32 apart.
- Each button opens the same flow as today.
- [CONFIRM] Whether ISN Contractor shows at a location with contractor scanning off follows the product decision in open question 3.
- When ISN Contractor is not shown, the other three stay in the same column and order, with no empty slot.
- The column stays centered in landscape and portrait.

</details>

<details><summary>Rev 15 — System.Description</summary>

Spike 429071 compared the CheckPoint App (Android and iPad) with the web kiosk in the wrapper, from login to Home. On Location selection and Home, these differences are still open:

- **Clock shows UTC.** Android shows "5:38 PM · UTC" and iPad "15:59 · UTC" where the web shows "07:59 AM" for a Pacific location.
  - The app logic is correct: before a location is set the clock uses the device's zone, and after Set Location it switches to the location's zone.
  - The data is missing. VMS sends the location's zone only as a numeric `timeZoneId`; the web resolves it with `GET /time-zones` (`ianaIdentifier`) and applies daylight saving. The STG proxy doesn't make that call and fills `timeZone` with a "UTC" placeholder, so the clock jumps from 9:16 AM to 12:16 PM · UTC when the location is set.
  - On the mock, which sends a full time zone, the iPad shows the right time (8:05 · CST).
  - The iPad also uses a 24-hour clock with the day first ("15:59", "Wednesday, 2 December"), and both platforms add a time zone label that the web doesn't show.
- **Action buttons use a different layout.** The app shows New Visitor, Prescheduled or Returning Visitor and ISN Contractor as three blue tiles with icons side by side, with Check Out below. The web shows four buttons stacked in one centered column, with ISN Contractor in dark grey and Check Out as an outline button.
- **ISN Contractor visibility.** The web shows ISN Contractor at every location; the location's contractor scanning setting only turns QuickCheck on later. The app hides it when contractor scanning is off (seen on the mock at North Gate). This needs a product decision.
- **Account name under the location.** The app shows the account (hiring client) name under the location name, e.g. "RAVS Owner Client 6 (ISN Test)" or "Acme Refining". The web shows only "Welcome to" and the location name.
- **Set Location makes an extra request.** The web goes straight to Home with the location already loaded. The app calls `GET /locations/{id}`, locks the inputs while it runs, and on failure shows an error and stays on Location. Both end on Home; the spike calls it an API detail, not a bug.
- **Set Location appears twice on iOS.** The iPad shows a second Set Location in the navigation bar, with the same action and enable rule as the one under the dropdown. Android and the web have one.

### Scenario

An admin sets the kiosk up for a location, and then visitors and contractors use it. Location selection should take the admin to Home in one step. Home is the first screen every visitor sees, so it should show the local time at that site and make the entry points easy to tell apart.

### Scope

- Location selection: clock, Set Location button and what happens when it is tapped.
- Home: clock, welcome block, action buttons and when ISN Contractor is shown.
- Both platforms (Android and iOS).
- Not included: language control and top bar menu.

### General Rules

**Clock**

- After Set Location, the clock shows the current time in the selected location's time zone, with daylight saving, on every screen that shows the clock.
- Before a location is set, Location selection shows the device time. This is today's behavior and stays.
- Format: 12-hour time with AM/PM, and the date as weekday, month and day, e.g. "9:18 AM" / "Tuesday, April 19".
- The format is the same on both platforms whatever the device's region or 24-hour setting.
- No time zone label next to the time (today "· UTC", "· CST").
- The app reads the location's time zone from the API (`timeZone`, ideally with the IANA id). No time zone is hard-coded or guessed in the app.

**Set Location**

- One Set Location button, under the location dropdown, on both platforms. The second one in the iOS navigation bar is removed.
- Set Location stays disabled until a location is picked, as today.
- [CONFIRM] Set Location opens Home with the data already loaded by the location list, with no extra `GET /locations/{id}`, as the web does. If the list doesn't carry everything Home needs.

**Welcome block**

- "Welcome to" and the location name only. The account (hiring client) name is removed.

**Action buttons**

- Four buttons in one centered column, all the same width, in this order: New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out.
- New Visitor and Prescheduled or Returning Visitor are filled blue (primary). ISN Contractor is filled dark grey. Check Out is an outline button: white with a blue border and blue text.
- Text only, no icons. Buttons are 500 wide and 64 tall, 32 apart.
- Each button opens the same flow as today.
- When ISN Contractor is not shown, the other three stay in the same column and order, with no empty slot.
- The column stays centered in landscape and portrait.

</details>

<details><summary>Rev 16 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

**Scenario 1: Clock in the location's time**

**Given** a location is selected

**When** Home opens

**Then** the clock shows the current time in the location's time zone in the 12-hour format

**And** the date below it is the location's date

**Scenario 2: Clock before a location is set**

**Given** no location is set

**When** Location selection opens

**Then** the clock shows the device time in the 12-hour format with the date

**Scenario 3: Same format on any device setting**

**Given** the device uses a 24-hour clock or a non-US region

**When** the clock shows on Location selection or Home

**Then** it shows 12-hour time with AM/PM and the date as weekday, month and day (e.g. "Tuesday, April 19")

**And** no time zone label is shown

**Scenario 4: Single Set Location button**

**Given** the user is on Location selection on Android or iOS

**When** the screen renders

**Then** only the Set Location button under the dropdown is shown

**And** it stays disabled until a location is picked

**Scenario 5: Set Location goes straight to Home**

**Given** the user picked a location

**When** they tap Set Location

**Then** Home opens for that location

**And** no extra request for the location is made

**Scenario 6: Welcome block**

**Given** a location is selected

**When** Home opens

**Then** "Welcome to" and the location name are shown

**And** the account name (e.g. "Acme Refining") is not shown

**Scenario 7: Action buttons layout**

**Given** the location offers all four actions

**When** Home opens

**Then** New Visitor, Prescheduled or Returning Visitor, ISN Contractor and Check Out are shown in one centered column, in that order

**And** all four buttons have the same width and no icons

**Scenario 8: Action button styles**

**Given** Home is open

**When** the buttons render

**Then** New Visitor and Prescheduled or Returning Visitor are filled blue

**And** ISN Contractor is filled dark grey

**And** Check Out is an outline button with blue border and text

**Scenario 9: Actions open the same flows**

**Given** Home is open

**When** the user taps a button

**Then** New Visitor opens Register a New Visit, Prescheduled or Returning Visitor opens Check-In, ISN Contractor opens the contractor scan and Check Out opens Check Out, as today

**Scenario 10: ISN Contractor at a location with contractor scanning off** (pending the open question)

**Given** the selected location has contractor scanning off

**When** Home opens

**Then** ISN Contractor is shown or hidden as decided in the open question

**Scenario 11: ISN Contractor not offered**

**Given** ISN Contractor is not shown at the selected location

**When** Home opens

**Then** New Visitor, Prescheduled or Returning Visitor and Check Out stay in the same column and order

**And** no empty slot is left where ISN Contractor would be

</details>

<details><summary>Rev 17 — System.History</summary>

**Open question:**
- **ISN Contractor visibility** — At a location with contractor scanning off, should Home hide ISN Contractor (app today) or always show it (web)? The ISN Contractor display logic is being checked.

</details>

<details><summary>Rev 18 — System.Description</summary>

Spike 429071 compared the CheckPoint App (Android and iPad) with the web kiosk in the wrapper, from login to Home. On Location selection and Home, these differences are still open:

- **Clock shows UTC.** Android shows "5:38 PM · UTC" and iPad "15:59 · UTC" where the web shows "07:59 AM" for a Pacific location.
  - The app logic is correct: before a location is set the clock uses the device's zone, and after Set Location it switches to the location's zone.
  - The data is missing. VMS sends the location's zone only as a numeric `timeZoneId`; the web resolves it with `GET /time-zones` (`ianaIdentifier`) and applies daylight saving. The STG proxy doesn't make that call and fills `timeZone` with a "UTC" placeholder, so the clock jumps from 9:16 AM to 12:16 PM · UTC when the location is set.
  - On the mock, which sends a full time zone, the iPad shows the right time (8:05 · CST).
  - The iPad also uses a 24-hour clock with the day first ("15:59", "Wednesday, 2 December"), and both platforms add a time zone label that the web doesn't show.
- **Action buttons use a different layout.** The app shows New Visitor, Prescheduled or Returning Visitor and ISN Contractor as three blue tiles with icons side by side, with Check Out below. The web shows four buttons stacked in one centered column, with ISN Contractor in dark grey and Check Out as an outline button.
- **ISN Contractor visibility.** The web shows ISN Contractor at every location; the location's contractor scanning setting only turns QuickCheck on later. The app hides it when contractor scanning is off (seen on the mock at North Gate). This needs a product decision.
- **Account name under the location.** The app shows the account (hiring client) name under the location name, e.g. "RAVS Owner Client 6 (ISN Test)" or "Acme Refining". The web shows only "Welcome to" and the location name.
- **Set Location makes an extra request.** The web goes straight to Home with the location already loaded. The app calls `GET /locations/{id}`, locks the inputs while it runs, and on failure shows an error and stays on Location. Both end on Home; the spike calls it an API detail, not a bug.
- **Set Location appears twice on iOS.** The iPad shows a second Set Location in the navigation bar, with the same action and enable rule as the one under the dropdown. Android and the web have one.

### Scenario

An admin sets the kiosk up for a location, and then visitors and contractors use it. Location selection should take the admin to Home in one step. Home is the first screen every visitor sees, so it should show the local time at that site and make the entry points easy to tell apart.

### Scope

- Location selection: clock, Set Location button and what happens when it is tapped.
- Home: clock, welcome block, action buttons and when ISN Contractor is shown.
- Both platforms (Android and iOS).
- Not included: language control and top bar menu.

### General Rules

**Clock**

- After Set Location, the clock shows the current time in the selected location's time zone, with daylight saving, on every screen that shows the clock.
- Before a location is set, Location selection shows the device time, as today.
- Format: 12-hour time with AM/PM, and the date as weekday, month and day, e.g. "9:18 AM" / "Tuesday, April 19".
- The format is the same on both platforms, whatever the device's region or 24-hour setting.
- No time zone label next to the time (today "· UTC", "· CST").
- The app reads the location's time zone from the API (timeZone, ideally with the IANA id). No time zone is hard-coded or guessed in the app.

**Set Location**

- One Set Location button, under the location dropdown, on both platforms. The second one in the iOS navigation bar is removed.
- Set Location stays disabled until a location is picked, as today.
- Set Location opens Home with the data already loaded by the location list, with no extra GET /locations/{id}, as the web does.

**Welcome block**

- "Welcome to" and the location name only. The account (hiring client) name is removed.

**Action buttons**

- Four buttons in one centered column, all the same width, in this order: New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out.
- New Visitor and Prescheduled or Returning Visitor are filled blue (primary). ISN Contractor is filled dark grey. Check Out is an outline button: white with a blue border and blue text.
- Text only, no icons. Buttons are 500 wide and 64 tall (pt / dp), 32 apart.
- ISN Contractor is shown at every location, whatever the location's contractor scanning setting. That setting only affects QuickCheck later in the flow.
- Each button opens the same flow as today.
- The column stays centered in landscape and portrait.

</details>

<details><summary>Rev 19 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

Clock

**Scenario 1: Clock before a location is set**

**Given** the admin is on Location selection and no location is set

**When** the screen loads

**Then** the clock shows the device's current time and date

**And** it uses the 12-hour format, e.g. "9:18 AM" / "Tuesday, April 19"

**Scenario 2: Clock after Set Location**

**Given** the device is in one time zone and the selected location is in another

**When** the admin taps Set Location

**Then** Home shows the current time in the location's time zone

**And** the time follows daylight saving for that zone

**Scenario 3: Same format on every device**

**Given** the device's region uses a 24-hour clock or day-first dates

**When** Location selection or Home loads

**Then** the clock still shows 12-hour time with AM/PM and the date as weekday, month and day

**Scenario 4: No time zone label**

**Given** a location is set

**When** Home loads

**Then** the clock shows the time and the date only

**And** no time zone label (such as "· UTC" or "· CST") appears next to the time

Set Location

**Scenario 5: Set Location needs a location**

**Given** the admin is on Location selection

**And** no location is picked

**When** the screen loads

**Then** Set Location is disabled

**And** it becomes enabled once a location is picked

**Scenario 6: Set Location goes straight to Home**

**Given** the admin picked a location

**When** they tap Set Location

**Then** Home opens with that location

**And** the app does not call GET /locations/{id}

**Scenario 7: One Set Location on iOS**

**Given** the admin is on Location selection on the iPad

**When** the screen loads

**Then** Set Location appears only under the location dropdown

**And** the navigation bar has no Set Location

Home

**Scenario 8: Welcome block**

**Given** a location is set

**When** Home loads

**Then** it shows "Welcome to" and the location name

**And** it does not show the account (hiring client) name

**Scenario 9: Action buttons**

**Given** a location is set

**When** Home loads

**Then** it shows four text buttons in one centered column, in this order: New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out

**And** New Visitor and Prescheduled or Returning Visitor are filled blue, ISN Contractor is filled dark grey and Check Out is an outline button

**And** the buttons have no icons and the same width

**Scenario 10: ISN Contractor with contractor scanning off**

**Given** the location has contractor scanning turned off

**When** Home loads

**Then** ISN Contractor is shown in its usual place, with the other three buttons

**Scenario 11: Each button opens its flow**

**Given** the visitor is on Home

**When** they tap one of the buttons

**Then** New Visitor opens Register a New Visit, Prescheduled or Returning Visitor opens Check In, ISN Contractor opens the contractor scan and Check Out opens Check Out

**Scenario 12: Portrait and landscape**

**Given** the visitor is on Home

**When** the device turns between landscape and portrait

**Then** the button column stays centered, with the same order, sizes and spacing

</details>

<details><summary>Rev 20 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

Clock

**Scenario 1: Clock before a location is set**

**Given** the admin is on Location selection and no location is set

**When** the screen loads

**Then** the clock shows the device's current time and date

**And** it uses the 12-hour format, e.g. "9:18 AM" / "Tuesday, April 19"

**Scenario 2: Clock after Set Location**

**Given** the device is in one time zone and the selected location is in another

**When** the admin taps Set Location

**Then** Home shows the current time in the location's time zone

**And** the time follows daylight saving for that zone

**Scenario 3: Same format on every device**

**Given** the device's region uses a 24-hour clock or day-first dates

**When** Location selection or Home loads

**Then** the clock still shows 12-hour time with AM/PM and the date as weekday, month and day

**Scenario 4: No time zone label**

**Given** a location is set

**When** Home loads

**Then** the clock shows the time and the date only

**And** no time zone label (such as "· UTC" or "· CST") appears next to the time

Set Location

**Scenario 5: Set Location needs a location**

**Given** the admin is on Location selection

**And** no location is picked

**When** the screen loads

**Then** Set Location is disabled

**And** it becomes enabled once a location is picked

**Scenario 6: Set Location goes straight to Home**

**Given** the admin picked a location

**When** they tap Set Location

**Then** Home opens with that location

**And** the app does not call GET /locations/{id}

**Scenario 7: One Set Location on iOS**

**Given** the admin is on Location selection on the iPad

**When** the screen loads

**Then** Set Location appears only under the location dropdown

**And** the navigation bar has no Set Location

Home

**Scenario 8: Welcome block**

**Given** a location is set

**When** Home loads

**Then** it shows "Welcome to" and the location name

**And** it does not show the account (hiring client) name

**Scenario 9: Action buttons**

**Given** a location is set

**When** Home loads

**Then** it shows four text buttons in one centered column, in this order: New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out

**And** New Visitor and Prescheduled or Returning Visitor are filled blue, ISN Contractor is filled dark grey and Check Out is an outline button

**And** the buttons have no icons and the same width

**Scenario 10: ISN Contractor with contractor scanning off**

**Given** the location has contractor scanning turned off

**When** Home loads

**Then** ISN Contractor is shown in its usual place, with the other three buttons

**Scenario 11: Each button opens its flow**

**Given** the visitor is on Home

**When** they tap one of the buttons

**Then** New Visitor opens Register a New Visit, Prescheduled or Returning Visitor opens Check In, ISN Contractor opens the contractor scan and Check Out opens Check Out

</details>

<details><summary>Rev 24 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

### Clock

**Scenario 1: Clock before a location is set**

**Given** the admin is on Location selection and no location is set

**When** the screen loads

**Then** the clock shows the device's current time and date

**And** it uses the 12-hour format, e.g. "9:18 AM" / "Tuesday, April 19"

**Scenario 2: Clock after Set Location**

**Given** the device is in one time zone and the selected location is in another

**When** the admin taps Set Location

**Then** Home shows the current time in the location's time zone

**And** the time follows daylight saving for that zone

**Scenario 3: Same format on every device**

**Given** the device's region uses a 24-hour clock or day-first dates

**When** Location selection or Home loads

**Then** the clock still shows 12-hour time with AM/PM and the date as weekday, month and day

**Scenario 4: No time zone label**

**Given** a location is set

**When** Home loads

**Then** the clock shows the time and the date only

**And** no time zone label (such as "· UTC" or "· CST") appears next to the time

### Set Location

**Scenario 5: Set Location needs a location**

**Given** the admin is on Location selection

**And** no location is picked

**When** the screen loads

**Then** Set Location is disabled

**And** it becomes enabled once a location is picked

**Scenario 6: Set Location goes straight to Home**

**Given** the admin picked a location

**When** they tap Set Location

**Then** Home opens with that location

**And** the app does not call GET /locations/{id}

**Scenario 7: One Set Location on iOS**

**Given** the admin is on Location selection on the iPad

**When** the screen loads

**Then** Set Location appears only under the location dropdown

**And** the navigation bar has no Set Location

### Home

**Scenario 8: Welcome block**

**Given** a location is set

**When** Home loads

**Then** it shows "Welcome to" and the location name

**And** it does not show the account (hiring client) name

**Scenario 9: Action buttons**

**Given** a location is set

**When** Home loads

**Then** it shows four text buttons in one centered column, in this order: New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out

**And** New Visitor and Prescheduled or Returning Visitor are filled blue, ISN Contractor is filled dark grey and Check Out is an outline button

**And** the buttons have no icons and the same width

**Scenario 10: ISN Contractor with contractor scanning off**

**Given** the location has contractor scanning turned off

**When** Home loads

**Then** ISN Contractor is shown in its usual place, with the other three buttons

**Scenario 11: Each button opens its flow**

**Given** the visitor is on Home

**When** they tap one of the buttons

**Then** New Visitor opens Register a New Visit, Prescheduled or Returning Visitor opens Check In, ISN Contractor opens the contractor scan and Check Out opens Check Out

</details>

