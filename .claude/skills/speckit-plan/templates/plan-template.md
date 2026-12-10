# Plan: ADO-[ID] [TITLE]

**Approval Status**: Pending
**Approved By**: N/A
**Approved At**: N/A
**Approval Notes**:

**Work Item**: [ADO-[ID]](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/[ID]) · **Lanes**: [mockoon, shared, android, ios] · **Branch**: `[feature|bugfix]/ADO-[ID]-[slug]`
**Spec**: [../description/spec.md](../description/spec.md) · **Design**: [design.md](design.md) (UI lanes) · **Date**: [DATE]
**Profiles**: `constitution/kmp/kmp-speckit-profile.md` [· `constitution/mockoon/mockoon-speckit-profile.md`]

## Summary

[Primary requirement from the spec + the technical approach chosen in research.md, in a few sentences. Bug: the verified root cause (research.md) and the fix.]

## Technical Context

<!-- Every value comes from the profiles or the repos' rule sources. Unknowns are marked
     NEEDS CLARIFICATION and resolved in research.md, or carried to Risks. -->

**Repos and lanes**: [VMS.Kiosk.Mobile: shared, android, ios · Mockoon: mockoon]
**Platforms**: [Android tablets, iPad — from the profile]
**Languages and frameworks**: [from the profile]
**Packages / folders touched**: [real paths, per lane]
**Dependencies touched**: [none — or what, needing the user's confirmation]
**Testing**: [frameworks and commands per lane; the agent runs them — from the profile]
**Constraints**: [tablet only, landscape first and portrait fills; timers from the session policy; installed builds on the old contract; locales]

## Rules Check

*Before design, and again after the Phase 1 design.*

| Rule | Source | Status | How this plan complies |
|---|---|---|---|
| [kmp quality gate N] | kmp profile `## Quality gates` | ✅ / ⚠️ justified / ❌ | [...] |
| [mockoon quality gate N — only when mockoon is in scope] | mockoon profile `## Quality gates` | | |
| Never-log list and telemetry seam | hub constitution §7, app `AGENTS.md` | | |
| Contract additive vs breaking, consumers, installed builds | hub constitution §7, §9 | | |
| Security and privacy on an unattended shared device | hub constitution §10 | | |
| One UI lane per session; Swift call sites in the ios lane | hub constitution §11 | | |
| Tablet rules | hub constitution §12, `docs/engineering/tablet-guidelines.md` | | |
| Timers from the session policy; no invented limits | hub constitution §5, ADR-0001 | | |
| [Accepted ADR on the area] | `constitution/hub/adr/` | | |
| Product code never references the hub | hub constitution §4 | | |

**Post-design re-check**: [✅ still passes / what changed]

## Project Structure

### Work item artifacts

```text
[root]/ADO-[ID]-[slug]/refinement/
├── plan.md           # this file
├── design.md         # /speckit-design (UI lanes), with screenshots/
├── research.md       # Phase 0
├── data-model.md     # Phase 1 (only when there are entities or states)
├── contracts/        # Phase 1 (only when an interface changes)
└── quickstart.md     # Phase 1 (verification; Evidence Matrix for high-risk flows)
```

### Source files (per lane)

<!-- Real paths only, grouped by lane, each marked new or modified. -->

```text
[lane] [path/to/file]   # new | modified — why
```

## Branches

| Repo | Branch | Base | Status |
|---|---|---|---|
| VMS.Kiosk.Mobile | `[feature|bugfix]/ADO-[ID]-[slug]` | `origin/native` | created by /speckit-specify |
| Mockoon | `[feature|bugfix]/ADO-[ID]-[slug]` | `origin/master` | [created / proposed, awaiting confirmation / not in scope] |

## Lane Plans

### mockoon *(omit if no impact)*

Contract diff in `specs/VMS-Kiosk/VmsKiosk_v1.yaml` (additive / breaking), route and response in `mockoon-configs/kiosk/vms-kiosk.json`, lever rows in `docs/kiosk-levers.md`, the contract copy in `mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` kept in sync.

### shared

Package `com.isn.vms.kiosk.<group>/<screen>/`: State / Action / Effect / ViewModel / rules; services regenerated (never hand-edited) or a new call via `add-api-call`; `<Screen>TestTags` (design.md §8); `NavTarget` changes (owned seam — flag it); Koin; telemetry classification and catalog events; `@Redacted` fields; `AgentContracts.kt`; `commonTest` coverage.

### android

`composeApp/.../ui/<group>/<screen>/` host + screen, `strings_<group>_<screen>.xml`, route table, previews (tablet, landscape + portrait); repo skill to use (`create-feature-screen`, `generate-previews`); design.md sections implemented.

### ios

`iosApp/iosApp/Screens/<Group>/<Screen>/` via `ScreenModel`, `<Group><Screen>.xcstrings`, `Router.swift`, previews; Swift call sites affected by `shared` changes. No `project.pbxproj` edits (synchronized groups); design.md sections implemented.

## Tablet & Kiosk

[How each item in the spec's Tablet & Kiosk Behaviour is met: window-size layout and portrait, keyboard in both orientations, idle timers from the session `policy`, visitor data cleared on exit, camera/scanner.]

## Contract & Mock

[Before → after for each touched endpoint and lever; additive or breaking; consumers; how an installed build that hasn't updated copes (hub constitution §9). "None" if nothing changes.]

## Observability

[Events (name and param keys ≤ 40 chars, added to `analyticsCatalogSamples`), telemetry classification per Action, breadcrumbs or none, redacted fields. "None" if nothing changes.]

## Feature Flags

[New flag? Its default (the profile's `## Feature flags`), `add-feature-flag`, the `docs/feature-flags.md` update, Remote Config keys. "None" if no flag.]

## Validation

[Per lane: the profile commands and the repo's `pre-flight-check`; devices (`docs/engineering/tablet-guidelines.md` §2); screenshots needed, both platforms and orientations; design-sensor targets; levers. High-risk flows: see the Evidence Matrix in quickstart.md.]

## Order

<!-- Phases in the profiles' layer order, each mapped to the requirements it delivers.
     Usually mockoon → shared → android | ios (parallel sessions). -->

| Phase | Lane | What | Requirements |
|---|---|---|---|
| 1 | [mockoon] | [...] | FR-001, SC-001 |

## External Dependencies

<!-- Work outside the hub's repos. Never planned here: each needs its own work item for that team. -->

| Who | What it needs | Why | Work item |
|---|---|---|---|
| [real BFF / other ISN app / web kiosk] | [...] | [...] | [ADO-… or "to create"] |

## Risks

<!-- Include every Open Question still in the spec and every Proposed ADR the plan depends on. -->

| Risk / open question | Impact | Mitigation or owner |
|---|---|---|

## Complexity Tracking

> Fill ONLY when the Rules Check has a justified deviation.

| Deviation | Why needed | Simpler alternative rejected because |
|---|---|---|
