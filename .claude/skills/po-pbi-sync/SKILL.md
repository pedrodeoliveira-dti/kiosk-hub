---
name: po-pbi-sync
description: Sync an existing kiosk work item in Azure DevOps (org isnsoftware, project ISN) with its specs/po/<feature-slug>/ artifacts — read its real fields, comments and revisions, reconcile the local drafts, and only on an explicit approval phrase write a change back. Use for "sync PBI 429020", "what changed on this PBI", "update the PBI with …". Update-only; creating is po-work-item-publish.
---

# PO PBI Sync

Read first, reconcile second, write back only when asked and approved. Uses the `az` CLI (constitution §8).

## Boundaries

- Update-only, on the one id the user named (ask if not given). Never create, add children or link.
- Writable fields: Title, Description, Acceptance Criteria (Repro Steps for a Bug), Tags, plus adding a comment.
  State, Area, Iteration, Parent, assignment, estimates only if the user states the exact value in the same message
  as the approval phrase; otherwise record an Open Question.
- Never overwrite a side silently: show the per-field diff and let the user choose.
- Local content in English.

## Stage 1 — Resolve

Search `specs/po/*/ado-sync.md` and `specs/po/*/work-items/*.md` for the id. Not found → ask which feature folder it
belongs to, or offer a first-time import (run `po-functional-documentation` with this item as an Azure DevOps
reference). Also check `specs/pbis/*/ADO-<id>-*/` and `specs/bugs/*/ADO-<id>-*/` (any sprint folder): if the item
is in the engineering flow, mention it.

## Stage 2 — Read history (read-only)

```bash
az boards work-item show --id <id> --org https://dev.azure.com/isnsoftware --expand all -o json
az devops invoke --org https://dev.azure.com/isnsoftware --area wit --resource comments \
  --route-parameters project=ISN workItemId=<id> --api-version 7.1-preview.4 -o json
az devops invoke --org https://dev.azure.com/isnsoftware --area wit --resource revisions \
  --route-parameters project=ISN id=<id> --api-version 7.1 -o json
```

If an `invoke` route fails, fall back to `az rest --resource 499b84ac-1321-427f-aa17-267ca6975798 --url
"https://dev.azure.com/isnsoftware/ISN/_apis/wit/workItems/<id>/comments?api-version=7.1-preview.4"` (and
`/revisions?api-version=7.1`). No write calls in this stage.

## Stage 3 — Reconcile

```markdown
## Sync Check: <id>
| Field | Local draft | ADO now | Changed? |
## Comments since last sync
| Date | Author | Summary |
## Recommended local updates
```

Ask before writing local files. On approval: update `work-items/NNN-<slug>.md` (`Status: Synced from ADO`,
`Last Synced: <date>`), `ado-sync.md` (create from the `po-work-item-publish` template if missing), and fold answered
Open Questions into `functional-documentation.md`.

## Stage 4 — Write back (optional, gated)

Only when the user describes a change to make on the item. Show old → new per field, then require exactly:
`aprovo atualizar a PBI <id>`.

```bash
az boards work-item update --id <id> --org https://dev.azure.com/isnsoftware \
  [--title "<t>"] [--description "<html>"] [--fields "Microsoft.VSTS.Common.AcceptanceCriteria=<html>" "System.Tags=<tags>"]
# comment:
az boards work-item update --id <id> --org https://dev.azure.com/isnsoftware --discussion "<comment>"
```

Then update the draft and `ado-sync.md` (`Last Action`, date). On failure, report the error; no silent retry.

## Output

```markdown
# PO PBI Sync Result
## PBI
## Local files updated
## Changes found on Azure DevOps
## Written back to Azure DevOps
## Open Questions
## Recommended Next Step   (exactly one)
```
