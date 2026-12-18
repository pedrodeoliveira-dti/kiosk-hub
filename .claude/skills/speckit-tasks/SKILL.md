---
name: speckit-tasks
description: Turn one VMS Kiosk work item's approved plan into an executable tasks.md with one section per lane in plan order (mockoon / shared / android / ios) — foundations first, tests before code, each task tagged with its lane and story, its exact path, the repo skill to use, the design.md sections it implements and a short before/after impact snippet; every lane ends with its validation and every UI lane with tablet evidence. Starts with Approval Status Pending (gate 2). User-invoked; run after plan.md is Approved.
argument-hint: "[optional guidance, e.g. MVP only]"
disable-model-invocation: true
---

# speckit-tasks

Ported from empower-hub's `speckit-tasks` (itself from `MyIsn.iOS`, spec-kit 0.5.0) and filled with the kiosk hub's former `/speckit.tasks` command. Every repo-specific value comes from the profile of each lane in scope. Changes are listed at the end.

`tasks.md`'s **Approval Status** is the hub's second formal gate ([hub constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)).

## Step 0 — Check gate 1

1. Locate the work item and its lanes as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills); resolve each lane's repo and profile as in the [lane argument](../speckit-specify/SKILL.md#lane-argument-shared-with-the-later-spec-kit-skills).
2. Read `<refinementDir>/plan.md`. If it's missing, refuse and point to `/speckit-plan`.
3. If its Approval Status isn't `Approved`, stop and say gate 1 is pending.
   - Only an explicit, in-the-moment override from the user lets you continue.
   - Record the override in `tasks.md`'s Approval Notes ([hub constitution §5](../../../constitution/hub/hub-constitution.md#5-operational-invariants)); never proceed silently.

## Step 1 — Load

- **Required:** `plan.md` (lane sections, Order, Branches), `<descriptionDir>/spec.md` (Scope, user stories with priorities, reused and new scenarios, FR/SC, Clarifications).
- **When present:**
  - `design.md` (UI lanes: §2 tokens, §4 states, §7 strings, §8 test ids, §9 navigation);
  - `research.md` (decisions), `data-model.md` (entities), `contracts/` (interfaces);
  - `quickstart.md`, including its Evidence Matrix;
  - `checklists/` (report unchecked items; they don't block this step).
- **From each lane's profile:** `## Lanes`, `## Architecture and layer order`, `## Build, lint and test`, `## Test policy`, `## Repo skills`, `## Localization`, `## Feature flags`, `## Quality gates`. No task may break a quality gate.

## Step 2 — Existing `tasks.md` guard

If `<refinementDir>/tasks.md` exists, never overwrite it silently.
1. Count its `[X]` and `[ ]` tasks and tell the user.
2. Ask with `AskUserQuestion`:
   - **Update in place** (recommended when any task is done): keep every completed task, its ID and its `[X]`; change only open or new tasks; continue the `T###` numbering.
   - **Regenerate**: warn that the progress is lost.
   - **Stop**.
3. If the file was `Approved` and the update is material, set it back to `Pending` and note why in Approval Notes.

## Step 3 — Generate the tasks

Use [`templates/tasks-template.md`](templates/tasks-template.md). Tasks must be specific enough that an agent can do each one without extra context.

1. **Header and Approval block** (`Pending`).
2. **Skills & Gates block**, built from each lane profile's `## Repo skills`:
   - each repo (or hub) skill this work item needs, its lane, the task type it covers, and the task IDs that must use it (`add-api-call`, `create-feature-screen`, `generate-previews`, `pre-flight-check`, `add-feature-flag`, `kiosk-translation`…);
   - the test policy;
   - who runs builds and tests (the agent, on every lane).

   Omit skills the work item doesn't use. A task covered by a repo skill names the skill; it is never hand-written.
3. **One section per lane in scope, in the plan's order** (usually `mockoon` → `shared` → `android` → `ios`; `wrapper` only when the spec names it). Inside each lane:
   - **Foundations** first, in the profile's layer order: contract / mock → generated service or `add-api-call` → shared models and rules → `<Screen>TestTags` → State / Action / Effect / ViewModel → DI → navigation → UI → strings → previews.
   - **One block per user story**, in priority order, with its goal and independent test, when the lane has story work.
   - **Closing tasks** (below).
4. **Tests before the code they cover**, as the kmp profile's `## Test policy` says: `shared/src/commonTest/kotlin/…` against the generated fakes; `composeApp/src/test/kotlin/…`; Swift tests in `iosApp/iosAppTests/` when Swift logic changes. Compose and SwiftUI views are covered by previews and tablet screenshots, not unit tests. Mockoon has no test suite: its commands are the evidence.
5. **Format:** `- [ ] T### [lane] [P?] [US#?] Description — exact path`, e.g. `- [ ] T012 [android] [US1] Check-out screen list states (design.md §4, §7) — composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/checkin/checkout/…`.
   - `[lane]` always: `mockoon`, `shared`, `android`, `ios` or `wrapper`. A task never spans two lanes.
   - `[P]` only when the task touches different files and has no dependency on an open task.
   - `[US#]` only inside story blocks.
6. **Design (UI lanes).**
   - Every UI task cites the `design.md` sections it implements (§2 tokens, §4 states, §7 strings, §8 test ids).
   - The shared `<Screen>TestTags` object is its own task in the `shared` lane, before either UI lane.
   - Strings: one task per platform for the same keys (kmp profile `## Localization`, `kiosk-translation`).
7. **Impact snippet.** Every code-touching task is followed by a short fenced block, indented under the task, in the repo's language (Kotlin, Swift, JSON, YAML).
   - **Existing code:** a minimal `// before` / `// after` of only the lines that change, read from the real file first (on the work item branch, or `origin/native`). Never invent the "before".
   - **New code:** only the new lines, in the context of the declaration they join.
   - **Size:** a few lines; a preview, not the change (hub constitution §4 allows short excerpts only).
   - **Unresolved details:** if the code depends on something still open, say so in the snippet instead of inventing it.
   - **Generated code:** a task fully done by a repo skill (e.g. `create-feature-screen` with its inputs, `add-api-call` with the contract operation) gets one line instead of a snippet: `Generated by <skill>: <inputs>`. A hand edit the task makes on top of the generated code still gets its snippet.
   - Tasks without a code edit (confirmations, evidence, manual checks) have no snippet.
8. **Closing tasks of every lane:**
   - **Every lane:** its validation task, with the profile's exact commands for that lane (kmp `## Build, lint and test` → the lane's row, i.e. the repo's `pre-flight-check` steps for that lane; mockoon: JSON valid, merge check, the mock starts on port 3002 and answers each new or changed lever).
   - **Every UI lane** (`android`, `ios`) ends with:
     - a `design-sensor` run against the `design.md` baselines (iPad ≥ 98 %; Android pass/fail on the Figma-sized AVD, advisory on a 16:10 tablet);
     - previews at tablet size, landscape + portrait (`generate-previews`);
     - screenshots of every touched screen on the reference Android tablet and iPad (this lane's platform now; together they make the side-by-side table), same step and mock data, both orientations;
     - a keyboard and idle-timer check (`+mock-fast-timers`) when the screen has inputs or sits inside a flow.

     Their evidence is recorded by `/speckit-smoke-tests <lane>` in `smoke-tests.md`, which ticks them; `/speckit-implement` leaves them open.
9. **Evidence Matrix.** One task per automated row of `quickstart.md`'s Evidence Matrix, in its lane. Manual tablet-smoke rows are left to `/speckit-smoke-tests`; list them in a note.
10. **Observability and flags.** Tasks for new analytics events (`analyticsCatalogSamples`), telemetry classification and redacted fields named in the plan; a new flag through `add-feature-flag`.
11. **Repo docs.** Tasks in the lane that changes them, when the plan changes what they document: `docs/feature-flags.md`, `docs/design-system.md`, `.claude/architecture.md`, `AgentContracts.kt`. These are repo docs, not hub docs.
12. **Field constraints.** When `data-model.md` defines constrained fields (length, required, allowed values, validation, or a constraint carried by the field's type), cite each one in at least one implementing task as `data-model.md` `Entity.field`.
    - `data-model.md` is the source of truth. Cite it; don't copy the constraint into the task.
    - State a constraint in the task only when the task narrows or adds to it, and never contradict it.
    - Before saving, check that every constrained field has a citation, and add the missing ones.
13. **Hub updates:** `[HUB]` tasks, only when the plan changes what they document: `docs/product/features/<slug>.md` (what the app does today) and the Known drift table of `docs/engineering/sources-of-truth.md`. `/speckit-implement` does them with the last lane.
14. **External dependencies** from the plan are not tasks here. List them in the Dependencies section with their work item.
15. **Closing sections:** dependencies and execution order (lanes, then stories), parallel opportunities (`android` and `ios` in parallel sessions once `shared` is done), MVP and incremental strategy.

## Step 4 — Report

- Path; total tasks; tasks per lane and per story; parallel opportunities; suggested MVP.
- **Format check:**
  - every task has a checkbox, an ID, a lane tag and a file path;
  - every code task has a snippet, or a `Generated by` line when a repo skill generates the code;
  - every UI task cites `design.md`; `<Screen>TestTags` sits in `shared` before the UI lanes;
  - every lane has its validation task; every UI lane has its closing tasks;
  - the Skills & Gates block is present; tests come before the code they cover;
  - every constrained field in `data-model.md` is cited by a task.
- Unchecked checklist items, if any.
- Next steps:
  1. `/speckit-analyze` to check spec, plan, design and tasks consistency.
  2. The user approves `tasks.md` (gate 2).
  3. `/speckit-implement <lane>`, in plan order (e.g. `mockoon`, then `shared+android` in this session and `ios` in a parallel session).

## Step 5 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Writes only `<refinementDir>/tasks.md`. Never edits product code; never commits or pushes.
- Never invents a path, command or skill: everything comes from the plan, `design.md`, the real files or the profiles.
- Artifacts in English. One work item per run.

## Changes from the former kiosk command

| Former `/speckit.tasks` | Here | Why |
|---|---|---|
| `- [ ] T<n> [<lane>] <action> — <path>` | `- [ ] T### [lane] [P?] [US#?] … — path`, plus an impact snippet or `Generated by` line | Stories and parallelism visible; snippets read from the real code |
| Repo skill named "where one applies" | Skills & Gates block from each profile's `## Repo skills`; a covered task is never hand-written | Same as empower |
| Existing `tasks.md` not guarded | Update in place keeps completed tasks and IDs | Progress isn't lost |
| Lane closing tasks and validation | Kept as they were; evidence goes to `smoke-tests.md` | `pr-evidence.md` no longer exists |
| — | Evidence Matrix rows, field constraints, `[HUB]` tasks | Same as empower, with kiosk hub docs |
