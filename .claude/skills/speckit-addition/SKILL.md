---
name: speckit-addition
description: Apply a small follow-up change (bug fix, UX tweak, smoke-test failure, review finding) to one lane of an already-implemented VMS Kiosk work item — a brief spec-impact check, the exact spec/tasks edits for approval, then a focused implementation in the lane's repo. User-invoked; run on the work item's branch after /speckit-implement <lane>.
argument-hint: "<mockoon | shared | android | ios | shared+android | shared+ios | wrapper> \"<the change: what and where>\""
disable-model-invocation: true
---

# speckit-addition

Ported from empower-hub's `speckit-addition` (itself from `MyIsn.iOS`). The kiosk hub had no equivalent. It is the light loop after `/speckit-implement <lane>`: fix, adjust and polish until the lane behaves as specified, without re-running plan and tasks. Every repo-specific value comes from the lane's repo profile. Differences are listed at the end.

## Step 1 — Locate and check

1. Parse the [lane argument](../speckit-specify/SKILL.md#lane-argument-shared-with-the-later-spec-kit-skills) and locate the work item as in the [folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. Require `spec.md`, `plan.md` and `tasks.md`. If any is missing, refuse and name the skill that creates it.
3. Do the same repo and branch checks as [`/speckit-implement` Step 1](../speckit-implement/SKILL.md#step-1--repo-and-branch): the lane's folders only, never a protected branch, on the work item's branch, based on `origin/<integrationBranch>`.
4. The quoted argument is the change request. If it's empty, ask for it.
5. **Right lane?** If the change belongs in another lane's folders (e.g. the fix is in `iosApp/` but the lane is `android`), say so and stop: run `/speckit-addition <that lane>`, the other UI lane in its own session. A fix both UI lanes need is two runs, one per session; say so, so parity isn't lost.

## Step 2 — Brief spec-impact check

Keep it light: load only the parts of the artifacts the change touches.

- **Impacted requirements:** which FR, SC or acceptance scenarios (reused or new) the change touches.
- **Contradictions:** with the spec, a plan decision, `design.md` (UI lanes), the profile's `## Quality gates` or a hub rule (tablet rules, never-log list, timers from the session `policy`, hub references). A conflict with a quality gate or the hub constitution is **CRITICAL**: resolve the design first; never implement around it. A UI change that departs from `design.md` is a design-system deviation the PR must list (repo `docs/design-system.md` §5).
- **Scope:**
  - Is this a minor change to this work item, or new scope?
  - New scope needs its own Azure DevOps work item. Say so and stop; `/speckit-specify` runs only on a real work item.

## Step 3 — Propose, then wait

Show one compact block:
1. **Impacted requirements**, by ID.
2. **Contradictions or rule conflicts**, or "None found".
3. **The exact edits** to `spec.md` and `tasks.md`: amended FR or acceptance scenario; new tasks for this lane continuing the `T###` numbering, tagged with their story, with file paths, the repo skill and an impact snippet as `/speckit-tasks` writes them. Or "No spec changes required — pure implementation fix".

Ask exactly: **"Apply these spec/tasks updates and start the change? (yes/no)"**. Edit nothing before a "yes".

## Step 4 — Implement (one focused pass)

1. **Artifacts first:** apply the approved `spec.md` and `tasks.md` edits.
   - If `tasks.md` is `Approved`, append to its Approval Notes: `<date> — addition <lane>: <summary> (approved in chat)`.
   - A change big enough to need re-planning isn't an addition: stop and point to `/speckit-plan`.
2. **The code**, following the profile as [`/speckit-implement` Step 4](../speckit-implement/SKILL.md#step-4--execute-phase-by-phase) does: repo skills for covered patterns, the test policy, localization and flags, the agent protocol, seams other tasks own, nothing generated / `project.pbxproj` / lockfiles / secrets hand-edited, no hub references in product code.
3. **Checks:** lint fix and lint on the changed files; the lane's builds and tests from the profile's `## Build, lint and test`, run by the agent, with the real result quoted. A command that can't start is `Not run` with the reason.
4. **Bookkeeping:** mark the new tasks `[X]`.
5. **Commit message:** offer `commit-message` for this repo, with the explicit paths it covers. The user commits.

## Step 5 — Report and next step

Summarize what changed (files, behaviour now) and suggest the next step:
- **The change fixed a smoke-test failure:** re-run that batch with `/speckit-smoke-tests <lane> drive` (name the batch and test IDs). A visible change also needs fresh screenshots in both orientations.
- **A larger change:** `/speckit-converge <lane>` again.
- **The other UI lane needs the same change:** `/speckit-addition <other lane> "<same change>"` in its own session.
- **More tweaks:** `/speckit-addition <lane>` again.
- **Done:** `/speckit-finish app` (or `mockoon`).

## Step 6 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Check before coding; never silently change scope; never fabricate requirements or contradictions.
- One lane run per invocation. Never commits or pushes; never edits another lane or another repo.

## Differences from empower-hub's skill

| empower-hub | Here | Why |
|---|---|---|
| One stack repo per work item | The lane argument picks the repo and folders; a change in another lane is refused and redirected | One KMP repo with lanes ([§11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy)) |
| Stack constitution | Profile quality gates, `design.md` and the hub constitution (tablet rules included) | No stack constitution for `kmp` or `mockoon` |
| Who runs builds comes from the profile | The agent runs the lane's builds and tests | kmp and Mockoon profiles |
| Next step `/speckit-finish` | `/speckit-finish app` or `mockoon`, and the other UI lane when parity needs the same change | Gate 3 per repo; parity across tablets |
