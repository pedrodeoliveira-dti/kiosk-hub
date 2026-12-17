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
*   The selected language applies to the whole Kiosk session, not only to the current flow: it stays selected on every following step and flow until the session ends.
*   The chosen language stays until someone picks another one or the kiosk signs out. It does not reset between visitors or after inactivity.
*   **When the language resets** (goes back to the default):
    *   **The visitor finishes.** For example, after the check-in or check-out confirmation screen times out or is dismissed.
    *   **The visitor goes idle.** An inactivity timer (60–120 s is typical) restarts on every touch. When it fires, the app returns to the welcome screen and resets the language.
    *   **The visitor cancels.** For example, they tap "Start over" or the Home button.
    *   **The app launches or returns to the foreground.** This covers crashes, restarts and Guided Access interruptions.
    *   **The welcome screen appears.** The reset runs when that screen appears. This is the safety net: whatever path someone takes back to the start, they get the default.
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

**Scenario 3: Language stays for the whole session**
*   Given the visitor picked a language in the selector
*   When they move to another step or start another flow in the same session
*   Then the screens are shown in the language they picked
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

