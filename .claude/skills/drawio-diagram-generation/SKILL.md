---
name: drawio-diagram-generation
description: Generate diagrams.net / draw.io mxGraphModel XML for VMS Kiosk architecture, integration maps (kiosk app, BFF, Mockoon, ISN services) and system context. Use only when the user asks for a draw.io file or the map is too large for Mermaid.
---

# Draw.io Diagram Generation (kiosk)

Default to Mermaid (`architecture-diagrams`) inside specs, plans and `pr-evidence.md`. Use draw.io only when asked for
a `.drawio` file or the map is too big. Flow and integration only; no code structure.

## Before generating

- Name the question and the scope (which lanes, which services).
- Ground nodes in `docs/product-overview.md` (§2 shared compliance data, §5 teams/integrations), the repo's `AGENTS.md` (modules)
  and Mockoon `VmsKiosk_v1.yaml`. Unconfirmed → `Unknown` or omitted.
- One file, only if requested, saved next to the artifact it supports.

## Output contract

- Valid `mxGraphModel` XML in one `xml` block or `<name>.drawio`.
- Root cells `id="0"` and `id="1" parent="0"`; unique ids; vertices `vertex="1"` with `mxGeometry as="geometry"`;
  edges `edge="1"` with `source` and `target`.
- Left-to-right grid, ~40 px spacing, no overlaps, short labels, escaped `& < > "`.
- No secrets, tokens, visitor data or internal URLs.

## Styles

| Element | Style |
|---|---|
| Kiosk app | `rounded=1;whiteSpace=wrap;html=1;` |
| BFF, Mockoon, internal service | `shape=cylinder3;whiteSpace=wrap;html=1;` |
| External (ISNetworld, Auth0, Firebase) | `rounded=1;dashed=1;whiteSpace=wrap;html=1;` |
| Sync call | `endArrow=classic;html=1;` |
| Async / optional | `dashed=1;endArrow=classic;html=1;` |

Label every edge with the action or endpoint.

## Skeleton

```xml
<mxGraphModel>
  <root>
    <mxCell id="0"/>
    <mxCell id="1" parent="0"/>
    <mxCell id="app" value="Kiosk app (tablet)" style="rounded=1;whiteSpace=wrap;html=1;" vertex="1" parent="1">
      <mxGeometry x="40" y="40" width="160" height="60" as="geometry"/>
    </mxCell>
    <mxCell id="bff" value="Kiosk BFF" style="shape=cylinder3;whiteSpace=wrap;html=1;" vertex="1" parent="1">
      <mxGeometry x="280" y="40" width="140" height="60" as="geometry"/>
    </mxCell>
    <mxCell id="e1" value="GET /sessions/current" style="endArrow=classic;html=1;" edge="1" parent="1" source="app" target="bff">
      <mxGeometry relative="1" as="geometry"/>
    </mxCell>
  </root>
</mxGraphModel>
```

## Before presenting

Unique ids, valid source/target, balanced tags, matches the artifact; assumptions stated as Open Questions.
