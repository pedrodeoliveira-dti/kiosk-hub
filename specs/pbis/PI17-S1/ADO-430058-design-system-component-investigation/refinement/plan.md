# Plan: ADO-430058 CheckPoint App - Design System Component Investigation

**Approval Status**: Approved
**Approved By**: the user, in chat
**Approved At**: 2026-12-08
**Approval Notes**: 2026-12-08 — approved in chat: "aprovo o plano, segue para as tasks". The research R6 effort
thresholds were accepted with the plan. `/speckit-checklist` was offered and not run.

**Work Item**: [ADO-430058](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/430058) · **Lanes**: shared, android, ios (read-only) · **Branch**: `feature/ADO-430058-design-system-component-investigation`
**Spec**: [../description/spec.md](../description/spec.md) · **Design**: none (Design Scope empty, see research R5) · **Date**: 2026-12-08
**Profiles**: `constitution/kmp/kmp-speckit-profile.md`

## Summary

Produce one hub report, `refinement/spike.md`, that catalogs every reusable UI component of the CheckPoint app on the
Android tablet and the iPad. For each component it records:
- variations and usage;
- the counterpart on the other tablet;
- origin and status;
- departures from the repo's design and tablet rules;
- the Empower Design System counterpart, by name.

The report then groups duplicates, lists gaps and proposes a standardization order with effort. Research already
mapped the code at `b3b9fcaa`. The tasks recount, verify and write the report. No product code or repo doc changes.

## Technical Context

**Repos and lanes**: VMS.Kiosk.Mobile — `shared` (token objects), `android` (`composeApp/`), `ios` (`iosApp/`); read
on `origin/native` @ `b3b9fcaa` (kmp profile `## Lanes`).
**Platforms**: Android tablets, iPad (kmp profile `## Identity`; hub constitution §12).
**Languages and frameworks**: Kotlin Multiplatform + Compose; SwiftUI over the shared framework (repo `AGENTS.md`).
Only read, never built.
**Packages / folders touched**: none written. Read: `shared/.../{designsystem,citrus,ui/design}/`,
`composeApp/.../ui/{kit,designsystem,components,citrus}/` and feature `components/` folders,
`iosApp/iosApp/{DesignSystem,Citrus,Shared/Views}/` and feature `Views/` folders (research R2).
**Dependencies touched**: none.
**Testing**: no build, lint or test run. Nothing changes, so the kmp profile's `## Build, lint and test` commands
do not apply. Verification is a recount (research R7).
**Constraints**: read-only on the app repo (FR-010, FR-012); counts reproducible at a fixed commit (FR-009); the hub
copies no source files, only short excerpts (hub constitution §4).

## Rules Check

*Before design, and again after the Phase 1 design.*

| Rule | Source | Status | How this plan complies |
|---|---|---|---|
| Gates 1–4, lint, tests, coverage and builds | kmp profile `## Quality gates` | ✅ | No code change; nothing to run |
| Gates 5–11, 13: folder scheme, MVI, telemetry, analytics, redaction, generated services, strings, flags | kmp profile `## Quality gates` | ✅ | No code change. Gate 5's one-declaration-per-file rule is a lens the report applies to components |
| Gate 12 Design-system tokens, `docs/design-system.md` updated with any token/component | kmp profile `## Quality gates` | ✅ | Nothing added. The report lists the repo-doc drift it finds; it does not fix it (FR-012) |
| Gate 14 No dependency or lockfile change | kmp profile `## Quality gates` | ✅ | None |
| Gate 15 Tablet rules, touch targets ≥ 48dp / 44pt | kmp profile; hub constitution §12 | ✅ | No UI change. The report measures every component against it (research R4) |
| Gate 16 No secrets, no `project.pbxproj` / pipeline / signing edits | kmp profile; hub `CLAUDE.md` | ✅ | Read-only; secret and generated-project files are never opened |
| Never-log list and telemetry seam | hub constitution §7 | ✅ | No logging or analytics change |
| Contract additive vs breaking | hub constitution §7, §9 | ✅ | No contract, route or lever involved |
| Security and privacy on an unattended shared device | hub constitution §10 | ✅ | No visitor data read; the report holds code facts only |
| One UI lane per session | hub constitution §11 | ✅ | No lane is implemented; the report is a hub file |
| Timers from the session policy; no invented limits | hub constitution §5, ADR-0001 | ✅ | No timer. The effort thresholds are a proposal for this gate (research R6) |
| ADR-0002 tablet orientation | `constitution/hub/adr/` | ✅ | The report records landscape and portrait previews per component |
| Product code never references the hub | hub constitution §4 | ✅ | The app branch stays identical to `origin/native` (research R7) |

**Post-design re-check**: ✅ unchanged. Phase 1 adds no artifact: the inventory is not a data model, nothing
crosses a contract, and verification is in the Validation section below.

## Project Structure

### Work item artifacts

```text
specs/pbis/PI17-S1/ADO-430058-design-system-component-investigation/
├── description/
│   ├── pbi.md              # verbatim work item
│   └── spec.md             # clarified 2026-12-08
└── refinement/
    ├── checklists/requirements.md
    ├── research.md         # Phase 0: current state + decisions R1–R7
    ├── plan.md             # this file
    ├── tasks.md            # /speckit-tasks (next)
    └── spike.md            # the deliverable, written by the tasks (research R1)
```

### Source files (per lane)

None. No file in `VMS.Kiosk.Mobile` is created or modified.

## Branches

| Repo | Branch | Base | Status |
|---|---|---|---|
| VMS.Kiosk.Mobile | `feature/ADO-430058-design-system-component-investigation` | `origin/native` | created by /speckit-specify; stays without commits |
| Mockoon | — | — | not in scope |

## Lane Plans

### shared

Read only. Describe the three token layers (Odyssey, Citrus, kit): where each lives, who reads it, the
same-name / different-value tokens and the literals in the kit colours (research, Token layers). Catalogue token
objects as layers, not as components (research R2).

### android

Read only. One row per component under `ui/kit/`, `ui/designsystem/`, `ui/components/`, plus feature-level copies
(research R2). For each row record:
- the variants;
- usage (feature files that call it);
- origin, status and the Empower counterpart (research R3);
- touch target, accessibility, test tags, previews and tests (research R4).

No `design.md`: the Design Scope is empty (research R5).

### ios

Read only. Same row set for `DesignSystem/`, `Shared/Views/` and feature-level copies, each paired with its Android
row by role. Platform-convention differences are marked as such; everything else is drift (research R4). No
`design.md` (research R5).

## Tablet & Kiosk

N/A: no UI change (spec). Previews in landscape and portrait, and touch targets against the tablet floor, are recorded
per component as input for later work items.

## Contract & Mock

None.

## Observability

None.

## Feature Flags

None.

## Validation

- Recount every number in `spike.md` with the commands in its appendix at `b3b9fcaa`. A count that differs from
  `research.md` is corrected in the report, not explained away.
- Coverage: every file in the R2 folders appears as a row, as Demo / preview-only, or as part of another
  component's row. The report shows N/N per folder (SC-001).
- Every row has a counterpart status (SC-002); every duplicate group has a recommendation and every gap names a
  screen (SC-003); every flagged row is in the standardization order (SC-004).
- `git -C VMS.Kiosk.Mobile diff --stat origin/native...feature/ADO-430058-design-system-component-investigation` is
  empty (FR-010, FR-012).
- No Evidence Matrix: no high-risk flow is touched (`quality-gates` → High-risk flows).

## Order

| Phase | Lane | What | Requirements |
|---|---|---|---|
| 1 | shared, android, ios | Freeze the baseline: commit, file lists per R2 folder, demo/preview exclusions | FR-009, FR-011, SC-001 |
| 2 | shared | Token layers section | FR-007 |
| 3 | android, ios | Component inventory by family, paired, with variants, usage, origin, status, Empower counterpart | FR-001, FR-002, FR-003, FR-005, FR-013, SC-001, SC-002 |
| 4 | android, ios | Duplicate groups with keep / merge / retire | FR-004, SC-003 |
| 5 | android, ios | Gaps against the kiosk designs and patterns built inline | FR-006, SC-003 |
| 6 | android, ios | Departures: design values, touch targets, accessibility, previews, tests | FR-007 |
| 7 | — | Standardization order with effort and the follow-up work items it implies | FR-008, SC-004 |
| 8 | — | Coverage and recount check; app branch still empty | FR-009, FR-010, FR-012 |

All phases write only the hub's `spike.md`; there is no `/speckit-implement` lane run.

## External Dependencies

| Who | What it needs | Why | Work item |
|---|---|---|---|
| Design | Confirm the origin column against the Odyssey library and the kiosk Figma; answer `design-notes.md` §4 Q1 (`textBaseSecondary`) | The report classifies from digests, not a live Figma capture (research R5) | to create, or a comment on 430058 |
| Native team + design | Decide which token layer is the design system going forward (kit or Odyssey + Citrus) | Two layers carry the same names with different values | to create (follow-up of this spike) |
| PO | Record the spike result in the work item's Outcome field | The hub never edits Azure DevOps | 430058 |

## Risks

| Risk / open question | Impact | Mitigation or owner |
|---|---|---|
| Which component layer is the design system going forward (spec Open Question) | The standardization order's first step depends on it | Report both layers and the conflicts; native team + design decide |
| Who records the result in the work item's Outcome field (spec Open Question) | The result stays invisible in Azure DevOps | PO (assignee) |
| Code Connect mapping: follow-up or part of this spike (spec Open Question) | Scope creep | Treated as a follow-up in the order; native team + design |
| Origin classified from digests, not from the live Figma library | A component may be marked kiosk-specific while Odyssey has it | Origin column marked "from digest"; design confirms |
| Whether the ISN.Mobile screens (Landing, SSO, AccountSelection) run in the kiosk flow is unconfirmed | Their components may be counted Active while unreachable | Status says "legacy screens only" for them; native team confirms |
| Counts from the research passes | A wrong count misleads the order | Recount in phase 8 (research R7) |
| Effort thresholds are a proposal (research R6) | Different team calibration | Approve or adjust at this gate |
| The path-A decision (kiosk keeps Odyssey; Empower as method only) is not recorded in the hub ledger | Later work items may revisit it | Suggest an ADR or a ledger row after this gate |
