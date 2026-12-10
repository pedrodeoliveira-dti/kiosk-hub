---
name: po-functional-documentation
description: Turn a PO's feature brief, notes, Figma context, existing docs and/or an Azure DevOps reference into functional documentation and Azure DevOps-ready work item drafts for the VMS Kiosk (CheckPoint) native app, before formal PBIs exist. Interactive wizard, approval at every stage, writes only under specs/po/<feature-slug>/. Use for "document this feature", "turn this brief into stories", "PO functional doc", "break this down into work items".
---

# PO Functional Documentation

The PO-facing counterpart to the engineering flow. It never implements, never analyses code, and never writes to Azure
DevOps (that is `po-work-item-publish`, then `po-pbi-sync`).

## Ground truth to read before writing anything

- `docs/product-overview.md` — what CheckPoint is, users, business rules per journey, shared compliance data, Epic 314440.
- `docs/design-reference.md` + `docs/figma/` — captured Figma screens and designer annotations.
- `docs/web-kiosk-reference.md` — rules the web kiosk already settled (timers, contractor pipeline, WRK 2.0).
- `docs/tablet-guidelines.md` — tablet-only rules (landscape first, portrait fills, unattended device).
- Repo (native branch) `docs/plans/kiosk-native-rewrite/acceptance/*.feature` — existing Gherkin; cite, don't rewrite.

A rule from these sources is cited with its source; anything not in them or in the PO's input is `[TBD]` + Open
Question.

## Boundaries

- Never create, update, comment on or link an ADO work item.
- A Figma link alone is a reference: use only what `docs/design-reference.md` captured or what the PO pastes. To capture
  new frames, suggest the `speckit.design` step rather than inventing UI.
- Never invent requirements, copy, timers, Area Paths, tags, sprint, points or estimates.
- Write only under `specs/po/<feature-slug>/`. No code repos, no build/commit/push.
- No secrets or visitor PII in artifacts. English only.

## Input wizard

```
What input do you want to add?
1. Feature brief
2. PO notes / open input
3. Figma input
4. Existing documentation
5. Azure DevOps reference
6. Finish input collection and generate functional documentation
7. Cancel
```

Re-show the menu with the current source list after each input. Generate only on option 6 or an explicit request.
For option 5, fetch with `az boards work-item show --id <id> --org https://dev.azure.com/isnsoftware` only if the PO
asks; treat it as reference, not as current implementation truth. Ask "What is the feature name?" before creating
the folder.

## Artifacts

```
specs/po/<feature-slug>/
├── README.md                    links only + Related Work Items table
├── source-material.md           captured input log
├── functional-documentation.md  Stage 1
├── work-item-list.md            Stage 2 (conditional)
├── work-items/NNN-<slug>.md     Stage 3
└── ado-sync.md                  created later by po-work-item-publish
```

`source-material.md`: header (slug, status Collecting|Complete, last updated) + table `# | Source Type | Summary |
Status` (`Captured`, `Needs clarification`, `Partially usable`, `Ignored with reason`).

## Stage 1 — Functional documentation

```markdown
# Functional Documentation: <Feature Name>
**Feature Slug**: … · **Source Material**: ./source-material.md · **Status**: Draft | Approved · **Last Updated**: …

## Feature Summary
Prose: what it is, who it's for, how it works end to end. No business value, KPIs or revenue.

## Users / Actors
Only real actors: HC user / guard (sets up the kiosk), visitor, ISN contractor, host (receives notifications),
VMS administrator (portal settings). Not services the feature calls.

## Platforms Covered
| Platform | Covered | Notes |
| Android tablet | Yes/No/Unknown | |
| iPad | Yes/No/Unknown | |
Note here (not as a row) if the kiosk mock (Mockoon), the BFF contract, the web kiosk (VMS.Ui) or another ISN app also change.

## User Journeys
Grouped by visitor-facing flow (New Visit, Pre-Scheduled Visit / Check-In, ISN Contractor, Check-Out, session).
1. Visitor does X. 2. Kiosk does Y. 3. Expected result Z. 4. Error / idle / fallback A.

## Business Rules
| Rule | Source (product-overview §, web PBI id, Figma note, PO) | Confidence |

## Location Settings & Permissions
Which location settings (contractor kiosk badging, trainings on tablet, default host, visitor types, requirements)
and permissions (VMS Kiosk, subscription gating) drive the behaviour. "None" if none.

## Tablet & Kiosk Behaviour
Landscape and portrait, keyboard, inactivity (session `policy` timers), what is cleared when the visitor leaves,
scanner/camera. "Not applicable" only for non-UI features.

## Other-app Touch-points
QuickCheck statuses, requirement types, ISN ID barcode — or "None".

## Platform-Specific Behaviour
Only real Android/iPad differences beyond platform conventions.

## Acceptance Criteria
Feature-level Given/When/Then, observable only. Reference matching repo `.feature` scenarios by file + name.

## Edge Cases
## Security & Privacy
Mandatory when visitor PII, session/auth, scanning or host notifications are involved.
## Analytics and Measurement
Events to capture (names ≤ 40 chars per repo rules) and open questions.
## Dependencies
Only new/external/blocking (BFF endpoint not built, ISN service, design not final).
| Dependency | Owner | Needed For | Notes |
## Risks and Assumptions
| Item | Type | Impact | Mitigation |
## Out of Scope
## Open Questions
| # | Question | Owner | Required before breakdown? | Notes |

## Approval Gate
Do you approve this functional documentation and want to continue to work item breakdown?
```

Updated in place as input arrives; re-present only changed sections and re-run the gate. Stop until approved.

## Stage 2 — Work item list (conditional)

- **Tier 1 (inline)**: 1–3 simple, independent items, single lane, not high-risk (session/auth, contractor
  compliance, visitor PII, host notifications). Present the list inline and ask to draft.
- **Tier 2 (`work-item-list.md`)**: otherwise, or when unsure.

```markdown
# Work Item List: <Feature Name>
| # | Title | Type | Stream | Lanes | Area Path | Depends On | Notes |
## Recommended Sequencing
## Gaps Before Drafting
## Approval Gate
```

Types: `Mobile Engineering PBI` (native default), `Product Backlog Item` (web), `Bug`, `Spike`. Stream: native |
web. Lanes: mockoon / shared / android / ios.

Breakdown: the native team's convention is one PBI per flow area (e.g. "CheckPoint App - UI/UX Improvements: Check-
In") with standard child tasks; split further only when acceptance or sequencing differs. Contract/mock work that
blocks UI work is its own item, sequenced first.

Area Path: known values are `ISN\Ninja Storm` (native) and `ISN\VMS` (web). Still ask the PO to confirm per item;
until confirmed write `[TBD - confirm Area Path]`.

## Stage 3 — Work item drafts

One file per item, `work-items/NNN-<slug>.md`, ending with:

```markdown
## Azure DevOps Fields
| Field | Value | Required? |
| Work Item Type | <type> | Yes |
| Area Path | [TBD] | Yes |
| Iteration Path | TBD | Depends |
| State | New | Yes |
| Tags | TBD | Yes |
| Parent | TBD (e.g. Epic 429005 / a Feature) | Optional |
| Story Points | TBD | Optional |

**Source Traceability**: ./functional-documentation.md, ./work-item-list.md
**Open Questions**: …
```

Body templates:

- **PBI / User Story**: Title (verb + object) · "As a <actor> I want <action>" · Goal · Notes (behaviour, Android/iPad
  notes, tablet & idle behaviour, accessibility, security, edge cases, Figma node, related docs) · Acceptance Criteria
  (Given/When/Then, plus "Reused: acceptance/<file>.feature — <scenario>").
- **Bug**: Title (symptom + where) · Repro Steps · Expected · Current · Environment (Android tablet | iPad, app version,
  device, OS, environment/mock lever, location settings).
- **Spike**: Title "Investigation: <topic>" · Context · Objective (decision/POC) · Notes (time-box, output format).

Update `README.md` Related Work Items (Status `Draft`; never invent an ADO id). Then ask once:

```
Next: create these in Azure DevOps with po-work-item-publish, or start engineering with /orchestrate-pbi once an ADO
id exists? [publish / later]
```

Never run either yourself.

## Final output

```markdown
# PO Functional Documentation Result
## Feature
## Files Created / Updated
## Work Items   | # | Title | Type | Stream | Lanes | Tier | Area Path |
## Open Questions
## Recommended Next Step   (exactly one)
```

## Rules

English only; only `specs/po/<feature-slug>/`; no ADO writes; no invented values; never past a gate without explicit
approval; always offer to add more input before generating the next artifact.
