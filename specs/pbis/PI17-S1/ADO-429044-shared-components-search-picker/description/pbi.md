# ADO-429044: CheckPoint App - Shared Components: Search Picker

> Verbatim copy of Azure DevOps work item 429044, fetched 2026-12-17 by `/speckit-specify` (via `/orchestrate-pbi`).
> Source language preserved. Email addresses omitted; secrets redacted as `[REDACTED: <kind>]` (0 redactions).

| Field | Value |
|---|---|
| Link | https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429044 |
| Type / State / Reason | Mobile Engineering PBI / Committed / Moved to state Committed |
| Area / Iteration | ISN\Ninja Storm / ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4) |
| Effort / Story Points / Backlog Priority | 8 / 8 / 1450334 |
| Tags | New Commit |
| Assigned To / Created By / Changed By | Clara Cordeiro Mariano (External) / Clara Cordeiro Mariano (External) / Clara Cordeiro Mariano (External) |
| Created / Changed | 2026-11-26T12:43:08.56Z / 2026-12-17T13:31:03.51Z |

## Description

*   The component is a dropdown-style field that shows the current selection or a placeholder, plus a search modal with a search field, a Close button, the list of options and an empty state.
*   Single selection.
*   Data source: a local list filtered on the device.
*   Each screen that uses it configures: the field placeholder and the search placeholder (e.g. "Filter locations"); the items (id, label, optional second line) and the selected id; the empty-state text (e.g. "No locations match your filter.").
*   Matching: case- and accent-insensitive. An item matches when any word in its label starts with the typed text, so "gate" finds North Gate and South Gate.
*   Order: items keep the order the screen provides. The component does not re-sort them.
*   Selection: the current selection is marked with a check (✓) and scrolled into view when the modal opens.
*   Clearing: clearing the search (✕ or deleting all the text) shows the full list again and keeps the focus and the keyboard in the search field.

## Acceptance Criteria

**Design Reference:** [Checkpoint App – Figma](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-29975&t=7EQxaZXfQuJ9cEb3-4)  

**Scenario 1: Open the picker**
*   Given a screen uses the Search Picker
*   When the user taps the field
*   Then the search modal opens with the search field focused and the keyboard open
*   And the full list is shown, with the current selection marked with a check

**Scenario 2: Filter as you type**
*   Given the search modal is open
*   When the user types in the search field
*   Then the list updates on each keystroke to the items with a word that starts with the typed text
*   And a ✕ appears in the search field

**Scenario 3: No results**
*   Given the search modal is open
*   When no item matches the typed text
*   Then the list is replaced by the empty-state text set by the screen

**Scenario 4: Clear the search**
*   Given the user has typed in the search field
*   When they tap ✕ or delete all the text
*   Then the full list is shown again
*   And the focus and the keyboard stay in the search field

**Scenario 5: Pick an item**
*   Given the search modal shows one or more items
*   When the user taps an item
*   Then the modal closes
*   And the field shows the selected item
*   And the screen receives the new selection

**Scenario 6: Close without changing**
*   Given the search modal is open
*   When the user taps Close (or the Android system Back)
*   Then the modal closes
*   And the selection stays as it was

**Scenario 7: Reopen the picker**
*   Given the user has picked an item before
*   When they open the picker again
*   Then the search field is empty
*   And the current selection is marked and visible in the list

**Scenario 8: Keyboard with the search modal**
*   Given the search modal is open
*   When the keyboard is shown
*   Then the search field, the Close button and the list stay fully visible above it
*   And the list scrolls to show items hidden behind the keyboard
*   And when the keyboard is hidden, the list grows to use the free space

**Scenario 9: Location selection uses the Search Picker**
*   Given the kiosk is on "Please Select a Location"
*   When the user opens the location field
*   Then the Search Picker opens with the placeholder "Filter locations"
*   And the empty state reads "No locations match your filter."

## Other Fields

| Field | Value |
|---|---|
| TEST-ISNScrum.ISNetworldProduct | CheckPoint |
| Custom.Prioritization | 2 - Quarterly Roadmap Items |
| Custom.QAAutomation | Automatable |
| Custom.ExcludefromTAT | No |
| Custom.CommittedDate | 2026-12-17T13:30:52.09Z |
| Microsoft.VSTS.Common.ActivatedDate | 2026-12-17T13:31:03.51Z |
| Microsoft.VSTS.Common.ActivatedBy | Clara Cordeiro Mariano (External) |
| Microsoft.VSTS.Common.StateChangeDate | 2026-12-17T13:31:03.51Z |
| System.BoardColumn | Committed |
| Custom.ProjectSMEsandParticipants | URL with Spreadsheet: https://isnetworld.sharepoint.com/:x:/r/Shared%20Documents/Products/Administrative/R%20%26%20D%20Tax%20Credit%20Template%20and%20QRGs/Time%20and%20Effort%20Summary%20-%20Template%20-%20Level%204%20-%20Internal%20Use%20Only.xlsx?d=w10 |
| Custom.TestingProcessandReminders | https://knowledge.isnetworld.com/s/article/Azure-DevOps-Testing-Publishing-Process2 |

## Relations

| Relation | Id | Type | Title | State |
|---|---|---|---|---|
| Parent | 429068 | Feature | CheckPoint App - Functional Validation & UI/UX Improvements | New |
| Child | 429039 | Task | Code Review | To Do |
| Child | 429040 | Task | Create Test Plan | To Do |
| Child | 429041 | Task | Design Review | To Do |
| Child | 429042 | Task | Development | To Do |
| Child | 429043 | Task | QA Test | To Do |
| Related | 429009 | Mobile Engineering PBI | CheckPoint App - Shared Components: Keyboard and Scroll Behavior | Approved |
| Related | 429020 | Mobile Engineering PBI | CheckPoint App - Is This You? dialog | New |
| Related | 429026 | Mobile Engineering PBI | CheckPoint App - Shared Components: Dialogs | Approved |
| Related | 429032 | Mobile Engineering PBI | CheckPoint App - UI/UX Improvements: Check Out | New |
| Related | 429038 | Mobile Engineering PBI | CheckPoint App - UI/UX Improvements: ISN Contractor | New |
| Related | 429061 | Mobile Engineering PBI | CheckPoint App - Shared Components: Language Selection, top bar and bottom bar | Committed |
| Related | 429063 | Mobile Engineering PBI | CheckPoint App - Functional Improvements: Check- In | New |
| Related | 429112 | Mobile Engineering PBI | CheckPoint App - QA Test Case Creation: Shared Components & UI States | Approved |
| Related | 429113 | Mobile Engineering PBI | CheckPoint App - QA Test Case Creation: Home & Location Selection | Approved |
| Related | 429114 | Mobile Engineering PBI | CheckPoint App - QA Test Case Creation: Check- In | New |
| Related | 429115 | Mobile Engineering PBI | CheckPoint App - QA Test Case Creation: Register New Visit | Approved |
| Related | 429116 | Mobile Engineering PBI | CheckPoint App - QA Test Case Creation: Check Out | New |
| Related | 429117 | Mobile Engineering PBI | CheckPoint App - QA Test Case Creation: ISN Contractor | New |
| Related | 429185 | Mobile Engineering PBI | CheckPoint App - E2E Validation: Home, Location Selection & Log Out | New |
| Related | 429186 | Mobile Engineering PBI | CheckPoint App - E2E Validation: ISN Contractor | New |
| Related | 429187 | Mobile Engineering PBI | CheckPoint App - E2E Validation: Register New Visit | New |
| Related | 429188 | Mobile Engineering PBI | CheckPoint App - E2E Validation: Check- In | New |
| Related | 429189 | Mobile Engineering PBI | CheckPoint App - E2E Validation: Check Out | New |
| Tested By | 433811 | Test Case | Validate opening the picker | Design |
| Tested By | 433812 | Test Case | Validate filter as you type | Design |
| Tested By | 433813 | Test Case | Validate no search results | Design |
| Tested By | 433950 | Test Case | Validate clear search field | Design |
| Tested By | 433951 | Test Case | Validate pick search item | Design |
| Tested By | 433952 | Test Case | Validate close search without changing the selected search item | Design |
| Tested By | 433953 | Test Case | Validate reopening the search picker | Design |
| Tested By | 433954 | Test Case | Validate keyboard behavior with the search modal | Design |
| Tested By | 433956 | Test Case | Validate location selection uses the Search Picker | Design |

No Git or PR links.

## Attachments

Not downloaded; Azure DevOps URLs need a login.

- `iosSearchModalExample.mp4` (5,555,673 bytes, 2026-12-11) — https://dev.azure.com/isnsoftware/e3cbfab9-2544-4d07-aa0f-aa1a5c79aa0d/_apis/wit/attachments/9639ee79-b3df-403a-9685-b578d4f8a8e3
- `androidSearchModalExample.mp4` (6,108,717 bytes, 2026-12-11) — https://dev.azure.com/isnsoftware/e3cbfab9-2544-4d07-aa0f-aa1a5c79aa0d/_apis/wit/attachments/da6a9255-e6a8-4300-a377-00c93de37d73

## Comments

### Clara Cordeiro Mariano (External) — 2026-11-26T12:43:08Z

Copied with all links from #429020

## History

| Rev | Date | Changed By | Changed fields |
|---|---|---|---|
| 1 | 2026-11-26T12:43:08.56Z | Clara Cordeiro Mariano (External) | Custom.ExcludefromTAT: ∅ → No; Custom.Prioritization: ∅ → 2 - Quarterly Roadmap Items; Custom.ProjectSMEsandParticipants: changed; Custom.TestingProcessandReminders: changed; Microsoft.VSTS.Common.AcceptanceCriteria: changed; Microsoft.VSTS.Common.StateChangeDate: ∅ → 2026-11-26T12:43:08.56Z; System.AreaPath: ∅ → ISN\Ninja Storm; System.AssignedTo: ∅ → Clara Cordeiro Mariano (External); System.BoardColumn: ∅ → New; System.CreatedBy: ∅ → Clara Cordeiro Mariano (External); System.CreatedDate: ∅ → 2026-11-26T12:43:08.56Z; System.Description: changed; System.History: changed; System.IterationPath: ∅ → ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4); System.Reason: ∅ → Moved to state New; System.State: ∅ → New; System.Tags: ∅ → ∅; System.TeamProject: ∅ → ISN; System.Title: ∅ → CheckPoint App - UI/UX Improvements: Shared Components & UI States; System.WorkItemType: ∅ → Mobile Engineering PBI; TEST-ISNScrum.ISNetworldProduct: ∅ → Visitor Management |
| 2 | 2026-11-26T12:48:47.953Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: ∅ → 1450874; System.History: changed |
| 3 | 2026-11-26T12:49:59.89Z | Clara Cordeiro Mariano (External) | System.Description: changed |
| 4 | 2026-11-26T12:52:26.067Z | Clara Cordeiro Mariano (External) | (no tracked field change) |
| 5 | 2026-11-26T12:52:26.667Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed |
| 6 | 2026-11-26T12:58:49.44Z | Clara Cordeiro Mariano (External) | (no tracked field change) |
| 7 | 2026-11-26T12:58:51.7Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed |
| 8 | 2026-11-30T13:56:23.9Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Scheduling.Effort: ∅ → 8; Microsoft.VSTS.Scheduling.StoryPoints: ∅ → 8 |
| 9 | 2026-12-01T17:48:18.28Z | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4) → ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) |
| 10 | 2026-12-01T17:56:40.76Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: 1450874 → 1450322 |
| 11 | 2026-12-01T18:48:04.897Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.StateChangeDate: 2026-11-26T12:43:08.56Z → 2026-12-01T18:48:04.897Z; System.BoardColumn: New → Approved; System.Reason: Moved to state New → Moved to state Approved; System.State: New → Approved |
| 12 | 2026-12-02T18:07:29.627Z | Clara Cordeiro Mariano (External) | System.Description: changed |
| 13 | 2026-12-02T18:11:15.527Z | Clara Cordeiro Mariano (External) | System.Description: changed |
| 14 | 2026-12-11T20:01:39.007Z | Clara Cordeiro Mariano (External) | System.History: changed |
| 15 | 2026-12-11T20:03:01.86Z | Clara Cordeiro Mariano (External) | System.History: changed; System.Title: CheckPoint App - UI/UX Improvements: Shared Components & UI States → CheckPoint App - Shared Components: Search Picker |
| 16 | 2026-12-11T20:11:26.18Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed |
| 17 | 2026-12-11T20:15:31.783Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.AcceptanceCriteria: changed; System.Description: changed |
| 18 | 2026-12-14T17:48:56.277Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: 1450322 → 1495071 |
| 19 | 2026-12-14T21:35:54.483Z | Sohaila Herman | TEST-ISNScrum.ISNetworldProduct: Visitor Management → CheckPoint |
| 20 | 2026-12-15T11:49:03.817Z | Clara Cordeiro Mariano (External) | Microsoft.VSTS.Common.BacklogPriority: 1495071 → 1450334 |
| 21 | 2026-12-17T13:30:06.05Z | Clara Cordeiro Mariano (External) | System.Tags: ∅ → New Commit |
| 22 | 2026-12-17T13:30:19.583Z | Clara Cordeiro Mariano (External) | System.IterationPath: ISN\Ninja Storm\PI17 S2 (Jan 5 - Jan 18) → ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4) |
| 23 | 2026-12-17T13:31:03.51Z | Clara Cordeiro Mariano (External) | Custom.CommittedDate: ∅ → 2026-12-17T13:30:52.09Z; Custom.QAAutomation: ∅ → Automatable; Microsoft.VSTS.Common.ActivatedBy: ∅ → Clara Cordeiro Mariano (External); Microsoft.VSTS.Common.ActivatedDate: ∅ → 2026-12-17T13:31:03.51Z; Microsoft.VSTS.Common.StateChangeDate: 2026-12-01T18:48:04.897Z → 2026-12-17T13:31:03.51Z; System.BoardColumn: Approved → Committed; System.Reason: Moved to state Approved → Moved to state Committed; System.State: Approved → Committed |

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

Shared modals, banners, buttons, cards, loading states, timeout/confirmation behavior and cross-flow consistency

</details>

<details><summary>Rev 1 — System.History</summary>

Copied with all links from #429020

</details>

<details><summary>Rev 2 — System.History</summary>

(empty)

</details>

<details><summary>Rev 3 — System.Description</summary>

**Description:** This PBI covers the UI pieces that every flow reuses: the bottom navigation footer and keyboard behavior, the kiosk confirmation modal, the page error banner and action toast, the top bar clock and full-height layout, and visitor photos on cards. Most of the smoke-test findings are placement issues that a shared layout fix clears at once.

**General Rules:**

*A. Bottom navigation footer and keyboard* — [Smoke test] + [Figma V2]

* Every flow screen has a fixed footer: **Back** bottom-left; **Cancel** and the primary action (Next, Check-In, Check Out, Submit, Finish, I Agree) bottom-right, with the primary action as a filled button on the far right.
* Today: Back is top-left, Next is centered, Cancel is top-right next to the language control, and Done is centered.
* When the on-screen keyboard opens, no button floats above it. The keyboard covers the footer, as in the V2 keyboard frames. Today a fixed Next/Check Out button sits above the keyboard and shrinks the visible area to a sliver (visitor search, check-out search).
* Numeric keypad: opens at full size and anchored to the field that has focus, with no special characters in the bottom-left. Today it opens small at the middle-top of the screen. [Smoke test only — no V2 frame]

*B. Kiosk confirmation modal* — [Audit] + [Figma V2]

* Layout: title, body copy, ✕ close button top-right, outline secondary button and red destructive button (see `pbi1_cancel-checkin-modal`).
* Today on iOS: sign out, cancel check-in, cancel check-out, cancel registration and exit training use the system alert (grey buttons, no ✕). On Android, the sign-out modal has no red button and no ✕.
* In scope: Sign out, Cancel Check-In, Cancel Check Out, Cancel Visit Registration, Exit Training.
* Built as a native shared component (Compose / SwiftUI), styled per Figma — not an OS alert.
* The existing inactivity auto-close on confirmations is unchanged.

*C. Page error banner and action toast* — [Audit] + [Figma V2]

* Load failures: a red page-level banner under the top bar reading "Some data may have failed to load. Please refresh the page." with a "Refresh Page" link and ✕, plus the inline "Failed to load, please refresh." error with Refresh. Today only the inline error exists.
* Action failures: a toast in the bottom-right corner with an error icon, a title (e.g., "Failed to Check-In"), "Please try again", ✕ and a red bottom border. Today these are inline banners.

*D. Top bar clock and screen layout* — [Audit] + [Figma V2]

* Clock: 12-hour time with AM/PM and the date below it (e.g., "9:18 AM / Tuesday, April 19"), in the selected location's time. iOS today shows "9:52 · CST" with no AM/PM.
* iOS screens fill the full height of the iPad in landscape, as drawn in V2.

*E. Visitor photo on cards* — [Audit]

* A visitor with a profile image (`hasProfileImage: true`) shows the photo; otherwise initials. Applies to Check-In results, Check Out results and success cards.
* Today visitors always show initials (seen on iOS with Jane Doe and Tom Baker) *(verify on Android)*. Contractor photos already work.

**Screens to change:**

| Area | Figma frame | What changes |
|---|---|---|
| A | [Check-In search with keyboard — 15729:39617](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15729-39617) | No button above the keyboard |
| A | [ISN-ID lookup with keyboard — 15730:31557](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-31557) | No button above the keyboard |
| A | [Check Out search with keyboard — 15730:38526](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-38526) | No button above the keyboard |
| A | [Check-In search — 15737:16496](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15737-16496) | Footer: Back left, Cancel + Next right |
| B | [Cancel Check-In — 16152:35560](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=16152-35560) | Kiosk modal replaces system alert |
| B | [Cancel Check Out — 16152:36428](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=16152-36428) | Kiosk modal replaces system alert |
| B | [Cancel Visit Registration — 16152:42778](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=16152-42778) | Kiosk modal replaces system alert |
| B | [Sign out — V1 15690:30833](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15690-30833) | Red button and ✕ (V1 reference) |
| B | [Exit Training — V1 15690:17582](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15690-17582) | Kiosk modal (V1 reference) |
| C | [Check Out load error — 15730:38686](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-38686) | Page banner + inline error |
| C | [Failed to Check-In toast — 15729:40148](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15729-40148) | Toast component |
| D | [Visitor Home Screen — 15714:59727](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15714-59727) | Clock format |
| E | [Check-In results — 19438:21805](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=19438-21805) | Visitor photo on cards |
| E | [Check Out Complete — 15730:38628](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-38628) | Visitor photo on success card |

</details>

<details><summary>Rev 5 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

**Design Reference:** [Checkpoint App – Figma](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15707-16324&m=dev)

Scenario 1: Footer layout

* Given the user is on any flow screen (Check-In, Register, Check Out, ISN Contractor)
* When the screen renders
* Then Back is at the bottom-left
* And Cancel and the primary action are at the bottom-right, as in Figma V2
* And no navigation button appears in the top bar or centered on the screen

Scenario 2: Keyboard open

* Given the user taps a text field on visitor search, check-out search or any form
* When the on-screen keyboard opens
* Then no button is shown above the keyboard
* And the content above the keyboard keeps its full visible area

Scenario 3: Numeric keypad

* Given the user taps a numeric field
* When the numeric keypad opens
* Then it opens at full size, anchored to the field
* And it shows no special characters in the bottom-left

Scenario 4: Modal layout

* Given any in-scope confirmation is triggered
* When the modal opens
* Then it shows the title, body copy, ✕, an outline secondary button and a red destructive button, as drawn in Figma V2
* And no system alert is shown

Scenario 5: Modal secondary action and ✕

* Given the confirmation modal is open
* When the user taps the secondary button or ✕
* Then the modal closes and the user stays on the same step with progress kept

Scenario 6: Modal destructive action

* Given the confirmation modal is open
* When the user taps the red button
* Then the action runs as it does today (cancel returns Home, sign-out ends the session)

Scenario 7: Load failure shows banner and inline error

* Given a screen's data fails to load
* When the error state is shown
* Then the banner "Some data may have failed to load. Please refresh the page." appears under the top bar with "Refresh Page" and ✕
* And the inline "Failed to load, please refresh." error with Refresh is shown in the affected area

Scenario 8: Dismiss banner

* Given the page-level banner is visible
* When the user taps ✕
* Then the banner closes and the inline error stays visible

Scenario 9: Refresh succeeds

* Given the error state is visible
* When the user taps Refresh or Refresh Page and the data loads
* Then the banner and the inline error are removed

Scenario 10: Action failure shows a toast

* Given the user submits an action (check in, check out, registration check)
* When the request fails
* Then a toast appears in the bottom-right with the failure title, "Please try again" and ✕
* And the user stays on the same screen with their input kept

Scenario 11: Clock format

* Given the user is on any screen that shows the clock
* When the clock renders
* Then it shows 12-hour time with AM/PM and the date, as in Figma V2

Scenario 12: Full-height layout on iOS

* Given the app runs on an iPad in landscape
* When any kiosk screen opens
* Then its content and footer fill the screen as drawn in Figma V2

Scenario 13: Visitor photo

* Given a visitor appears in Check-In results, Check Out results or a success card
* When the card renders
* Then the visitor's photo is shown if they have one, otherwise their initials

</details>

<details><summary>Rev 7 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

**Design Reference:** [Checkpoint App – Figma](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15707-16324&m=dev)

Scenario 1: Footer layout

* Given the user is on any flow screen (Check-In, Register, Check Out, ISN Contractor)
* When the screen renders
* Then Back is at the bottom-left
* And Cancel and the primary action are at the bottom-right, as in Figma V2
* And no navigation button appears in the top bar or centered on the screen

Scenario 2: Keyboard open

* Given the user taps a text field on visitor search, check-out search or any form
* When the on-screen keyboard opens
* Then no button is shown above the keyboard
* And the content above the keyboard keeps its full visible area

Scenario 3: Numeric keypad

* Given the user taps a numeric field
* When the numeric keypad opens
* Then it opens at full size, anchored to the field
* And it shows no special characters in the bottom-left

Scenario 4: Modal layout *(pending open question 1)*

* Given any in-scope confirmation is triggered
* When the modal opens
* Then it shows the title, body copy, ✕, an outline secondary button and a red destructive button, as drawn in Figma V2
* And no system alert is shown

Scenario 5: Modal secondary action and ✕ *(pending open question 1)*

* Given the confirmation modal is open
* When the user taps the secondary button or ✕
* Then the modal closes and the user stays on the same step with progress kept

Scenario 6: Modal destructive action *(pending open question 1)*

* Given the confirmation modal is open
* When the user taps the red button
* Then the action runs as it does today (cancel returns Home, sign-out ends the session)

Scenario 7: Load failure shows banner and inline error

* Given a screen's data fails to load
* When the error state is shown
* Then the banner "Some data may have failed to load. Please refresh the page." appears under the top bar with "Refresh Page" and ✕
* And the inline "Failed to load, please refresh." error with Refresh is shown in the affected area

Scenario 8: Dismiss banner

* Given the page-level banner is visible
* When the user taps ✕
* Then the banner closes and the inline error stays visible

Scenario 9: Refresh succeeds

* Given the error state is visible
* When the user taps Refresh or Refresh Page and the data loads
* Then the banner and the inline error are removed

Scenario 10: Action failure shows a toast

* Given the user submits an action (check in, check out, registration check)
* When the request fails
* Then a toast appears in the bottom-right with the failure title, "Please try again" and ✕
* And the user stays on the same screen with their input kept

Scenario 11: Clock format

* Given the user is on any screen that shows the clock
* When the clock renders
* Then it shows 12-hour time with AM/PM and the date, as in Figma V2

Scenario 12: Full-height layout on iOS

* Given the app runs on an iPad in landscape
* When any kiosk screen opens
* Then its content and footer fill the screen as drawn in Figma V2

Scenario 13: Visitor photo

* Given a visitor appears in Check-In results, Check Out results or a success card
* When the card renders
* Then the visitor's photo is shown if they have one, otherwise their initials

</details>

<details><summary>Rev 12 — System.Description</summary>

**Description:** This PBI covers the UI pieces that every flow reuses: the bottom navigation footer and keyboard behavior, the kiosk confirmation modal, the page error banner and action toast, the top bar clock and full-height layout, and visitor photos on cards. Most of the smoke-test findings are placement issues that a shared layout fix clears at once.

**General Rules:**

*A. Bottom navigation footer and keyboard*

* Every flow screen has a fixed footer: **Back** bottom-left; **Cancel** and the primary action (Next, Check-In, Check Out, Submit, Finish, I Agree) bottom-right, with the primary action as a filled button on the far right.
* When the on-screen keyboard opens, no button floats above it. The keyboard covers the footer, as in the [Figma](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-32976&m=dev) keyboard frames.
* Numeric keypad: opens at full size and anchored to the field that has focus, with no special characters in the bottom-left.

*B. Kiosk confirmation modal*

* Layout: title, body copy, ✕ close button top-right, outline secondary button and red destructive button

  * Today on iOS: sign out, cancel check-in, cancel check-out, cancel registration and exit training use the system alert (grey buttons, no ✕). On Android, the sign-out modal has no red button and no ✕.
  * In scope: Sign out, Cancel Check-In, Cancel Check Out, Cancel Visit Registration, Exit Training.

* Built as a native shared component (Compose / SwiftUI).

*C. Page error banner and action toast*

* Load failures: a red page-level banner under the top bar reading "Some data may have failed to load. Please refresh the page." with a "Refresh Page" link and ✕, plus the inline "Failed to load, please refresh." error with Refresh. Today only the inline error exists.
* Action failures: a toast in the bottom-right corner with an error icon, a title (e.g., "Failed to Check-In"), "Please try again", ✕ and a red bottom border. Today these are inline banners.

*D. Top bar clock and screen layout*

* Clock: 12-hour time with AM/PM and the date below it (e.g., "9:18 AM / Tuesday, April 19"), in the selected location's time. iOS today shows "9:52 · CST" with no AM/PM.

*E. Visitor photo on cards*

* A visitor with a profile image (`hasProfileImage: true`) shows the photo; otherwise initials. Applies to Check-In results, Check Out results and success cards.

**Screens to change:**

| Area | Figma frame | What changes |
|---|---|---|
| A | [Check-In search with keyboard — 15729:39617](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15729-39617) | No button above the keyboard |
| A | [ISN-ID lookup with keyboard — 15730:31557](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-31557) | No button above the keyboard |
| A | [Check Out search with keyboard — 15730:38526](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-38526) | No button above the keyboard |
| A | [Check-In search — 15737:16496](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15737-16496) | Footer: Back left, Cancel + Next right |
| B | [Cancel Check-In — 16152:35560](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=16152-35560) | Kiosk modal replaces system alert |
| B | [Cancel Check Out — 16152:36428](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=16152-36428) | Kiosk modal replaces system alert |
| B | [Cancel Visit Registration — 16152:42778](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=16152-42778) | Kiosk modal replaces system alert |
|  |  |  |
| C | [Check Out load error — 15730:38686](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-38686) | Page banner + inline error |
| C | [Failed to Check-In toast — 15729:40148](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15729-40148) | Toast component |
| D | [Visitor Home Screen — 15714:59727](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15714-59727) | Clock format |
| E | [Check-In results — 19438:21805](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=19438-21805) | Visitor photo on cards |
| E | [Check Out Complete — 15730:38628](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-38628) | Visitor photo on success card |

</details>

<details><summary>Rev 13 — System.Description</summary>

**Description:** This PBI covers the UI pieces that every flow reuses: the bottom navigation footer and keyboard behavior, the kiosk confirmation modal, the page error banner and action toast, the top bar clock and full-height layout, and visitor photos on cards. Most of the smoke-test findings are placement issues that a shared layout fix clears at once.

**General Rules:**

*A. Bottom navigation footer and keyboard*

* Every flow screen has a fixed footer: **Back** bottom-left; **Cancel** and the primary action (Next, Check-In, Check Out, Submit, Finish, I Agree) bottom-right, with the primary action as a filled button on the far right.
* When the on-screen keyboard opens, no button floats above it. The keyboard covers the footer, as in the [Figma](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-32976&m=dev) keyboard frames.
* Numeric keypad: opens at full size and anchored to the field that has focus, with no special characters in the bottom-left.

*B. Kiosk confirmation modal*

* Layout: title, body copy, ✕ close button top-right, outline secondary button and red destructive button

  * Today on iOS: sign out, cancel check-in, cancel check-out, cancel registration and exit training use the system alert (grey buttons, no ✕). On Android, the sign-out modal has no red button and no ✕.
  * In scope: Sign out, Cancel Check-In, Cancel Check Out, Cancel Visit Registration, Exit Training.

* Built as a native shared component (Compose / SwiftUI).

*C. Page error banner and action toast*

* Load failures: a red page-level banner under the top bar reading "Some data may have failed to load. Please refresh the page." with a "Refresh Page" link and ✕, plus the inline "Failed to load, please refresh." error with Refresh. Today only the inline error exists.
* Action failures: a toast in the bottom-right corner with an error icon, a title (e.g., "Failed to Check-In"), "Please try again", ✕ and a red bottom border. Today these are inline banners.

*D. Top bar clock and screen layout*

* Clock: 12-hour time with AM/PM and the date below it (e.g., "9:18 AM / Tuesday, April 19"), in the selected location's time. iOS today shows "9:52 · CST" with no AM/PM.

*E. Visitor photo on cards*

* A visitor with a profile image (`hasProfileImage: true`) shows the photo; otherwise initials. Applies to Check-In results, Check Out results and success cards.

**Screens to change:**

| Area | Figma frame | What changes |
|---|---|---|
| A | [Check-In search with keyboard — 15729:39617](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15729-39617) | No button above the keyboard |
| A | [ISN-ID lookup with keyboard — 15730:31557](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-31557) | No button above the keyboard |
| A | [Check Out search with keyboard — 15730:38526](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-38526) | No button above the keyboard |
| A | [Check-In search — 15737:16496](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15737-16496) | Footer: Back left, Cancel + Next right |
| B | [Cancel Check-In — 16152:35560](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=16152-35560) | System alert replaces Kiosk modal |
| B | [Cancel Check Out — 16152:36428](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=16152-36428) | System alert replaces Kiosk modal |
| B | [Cancel Visit Registration — 16152:42778](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=16152-42778) | System alert replaces Kiosk modal |
|  |  |  |
| C | [Check Out load error — 15730:38686](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-38686) | Page banner + inline error |
| C | [Failed to Check-In toast — 15729:40148](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15729-40148) | Toast component |
| D | [Visitor Home Screen — 15714:59727](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15714-59727) | Clock format |
| E | [Check-In results — 19438:21805](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=19438-21805) | Visitor photo on cards |
| E | [Check Out Complete — 15730:38628](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/Kiosk--VMS----222303?node-id=15730-38628) | Visitor photo on success card |

</details>

<details><summary>Rev 14 — System.History</summary>



</details>

<details><summary>Rev 15 — System.History</summary>

(empty)

</details>

<details><summary>Rev 16 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

**Design Reference:** [Checkpoint App – Figma](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-29975&t=7EQxaZXfQuJ9cEb3-4)  

**Scenario 1: Keyboard opens over the bottom bar**

*   Given the visitor is on a step with a text field
*   When they tap the field and the keyboard opens
*   Then the keyboard covers the bottom action bar
*   And the bottom bar is not pushed up above the keyboard
*   And the top bar stays in place

**Scenario 2: Field being filled in stays visible**

*   Given the keyboard is open
*   When the visitor moves to a field that would be behind the keyboard
*   Then the content scrolls so that the field is visible above the keyboard
*   And the field's error message, if shown, is visible too

**Scenario 3: Scroll with the keyboard open**

*   Given the keyboard is open on a step with several fields
*   When the visitor scrolls the content
*   Then every field on the step can be reached without closing the keyboard

**Scenario 4: Keyboard closes**

*   Given the keyboard is open
*   When it closes
*   Then the bottom action bar is shown again in its place
*   And the screen returns to its normal layout

</details>

<details><summary>Rev 17 — Microsoft.VSTS.Common.AcceptanceCriteria</summary>

**Design Reference:** [Checkpoint App – Figma](https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=29-29975&t=7EQxaZXfQuJ9cEb3-4)  

**Scenario 1: Open the picker**
*   Given a screen uses the Search Picker
*   When the user taps the field
*   Then the search modal opens with the search field focused and the keyboard open
*   And the full list is shown, with the current selection marked with a check

**Scenario 2: Filter as you type**
*   Given the search modal is open
*   When the user types in the search field
*   Then the list updates on each keystroke to the items with a word that starts with the typed text
*   And a ✕ appears in the search field

**Scenario 3: No results**
*   Given the search modal is open
*   When no item matches the typed text
*   Then the list is replaced by the empty-state text set by the screen

**Scenario 4: Clear the search**
*   Given the user has typed in the search field
*   When they tap ✕ or delete all the text
*   Then the full list is shown again
*   And the focus and the keyboard stay in the search field

**Scenario 5: Pick an item**
*   Given the search modal shows one or more items
*   When the user taps an item
*   Then the modal closes
*   And the field shows the selected item
*   And the screen receives the new selection

**Scenario 6: Close without changing**
*   Given the search modal is open
*   When the user taps Close (or the Android system Back)
*   Then the modal closes
*   And the selection stays as it was

**Scenario 7: Reopen the picker**
*   Given the user has picked an item before
*   When they open the picker again
*   Then the search field is empty
*   And the current selection is marked and visible in the list

**Scenario 8: Keyboard with the search modal**
*   Given the search modal is open
*   When the keyboard is shown
*   Then the search field, the Close button and the list stay fully visible above it
*   And the list scrolls to show items hidden behind the keyboard
*   And when the keyboard is hidden, the list grows to use the free space

**Scenario 9: Location selection uses the Search Picker**
*   Given the kiosk is on "Please Select a Location"
*   When the user opens the location field
*   Then the Search Picker opens with the placeholder "Filter locations"
*   And the empty state reads "No locations match your filter."

</details>

<details><summary>Rev 17 — System.Description</summary>

*   The component is a dropdown-style field that shows the current selection or a placeholder, plus a search modal with a search field, a Close button, the list of options and an empty state.
*   Single selection.
*   Data source: a local list filtered on the device.
*   Each screen that uses it configures: the field placeholder and the search placeholder (e.g. "Filter locations"); the items (id, label, optional second line) and the selected id; the empty-state text (e.g. "No locations match your filter.").
*   Matching: case- and accent-insensitive. An item matches when any word in its label starts with the typed text, so "gate" finds North Gate and South Gate.
*   Order: items keep the order the screen provides. The component does not re-sort them.
*   Selection: the current selection is marked with a check (✓) and scrolled into view when the modal opens.
*   Clearing: clearing the search (✕ or deleting all the text) shows the full list again and keeps the focus and the keyboard in the search field.

</details>

