---
name: architecture-diagrams
description: Mermaid diagrams of VMS Kiosk flows and impact for specs, plans and PR evidence — visitor journeys, screen/session states, kiosk app ↔ BFF ↔ ISN services sequences, lane impact. Use when a visual clarifies a flow, decision, timer or failure path better than prose. Not for documenting class or file structure.
---

# Architecture Diagrams (kiosk)

The hub holds no product code: a diagram shows **flow and impact** at spec/plan level, never classes lifted from
source.

## When

- `/speckit.plan`: how a change moves across lanes (shared → Android/iPad) and the BFF/Mockoon.
- `/speckit.specify` / `/speckit.clarify`: a visitor journey, a decision (QuickCheck outcome) or screen states.
- `pr-evidence.md`: what actually changed vs `plan.md`.
- Timers, retries and cancellation paths.

Not by default; a diagram restating a paragraph is clutter. Embed it as a fenced `mermaid` block in the existing
artifact.

## Pick the type

| Need | Type |
|---|---|
| Who calls whom, in order | `sequenceDiagram` |
| Lane impact / dependencies | `flowchart LR` |
| Session, flow or screen states (idle → warning → home) | `stateDiagram-v2` |
| Decision (contractor pipeline) | `flowchart TD` |

## Rules

1. One diagram, one question; ≤ ~12 nodes; short labels.
2. Real participants only: `Kiosk app (shared)`, `Android UI`, `iPad UI`, `Kiosk BFF` / `Mockoon`, and services named in
   `docs/product-overview.md` §5 (QuickCheck API, ISNetworld, Auth0…). Unknowns are Open Questions, not nodes.
3. Edges carry the action or endpoint from `VmsKiosk_v1.yaml`, not code symbols.
4. Lane impact marked `Required` / `Possible` / `None`, consistent with the artifact.
5. No tokens, `X-ISN-Account` values, real visitor data or internal URLs.
6. Validate syntax before presenting.

## Skeleton

```mermaid
stateDiagram-v2
    [*] --> InFlow
    InFlow --> Warning: idle for policy.warning
    Warning --> InFlow: "Yes, I'm Still Here"
    Warning --> Home: countdown ends / "Go Home"
    InFlow --> Home: flow finished, confirmation timer
    Home --> [*]
```
