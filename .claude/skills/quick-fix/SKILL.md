---
name: quick-fix
description: Short path for a broken test, build error or narrow bug in ONE lane of the VMS Kiosk (shared, android, ios, or the kiosk Mockoon files), without the Spec Kit flow. Refuses and redirects anything larger.
argument-hint: "\"<short description of the problem>\" [lane]"
allowed-tools: Read, Glob, Grep, Edit, Bash(ls:*), Bash(git -C * branch:*), Bash(git -C * status:*), Bash(git -C * diff:*), Bash(git -C * merge-base:*)
disable-model-invocation: true
---

# quick-fix

A fast lane, not a bypass. It skips `spec.md` / `plan.md` / `tasks.md` for tiny, well-understood fixes, so none of the three formal gates in [hub constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates) is touched or satisfied by it. It is one of the two narrow exceptions that may write product code outside the Spec Kit flow ([hub constitution §4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)): one lane per run, within the eligibility limits below, after the user approves the change. The hub holds no product code: edits happen only in the lane's folder.

```
/quick-fix "<problem>" [lane]
```

## Step 1 — Resolve lane, repo and branch

- **Lane:** from the argument; else infer it from the problem (a failing test's path) and confirm; else ask. Exactly one of `shared`, `android`, `ios` or `mockoon` ([lane grammar](../speckit-specify/SKILL.md#lane-argument-shared-with-the-later-spec-kit-skills)). A combined lane (`shared+android`, `shared+ios`) means the fix crosses lanes: refuse and redirect (Step 3). `wrapper` is refused: it is the legacy app released from `master` ([hub constitution §2](../../../constitution/hub/hub-constitution.md#2-repository-scope)).
- **Repo:** the one whose `lanes` in `workspace.config.json` hold the lane; `ls` its path and read its `profile`.
- **Branch:** `git -C <path> branch --show-current`. **Refuse on a protected branch** (`protectedBranches`; hub constitution §4). The branch must be based on the repo's `integrationBranch`: `git -C <path> merge-base --is-ancestor origin/<integrationBranch> HEAD`. For the app, "no" usually means a branch off `master` (the legacy wrapper). Do not create, switch or check out branches; tell the user, offering `git -C <path> switch --no-track -c bugfix/ADO-<id>-<slug> origin/<integrationBranch>` (profile `## Identity` → Branch types). Never `git checkout native`.

## Step 2 — Read the repo's guidance first

1. The profile's `## Rule sources` for the lane: for the app, `AGENTS.md` first, since the fix must follow it. The profile's `## Repo skills` says which skill covers the change: invoke it instead of hand-writing. For `android` and `ios`, [`android-expert`](../android-expert/SKILL.md) / [`ios-expert`](../ios-expert/SKILL.md) route to the rest.
2. If `<repo>/graphify-out/graph.json` exists, run `graphify query "<question>"` from inside the repo before grepping. Native code is on `origin/native`.
3. Only the source and test files the problem implicates.

## Step 3 — Eligibility check

**Eligible** only if all hold:

- One lane, one concern; the diff stays within about 5 files and 100 changed lines.
- A broken or flaky unit test, a compile or build error, a lint violation, or a narrow bug with a clear cause.
- The root cause can be stated in one or two sentences.
- None of the refusals below applies.

Otherwise **refuse** and redirect, naming the reason:

| The fix would… | Redirect |
|---|---|
| need new acceptance criteria, new copy or a behaviour change | `/speckit-specify #<id>` (needs a work item) or `/orchestrate-pbi #<id>` |
| change the BFF contract, a Mockoon lever, auth/session, scanning or visitor-data handling | `/orchestrate-pbi #<id>` |
| change UI layout or design-system usage beyond a one-line correction | `/orchestrate-pbi #<id>` |
| touch both UI lanes, more than one lane, or a seam another task owns (services, `KioskSession`, navigation tables, DevOptions, UI kit) | `/orchestrate-feature`, then `/orchestrate-pbi #<id>` |
| touch dependencies, lockfiles, CI, signing, secrets, generated services or `project.pbxproj` | Refuse ([hub constitution §5](../../../constitution/hub/hub-constitution.md#5-operational-invariants)); a planned change goes through `/orchestrate-pbi #<id>` |
| add or remove a feature flag | [`add-feature-flag`](../add-feature-flag/SKILL.md) |
| belong to a work item already in the Spec Kit flow | `/speckit-addition <lane>` |
| start from a defect whose cause is unknown, or a bug description with no fix yet | [`bug-investigation`](../bug-investigation/SKILL.md), or `/orchestrate-feature` for read-only analysis |
| grow beyond about 5 files or 100 changed lines | `/orchestrate-pbi #<id>` |

## Step 4 — Reproduce, propose, apply

1. **Reproduce.** Run the failing test or build target (from the repo root, as the profile's `## Build, lint and test` says) and quote the real failure. If it can't be reproduced, stop and say so: a fix needs a failure to make go away (`AGENTS.md` → Code Quality, "reproduce before you fix").
2. **Propose.** Show the root cause, the smallest change, the files touched and the validation you'll run.
3. **Apply** only after the user approves. Fix in the repo following `AGENTS.md`. No refactor beyond the fix; no reference to the hub in product code (hub constitution §4).

## Step 5 — Validate the lane

The agent runs the validation on every lane (profile `## Build, lint and test`): first the narrowed target that reproduced the problem, then the lane's row, lint included. A `shared` fix also builds the Android app and links the iOS framework, as the [kmp profile](../../../constitution/kmp/kmp-speckit-profile.md#lanes) requires. A `mockoon` fix runs the [mockoon profile](../../../constitution/mockoon/mockoon-speckit-profile.md#build-lint-and-test) checks and touches only `kioskScope` paths.

Report each result plainly: `PASSED`, `FAILED`, or `Not run` with the reason (hub constitution §5). If it fails, stop and report instead of widening the change.

## Output

```markdown
## Quick Fix — <lane> (<repo>, branch <branch>)
Eligibility: Eligible | Refused — <reason> → <redirect>
Reproduced: <command> → <failure, quoted briefly>
Root cause: ...
Changed files: ...
Validation: <command> → PASSED | FAILED | Not run — <reason>
Follow-ups: ...
```

For a commit message, `/commit-message <lane>`; the user commits.

## Rules

- Do not commit, push or open a PR. Leave the diff for the user.
- Write no hub files: no spec, plan, tasks or evidence. The summary above is chat output only.
- If the fix grows beyond the limits mid-way, stop and redirect.
- Never touch another lane in the same run. Writing in both UI lanes in one session is blocked by the lane hook.
- Never read or print the secrets files listed in hub constitution §5.
