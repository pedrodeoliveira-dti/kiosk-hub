# Specification Quality Checklist: ADO-429062 CheckPoint App - Show the location's local time, fix the Home buttons layout and simplify Set Location
**Created**: 2026-12-17 · **Spec**: ../../description/spec.md

## Content Quality
- [x] No implementation details (languages, frameworks, request/response fields, package paths)
- [x] Focused on visitor and guard value; readable by non-technical stakeholders
- [x] All mandatory sections completed
## Requirement Completeness
- [x] No [NEEDS CLARIFICATION] markers remain
- [x] Requirements are testable and unambiguous
- [x] Success criteria are measurable and technology-agnostic
- [x] All acceptance scenarios are defined; edge cases identified
- [x] Scope is clearly bounded; every assumption cites its source
- [x] No invented copy, timers, numeric limits or endpoints
## Kiosk Coverage
- [x] Every lane has a Scope row with its source
- [x] Repo scenarios and web kiosk precedent were checked; reused ones are cited, not rewritten
- [x] Figma User Flow with a Design Scope block is present when android or ios is in scope
- [x] Tablet & Kiosk Behaviour covers orientation, keyboard, idle/timeout and visitor data (or "N/A — no UI")
- [x] Android / iPad Parity Notes present when a UI lane is in scope
## Feature Readiness
- [x] Every functional requirement maps to at least one acceptance scenario
- [x] User stories cover the primary flows
## Notes
- Passed on the first round after the one clarification (FR-005, zone list kept) was answered by the user on 2026-12-17.
- Endpoints appear only in Contract Impact, to identify them.
- `acceptance/home-and-chrome.feature` — "ISN Contractor is hidden when contractor badging is off" (`@D34`) contradicts FR-013 and is superseded; `/speckit-plan` should include rewriting it.
- 2026-12-21: landscape only (user). FR-015, Tablet & Kiosk Behaviour and Out of Scope updated; ADO-429062's description still says "in landscape and portrait" (PO to align the work item).
- `dti-vms-ace` is not present at `../dti-vms-ace`; the web precedent comes from the spike findings in the work item and `docs/product/web-kiosk-reference.md`.
- FR-012 (500 × 64, 32 apart) and FR-015 (centred in landscape) map to User Story 2 scenario 2 and its Independent Test; they are checked in `/speckit-smoke-tests` and the design sensor.
- Five Open Questions remain (zone fallback, source of the rest of the location setup, removed location, STG zone data, Figma for four buttons); `/speckit-clarify` should take them up.
