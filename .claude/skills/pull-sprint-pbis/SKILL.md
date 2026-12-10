---
name: pull-sprint-pbis
description: Find VMS Kiosk / CheckPoint work items in Azure DevOps for a sprint (native - the Epic 429005 tree; web - by keyword or tag), show them as a table with the hub folder of the ones already started, and optionally start specs. Writes no files. Use for "what kiosk PBIs are in PI17 S1", "pull the sprint items", "list CheckPoint work for this sprint", "what's in the current sprint for the native app". Read-only against ADO.
---

# pull-sprint-pbis

Answers "what are the kiosk work items in `<sprint>`?" and shows which of them already have a hub folder. It writes
nothing: a sprint folder is created only when a work item of that sprint is started with `/speckit-specify`.

## Where kiosk work lives in ADO (org `isnsoftware`, project `ISN`)

| Stream | Area path | Iteration pattern | Types | Typical title / tags |
|---|---|---|---|---|
| **Native app** (this hub's main target) | `ISN\Ninja Storm` (the whole team's area: other products too) | `ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4)` | Epic 429005 "CheckPoint Native App" → Feature → `Mobile Engineering PBI` → `Task` (Development, Code Review, Design Review, Create Test Plan, QA Test) | `CheckPoint App - …` |
| Native app, AI Day build (Oct 2026, done) | `ISN\Mobile Engineering` | `ISN\MobE\PI16 S2 (Oct 6 - Oct 19)` | `Mobile Engineering PBI` 415800 → `Task` `[S1] … (shared + Android)` / `[S1i] … (iOS)` | tags `ai-day` + group (`home`, `Check in`, `Register`, `Contractor`, …) |
| **Web kiosk** (VMS.Ui; precedent for native) | `ISN\VMS` | `ISN\VMS\PI 16\PI16 SP5 (Nov 17 - Dec 2)` | `Product Backlog Item`, `Bug`, `Staging Bug`, `Spike`, `Feature` | `VMS - Kiosk: …`, `CheckPoint …`; tag `VMS Theme: Kiosk` |

These are observed facts (2026-11-26; native area re-checked 2026-12-10: `ISN\Ninja Storm` alone returns hundreds of
non-kiosk items, and kiosk "Additional Work" items such as repo setup hang outside the epic). If a query returns nothing where they say it should, say so and ask; never
assume the convention changed silently.

## Step 0 — Inputs

Ask for what isn't given:
1. **Stream** — native (default), web, or both.
2. **Sprint** — a name (`PI17 S1`, `PI16 SP5`) or "current sprint".
3. **Filter** — native: the tree of `azureDevOps.streams.native.epic` (429005) by default, never the area alone; a
   keyword or tag narrows it further. Web: keyword (title/description) and/or tag, needed because `ISN\VMS` holds the
   whole VMS product; default `Kiosk` / `CheckPoint`.
4. **Types** — default: native `Mobile Engineering PBI`, `Spike`, `Bug`; web `Product Backlog Item`, `Bug`,
   `Staging Bug`.

## Step 1 — Auth

`az account show`. If it fails, ask the user to run `az login` (ISN tenant).

## Step 2 — Resolve the iteration path

```bash
az boards iteration project list --project ISN --org https://dev.azure.com/isnsoftware \
  --path "\\ISN\\Iteration\\Ninja Storm" --depth 1 -o json      # or "\\ISN\\Iteration\\VMS\\PI 17"
```

"Current sprint" = the child whose date range contains today. More than one candidate → ask.

## Step 3 — Query

Native stream: first the epic's Features, then the work items under them (and directly under the epic) in the
sprint. Two flat queries, so `az boards query` returns them as plain rows:

```bash
az boards query --org https://dev.azure.com/isnsoftware --project ISN -o json --wiql "
SELECT [System.Id] FROM WorkItems
WHERE [System.Parent] = <epic> AND [System.WorkItemType] = 'Feature'"

az boards query --org https://dev.azure.com/isnsoftware --project ISN -o json --wiql "
SELECT [System.Id],[System.Title],[System.State],[System.WorkItemType],[System.Tags],[System.Parent],[System.IterationPath]
FROM WorkItems
WHERE [System.TeamProject] = 'ISN'
  AND [System.Parent] IN (<epic>, <feature ids>)
  AND [System.IterationPath] UNDER '<resolved iteration>'
  AND [System.WorkItemType] IN (<types>)
ORDER BY [System.Id]"
```

Web stream: one query with `[System.AreaPath] UNDER '<area>'` in place of the `[System.Parent]` clause, plus
`AND ( [System.Title] CONTAINS '<kw>' OR [System.Tags] CONTAINS '<kw>' )`. A keyword given for the native stream adds
the same clause. Zero results → widen once (drop a clause), say you widened it, and report what came back.

## Step 4 — Present

```
| ID | Title | Type | State | Parent | Hub folder |
```

**Hub folder**: glob `<pbiRoot>/*/ADO-<id>-*/` and `<bugRoot>/*/ADO-<id>-*/` (any sprint folder) and show the path,
otherwise `—`. Nothing is written: no archive, no sprint folder.

## Step 5 — Optional: start specs

For items the user picks, point to `/orchestrate-pbi #<id>` (full fetch + spec pipeline) or `/speckit-specify #<id>`.
Both read the item's sprint and create its folder inside `<pbiRoot>/<sprint>/`, creating the sprint folder first
when it doesn't exist yet. Never write acceptance criteria from a title.

## Rules

- Read-only against ADO, and writes no hub files.
- Never invent iteration names, tags or results.
- Web-stream items are listed as precedent; implementation on the native app still needs its own native work item.
