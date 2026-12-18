---
name: speckit-pull-request
description: Open the draft pull request for one repo of a VMS Kiosk work item from its finish.md — app (VMS.Kiosk.Mobile on GitHub, base native, AB# link) or mockoon (Azure Repos, base master) — after checking that repo's Ready for PR verdict (gate 3), showing the exact title, body and command, and getting explicit confirmation. Never pushes, merges, completes or marks ready. User-invoked; run on the work item's branch after /speckit-finish.
argument-hint: "[app | mockoon]"
disable-model-invocation: true
---

# speckit-pull-request

Ported from empower-hub's `speckit-pull-request`. It replaces the kiosk hub's former `/speckit.pull-request` command. Creating a PR is an outward-facing action: always show the draft and wait for explicit confirmation, even when the verdict is Ready ([hub constitution §5](../../../constitution/hub/hub-constitution.md#5-operational-invariants)).

## Step 1 — Check gate 3

1. **Repo.** The argument picks one repo: `app` (VMS.Kiosk.Mobile) or `mockoon`. With no argument, use the only repo whose lanes are in scope; when both are, ask. Resolve its `path`, `integrationBranch` and `profile` from `workspace.config.json`.
2. Locate the work item as in the [folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
3. Read `<refinementDir>/finish.md`. If it's missing, or has no `## Verdict — <repo>` section for this repo, refuse and point to `/speckit-finish <app|mockoon>`.
4. If that repo's verdict isn't `Ready for PR`, warn explicitly with the recorded reasons ([hub constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)). The other repo's verdict never counts for this one.
   - Continue only if the user says so in this conversation.
   - Then add the override to `finish.md` → Risk acceptances and overrides, and put a line at the top of the PR body: `⚠️ Opened without a Ready for PR verdict: <reason>`.
5. **Freshness:** compare the verdict's **Head** with `git -C <path> rev-parse --short HEAD`. If they differ, the verdict is stale: warn and recommend re-running `/speckit-finish`.

## Step 2 — Branch and remote

- The repo must be on the work item's branch. Never open a PR from an integration or protected branch (`protectedBranches`).
- **The user pushes.** Check the upstream with `git -C <path> rev-parse --abbrev-ref --symbolic-full-name @{u}`.
  - No upstream: give the user `git -C <path> push -u origin <branch>` and **stop**.
  - Upstream set but `git -C <path> rev-list --count @{u}..HEAD` > 0: local commits aren't pushed; give the push command and stop.
  - Never push yourself; the hub's settings deny it.
- **Base:** the repo's `integrationBranch`: `native` for the app, `master` for Mockoon. Always passed explicitly: the app repo's `create-pr` defaults to `master`, which is wrong for native work (kmp profile `## Identity`).

## Step 3 — Draft

1. **Title and body:** take them from `finish.md` section B for this repo; add the section A checklist under the body when the template has no place for it.
   - App title: Conventional Commits, ≤ 100 characters (the repo's `create-pr`).
   - The body carries no hub path or reference ([hub constitution §4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)).
2. **Work-item link:** the app body must have `AB#<id>` (the *Require Work Item* check fails without it). On Azure Repos, use `--work-items <id>`.
3. **Show the user:**
   - repo, head → base;
   - title;
   - the full body;
   - the exact command you will run.

   Ask for explicit confirmation.

## Step 4 — Create (only after confirmation)

Pick the tool from the profile's `## Identity`.

**GitHub** (VMS.Kiosk.Mobile): check `gh auth status`, then from inside the repo pass the approved body on stdin:

```bash
cd <VMS.Kiosk.Mobile path> && gh pr create --draft --base native --head <branch> --title "<title>" --body-file - <<'EOF'
<approved body>
EOF
```

**Azure Repos** (Mockoon):

```bash
az repos pr create --org https://dev.azure.com/isnsoftware/ --project ISN --repository Mockoon \
  --source-branch <branch> --target-branch master --title "<title>" \
  --description "<line 1>" "<line 2>" --work-items <id> --draft true
```

**If it fails:** the tool may be missing or not logged in (`gh auth login`, or `az login` plus `az extension add --name azure-devops`). Say so and hand over the title and body to create the PR by hand.

## Step 5 — Summary

| Repo | Branch | Base | PR URL | Work item linked |
|---|---|---|---|---|

Add the PR URL to `finish.md` under this repo's verdict.

## Step 6 — Hand-off

Remind the user:

1. **Hub branch:** the work item's hub files (`pbi.md`, `spec.md`, the refinement folder, `[HUB]` docs) are committed on the hub branch with the same name as the product branch; Step 7 offers the message for this run's change to `finish.md`. Pushing the hub branch and any hub PR are the user's; this skill never commits or pushes the hub.

2. **Screenshots:** attach the Android vs iPad images to the PR by hand, using the cell → file map under section B in `finish.md` (files in `<refinementDir>/smoke-tests-screenshots/`).
3. **Hub artifacts stay in the hub.** `pbi.md`, `spec.md`, the plan artifacts, `tasks.md`, `smoke-tests.md`, the screenshots and `finish.md` are never copied into or committed to a product repo (§4).
4. **Section A** of `finish.md` (out-of-code changes) is done by hand.
5. **The other repo**, when it also changed: `/speckit-finish` and `/speckit-pull-request` for it. When the app relies on new Mockoon routes or levers, the Mockoon PR merges first: the deployed mock follows `master`.

## Step 7 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Always a draft. Never mark it ready, merge, complete, close or push (the hub's settings deny `gh pr merge` and completing an Azure Repos PR).
- Never creates anything without the user's explicit confirmation in this conversation.
- One repo per run. In the hub it writes only `finish.md` (the PR URL and any override).

## Differences from empower-hub's skill

| empower-hub | Here | Why |
|---|---|---|
| No argument: the work item's stack repo | `app` or `mockoon`; reads that repo's `## Verdict — <repo>` | Gate 3 is per repo ([§6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)) |
| Branch pushed? via `ls-remote` | Upstream via `rev-parse … @{u}` and unpushed commits via `rev-list`; stop with the push command | Former `/speckit.pull-request` |
| Base = the profile's default branch | Base always explicit: `native` (app), `master` (Mockoon) | The app's `create-pr` defaults to `master` |
| Hub hand-off: commit the work item files on the hub branch | Same, as a reminder (the user commits), plus screenshots attached by hand; hub artifacts never go into a product repo | No skill commits ([§4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)) |
