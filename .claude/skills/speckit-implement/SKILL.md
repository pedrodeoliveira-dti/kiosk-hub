---
name: speckit-implement
description: Execute one lane run (mockoon, shared, android, ios, shared+android or shared+ios) of a VMS Kiosk work item's approved tasks.md in the lane's repo, on the work item's branch, phase by phase — delegating to the repo's own skills, running the lane's builds and tests, and stopping at the end of every phase for review and a ready-to-paste commit message (the user commits). User-invoked; run from the hub after tasks.md is Approved.
argument-hint: "<mockoon | shared | android | ios | shared+android | shared+ios | wrapper> [optional: phase or task IDs to start from]"
disable-model-invocation: true
---

# speckit-implement

Ported from empower-hub's `speckit-implement`. It replaces the kiosk hub's former `/speckit.implement` command. Every repo-specific value comes from the lane's repo profile. Differences are listed at the end.

This is the step that writes product code: only in the lane's folders of its repo, for one lane run, and only against an approved `tasks.md` ([hub constitution §4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)).

```
/speckit-implement shared+android        /speckit-implement ios        /speckit-implement mockoon T004
```

## Step 0 — Lane and gate 2

1. **Lane.** Parse the argument as in the [`speckit-specify` lane argument](../speckit-specify/SKILL.md#lane-argument-shared-with-the-later-spec-kit-skills) and resolve the lane's repo, folders and profile. Refuse what that section refuses (`android` with `ios`, a lane out of scope). `wrapper` also needs the user's yes before any edit (kmp profile `## Lanes`) and the base branch from the user (kmp profile `## Open questions`).
2. Locate the work item as in the [folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
3. Read `<refinementDir>/tasks.md`. If it's missing, refuse and point to `/speckit-tasks`. If it has no task for this lane, refuse: the plan didn't include it (`/speckit-plan`, then `/speckit-tasks`).
4. If its Approval Status isn't `Approved`, stop and say gate 2 is pending ([hub constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)).
   - Only an explicit, in-the-moment override from the user lets you continue.
   - Record the override in `tasks.md`'s Approval Notes ([hub constitution §5](../../../constitution/hub/hub-constitution.md#5-operational-invariants)).

## Step 1 — Repo and branch

Resolve `path`, `integrationBranch` and `protectedBranches` of the lane's repo from `workspace.config.json`. Run `git -C <path> branch --show-current` and `git -C <path> status --porcelain`.

- **Protected branch** (`protectedBranches`: app `master`, `native`, `native-release`, `release/*`; Mockoon `master`, `main`): refuse. Never `git checkout native` (hub constitution §4).
- **Expected branch:** `<prefix>/ADO-<id>-<slug>`, the work item folder's name with `bugfix/` for a folder under `<bugRoot>` and `feature/` otherwise. The same name in the app and in Mockoon.
  - It exists but isn't checked out: ask before switching (`git -C <path> switch <branch>`).
  - It doesn't exist (typically Mockoon, when the `mockoon` lane was confirmed after `/speckit-specify`): propose `git -C <path> switch --no-track -c <branch> origin/<integrationBranch>` (app `origin/native`, Mockoon `origin/master`) and wait for the user's yes before running it.
- **Hub branch:** the hub (`git branch --show-current` at the hub root) should be on the same branch, where `tasks.md` and the `[HUB]` files are written. If it is on another branch, warn and ask before switching; if the branch is missing, propose `git switch --no-track -c <branch> origin/main` and wait for a yes.
- **Base:** `git -C <path> merge-base --is-ancestor origin/<integrationBranch> HEAD` must succeed. If it fails, the branch was cut from elsewhere (e.g. the legacy `master`): stop and tell the user. Never rebase, merge or reset for them.
- **Changes the tasks don't explain:** ask how to proceed. Never stash, reset or discard on the user's behalf (the hub's settings deny them). Changes in another lane's folders may belong to a parallel session on the same branch ([hub constitution §11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy)): leave them alone and keep them out of this lane's commit message.
- **Where writes go:** only the lane's folders (`repos.<name>.lanes`; Mockoon: only `kioskScope`). In the hub, only `tasks.md` and the files that `[HUB]` tasks name. Never the other UI lane: the one-lane hook blocks it, and a Swift call site broken by a `shared` change belongs to the `ios` lane's tasks, never silently patched (§11).

## Step 2 — Checklist gate

If `<refinementDir>/checklists/` exists:
1. Count the items in every file (`- [ ]`, `- [x]`, `- [X]`) and show a table: `| Checklist | Owner | Total | Checked | Unchecked | Status |`. `requirements.md` is the spec-quality checklist that `/speckit-specify` and `/speckit-clarify` maintain (owner: agent); every other file belongs to the reviewer (see `/speckit-checklist`). This gate only reads the boxes and never changes a marker.
2. If any item is unchecked, stop and ask: "Some checklists have unchecked items. Proceed with implementation anyway?"
   - "No" halts.
   - "Yes" is recorded in `tasks.md`'s Approval Notes.

## Step 3 — Load the context

- **Required:** this lane's tasks in `tasks.md`, and `plan.md` (its section for the lane plus the decisions every lane shares).
- **Per phase, not up front:** the parts of `research.md`, `data-model.md`, `contracts/` and `quickstart.md` that the current phase's tasks cite or whose files they touch. Loading them all fills the context in the longest session of the flow.
- **UI lanes:** `design.md` (the sections the tasks cite: tokens, strings, `<Screen>TestTags`) and its baselines in `<refinementDir>/screenshots/`, written by `/speckit-design`. Build from them; never re-derive a value from Figma here. A value `design.md` doesn't settle is reported, not guessed.
- **The whole profile** ([`repo profile`](../speckit-specify/SKILL.md#repo-profile-shared-with-the-later-spec-kit-skills)). Read its `## Rule sources` that match the files the tasks touch: for the app, `AGENTS.md` and the `.claude/architecture.md` patterns involved; for UI lanes also the repo's `docs/design-system.md`, `native-ux.md` and the hub's [`tablet-guidelines.md`](../../../docs/engineering/tablet-guidelines.md); for `mockoon`, `docs/kiosk-levers.md` and the contract.
- **The profile's `## Agent protocol`:** follow it. For the app, the hub forwards the repo's hooks (per-task folder ownership, telemetry and comment reminders): a write a hook blocks is reported, never worked around.
- **Code exploration:** graphify first when the repo has a graph ([`CLAUDE.md`](../../../CLAUDE.md#code-exploration)).

## Step 4 — Execute, phase by phase

Work in the order of `tasks.md`, this lane's section only (tasks tagged `[<lane>]`; `shared+android` and `shared+ios` run the `shared` section first). A **phase** is one block of the section, as `/speckit-tasks` writes it: Foundations, each user-story block, the closing tasks (the Polish phase), or a Convergence section added by `/speckit-converge`.

- **Order:** respect dependencies (the profile's `## Architecture and layer order`). Tasks marked `[P]` may run together; tasks on the same file run one after another.
- **Repo skills:** every task listed in the Skills & Gates block goes through that skill (profile `## Repo skills`: e.g. `add-api-call` before the screen, `create-feature-screen`, `generate-previews`; hub `add-feature-flag`, `kiosk-translation`). Use the Skill tool when the repo skill is listed as available (they surface once you work under the repo path); otherwise read `<path>/.claude/skills/<skill>/SKILL.md` and follow it. Never hand-write a pattern a repo skill covers.
  - **Hub rules still apply inside a repo skill.** Skip any step that stages, commits, pushes or opens a PR (`create-pr` pushes).
- **Seams other tasks own** (services, `KioskSession`, navigation tables, DevOptions, UI kit; profile `## Architecture and layer order`): touch them only when the task says so.
- **Never hand-edit** generated services, `project.pbxproj`, lockfiles (only regenerated, and only when the approved plan says so) or anything under `shared/secrets/`; never read or print a secrets file (hub constitution §5, §7; profile `## Quality gates`).
- **Test policy:** follow the profile's `## Test policy` (app: tests before the code they cover; Mockoon: the commands are the evidence).
- **Strings, flags, timers:** user-facing text follows the profile's `## Localization` (same keys on both platforms); never hardcode it. Flags follow `## Feature flags`. Timers and limits come from the session `policy` or the spec, never invented ([ADR-0001](../../../constitution/hub/adr/hub-adr-0001-kiosk-timers-from-session-policy.md)).
- **No hub references:** product code never references the hub: no comment, string, test name or repo doc pointing at `kiosk-hub`, `.claude`, `specs/`, a spec or a task (hub constitution §4).
- **`[HUB]` tasks** run with the closing tasks (the Polish phase) of the last lane run in the plan's order: edit only the hub doc the task names (e.g. `docs/product/features/<slug>.md`, the Known drift table in `docs/engineering/sources-of-truth.md`), from the plan. They are not part of the product repo's commit message: they belong to the hub branch and are covered by the hub commit message offered in Step 7, with `tasks.md`.
- **Evidence tasks** among the UI lane's closing tasks (tablet screenshots, `design-sensor` run, keyboard and idle-timer checks): leave them open with `→ /speckit-smoke-tests <lane>`; that skill ticks them when the evidence is recorded. Previews (`generate-previews`) and the lane's validation task are done here.
- **Progress:** mark each task `[X]` in the hub's `tasks.md` once it is done and validated.
- **Failures:** if a non-parallel task fails, stop and report. If a `[P]` task fails, continue with the others and report it.
- **Plan turns out wrong:** stop and report. Don't improvise a different approach; the fix is `/speckit-plan` (and `/speckit-tasks`) or `/speckit-addition`.

## Step 5 — Phase-end checkpoint (hard stop after every phase)

1. **Self-review** the phase's diff: naming, duplication, missed edge cases, drift from the profile's `## Quality gates`, hub references.
2. **Lint** the changed files with the profile's lint commands for the lane (lint fix first).
3. **Builds and tests:** the agent runs the lane's commands from the profile's `## Build, lint and test`, from the repo root (iOS from `iosApp/`), and quotes the real result. A command that can't start is `Not run` with the reason. A failed validation means the task is not done; a test task is marked `[X]` only once its result is real.
4. Print `### Phase: <name> (<lane>)`: tasks done, files touched, lint and test results, and review notes. Offer improvements; never apply them automatically.
5. Ask exactly: **"Ready to proceed to the next phase? (yes/no)"**
   - **No:** halt and let the user direct the changes. Don't produce a commit message yet.
   - **Yes:** invoke the `commit-message` skill for this repo (convention: the profile's `## Commit messages`; for the app one line, no body, no work-item number) and show it as a copy-paste block with the explicit paths it covers (never `git add -A`). Then **stop**.
6. **Commit hand-off.** Never `git add`, `commit` or `push` (the hub's settings deny commit and push). Touch nothing for the next phase until the user says they committed. Then ask: "Start the next phase (<name>)? (yes/no)".

## Step 6 — Completion

- Verify every task of the lane is `[X]`, explicitly deferred with a reason, or an evidence task marked for `/speckit-smoke-tests`.
- Check the implementation against the spec's acceptance scenarios and the plan.
- Report: what was done, the test results as they actually ran, anything deferred.
- Next steps: `/speckit-converge <lane>` to check the code against the spec, plan and tasks; then `/speckit-smoke-tests <lane>`. Other lanes still open: `/speckit-implement <lane>` for each, the other UI lane in its own session. Recommend them; don't invoke them.

## Step 7 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- One lane run, in the lane's folders of one repo (plus `tasks.md` and `[HUB]` files in the hub). Never on a protected branch; never `git checkout native`. Never commit, push or deploy.
- Never reports a check as passed unless it ran (hub constitution §5).
- Never edits CI/CD (`azure-pipelines*.yml`), signing, secrets or release configuration (hub constitution §5).

## Differences from empower-hub's skill

| empower-hub | Here | Why |
|---|---|---|
| One stack repo per work item | One lane run per invocation; the lane picks the repo, folders and profile | One KMP repo with lanes ([§11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy)) |
| Branch must match the hub branch | Same name in the lane's repo and the hub; the repo branch must contain `origin/<integrationBranch>`; a missing one is proposed and created only after a yes | Mockoon's branch may come later |
| Who runs builds comes from the profile (user on iOS) | The agent runs every lane's builds and tests | kmp and Mockoon profiles |
| `figma-ui` repo skill for Figma views | `design.md` + baselines from `/speckit-design` | Kiosk design flow |
| `[HUB]` files committed with the hub hand-off | Same: `[HUB]` docs and `tasks.md` edited on the hub branch; Step 7 offers the hub commit message, the user commits | — |
| — | Evidence tasks left for `/speckit-smoke-tests`; seams owned by other tasks, generated services, `project.pbxproj`, lockfiles and secrets never hand-edited | Former `/speckit.implement` rules |
