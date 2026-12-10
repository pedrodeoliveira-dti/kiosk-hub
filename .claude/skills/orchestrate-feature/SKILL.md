---
name: orchestrate-feature
description: Read-only lane impact analysis for a VMS Kiosk feature, bug or change before any spec or code — mockoon / shared / android / ios / wrapper, contract and levers, existing Gherkin coverage, tablet and kiosk impact, observability, order and risks. Backed by the kiosk-impact-analyzer agent.
argument-hint: "<feature, bug or change description>"
---

# orchestrate-feature

Invoke the [`kiosk-impact-analyzer`](../../agents/kiosk-impact-analyzer.agent.md) agent with the feature, bug or change the user describes. It returns the [Impact Matrix](#impact-matrix-format) below; relay it.

This is always the first step for a change that might span more than one lane: no multi-lane edits without a plan ([decisions ledger](../../../constitution/hub/hub-current-decisions.md#lanes-and-branches)). It is read-only: no files are modified, nothing is implemented, nothing is committed.

## Usage

```
/orchestrate-feature
Feature: <describe the feature, bug or change here>
```

Given only a work item id, use the hub's archived copy when one exists (`<pbiRoot>/*/ADO-<id>-*/description/pbi.md`, in any sprint folder); otherwise ask the user for the description. This skill does not call Azure DevOps ([hub constitution §8](../../../constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries)); `/orchestrate-pbi #<id>` does.

The agent reads the product and feature docs, the repo's `AGENTS.md`, the `acceptance/*.feature` and `screen-map/` entries on `origin/native`, the kiosk contract and levers in Mockoon, and the web kiosk precedent; its file lists them in order.

## Impact Matrix format

The agent returns exactly these sections:

```markdown
## Impact Matrix
| Lane | Impact | Why | Existing code / skill to reuse |
|---|---|---|---|
| mockoon | None / Additive / Breaking / Not verified | | |
| shared | | | |
| android | | | |
| ios | | | |
| wrapper | Out of scope unless named | | |

## Contract
Endpoints touched in `VmsKiosk_v1.yaml`, additive vs breaking, levers to add or change, consumers affected.

## Existing acceptance coverage
`.feature` scenarios that already describe this behaviour (reuse, don't rewrite).

## Tablet & kiosk impact
Orientation, keyboard, idle timers, visitor data lifetime, scanner — per docs/engineering/tablet-guidelines.md §3.

## Observability
New analytics events (name ≤ 40 chars), telemetry classification, `@Redacted` fields.

## Recommended order and risks
Lane order, seams owned by other tasks, other ISN apps touched (QuickCheck status, requirement types,
ISN ID barcode), and what could not be verified.
```

Rules the sections apply: contracts and consumers [hub constitution §7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security) and [§9](../../../constitution/hub/hub-constitution.md#9-api-compatibility-and-client-impact); lane order [§11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy); tablet [§12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules) and [`tablet-guidelines.md` §3](../../../docs/engineering/tablet-guidelines.md#3-checklist-for-any-ui-visible-change); observability the app's `AGENTS.md` (see [`observability-review`](../observability-review/SKILL.md)).

## After this skill

Every spec starts from one real Azure DevOps work item (`/speckit-specify` refuses free text). One work item covers all the lanes it touches. The next step depends on what exists:

| Situation | Next step |
|---|---|
| A work item exists | `/orchestrate-pbi #<id>` (or `/speckit-specify #<id>`) |
| No work item yet | `po-functional-documentation` to draft it, `po-work-item-publish` to create it, then `/orchestrate-pbi #<id>` |
| A defect whose cause is unknown | `bug-investigation` (triage, reproduce with Mockoon levers, draft) |
| A narrow fix in one lane, no new acceptance criteria | `/quick-fix "<problem>" [lane]` |

Carry the Impact Matrix (lanes in scope) and the risks into the work item's spec and plan.

## Method

The kiosk checklist for lanes, contracts, location settings, other-app touch points and tablet rules is the [`product-context`](../product-context/SKILL.md) skill.

## Rules

- Read-only: write no file, edit nothing, never call Azure DevOps.
- `ls` a repo before analysing it; a repo that isn't on disk is reported, never described. Native code is read from `origin/native`.
- State what could not be verified; never fill a gap by guessing.
