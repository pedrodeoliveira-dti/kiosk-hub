# ADO-429061: CheckPoint App - Shared Components: Language Selection, top bar and bottom bar

> Text provided by the PO on 2026-12-15, copied without changes. **Not fetched from Azure DevOps**: type, state,
> area, iteration, comments, relations and history are missing. Refresh this file from the work item before planning.

| Field | Value |
|---|---|
| Link | https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429061 |

## Description

*   **Header:** add the language selector (dropdown, e.g. "English ⌄") to the top bar of every flow screen, and remove Back and Cancel from it.
*   **Bottom action bar:** a fixed bar on every flow step, with Back on the left and Cancel and the primary action on the right.
*   **Flows:** Register a New Visit, Check In, ISN Contractor, Check Out, Show All Visitors and Self Assign. Check Out gets the same top bar and bottom bar as the other flows.

### General Rules

**Header and bottom action bar**
*   Moving Back and Cancel does not change what they do. Back returns to the previous step. Cancel opens the existing cancel confirmation.
*   The first step of a flow has no Back button; Cancel and the primary action are still shown.
*   The primary action keeps the step's label (I Agree, Next, Submit, Check In, Check Out) and the step's current enabled/disabled logic.
*   The bottom bar stays fixed while the content scrolls. Nothing can stay hidden behind it: the last field or card must be reachable.
*   Labels use "Check In" / "Checked in", without hyphens.

**Language Selection**
*   Changing the language keeps what the visitor already entered on that step.
*   The selector offers English, French and Spanish.
*   The selected language applies only to the flow in progress: it stays selected on every following step of that flow. When the flow ends and the app returns to the welcome screen, the language goes back to the default, English.
*   The chosen language resets to English on these conditions:
    1.  **The visitor finishes.** For example, after the check-in or check-out confirmation screen times out or is dismissed.
    2.  **The visitor goes idle.** Set an inactivity timer (60–120s is typical) that restarts on every touch. When it fires, return to the welcome screen and reset.
    3.  **The visitor cancels.** For example, they tap "Start over" or the Home button.
    4.  **The app launches or returns to the foreground.** This catches crashes, restarts and Guided Access interruptions.
    5.  **The welcome screen appears.** Reset in that screen's appear handler. This is the safety net: whatever path someone takes back to the start, they get the default.
*   Translations of the French and Spanish texts are added later, outside this PBI.

## Acceptance Criteria

**Scenario 1: Language selector in the top bar**
*   Given the visitor is on any step of any Kiosk flow
*   When the screen loads
*   Then the top bar shows the language selector

**Scenario 2: Change the language mid-flow**
*   Given the visitor is on any step of a flow
*   When they pick another language in the selector
*   Then the screen text changes to that language
*   And what they already entered on that step is kept

**Scenario 3: Language stays for the whole flow**
*   Given the visitor picked a language in the selector
*   When they move to another step of the flow in the same session
*   Then the screens are shown in the chosen language
*   And the selector shows that language

**Scenario 4: Fixed bottom action bar**
*   Given the visitor is on a step after the first one
*   When the screen loads
*   Then a bar is fixed at the bottom of the screen
*   And it shows Back on the left
*   And it shows Cancel and the primary action on the right

**Scenario 5: First step of a flow**
*   Given the visitor is on the first step of a flow
*   When the screen loads
*   Then the bottom bar shows Cancel and the primary action
*   And Back is not shown

**Scenario 6: Long content**
*   Given the step's content is taller than the screen
*   When the visitor scrolls
*   Then the content scrolls behind the bottom bar
*   And the bottom bar stays in place
*   And the last element can be scrolled into view above the bar

**Scenario 7: Back**
*   Given the visitor is on a step after the first one
*   When they tap Back in the bottom bar
*   Then the previous step opens, as the top-bar Back does today

**Scenario 8: Cancel**
*   Given the visitor is on any step
*   When they tap Cancel in the bottom bar
*   Then the existing cancel confirmation dialog opens

**Scenario 9: Language resets when the flow ends**
*   Given the visitor picked French or Spanish in the selector
*   When the flow ends, is cancelled or times out for inactivity
*   Then the welcome screen opens in English
*   And the selector shows English

