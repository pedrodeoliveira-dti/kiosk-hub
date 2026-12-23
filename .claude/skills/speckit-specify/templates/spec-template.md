# Specification: ADO-[ID] [TITLE]

**Work Item**: [ADO-[ID]](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/[ID]) · [TYPE]
**Lanes**: [mockoon, shared, android, ios] · **Branch**: `[feature|bugfix]/ADO-[ID]-[slug]` (VMS.Kiosk.Mobile[, Mockoon])
**Source**: [pbi.md](pbi.md) (fetched [DATE])
**Created**: [DATE] · **Status**: Draft

## Summary

[Two or three sentences: the problem for the visitor or guard, and the outcome this work item delivers.] [Source: ADO-[ID] — …]

## Scope *(mandatory)*

<!-- One row per lane. This table is what the later Spec Kit skills read as the lanes in scope.
     wrapper: add a row only when the work item names it. -->

| Lane | In scope | Impact (behaviour terms) | Source |
|---|---|---|---|
| mockoon | [yes / no / to confirm] | [new or changed response / lever, or —] | [title prefix / tags / description / child tasks / impact analysis / user] |
| shared | | | |
| android | | | |
| ios | | | |

## Bug Details *(Bug only — remove for other work item types)*

- **Current behaviour**: [What happens today] [Source: ADO-[ID] — Repro Steps]
- **Expected behaviour**: [What should happen instead] [Source: …]
- **Repro steps**:
  1. [Step from the work item]
- **Environment**: [Device and OS, build variant, location, MOCK or STG — only what the work item states]

## User Scenarios & Testing *(mandatory)*

<!--
  Prioritize user stories as journeys ordered by importance (P1 = most critical).
  Each story must be INDEPENDENTLY TESTABLE: implementing only that story still
  delivers a viable slice of value.
  Reuse the repo's Gherkin first (docs/plans/kiosk-native-rewrite/acceptance/*.feature on origin/native);
  write new scenarios only for behaviour it and the web kiosk precedent don't cover (bdd-specification skill).
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this journey in plain language: visitor, ISN contractor or HC user/guard]

**Why this priority**: [Value, and why this priority] [Source: ADO-[ID] — …]

**Independent Test**: [How this story alone is tested on a tablet, and what value it delivers]

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/[file].feature` — "[Scenario name]"

*New*
1. **Given** [initial state], **When** [action], **Then** [expected outcome, quoting on-screen copy from its source]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

[Add more user stories as needed, each with a priority]

### Edge Cases

- What happens when the visitor leaves the tablet idle mid-flow?
- How does the app handle [offline, call failure, 401/403, permission denied (camera), empty result]?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The kiosk MUST [specific capability]
- **FR-002**: Visitors MUST be able to [key interaction]
- **FR-003**: The kiosk MUST [behaviour] [NEEDS CLARIFICATION: specific question]

### Key Entities *(include only if the work item involves data)*

- **[Entity]**: [What it represents, key attributes, relationships, without implementation]

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: [Measurable, technology-agnostic outcome]
- **SC-002**: [Measurable, technology-agnostic outcome]

## Figma User Flow *(required when android or ios is in scope; /speckit-design depends on it)*

**Figma**: [links to the frames; kiosk file and sections in docs/product/design-reference.md]
**Screen Flow**: [One paragraph: what the screen shows top to bottom, and the sections it names]

> **Design Scope** — [Screen]
> - [Element] (reason: new)
> - [Element] (reason: modified — [what changes])

## Tablet & Kiosk Behaviour *(mandatory; "N/A — no UI" for non-UI work)*

- **Orientation**: landscape only (ADR-0002); [how the layout fills the 16:10 Android tablet and the 4:3 iPad]
- **Keyboard**: [fields, Return behaviour, what stays visible above the landscape keyboard]
- **Idle / timeout**: [behaviour on the session `policy` timers — never a hardcoded number]
- **Visitor data**: [what is cleared when the flow ends, is cancelled or times out; what an unattended tablet may show]

## Contract Impact *(include only if the BFF contract, a Mockoon route or a lever is touched)*

- **Endpoint(s)**: [named only to identify them; fields and shapes go in plan.md]
- **Change**: [Additive | Breaking]: [before → after, in behaviour terms]
- **Consumers**: [native app (both platforms) | wrapper / web kiosk sharing the BFF | other ISN apps (QuickCheck statuses, requirement types, ISN ID barcode)]
- **Installed builds**: [how a kiosk that hasn't updated copes]
- **Levers**: [states that need a Mockoon lever, existing or new]

## Android / iPad Parity Notes *(when android or ios is in scope)*

- **Must be identical**: [copy, field order, validation, timers, analytics events, error handling]
- **Accepted platform-convention differences**: [navigation transition, sheet or alert style, system fonts — or none]

## Security & Privacy Considerations *(include only if the work item touches the Auth0 session or heartbeat, the X-ISN-Account blob, visitor PII, the camera/scanner, isnkiosk:// deep links, DevOptions / network inspector / agent bridge, or logging and analytics)*

<!-- Behaviour terms only: what must never be shown, stored, logged or sent, and to whom.
     Verified manually in /speckit-finish (security-review skill); never by a scanner. -->

- [What must be protected, and the observable rule, e.g. "Returning home leaves no visitor name on screen"] [Source: …]

## Assumptions

<!-- Only assumptions with a source. Anything unsourced goes to Open Questions. -->

- [Assumption] [Source: ADO-[ID] — field | comment by [name], [date] | Rev [n]]
- [Rule the web kiosk already settled] [Source: web kiosk ADO-[ace id]]

## Out of Scope

- [Explicitly excluded behaviour, lane or platform] [Source: …]

## Open Questions

- [Question that no source answers, and why it matters] · **Owner**: [PO | native team | BFF team | design]
