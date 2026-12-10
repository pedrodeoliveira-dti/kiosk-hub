---
name: kiosk-metrics
description: Extract VMS Kiosk / CheckPoint work items from Azure DevOps for given sprints (native app in ISN\Ninja Storm and/or ISN\Mobile Engineering, web kiosk in ISN\VMS) and write a metrics CSV plus a summary — counts by sprint, type, state, developer, defects. Use for "kiosk metrics", "metrics for PI17 S1", "how many kiosk items did we deliver", "export kiosk work items to CSV". Read-only against ADO.
---

# Kiosk metrics

Adapted from dti-vms-ace's `vms-metrics`, using the `az` CLI instead of an MCP server and filtered to kiosk work.

## Input

Sprints, one per line, full or short form (`PI17 S1`, `PI16 SP5`), and the stream: native (default), web, or both.
Empty → ask. Output path: the one the user gives, else the session scratchpad
(`<scratchpad>/kiosk_work_items.csv`). **Never write the CSV into `specs/` or a repo.**

## Kiosk filter (observed 2026-11-26)

| Stream | Area | Iteration pattern | Types | Kiosk filter |
|---|---|---|---|---|
| native | `ISN\Ninja Storm` | `ISN\Ninja Storm\PI<N> S<N> (<dates>)` | `Mobile Engineering PBI`, `Bug` | title contains `CheckPoint` or `Kiosk` (the area also holds other mobile work) |
| native (AI Day) | `ISN\Mobile Engineering` | `ISN\MobE\PI16 S2 (Oct 6 - Oct 19)` | `Mobile Engineering PBI`, `Task` | parent 415800 or tag `ai-day` |
| web | `ISN\VMS` | `ISN\VMS\PI <N>\PI<N> SP<N> (<dates>)` | `Product Backlog Item`, `Bug`, `Staging Bug` | title contains `Kiosk` or `CheckPoint`, or tag `VMS Theme: Kiosk` |

Run one discovery query first if the user asks for a sprint you haven't seen, and show the counts before extracting.

## Steps

1. **Resolve iterations**: `az boards iteration project list --project ISN --org https://dev.azure.com/isnsoftware
   --path "\\ISN\\Iteration\\<Ninja Storm | VMS\\PI <N>>" --depth 1 -o json`; expand short forms to full paths.
2. **Parent query** (`az boards query --project ISN -o json --wiql`):
   ```sql
   SELECT [System.Id],[System.Title],[System.WorkItemType],[System.AssignedTo],[System.State],
          [Microsoft.VSTS.Scheduling.Effort],[Microsoft.VSTS.Scheduling.StoryPoints],
          [System.IterationPath],[System.Tags],[System.Parent],[System.CreatedDate],[System.AreaPath]
   FROM WorkItems
   WHERE [System.AreaPath] UNDER '<area>' AND [System.WorkItemType] IN (<types>)
     AND [System.IterationPath] IN (<paths>) AND (<kiosk filter>)
   ORDER BY [System.IterationPath],[System.Id]
   ```
   `az boards query` returns fields directly; if a field is missing, fetch it with `az boards work-item show`.
3. **Children (do not filter by iteration — children often sit in another sprint)**:
   - Developer = assignee of the child `Task` titled `Development` (native Ninja Storm and web). For AI Day tasks the
     item itself is the task: Developer = its assignee.
   - Defects = count of children of type `Defect` or `Bug` whose parent is in the set (0 if the type doesn't exist).
   Query children by `[System.Parent] IN (<ids>)` in chunks of ≤ 200 ids.
4. **CSV** (UTF-8 with BOM, comma, quote fields containing commas/quotes):
   `Id,Title,Work Item Type,Stream,Assign To,Status,Effort,Developer,Defects,Iteration Path,Sprint,Tags,Parent Id,Created Date`
   - Assign To: display name or `Unassigned`. Effort: Effort or Story Points, blank if none.
   - Sprint: regex `PI\d+\s+S(P)?\d+` from the iteration (`PI17 S1`, `PI16 SP5`).
   - Created Date: `YYYY-MM-DD`. Sort: PI, sprint number, then Id.
   - Validate: no duplicate ids; flag blank titles as anomalies (keep the row).
5. **Summary**:

```
## Kiosk Metrics — Summary
File: <path> · Extracted: <date> · Sprints: <list> · Streams: <list>
### Total: N
### By sprint | Sprint | Count |
### By stream and type | Stream | Type | Count |
### By state (desc) | State | Count |
### Coverage | Developer filled | n (pct%) | Defects > 0 | n | Tags filled | n (pct%) | No parent | n |
### Anomalies  (or "None")
```

## Rules

Read-only against ADO. No invented iterations or filters: if a filter returns 0, say so and show what the
unfiltered area returns for that sprint.
