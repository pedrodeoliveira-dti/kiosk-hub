# Specification: ADO-429061 CheckPoint App - Shared Components: Language Selection, top bar and bottom bar

**Work Item**: [ADO-429061](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429061) · type to confirm in Azure DevOps
**Lanes**: shared, android, ios · **Branch**: `feature/ADO-429061-checkpoint-app-shared-components` (VMS.Kiosk.Mobile, not created yet)
**Source**: [CheckPoint App - Shared Components - Language Selection, top bar and bottom bar.md](<CheckPoint App - Shared Components - Language Selection, top bar and bottom bar.md>) (provided by the PO 2026-12-15, not fetched)
**Created**: 2026-12-15 · **Status**: Draft, 2 clarifications open

## Clarifications

### Session 2026-12-15

- Q: When does the language go back to the default? → A: When the user signs out.
- Q: Should the selector also work on Home? → A: Yes.
- Q: The repo's UX rules forbid a bottom bar with Back, Cancel and Next. Who approves and updates the rule? → A: The change is approved and is made in this work item.
- Q: Does the top bar keep the flow's name and gain the ISN logo? → A: Keep only what the UI design shows (Figma: language selector and ISN logo, no flow name).
- Q: Should visitors see French and Spanish in the selector before their translations are ready? → A: Yes, they are visible; the screens stay in English until the translations arrive.
- Q: Which part of the top bar goes to the other work item? → A: The whole top bar: its new look (including the answer above on flow name and logo) and its scrolling, which will match the web kiosk. This work item delivers the language selector and the bottom bar.

## Summary

Today Back and Cancel sit in the top bar, the main button sits at the end of the content, and the language label
cannot change the language. This work makes the selector work on Home and on every flow step, at the top,
and gives every flow step a fixed bar at the bottom with Back, Cancel and the main action. Visitors always find the next step in the same
place and can change language without losing what they typed. [Source: ADO-429061 — Description]

## Scope *(mandatory)*

| Lane | In scope | Impact (behaviour terms) | Source |
|---|---|---|---|
| mockoon | no | — | description: no new data or response |
| shared | yes | One language choice for the whole app, and one rule for when it resets | ADO-429061 — Language Selection; impact on both tablets |
| android | yes | Language selector works; Back, Cancel and the main action move to a fixed bottom bar | description; no platform named, so both tablets |
| ios | yes | Same as Android | same |

**Flows named in the work item, plus Home, and where they are in the app today:**

| Flow | In the app today | What this work changes |
|---|---|---|
| Register a New Visit ("New Visitor") | 4 steps | Every step |
| Check In | 3 steps | Every step |
| ISN Contractor | 3 steps | Every step |
| Home | The screen flows start from; the Android label does nothing and the iPad has none | Language selector only, no bottom bar (user, 2026-12-15) |
| Check Out | 1 step | That step; its top bar has no language label today |
| Show All Visitors | Not a flow of its own: the "All Visitors" results in the Check In search, which continue into Register or ISN Contractor | Covered by those flows |
| Self Assign | Not a flow of its own: a dialog on the ISN Contractor requirements step | Covered by the step behind the dialog; the dialog does not change |

[Source: app code on `origin/native` `67df9af5`]

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Same actions, same place, on every step (Priority: P1)

A visitor, ISN contractor or guard moves through any flow and always finds Back on the bottom left, and Cancel and the
main action on the bottom right.

**Why this priority**: It affects every step of every flow and is useful even without the language change.
[Source: ADO-429061 — Bottom action bar]

**Independent Test**: On each tablet, go through the four flows and check the bottom bar on every step, including one
step taller than the screen.

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/shared-flow.feature` — "Next stays disabled until the step is valid"
- `acceptance/shared-flow.feature` — "Cancel a registration"
- `acceptance/shared-flow.feature` — "Keep going after Cancel"
- `acceptance/shared-flow.feature` — "Cancel a check-in that has outstanding requirements"
- `acceptance/check-out.feature` — "Cancel check-out"

*New*
1. **Given** the visitor is on a step after the first one, **When** the screen loads, **Then** a bar is fixed at the
   bottom with Back on the left and Cancel and the step's main action on the right, **And** the top bar shows neither
   Back nor Cancel.
2. **Given** the visitor is on the screen a flow opens on (visitor type, Check In search, contractor scan, Check Out),
   **When** the screen loads, **Then** the bottom bar shows Cancel and the step's main action, if it has one, **And**
   Back is not shown.
3. **Given** a step's content is taller than the screen, **When** the visitor scrolls to the end, **Then** the bottom
   bar does not move **And** the last field or card is fully visible above it.
4. **Given** the visitor is on a step after the first one, **When** they tap Back in the bottom bar, **Then** the
   previous screen opens with what they entered there still filled in.
5. **Given** the visitor is on any flow step, **When** they tap Cancel in the bottom bar, **Then** that flow's current
   cancel confirmation opens, with the same text and buttons as today.
6. **Given** the visitor is on the first step, **When** they use the tablet's own back gesture, **Then** the cancel
   confirmation opens, as today.
7. **Given** the app is sending a check in, registration or check out, **When** the visitor taps Back or Cancel,
   **Then** nothing happens, as today.
8. **Given** a screen names the action or the status, **When** it is shown in English, **Then** it reads "Check In" or
   "Checked in", without a hyphen.

---

### User Story 2 - Change the language at any step (Priority: P2)

A visitor who prefers Spanish or French picks it in the top bar and carries on from where they were.

**Why this priority**: It depends on the translations, which come later, to reach its full value.
[Source: ADO-429061 — Language Selection]

**Independent Test**: With at least one step's texts available in Spanish and French, type in a field, change the
language, and check the texts, the field and the next steps.

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/home-and-chrome.feature` — "Choosing a language does not open the keyboard"
- `acceptance/home-and-chrome.feature` — "Switch the language" (Home)

*Replaced by this work item*
- `acceptance/home-and-chrome.feature` — "The language resets on the home screen": returning to Home no longer resets it.

*New*
1. **Given** the visitor is on Home or on any flow step, **When** the screen loads, **Then** the top bar shows the
   selector with the current language.
2. **Given** the visitor opens the selector, **When** the list is shown, **Then** it offers English, French and Spanish
   **And** marks the current one.
3. **Given** the visitor has filled in or selected something on a step, **When** they pick another language, **Then**
   they stay on the same step, every text that has a translation changes to that language, **And** what they entered or
   selected is kept.
4. **Given** a text has no translation yet, **When** French or Spanish is selected, **Then** that text is shown in
   English, never blank or as a technical name.
5. **Given** the visitor picked a language, **When** they move to another step, start another flow, or the kiosk returns
   to Home (flow finished, cancelled or timed out), **Then** the screens and the selector stay in that language.
6. **Given** the visitor picked a language, **When** a confirmation, an error or the "Are you still there?" warning
   opens, **Then** it follows the same language rule as the screen behind it.
7. **Given** a language other than English is selected, **When** the guard signs out, **Then** the kiosk is in English
   again.

### Edge Cases

- **Flow that opens past its first screen** (Check In requirements opened from Register; the contractor without an
  ISN ID, who starts on the purpose of visit): Back is shown, as today.
  [Source: app code, shared flow rule]
- **Step with no main action today**: the bar shows only Back and Cancel; no new action is added.
- **Language changed while a list or a submission is loading**: the request continues and nothing is sent twice.
- **Longer French and Spanish texts**: bar labels stay readable and do not overlap. The repo plans for texts 30% longer.
  [Source: repo `design-notes.md`]
- **Visitor walks away**: the inactivity warning and return to Home work as today. The language does not change, so the
  next visitor finds the previous visitor's language and can change it on Home. [Source: Clarification 2026-12-15, PO]

## Requirements *(mandatory)*

### Functional Requirements

**Top bar and bottom bar**

- **FR-001**: Every flow step MUST show a bar fixed at the bottom, with Back on the left and Cancel and the main action
  on the right. [Source: ADO-429061 — Description]
- **FR-002**: The top bar of flow steps MUST NOT show Back or Cancel, which move to the bottom bar. Apart from that and
  the language selector, the top bar stays as it is today, including the flow's name and staying fixed.
  [Source: ADO-429061 — Description; Clarification 2026-12-15, PO]
- **FR-003**: The screen a flow opens on MUST NOT show Back. Every other step MUST show it.
  [Source: ADO-429061 — General Rules; repo `native-ux.md` §2]
- **FR-004**: Back, Cancel and the tablet's own back gesture MUST keep their current behaviour, including when they are
  unavailable. [Source: ADO-429061 — General Rules]
- **FR-005**: The main action MUST keep each step's current label and enabled/disabled rule.
  [Source: ADO-429061 — General Rules]
- **FR-006**: All content MUST be reachable above the bottom bar. [Source: ADO-429061 — General Rules]
- **FR-007**: English texts MUST use "Check In" / "Checked in" without hyphens. Known cases today: "Check-in not
  available" (Check In review, contractor identity, contractor requirements) and "Loading checked-in visitors" (Check
  Out). [Source: ADO-429061 — General Rules; app texts on both tablets]

**Language**

- **FR-008**: The top bar of Home and of every flow step MUST show a selector with English, French and Spanish,
  including before the French and Spanish texts are ready.
  [Source: ADO-429061 — Language Selection; Clarification 2026-12-15, PO]
- **FR-009**: Changing the language MUST apply at once, without leaving the step or losing what was entered or selected.
  [Source: ADO-429061 — Language Selection; web kiosk ADO-379118]
- **FR-010**: Text without a translation MUST appear in English. [Source: translations are outside this work item; web
  kiosk ADO-381372, English fallback]
- **FR-011**: The chosen language MUST stay on every following step, flow and return to Home, and MUST go back to English
  when the guard signs out. [Source: Clarification 2026-12-15, PO]

**Boundaries to confirm**

- **FR-012**: The bars MUST apply to every flow step. [NEEDS CLARIFICATION: do they also apply to the screens opened
  from a requirement (document acknowledgement, additional information, photo, course)? **Recommended: the language
  selector and the bottom bar yes, Cancel no**, because acknowledgement, additional information and photo have Back but
  no Cancel today, so there is no "existing confirmation" to open.]
- **FR-013**: With the keyboard open, the field being filled in MUST stay visible. [NEEDS CLARIFICATION: what happens to
  the bottom bar? The shared-components breakdown says the keyboard covers it, while the repo requires the main action
  to be reachable without closing the keyboard (`shared-flow.feature`, "Actions stay visible with the on-screen
  keyboard up"). **Recommended: the keyboard covers the bar, and the last field's Return key runs the main action when
  it is enabled**, which the repo already asks for and meets both rules.]

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On 100% of the steps in the four flows, on both tablets and in both orientations, Back, Cancel and the main
  action are in the bottom bar as specified.
- **SC-002**: On 100% of those steps, the last field or card can be fully seen above the bar.
- **SC-003**: Changing the language on any step loses none of the data entered or selected.
- **SC-004**: No step shows a blank text or a technical name in any of the three languages.
- **SC-005**: Back, Cancel and the main action lead to the same result as before on every step.

## Figma User Flow *(required when android or ios is in scope; /speckit-design depends on it)*

**Figma**: file *222303 - VMS Kiosk*, page V 2.0.0 ([section Kiosk 2.0](https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/?node-id=15707-16324)):
Check-In (`15729:39616`), Show all Visitors (`18612:37083`), ISN Contractor (`15730:31530`), Register a New Visit
(`21338:23471`). Capture: [Check In search](../../../../../docs/product/figma/02-check-in-search-results.png).
**Screen Flow**: The top bar has the language selector on the right (the ISN logo in Figma belongs to the other work item). The step tracker and the content
follow. The bottom bar has "← Back" on the left, and "Cancel" and the main button on the right.

> **Design Scope** — every flow step
> - Language selector (reason: modified — it opens a list and changes the language; today it is a label)
> - Top bar (reason: modified — Back and Cancel removed; nothing else changes)
> - Bottom action bar (reason: new)

> **Design Scope** — Home (Start Point, `15714:59843`)
> - Language selector (reason: modified — it opens a list and changes the language; new on iPad)

> **Design Scope** — Check Out
> - Language selector (reason: new on this screen)
> - Bottom action bar (reason: new)

**Where the work item and Figma differ**: Figma shows Back on the first step of Check In. This spec follows the work
item and the repo: no Back there.

## Tablet & Kiosk Behaviour *(mandatory; "N/A — no UI" for non-UI work)*

- **Orientation**: landscape first. In portrait the bar stays at the bottom, full width, with the same order. Figma has
  no portrait frames.
- **Keyboard**: see FR-013. Opening the language selector never opens the keyboard.
- **Idle / timeout**: timers do not change and still come from the session `policy`. Using the selector counts as
  activity.
- **Visitor data**: unchanged. The chosen language is not linked to the visitor and stays until sign-out (FR-011).

## Android / iPad Parity Notes *(when android or ios is in scope)*

- **Must be identical**: position and order of the actions, when Back appears, labels, the language list and its order,
  when the language resets, and the English fallback.
- **Accepted platform-convention differences**: how the language list opens, the button press effect, and the native
  look of confirmations.

## Assumptions

- There is no language selector to reuse: flow steps on both tablets show an "English" label that does nothing. This work makes it
  functional. [Source: app code on `origin/native` `67df9af5`]
- The default language is English: the app has no other language's texts and no per-site language setting.
  [Source: app code on `origin/native` `67df9af5`]
- The repo's UX and requirement rules change with this work item: "No bottom bar holding Back, Cancel and Next", Back
  and Cancel in the top bar (`native-ux.md` §2–§3), and the language reset on Home (`requirements.md` §5.3).
  [Source: Clarification 2026-12-15, PO]
- The completion screens ("You Are Now Checked In!", "Registration Complete!", "Check out complete") are not flow steps
  and do not get the bottom bar. They stay in the chosen language. [Source: repo flow definitions]

## Out of Scope

- French and Spanish translations. Until they arrive, choosing either language leaves the screens in English, and the text
  change is tested with sample texts. [Source: ADO-429061 — Language Selection; Clarification 2026-12-15, PO]
- Search Picker, dialog button styles and the other shared components split from the original item.
  [Source: PO breakdown, empower-hub `specs/po/shared-flow-components/pbi-breakdown.md`]
- Changes to the text or timing of cancel confirmations. They close themselves in some flows and not in others today
  (`DEC-15`). [Source: ADO-429061 — "existing cancel confirmation"]
- The web kiosk and the legacy wrapper app.
