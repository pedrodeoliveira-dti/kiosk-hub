---
name: pr-comments
description: Fetch the review comments on a kiosk PR — VMS.Kiosk.Mobile on GitHub or Mockoon on Azure DevOps — classify open vs resolved, group by file and produce an action list. Resolves threads only on explicit request. Triggers - "PR comments", "what did reviewers ask", "pending comments on my PR", "analise os comentários do PR", "o que falta resolver no PR".
argument-hint: PR number or URL, or "auto" to detect from the current branch. Optional repo (VMS.Kiosk.Mobile | Mockoon).
---

# pr-comments

Read-only by default. Never posts comments; resolving a thread happens only when the user names it.

## Step 1 — Resolve repo and PR

Repo paths from `workspace.config.json`. With no PR number, detect from the current branch:
- App (GitHub): `cd <VMS.Kiosk.Mobile> && gh pr view --json number,title,url,headRefName,baseRefName`
- Mockoon (ADO): `az repos pr list --org https://dev.azure.com/isnsoftware --project ISN --repository Mockoon
  --source-branch <branch> --status active -o json`

No PR found → say so and stop. `gh` / `az` not authenticated → tell the user (`gh auth login`, `az login`) and stop.

## Step 2 — Fetch threads

**GitHub (app).** Review threads carry the resolved state only through GraphQL:

```bash
gh api graphql -f query='
query($owner:String!,$repo:String!,$pr:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$pr){
  reviewThreads(first:100){nodes{id isResolved isOutdated path line
    comments(first:20){nodes{author{login} body createdAt}}}}
  reviews(first:50){nodes{author{login} state body}}}}}' \
  -f owner=ISN-Software-Corp -f repo=VMS.Kiosk.Mobile -F pr=<n>
```

Also `gh pr view <n> --comments` for general (non-file) comments.

**Azure DevOps (Mockoon).**

```bash
az devops invoke --org https://dev.azure.com/isnsoftware --area git --resource pullRequestThreads \
  --route-parameters project=ISN repositoryId=Mockoon pullRequestId=<n> --api-version 7.1 -o json
```

Drop system threads (first comment `commentType == "system"`).

## Step 3 — Classify

| Source state | Class |
|---|---|
| GitHub `isResolved == false` | **Open** (note `isOutdated` when the code moved) |
| GitHub `isResolved == true` | Resolved |
| GitHub review `CHANGES_REQUESTED` | Blocking, until a later review from the same author approves |
| ADO `active` / `pending` | **Open** |
| ADO `fixed`, `closed`, `byDesign`, `wontFix` | Resolved |

## Step 4 — Report

```
=== PR #<n> — <repo> — <title> ===
Threads: <total> · Open: <n> · Resolved: <n> · Blocking reviews: <who>

OPEN
1. <path>:<line> — <author>  [outdated?]
   "<first 200 chars>"
   → suggested action: <one line, citing the spec/plan/rule if the comment is about one>
GENERAL
- <author>: "<…>"

<PR URL>
```

Zero open → "No open comments on PR #<n>." Group open items by file; flag ones that touch tablet rules, parity or
the contract so `/speckit.review` findings can be cross-checked.

## Optional — resolve threads (explicit request only)

GitHub: `gh api graphql -f query='mutation($id:ID!){resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}' -f id=<threadId>`.
ADO: update the thread `status` to `fixed` via `az devops invoke ... --http-method PATCH`. Confirm the list of threads
with the user first; never reply on their behalf.
