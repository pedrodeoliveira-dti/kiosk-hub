# ADO-429065: CheckPoint App - Functional Improvements: Check Out

> Verbatim copy of Azure DevOps work item 429065, fetched 2026-12-22T19:39:57Z by `/speckit-specify` (re-fetch; the
> first run used user-supplied text because the Azure DevOps MCP was not connected).
> Source language preserved. Email addresses omitted; secrets redacted as `[REDACTED: <kind>]` (0 redactions).

| Field | Value |
|---|---|
| Link | https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429065 |
| Type / State / Reason | Mobile Engineering PBI / New / Moved to state New |
| Area / Iteration | ISN\Ninja Storm / ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) |
| Story Points / Effort | 8 / 8 |
| Tags | — |
| Assigned To / Created By / Changed By | Clara Cordeiro Mariano (External) / Clara Cordeiro Mariano (External) / Clara Cordeiro Mariano (External) |
| Created / Changed | 2026-11-26T18:53:57.89Z / 2026-12-22T11:31:58.16Z |

## Description

The Check Out flow already works end to end on Android and iOS. A review against the web app and the web wrapper found differences, and the team agreed which ones to change. This PBI covers only those adjustments: no new flow and no backend changes.

Agreed changes:

1. Remove the "Check Out?" confirm step that appears after tapping Check Out.

2. Clearing the search field, with ✕ or by deleting the text, clears the results and returns the screen to its starting state.

3. Check Out search result cards show only name and company (no email, phone or check-in time).
* Each result is a card with, from left to right: the checkbox, the avatar, then the name (large) with the company below it.
*   The checkbox sits inside the card's border, not beside it.
*   The card shows only the name and company: no email, phone or check-in time.
*   A selected card has its checkbox ticked, a blue border and a light-blue fill

4. Align the search field text with the web (no "Search" label, same subtitle and placeholder). Searching stays as-you-type from 3 characters, with Search button.

5. Keep the Cancel Check Out wording the apps use today. On Android, give the modal a primary and a secondary button.

6. Update the "Check Out Complete" layout.

7. The results list grows with the page, so no card is cut off.

## Acceptance Criteria

**Scenario 1: Check out without a confirm step**

**Given** a visitor selected one or more cards on Check Out

**When** they tap Check Out

**Then** the selected visitors are checked out right away, with no "Check Out?" confirm

**And** "Check Out Complete" appears

**Scenario 2: Clear the search with ✕**

**Given** a visitor typed a search and results are showing

**When** they tap ✕ in the search field

**Then** the field is empty and shows its placeholder ("Search by Visitor Name or Company")

**And** no results from the earlier search remain

**And** the field stays enabled and in focus, with the keyboard open, so the visitor can start a new search right away

**Scenario 3: Delete the search text**

**Given** a visitor typed a search and results are showing

**When** they delete the text until the field is empty

**Then** the screen behaves the same as tapping ✕ (Scenario 2)

**Scenario 4: Late results after clearing**

**Given** a search is still loading

**When** the visitor clears the field before it finishes

**Then** results from that search never appear after the field is empty

**Scenario 5: Search with the Search button**
**Given** a visitor typed at least 3 characters in the search field
    **When** they tap Search, or the search key on the keyboard
    **Then** the results for that text show
    **And** typing alone does not run a search

**Scenario 6: Search result cards**

**Given** a search returns visitors

**When** the results show

**Then** each card shows the visitor's name and company

**And** no card shows an email, phone number or check-in time

**Scenario 7: Search field text**

**Given** a visitor opens Check Out

**When** the screen shows

**Then** the subtitle reads "Search by Visitor(s) name or company"

**And** the field has no "Search" label above it

**And** the placeholder reads "Search by Visitor Name or Company"

**Scenario 8: Cancel Check Out modal**

**Given** a visitor is on Check Out

**When** they tap Cancel

**Then** a confirm appears with the title "Cancel Check Out?" and the body "Are you sure you wish to cancel checking out?"

**And** its buttons read "Keep Checking Out" and "Cancel Check Out", on Android and iOS alike

**And** on Android, the two buttons look like a primary and a secondary button, not two plain text links

**And** on iOS, it stays the native system alert

**Scenario 9: Leave or stay from the Cancel Check Out confirm**

**Given** the Cancel Check Out confirm is open

**When** the visitor taps "Cancel Check Out"

**Then** the kiosk returns Home

**And** if they tap "Keep Checking Out" instead, the confirm closes and their search and selection stay as they were

**Scenario 10: Check Out Complete layout**

**Given** check-out succeeded

**When** "Check Out Complete" shows

**Then** it keeps the layout the app has today: green check icon, title and message and Done button available

**And** the title and message stay "Check Out Complete" / "Thank you for visiting. Have a nice day!"

**Scenario 11: Results are never cut off**

**Given** a search returns more visitors than fit on the screen

**When** the visitor scrolls

**Then** the results list grows with the page instead of sitting in a short fixed-height area

**And** every card, including the last one, can be scrolled fully into view above the footer

   **Scenario 12: Visitor photo when available**
    **Given** a visitor has a profile photo
    **When** their card shows in the search results or on "Check Out Complete"
    **Then** the card's avatar shows their photo
    **And** not their initials

**Scenario 13: Visitor without a photo**
    **Given** a visitor has no profile photo
    **When** their card shows in the search results or on "Check Out Complete"
    **Then** the avatar shows their initials, as today
    **And** the card keeps the same size and layout as a card with a photo

**Scenario 14: Checkbox inside the card**
    Given a search returns visitors
    When the results show
    Then each card has its checkbox inside the card, on the left, before the avatar
    And no checkbox sits outside the cards

**Scenario 15: Selected card**
    Given the results are showing
    When the visitor ticks a card's checkbox
    Then that card gets a blue border and a light-blue fill
    And when they untick it, the card goes back to the white background and grey border

**Scenario 16: Search button**
    Given a visitor opens Check Out
    When the screen shows
    Then a dark "Search" button is attached to the right of the search field, as in Figma
    And it stays disabled until at least 3 characters are typed

**Scenario 17: One search at a time**
    **Given** a search is still loading
    **When** the visitor taps Search again
    **Then** no second search starts
    **And**  the results that show are from the latest search

## Other Fields

| Field | Value |
|---|---|
| Product (ISNetworld) | CheckPoint |
| Prioritization | 2 - Quarterly Roadmap Items |
| Exclude from TAT | No |
| Backlog Priority | 206172 |
| Board Column | New |
| Project SMEs and Participants | URL with Spreadsheet: https://isnetworld.sharepoint.com/:x:/r/Shared%20Documents/Products/Administrative/R%20%26%20D%20Tax%20Credit%20Template%20and%20QRGs/Time%20and%20Effort%20Summary%20-%20Template%20-%20Level%204%20-%20Internal%20Use%20Only.xlsx?d=w10 |
| Testing Process and Reminders | https://knowledge.isnetworld.com/s/article/Azure-DevOps-Testing-Publishing-Process2 |

## Relations

| Relation | ID | Type | Title | State |
|---|---|---|---|---|
| Parent | 429068 | Feature | CheckPoint App - Functional Validation & UI/UX Improvements | In Progress |
| Predecessor | 429098 | Spike | CheckPoint App - CheckPoint Wrapper vs. App Behavior Analysis: Check Out | Done |
| Child | 429307 | Task | Development | To Do |
| Child | 429308 | Task | Code Review | To Do |
| Child | 429309 | Task | Code Review | To Do |
| Child | 429310 | Task | Create Test Plan | To Do |
| Child | 429311 | Task | Design Review | To Do |
| Child | 429313 | Task | QA Test | To Do |
| Tested By | 434978 | Test Case (tag DTI) | Validate check out with a confirm step | Design |
| Tested By | 434986 | Test Case (tag DTI) | Validate clear search with X icon | Design |

## Comments

### Clara Cordeiro Mariano (External) — 2026-11-26

Copied with all links from #429032

## History

| Rev | Date | Changed By | Changed fields |
|---|---|---|---|
| 1 | 2026-11-26 18:53 | Clara Cordeiro Mariano (External) | System.WorkItemType: — → Mobile Engineering PBI; System.State: — → New; System.Reason: — → Moved to state New; System.AssignedTo: — → Clara Cordeiro Mariano (External); System.CreatedDate: — → 2026-11-26T18:53:57.89Z; System.CreatedBy: — → Clara Cordeiro Mariano (External); System.AreaPath: — → ISN\Ninja Storm; System.IterationPath: — → ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4); Microsoft.VSTS.Common.StateChangeDate: — → 2026-11-26T18:53:57.89Z; Custom.ExcludefromTAT: — → No; Custom.Prioritization: — → 2 - Quarterly Roadmap Items; System.History: changed; Custom.ProjectSMEsandParticipants: changed; Custom.TestingProcessandReminders: changed; TEST-ISNScrum.ISNetworldProduct: — → Visitor Management; System.Description: changed; Microsoft.VSTS.Common.AcceptanceCriteria: changed; System.Title: — → CheckPoint App - UI/UX Improvements: Check Out |
| 2 | 2026-11-26 19:00 | Clara Cordeiro Mariano (External) | System.Title: CheckPoint App - UI/UX Improvements: Check Out → CheckPoint App - Functional Improvements: Check Out; System.History: removed |
| 3 | 2026-11-27 11:49 | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: — → 1450672 |
| 4 | 2026-11-30 13:56 | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Scheduling.StoryPoints: — → 8; Microsoft.VSTS.Scheduling.Effort: — → 8 |
| 5 | 2026-12-01 17:48 | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4) → ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) |
| 6 | 2026-12-01 18:00 | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) → ISN\Ninja Storm\PI17 S3 (Jan 19 - Feb 1) |
| 7 | 2026-12-01 18:08 | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S3 (Jan 19 - Feb 1) → ISN\Ninja Storm\PI17 S4 (Feb 2 - Feb 15) |
| 8 | 2026-12-09 17:55 | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed; System.Description: changed |
| 9 | 2026-12-10 17:46 | Clara Cordeiro Mariano (External) | System.Description: changed |
| 10 | 2026-12-14 21:35 | Sohaila Herman | TEST-ISNScrum.ISNetworldProduct: Visitor Management → CheckPoint |
| 11 | 2026-12-15 19:22 | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S4 (Feb 2 - Feb 15) → ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) |
| 12 | 2026-12-16 12:29 | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: 1450672 → 1450338 |
| 13 | 2026-12-16 18:34 | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed |
| 14 | 2026-12-16 18:37 | Clara Cordeiro Mariano (External) | System.Description: changed |
| 15 | 2026-12-17 17:31 | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: 1450338 → 621582 |
| 16 | 2026-12-17 17:46 | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: 621582 → 206172 |
| 17 | 2026-12-21 19:16 | Clara Cordeiro Mariano (External) | System.Description: changed |
| 18 | 2026-12-22 11:31 | Clara Cordeiro Mariano (External) | System.Description: changed; Microsoft.VSTS.Common.AcceptanceCriteria: changed |

<details><summary>Rev 1 — System.History</summary>

Copied with all links from #429032

</details>

<details><summary>Rev 1 — Custom.ProjectSMEsandParticipants</summary>

URL with Spreadsheet: https://isnetworld.sharepoint.com/:x:/r/Shared%20Documents/Products/Administrative/R%20%26%20D%20Tax%20Credit%20Template%20and%20QRGs/Time%20and%20Effort%20Summary%20-%20Template%20-%20Level%204%20-%20Internal%20Use%20Only.xlsx?d=w10

</details>

<details><summary>Rev 1 — Custom.TestingProcessandReminders</summary>

https://knowledge.isnetworld.com/s/article/Azure-DevOps-Testing-Publishing-Process2

</details>

<details><summary>Rev 1 — System.Description</summary>

<div>Search, visitor selection, confirmation modal, empty states, error states and success<br> </div><div> </div><div> </div>

</details>

<details><summary>Rev 1 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

<div><p><strong><span>Design Reference:</span></strong><span> </span><a href="https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15707-16324&m=dev"><span>Checkpoint App – Figma</span></a> </p> </div>

</details>

<details><summary>Rev 8 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

**Scenario 1: Check out without a confirm step**

**Given** a visitor selected one or more cards on Check Out

**When** they tap Check Out

**Then** the selected visitors are checked out right away, with no "Check Out?" confirm

**And** "Check Out Complete" appears

**Scenario 2: Clear the search with ✕**

**Given** a visitor typed a search and results are showing

**When** they tap ✕ in the search field

**Then** the field is empty and shows its placeholder ("Search by Visitor Name or Company")

**And** no results from the earlier search remain

**And** the field stays enabled and in focus, with the keyboard open, so the visitor can start a new search right away

**Scenario 3: Delete the search text**

**Given** a visitor typed a search and results are showing

**When** they delete the text until the field is empty

**Then** the screen behaves the same as tapping ✕ (Scenario 2)

**Scenario 4: Late results after clearing**

**Given** a search is still loading

**When** the visitor clears the field before it finishes

**Then** results from that search never appear after the field is empty

**Scenario 5: Search as you type**

**Given** a visitor is on Check Out

**When** they type at least 3 characters

**Then** results update on their own, with no Search button to press

**And** the list does not flicker while they are still typing

**Scenario 6: Search result cards**

**Given** a search returns visitors

**When** the results show

**Then** each card shows the visitor's name and company

**And** no card shows an email, phone number or check-in time

**Scenario 7: Search field text**

**Given** a visitor opens Check Out

**When** the screen shows

**Then** the subtitle reads "Search by Visitor(s) name or company"

**And** the field has no "Search" label above it

**And** the placeholder reads "Search by Visitor Name or Company"

**Scenario 8: Cancel Check Out modal**

**Given** a visitor is on Check Out

**When** they tap Cancel

**Then** a confirm appears with the title "Cancel Check Out?" and the body "Are you sure you wish to cancel checking out?"

**And** its buttons read "Keep Checking Out" and "Cancel Check Out", on Android and iOS alike

**And** on Android, the two buttons look like a primary and a secondary button, not two plain text links

**And** on iOS, it stays the native system alert

**Scenario 9: Leave or stay from the Cancel Check Out confirm**

**Given** the Cancel Check Out confirm is open

**When** the visitor taps "Cancel Check Out"

**Then** the kiosk returns Home

**And** if they tap "Keep Checking Out" instead, the confirm closes and their search and selection stay as they were

**Scenario 10: Check Out Complete lists every visitor**

**Given** a visitor selected two or more cards

**When** check-out succeeds

**Then** "Check Out Complete" shows a card for every checked-out visitor, not only the first

**Scenario 11: Check Out Complete layout**

**Given** check-out succeeded

**When** "Check Out Complete" shows

**Then** it keeps the layout the app has today: green check icon, title and message, visitor card and Done centered

**And** the title and message stay "Check Out Complete" / "Thank you for visiting. Have a nice day!"

**Scenario 12: Results are never cut off**

**Given** a search returns more visitors than fit on the screen

**When** the visitor scrolls

**Then** the results list grows with the page instead of sitting in a short fixed-height area

**And** every card, including the last one, can be scrolled fully into view above the footer

</details>

<details><summary>Rev 8 — System.Description</summary>

The Check Out flow already works end to end on Android and iOS. A review against the web app and the web wrapper found differences, and the team agreed which ones to change. This PBI covers only those adjustments: no new flow and no backend changes.

Agreed changes:

1. Remove the "Check Out?" confirm step that appears after tapping Check Out.

2. Clearing the search field, with ✕ or by deleting the text, clears the results

   and returns the screen to its starting state.

3. Check Out search result cards show only name and company (no email, phone or check-in time).

4. Align the search field text with the web (no "Search" label, same subtitle and

   placeholder). Searching stays as-you-type from 3 characters, with no Search button.

5. Keep the Cancel Check Out wording the apps use today. On Android, give the modal

   a primary and a secondary button.

6. "Check Out Complete" shows every checked-out visitor, not only the first.

7. Keep the "Check Out Complete" layout the app has today.

8. The results list grows with the page, so no card is cut off.

</details>

<details><summary>Rev 9 — System.Description</summary>

The Check Out flow already works end to end on Android and iOS. A review against the web app and the web wrapper found differences, and the team agreed which ones to change. This PBI covers only those adjustments: no new flow and no backend changes.

Agreed changes:

1. Remove the "Check Out?" confirm step that appears after tapping Check Out.

2. Clearing the search field, with ✕ or by deleting the text, clears the results and returns the screen to its starting state.

3. Check Out search result cards show only name and company (no email, phone or check-in time).

4. Align the search field text with the web (no "Search" label, same subtitle and placeholder). Searching stays as-you-type from 3 characters, with no Search button.

5. Keep the Cancel Check Out wording the apps use today. On Android, give the modal a primary and a secondary button.

6. "Check Out Complete" shows every checked-out visitor, not only the first.

7. Keep the "Check Out Complete" layout the app has today.

8. The results list grows with the page, so no card is cut off.

</details>

<details><summary>Rev 13 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

**Scenario 1: Check out without a confirm step**

**Given** a visitor selected one or more cards on Check Out

**When** they tap Check Out

**Then** the selected visitors are checked out right away, with no "Check Out?" confirm

**And** "Check Out Complete" appears

**Scenario 2: Clear the search with ✕**

**Given** a visitor typed a search and results are showing

**When** they tap ✕ in the search field

**Then** the field is empty and shows its placeholder ("Search by Visitor Name or Company")

**And** no results from the earlier search remain

**And** the field stays enabled and in focus, with the keyboard open, so the visitor can start a new search right away

**Scenario 3: Delete the search text**

**Given** a visitor typed a search and results are showing

**When** they delete the text until the field is empty

**Then** the screen behaves the same as tapping ✕ (Scenario 2)

**Scenario 4: Late results after clearing**

**Given** a search is still loading

**When** the visitor clears the field before it finishes

**Then** results from that search never appear after the field is empty

**Scenario 5: Search with the Search button**
**Given** a visitor typed at least 3 characters in the search field
    **When** they tap Search, or the search key on the keyboard
    **Then** the results for that text show
    **And** typing alone does not run a search

**Scenario 6: Search result cards**

**Given** a search returns visitors

**When** the results show

**Then** each card shows the visitor's name and company

**And** no card shows an email, phone number or check-in time

**Scenario 7: Search field text**

**Given** a visitor opens Check Out

**When** the screen shows

**Then** the subtitle reads "Search by Visitor(s) name or company"

**And** the field has no "Search" label above it

**And** the placeholder reads "Search by Visitor Name or Company"

**Scenario 8: Cancel Check Out modal**

**Given** a visitor is on Check Out

**When** they tap Cancel

**Then** a confirm appears with the title "Cancel Check Out?" and the body "Are you sure you wish to cancel checking out?"

**And** its buttons read "Keep Checking Out" and "Cancel Check Out", on Android and iOS alike

**And** on Android, the two buttons look like a primary and a secondary button, not two plain text links

**And** on iOS, it stays the native system alert

**Scenario 9: Leave or stay from the Cancel Check Out confirm**

**Given** the Cancel Check Out confirm is open

**When** the visitor taps "Cancel Check Out"

**Then** the kiosk returns Home

**And** if they tap "Keep Checking Out" instead, the confirm closes and their search and selection stay as they were

**Scenario 10: Check Out Complete lists every visitor**

**Given** a visitor selected two or more cards

**When** check-out succeeds

**Then** "Check Out Complete" shows a card for every checked-out visitor, not only the first

**Scenario 11: Check Out Complete layout**

**Given** check-out succeeded

**When** "Check Out Complete" shows

**Then** it keeps the layout the app has today: green check icon, title and message, visitor card and Done centered

**And** the title and message stay "Check Out Complete" / "Thank you for visiting. Have a nice day!"

**Scenario 12: Results are never cut off**

**Given** a search returns more visitors than fit on the screen

**When** the visitor scrolls

**Then** the results list grows with the page instead of sitting in a short fixed-height area

**And** every card, including the last one, can be scrolled fully into view above the footer

   **Scenario 13: Visitor photo when available**
    **Given** a visitor has a profile photo
    **When** their card shows in the search results or on "Check Out Complete"
    **Then** the card's avatar shows their photo
    **And** not their initials

**Scenario 14: Visitor without a photo**
    **Given** a visitor has no profile photo
    **When** their card shows in the search results or on "Check Out Complete"
    **Then** the avatar shows their initials, as today
    **And** the card keeps the same size and layout as a card with a photo

**Scenario 15: Checkbox inside the card**
    Given a search returns visitors
    When the results show
    Then each card has its checkbox inside the card, on the left, before the avatar
    And no checkbox sits outside the cards

**Scenario 16: Selected card**
    Given the results are showing
    When the visitor ticks a card's checkbox
    Then that card gets a blue border and a light-blue fill
    And when they untick it, the card goes back to the white background and grey border

**Scenario 17: Search button**
    Given a visitor opens Check Out
    When the screen shows
    Then a dark "Search" button is attached to the right of the search field, as in Figma
    And it stays disabled until at least 3 characters are typed

**Scenario 18: One search at a time**
    **Given** a search is still loading
    **When** the visitor taps Search again
    **Then** no second search starts
    **And**  the results that show are from the latest search

</details>

<details><summary>Rev 14 — System.Description</summary>

The Check Out flow already works end to end on Android and iOS. A review against the web app and the web wrapper found differences, and the team agreed which ones to change. This PBI covers only those adjustments: no new flow and no backend changes.

Agreed changes:

1. Remove the "Check Out?" confirm step that appears after tapping Check Out.

2. Clearing the search field, with ✕ or by deleting the text, clears the results and returns the screen to its starting state.

3. Check Out search result cards show only name and company (no email, phone or check-in time).

4. Align the search field text with the web (no "Search" label, same subtitle and placeholder). Searching stays as-you-type from 3 characters, with Search button.

5. Keep the Cancel Check Out wording the apps use today. On Android, give the modal a primary and a secondary button.

6. "Check Out Complete" shows every checked-out visitor, not only the first.

7. Keep the "Check Out Complete" layout the app has today.

8. The results list grows with the page, so no card is cut off.

</details>

<details><summary>Rev 17 — System.Description</summary>

The Check Out flow already works end to end on Android and iOS. A review against the web app and the web wrapper found differences, and the team agreed which ones to change. This PBI covers only those adjustments: no new flow and no backend changes.

Agreed changes:

1. Remove the "Check Out?" confirm step that appears after tapping Check Out.

2. Clearing the search field, with ✕ or by deleting the text, clears the results and returns the screen to its starting state.

3. Check Out search result cards show only name and company (no email, phone or check-in time).
* Each result is a card with, from left to right: the checkbox, the avatar, then the name (large) with the company below it.
*   The checkbox sits inside the card's border, not beside it.
*   The card shows only the name and company: no email, phone or check-in time.
*   A selected card has its checkbox ticked, a blue border and a light-blue fill

4. Align the search field text with the web (no "Search" label, same subtitle and placeholder). Searching stays as-you-type from 3 characters, with Search button.

5. Keep the Cancel Check Out wording the apps use today. On Android, give the modal a primary and a secondary button.

6. "Check Out Complete" shows every checked-out visitor, not only the first.

7. Keep the "Check Out Complete" layout the app has today.

8. The results list grows with the page, so no card is cut off.

</details>

<details><summary>Rev 18 — System.Description</summary>

The Check Out flow already works end to end on Android and iOS. A review against the web app and the web wrapper found differences, and the team agreed which ones to change. This PBI covers only those adjustments: no new flow and no backend changes.

Agreed changes:

1. Remove the "Check Out?" confirm step that appears after tapping Check Out.

2. Clearing the search field, with ✕ or by deleting the text, clears the results and returns the screen to its starting state.

3. Check Out search result cards show only name and company (no email, phone or check-in time).
* Each result is a card with, from left to right: the checkbox, the avatar, then the name (large) with the company below it.
*   The checkbox sits inside the card's border, not beside it.
*   The card shows only the name and company: no email, phone or check-in time.
*   A selected card has its checkbox ticked, a blue border and a light-blue fill

4. Align the search field text with the web (no "Search" label, same subtitle and placeholder). Searching stays as-you-type from 3 characters, with Search button.

5. Keep the Cancel Check Out wording the apps use today. On Android, give the modal a primary and a secondary button.

6. Update the "Check Out Complete" layout.

7. The results list grows with the page, so no card is cut off.

</details>

<details><summary>Rev 18 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

**Scenario 1: Check out without a confirm step**

**Given** a visitor selected one or more cards on Check Out

**When** they tap Check Out

**Then** the selected visitors are checked out right away, with no "Check Out?" confirm

**And** "Check Out Complete" appears

**Scenario 2: Clear the search with ✕**

**Given** a visitor typed a search and results are showing

**When** they tap ✕ in the search field

**Then** the field is empty and shows its placeholder ("Search by Visitor Name or Company")

**And** no results from the earlier search remain

**And** the field stays enabled and in focus, with the keyboard open, so the visitor can start a new search right away

**Scenario 3: Delete the search text**

**Given** a visitor typed a search and results are showing

**When** they delete the text until the field is empty

**Then** the screen behaves the same as tapping ✕ (Scenario 2)

**Scenario 4: Late results after clearing**

**Given** a search is still loading

**When** the visitor clears the field before it finishes

**Then** results from that search never appear after the field is empty

**Scenario 5: Search with the Search button**
**Given** a visitor typed at least 3 characters in the search field
    **When** they tap Search, or the search key on the keyboard
    **Then** the results for that text show
    **And** typing alone does not run a search

**Scenario 6: Search result cards**

**Given** a search returns visitors

**When** the results show

**Then** each card shows the visitor's name and company

**And** no card shows an email, phone number or check-in time

**Scenario 7: Search field text**

**Given** a visitor opens Check Out

**When** the screen shows

**Then** the subtitle reads "Search by Visitor(s) name or company"

**And** the field has no "Search" label above it

**And** the placeholder reads "Search by Visitor Name or Company"

**Scenario 8: Cancel Check Out modal**

**Given** a visitor is on Check Out

**When** they tap Cancel

**Then** a confirm appears with the title "Cancel Check Out?" and the body "Are you sure you wish to cancel checking out?"

**And** its buttons read "Keep Checking Out" and "Cancel Check Out", on Android and iOS alike

**And** on Android, the two buttons look like a primary and a secondary button, not two plain text links

**And** on iOS, it stays the native system alert

**Scenario 9: Leave or stay from the Cancel Check Out confirm**

**Given** the Cancel Check Out confirm is open

**When** the visitor taps "Cancel Check Out"

**Then** the kiosk returns Home

**And** if they tap "Keep Checking Out" instead, the confirm closes and their search and selection stay as they were

**Scenario 10: Check Out Complete layout**

**Given** check-out succeeded

**When** "Check Out Complete" shows

**Then** it keeps the layout the app has today: green check icon, title and message and Done button available

**And** the title and message stay "Check Out Complete" / "Thank you for visiting. Have a nice day!"

**Scenario 11: Results are never cut off**

**Given** a search returns more visitors than fit on the screen

**When** the visitor scrolls

**Then** the results list grows with the page instead of sitting in a short fixed-height area

**And** every card, including the last one, can be scrolled fully into view above the footer

   **Scenario 12: Visitor photo when available**
    **Given** a visitor has a profile photo
    **When** their card shows in the search results or on "Check Out Complete"
    **Then** the card's avatar shows their photo
    **And** not their initials

**Scenario 13: Visitor without a photo**
    **Given** a visitor has no profile photo
    **When** their card shows in the search results or on "Check Out Complete"
    **Then** the avatar shows their initials, as today
    **And** the card keeps the same size and layout as a card with a photo

**Scenario 14: Checkbox inside the card**
    Given a search returns visitors
    When the results show
    Then each card has its checkbox inside the card, on the left, before the avatar
    And no checkbox sits outside the cards

**Scenario 15: Selected card**
    Given the results are showing
    When the visitor ticks a card's checkbox
    Then that card gets a blue border and a light-blue fill
    And when they untick it, the card goes back to the white background and grey border

**Scenario 16: Search button**
    Given a visitor opens Check Out
    When the screen shows
    Then a dark "Search" button is attached to the right of the search field, as in Figma
    And it stays disabled until at least 3 characters are typed

**Scenario 17: One search at a time**
    **Given** a search is still loading
    **When** the visitor taps Search again
    **Then** no second search starts
    **And**  the results that show are from the latest search

</details>
