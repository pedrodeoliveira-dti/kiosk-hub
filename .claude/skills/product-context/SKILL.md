---
name: product-context
description: Kiosk product checklist — use when analysing or implementing any VMS Kiosk (Checkpoint) change, to confirm which lanes, contracts, location settings, other-app touch-points and tablet rules it affects before writing a spec or code.
---

# Product Context (kiosk)

## Sources

Repo paths from `workspace.config.json`; confirm presence with `ls`. Product rules: `docs/product-overview.md`. Web
kiosk precedent: `docs/web-kiosk-reference.md`. Screens: `docs/design-reference.md`. Code facts: the repo's
`AGENTS.md` (native branch).

## Checklist for any change

- **Lanes**: mockoon / shared / android / ios (wrapper only if named).
- **Who**: visitor, ISN contractor, HC user/guard. Guard-only actions (sign-out, location) stay unreachable by visitors.
- **Flow**: Register, Pre-scheduled check-in, ISN Contractor, Check-out, Requirements, Session.
- **Location settings**: contractor badging, allow trainings on tablet, default host and notifications, visitor
  types and their requirements.
- **QuickCheck**: green / green_waived / red / red_suspended, override, self-assignment, WRK 2.0 shape coming.
- **Contract**: endpoint in `VmsKiosk_v1.yaml`, additive vs breaking, Mockoon lever.
- **Timers**: from the session `policy` only.
- **Visitor data lifetime** and what an unattended tablet may show.
- **Other ISN apps**: does it touch QuickCheck status meaning, requirement types or the ISN ID barcode?
  If yes, flag it in the spec.
- **Tablet**: landscape first, portrait fills, Android + iPad parity (`docs/tablet-guidelines.md`).
- **Copy and translation**; **analytics/telemetry**; **feature flag** (default ON, kill switch).
- **Tests** per lane and the evidence `/speckit.validate` will need.

## Rules

- Prefer additive contract changes; never remove or rename a field the app relies on without a versioning plan.
- Never log tokens, `X-ISN-Account`, Authorization headers, secrets or visitor PII.
- Order: `/orchestrate-feature` → contract/lever confirmed → shared → Android and iPad (parallel sessions) →
  validate and review per PR → `/speckit.pull-request` only after confirmation.
