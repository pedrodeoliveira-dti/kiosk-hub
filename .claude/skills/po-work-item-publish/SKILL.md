---
name: po-work-item-publish
description: Create in Azure DevOps (org isnsoftware, project ISN) the kiosk work items already drafted and approved under specs/po/<feature-slug>/work-items/ by po-functional-documentation. Create-only, one item per call, explicit approval phrase. Use for "publish these drafts to ADO", "create the work items", "push the PO drafts to Azure DevOps". Never updates an existing item (that's po-pbi-sync).
---

# PO Work Item Publish

Create-only publishing of approved drafts. If the item already has an ADO id, use `po-pbi-sync`.

## Boundaries

- Create only: never update, delete, link (beyond setting Parent at creation if the PO gave one), or move state.
- Never publish with a required field still `TBD`: Work Item Type, Area Path, State, Tags (Iteration Path only if the
  team requires it at creation).
- Never invent Area Path, Iteration, Tags, Parent, Story Points or estimates. Known kiosk values the PO can pick from
  (observed 2026-11-26) — the PO still confirms per item:

  | Stream | Area Path | Native type | Parent candidates |
  |---|---|---|---|
  | Native app | `ISN\Ninja Storm` | `Mobile Engineering PBI` (children: `Task`) | Epic 429005 "CheckPoint Native App", Feature 429008 |
  | Web kiosk | `ISN\VMS` | `Product Backlog Item`, `Bug`, `Spike` | per feature |

- One work item per `az` call. Never publish twice: check `ado-sync.md` first.
- Exact approval phrase required (Stage 3). English content.

## Stage 1 — Metadata check

Read each draft's `## Azure DevOps Fields` table; for every required `TBD`, ask the PO. Update the draft in place.
Leave optional fields alone unless the PO volunteers values.

## Stage 2 — Preview (no ADO call)

```markdown
## Publish Preview: <feature-slug>
| # | Title | Type | Area Path | Iteration | Tags | Parent | Readiness |
```

`Ready` only when all required fields are filled (`N/A` counts if the PO confirmed it). `Blocked` items are never
published, even in an approved batch.

## Stage 3 — Publish (gated)

Ask: `Approve publishing <item numbers> by replying exactly: "aprovo publicar <item numbers>"`.

On that exact phrase, per Ready item:

```bash
az boards work-item create --org https://dev.azure.com/isnsoftware --project ISN \
  --type "<type>" --title "<title>" --area "<area>" [--iteration "<iteration>"] \
  --description "<description/notes, HTML>" \
  --fields "Microsoft.VSTS.Common.AcceptanceCriteria=<AC, HTML>" "System.Tags=<tags>" -o json
# then, only if the PO gave a parent:
az boards work-item relation add --id <new id> --relation-type parent --target-id <parent id> --org https://dev.azure.com/isnsoftware
```

For a Bug, repro steps go in `Microsoft.VSTS.TCM.ReproSteps`. Check the exact field names on a sample item of the same
type (`az boards work-item show --id <sample>`) before the first create of a type you haven't published yet.

After each success: draft header `Status: Published`, `Azure DevOps ID`, `Azure DevOps URL`; feature `README.md`
Related Work Items row; `ado-sync.md`. On failure: report the exact error, mark `Failed`, don't retry silently.

## Tracking — `specs/po/<feature-slug>/ado-sync.md`

```markdown
# Azure DevOps Sync: <Feature Name>
| # | Draft | Azure DevOps ID | Status | Last Action | Date |
```

Status: `Not Synced`, `Ready`, `Published`, `Failed`, `Synced`. Shared with `po-pbi-sync`. Append/update rows; never
rewrite history.

## Output

```markdown
# PO Work Item Publish Result
## Feature
## Published        | # | Title | ID | Link |
## Blocked          | # | Title | Missing field(s) |
## Recommended Next Step   (exactly one)
```

Next step options: provide missing fields and re-run · nothing further · use `po-pbi-sync` to change a published item
· run `/orchestrate-pbi <id>` to start engineering work.
