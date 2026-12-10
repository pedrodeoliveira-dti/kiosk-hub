# Specification: ADO-430058 CheckPoint App - Design System Component Investigation

**Work Item**: [ADO-430058](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/430058) · Spike
**Lanes**: shared, android, ios (read-only) · **Branch**: `feature/ADO-430058-design-system-component-investigation` (VMS.Kiosk.Mobile)
**Source**: [pbi.md](pbi.md) (fetched 2026-12-08)
**Created**: 2026-12-08 · **Status**: Draft

## Clarifications

### Session 2026-12-08

- Q: Should each component in the inventory also name its Empower Design System counterpart, so the two apps can
  later align on the same patterns? → A: Yes, name-level only: the Empower component that plays the same role, or
  none. No visual or token comparison.

## Summary

The CheckPoint app was built screen by screen on two tablets, so nobody can say today which UI components exist,
which ones do the same job twice, or where Android and iPad drifted apart. This spike produces an inventory of the
UI components the app implements and uses, with their variations, duplicates and gaps, as the foundation for a
design system. It investigates the current code only; it does not design or build the design system.
[Source: ADO-430058 — Description]

## Scope *(mandatory)*

| Lane | In scope | Impact (behaviour terms) | Source |
|---|---|---|---|
| mockoon | no | — | description (no contract or mock data involved) |
| shared | yes (read-only) | The shared design values both apps read are catalogued; nothing changes | description + user |
| android | yes (read-only) | Every Android tablet UI component is catalogued; nothing changes on screen | description + user |
| ios | yes (read-only) | Every iPad UI component is catalogued and paired with its Android counterpart; nothing changes on screen | description + user |

## User Scenarios & Testing *(mandatory)*

The readers of this spike are the native team, design and the PO, not visitors.

### User Story 1 - One catalog of the app's components (Priority: P1)

A designer or developer opens the inventory and finds every UI component the CheckPoint app uses on the Android
tablet and the iPad: what it is for, where it is used, which variations exist, and whether the two tablets have the
same component.

**Why this priority**: It is the deliverable the work item asks for; every later design system decision starts from
it. [Source: ADO-430058 — Description, "identify and catalog the UI components currently implemented and used"]

**Independent Test**: Pick any component file in the app's shared UI folders on either platform; it appears in the
inventory with its purpose, usage count, variations and counterpart status.

**Acceptance Scenarios**:

*Reused from the repo*: none. No `acceptance/*.feature` scenario covers UI components.

*New*
1. **Given** the inventory and the investigated code version, **When** a reviewer picks a reusable component file on
   Android or iPad at random, **Then** the inventory lists it with its purpose, the places it is used and its
   variations (styles, sizes, states).
2. **Given** a component listed for one tablet, **When** the reviewer looks for its counterpart, **Then** the
   inventory names the other tablet's component, or says it is missing there, and lists the visible or behavioural
   differences between the two.
3. **Given** a listed component, **When** the reviewer reads its entry, **Then** it shows the component's origin
   (from the kiosk design files, kiosk-specific, or inherited from another ISN app) and its Empower Design System
   counterpart or "none", and the inventory states the code version it was taken from.

---

### User Story 2 - Duplicates and inconsistencies made visible (Priority: P2)

The team sees where two or more components do the same job, where a component departs from the design values, and
where the two tablets differ, with a recommendation for each.

**Why this priority**: Duplicated implementations are named in the work item as a goal; they decide what the design
system keeps and what it retires. [Source: ADO-430058 — Description, "duplicated implementations"]

**Independent Test**: For every duplicate group in the report, both implementations can be found in the code and
the report says which one to keep and why.

**Acceptance Scenarios**:

*New*
1. **Given** two components that render the same UI pattern, **When** the inventory is reviewed, **Then** they appear
   as one duplicate group with a keep / merge / retire recommendation.
2. **Given** a component that uses a colour, text size or spacing outside the app's design values, **When** the
   inventory is reviewed, **Then** that component is flagged with what it uses instead.
3. **Given** an interactive component whose touch target is smaller than the platform minimum, or that has no spoken
   label, **When** the inventory is reviewed, **Then** that component is flagged with the gap.

---

### User Story 3 - Gaps and a standardization order (Priority: P3)

Design and the PO see which UI patterns have no shared component yet, and a proposed order to standardize the
components, with an effort level for each, to turn into follow-up work items.

**Why this priority**: The work item asks for gaps that "may require new components or standardization"; an order
with effort makes the next work items plannable. [Source: ADO-430058 — Description; user request 2026-12-08]

**Independent Test**: Every gap names the screens where the pattern appears; the order starts with base components
(buttons, inputs, text styles, cards) before composite ones, and each entry has an effort level.

**Acceptance Scenarios**:

*New*
1. **Given** a UI pattern built inline in two or more screens without a shared component, **When** the inventory is
   reviewed, **Then** it is listed as a gap with the screens where it appears.
2. **Given** the standardization order, **When** the PO reads it, **Then** each entry names the component, what has
   to change, an effort level (low / medium / high) and the base components it depends on.
3. **Given** the spike is finished, **When** the work item's app branch is compared with the integration branch,
   **Then** it has no changes, and the result is in the hub work item folder.

### Edge Cases

- A component exists on one tablet only: listed, with its counterpart marked missing.
- A component lives in a feature folder but is used by several features: counted as reusable.
- A component inherited from another ISN app and not used by any kiosk screen: listed as unused, recommended for
  removal review.
- A demo or preview-only component: noted, not counted as a product component.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The inventory MUST list every reusable UI component of the CheckPoint app on Android tablet and iPad
  at the investigated code version, with its purpose and the screens or places that use it.
  [Source: ADO-430058 — Description]
- **FR-002**: For each component, the inventory MUST record the variations implemented (styles, sizes, states such
  as disabled, selected, loading, error). [Source: ADO-430058 — Description, "existing variations"]
- **FR-003**: The inventory MUST pair each Android component with its iPad counterpart, or mark it missing on one
  tablet, and list the visible or behavioural differences. [Source: hub constitution §12, parity]
- **FR-004**: The inventory MUST group duplicated implementations and give a keep / merge / retire recommendation
  for each group. [Source: ADO-430058 — Description, "duplicated implementations"]
- **FR-005**: The inventory MUST classify each component by origin: matches a component in the kiosk's design files,
  kiosk-specific, or inherited from another ISN app. [Source: repo `lanes.md` seam 4; repo `docs/design-system.md` §7]
- **FR-006**: The inventory MUST list gaps: UI patterns built inline in two or more screens without a shared
  component, and patterns in the kiosk design files that have no component. [Source: ADO-430058 — Description, "gaps"]
- **FR-007**: For each component, the inventory MUST note where it departs from the app's design values (colours,
  text styles, sizes written by hand) and its basic accessibility (touch target size, spoken labels, state
  announced). [Source: user request 2026-12-08, "o que precisa mudar (tokens, props, estrutura, estilo)"]
- **FR-008**: The inventory MUST propose a standardization order, base components first, with an effort level per
  component. [Source: user request 2026-12-08, Etapa 4]
- **FR-009**: The inventory MUST state the code version it was taken from and how each count was obtained, so a
  reviewer can re-check it. [Source: hub constitution §5, evidence]
- **FR-010**: The investigation MUST NOT change the app's behaviour or appearance. [Source: ADO-430058 — Description,
  "rather than designing or implementing the Design System itself"]
- **FR-011**: The inventory MUST cover every component in the app's shared UI folders on both tablets, plus
  screen-level pieces that re-implement a shared pattern or are reused by two or more screens. Screen-specific layout
  is not catalogued. [Source: user, 2026-12-08 clarification]
- **FR-012**: The spike result MUST be delivered as a hub report in the work item folder. The app repository is not
  changed; its branch only locates the work item. [Source: user, 2026-12-08 clarification]
- **FR-013**: For each component, the inventory MUST name the Empower Design System component that plays the same
  role in the other ISN tablet apps, or say there is none. Names only: no visual or token comparison.
  [Source: Clarification 2026-12-08]

### Key Entities

- **Component**: a UI building block with a name, a purpose, its variations, the screens that use it, its
  counterpart on the other tablet, its origin and its departures from the design values.
- **Duplicate group**: two or more components that render the same pattern, with a recommendation.
- **Gap**: a pattern without a shared component, with the screens where it appears.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of the component files in scope (FR-011) on both platforms appear in the inventory, shown as an
  N/N coverage count that a reviewer can recount.
- **SC-002**: Every listed component has a counterpart status: paired, Android only or iPad only.
- **SC-003**: Every duplicate group has a recommendation, and every gap names at least one screen where it appears.
- **SC-004**: Every component flagged for a change appears in the standardization order with an effort level, and
  the order defines the scope of at least the first follow-up work item.

## Figma User Flow *(required when android or ios is in scope; /speckit-design depends on it)*

**Figma**: reference only, for classifying components (FR-005, FR-006). Kiosk file *222303 - VMS Kiosk*, page
V 2.0.0 (`liRwdTApoJtMs0x2gyh7cx`, node `15707-16324`); Contractor Integrated Badging (`yIcxwl162vEpf3shNxYcSg`,
page `2290:21585`), built on the team library *Odyssey DS 2.0*. [Source: `docs/product/design-reference.md`;
`docs/product/product-overview.md` §6; repo `design-notes.md`]
**Screen Flow**: no screen changes. The spike reads the frames to tell which components the designs use.

> **Design Scope** — none. Investigation only; no element is new or modified.

## Tablet & Kiosk Behaviour *(mandatory; "N/A — no UI" for non-UI work)*

N/A: no UI change. The inventory notes, per component, whether it has tablet previews in landscape and portrait
(FR-007), as input to later work items.

## Android / iPad Parity Notes *(when android or ios is in scope)*

- **Must be identical**: nothing changes. The inventory reports parity per component (FR-003).
- **Accepted platform-convention differences**: system alerts, sheet style and navigation transitions are recorded as
  conventions, not as drift. [Source: hub constitution §12; `docs/engineering/tablet-guidelines.md` §4]

## Assumptions

- The kiosk keeps its own visual language, the Odyssey design system used by the kiosk designs. The Empower design
  system of the other ISN tablet apps (empower-hub) serves only as a reference for how to organise components, not as
  the visual target. [Source: user decision 2026-12-08 (path A)]
- The legacy WebView app in the same repository is out of scope: the work item names the CheckPoint app, and the
  wrapper is only in scope when named. [Source: hub `CLAUDE.md`; hub constitution §2]
- The web kiosk precedent (`dti-vms-ace`) was not available locally; the hub digest has no rule about UI
  components. [Source: `docs/product/web-kiosk-reference.md`]

## Out of Scope

- Designing or implementing the design system: no new tokens, components, renames or Figma changes.
  [Source: ADO-430058 — Description]
- Migrating any component; migrations become follow-up work items after the plan is approved.
  [Source: user request 2026-12-08, "Só comece a migrar depois que eu aprovar o plano"]
- Any change to the app repository, including its docs; drift found in the repo's design-system docs is reported,
  not fixed. [Source: user, 2026-12-08 clarification]
- Screen-specific layout that no other screen repeats. [Source: user, 2026-12-08 clarification]
- The legacy wrapper app, the mock backend and the BFF contract.

## Open Questions

- Which component layer is the design system going forward? The repo documents two: the kit described in the
  rewrite plan (`lanes.md` seam 4) and the Odyssey layer described in `docs/design-system.md`. The spike reports both
  layers but does not decide. · **Owner**: native team + design
- Who records the result in the work item? Its Outcome field is empty, and the hub never edits Azure DevOps.
  · **Owner**: PO (assignee)
- Mapping kit components to Figma with Code Connect is planned "after the kit" (repo `lanes.md` seam 4,
  `design-notes.md` Q6): follow-up, or part of this spike? · **Owner**: native team + design
