---
name: pr-comments
description: Fetch the review comments on a kiosk PR — VMS.Kiosk.Mobile or Mockoon, both on GitHub — classify open vs resolved, group by file and produce an action list. Resolves threads only on explicit request. Triggers - "PR comments", "what did reviewers ask", "pending comments on my PR", "analise os comentários do PR", "o que falta resolver no PR".
argument-hint: PR number or URL, or "auto" to detect from the current branch. Optional repo (VMS.Kiosk.Mobile | Mockoon).
---

# pr-comments

Read-only by default. Never posts comments; resolving a thread happens only when the user names it.

## Step 1 — Resolve repo and PR

Repo paths from `workspace.config.json`. With no PR number, detect from the current branch:
`cd <repo path> && gh pr view --json number,title,url,headRefName,baseRefName` (app: VMS.Kiosk.Mobile; Mockoon:
`ISN-Software-Corp/Mockoon`, moved from Azure Repos).

No PR found → say so and stop. `gh` not authenticated → tell the user (`gh auth login`) and stop.

## Step 2 — Fetch threads

**GitHub (both repos).** Review threads carry the resolved state only through GraphQL:

```bash
gh api graphql -f query='
query($owner:String!,$repo:String!,$pr:Int!){repository(owner:$owner,name:$repo){pullRequest(number:$pr){
  reviewThreads(first:100){nodes{id isResolved isOutdated path line
    comments(first:20){nodes{author{login} body createdAt}}}}
  reviews(first:50){nodes{author{login} state body}}}}}' \
  -f owner=ISN-Software-Corp -f repo=<VMS.Kiosk.Mobile|Mockoon> -F pr=<n>
```

Also `gh pr view <n> --comments` for general (non-file) comments.

## Step 3 — Classify

| Source state | Class |
|---|---|
| GitHub `isResolved == false` | **Open** (note `isOutdated` when the code moved) |
| GitHub `isResolved == true` | Resolved |
| GitHub review `CHANGES_REQUESTED` | Blocking, until a later review from the same author approves |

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
Confirm the list of threads
with the user first; never reply on their behalf.
