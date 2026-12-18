---
name: speckit-plan
description: Turn one VMS Kiosk work item's clarified spec into a per-lane technical plan (mockoon / shared / android / ios) — runs /speckit-design first when a UI lane is in scope, research grounded in the real code (root cause first for a bug), data model, contracts, a quickstart with an Evidence Matrix for the kiosk's high-risk flows, and plan.md with Approval Status Pending (gate 1). User-invoked; run after /speckit-clarify and before /speckit-tasks.
argument-hint: "[optional technical direction or constraints]"
disable-model-invocation: true
---

# speckit-plan

Ported from empower-hub's `speckit-plan` (itself from `MyIsn.iOS`, spec-kit 0.5.0) and filled with the kiosk hub's former `/speckit.plan` command. Every repo-specific value comes from the profile of each lane in scope. Changes are listed at the end.

`plan.md`'s **Approval Status** is the hub's first formal gate ([hub constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)). This skill never implements anything and never edits a product repo.

## Step 1 — Locate and load

1. Locate the work item folder and its lanes in scope as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills). Resolve each lane's repo and profile as in the [lane argument](../speckit-specify/SKILL.md#lane-argument-shared-with-the-later-spec-kit-skills), and read every profile involved in full (`kmp` for `shared`/`android`/`ios`/`wrapper`, `mockoon` for `mockoon`).
2. Read `<descriptionDir>/spec.md` (including `## Clarifications`), `<refinementDir>/checklists/requirements.md`, and any artifacts already in `<refinementDir>/` (`design.md` included). Open `<descriptionDir>/pbi.md` only to look something up: the spec already carries what it says.
3. Confirm each repo with `ls`. If the app repo isn't on the work item's branch, warn and read native code with `git -C <app path> show origin/native:<path>`. Reading stays read-only either way.
4. The optional argument is technical direction from the user. Treat it as input with the source `user, <date>`; it never overrides a quality gate.

## Step 2 — Preconditions

- **Refuse** if `spec.md` still has a `[NEEDS CLARIFICATION]` marker; point to `/speckit-clarify`.
- **Warn** (don't block) about failing items in the requirements checklist.
- **A lane marked "to confirm"** in the spec's Scope is decided in `research.md` (an `R<n>` decision). When it is in, it gets its lane section and Branches row, and the user is told to record it in the spec's Scope (`/speckit-clarify` or a direct edit).
- **Plan already exists:** update it in place. Revise only the sections the spec change or the user's input affects; keep everything else; update the Phase 0/1 artifacts the same way. Never reset to the template.
  - If its Approval Status is `Approved` and the change is material (scope, lanes, approach, contract, sequencing or a new risk), set it back to `Pending`, clear Approved By/At, and add `<date> — reset to Pending: <reason>` to Approval Notes.
- Never write `Approved` yourself, unless the user explicitly approves in chat. Then record their name, the date and their words in Approval Notes.

## Step 3 — Design first (UI lanes)

If `android` or `ios` is in scope and `<refinementDir>/design.md` doesn't exist, run `/speckit-design` before anything else: tell the user, then read [`../speckit-design/SKILL.md`](../speckit-design/SKILL.md) and follow it as if they had typed the command (it is user-invoked only). If it can't run (no Figma User Flow in the spec, Figma unavailable), continue, say so in each UI lane section, and carry the gap to Risks.

When `design.md` exists but the spec's Figma User Flow or Design Scope changed after its **Captured** date, suggest re-running `/speckit-design`.

The plan's UI sections cite `design.md` sections (§2 tokens, §4 states, §7 strings, §8 test ids, §9 navigation) instead of restating Figma values.

## Step 4 — Rule sources and technical context

1. Read each profile's `## Rule sources` for the areas the spec touches. For the app that means the repo's `AGENTS.md` (folder scheme, seams owned by other tasks), the `.claude/architecture.md` sections relevant to the change, and, for UI, `docs/design-system.md`, `native-ux.md` and the hub's [`docs/engineering/tablet-guidelines.md`](../../../docs/engineering/tablet-guidelines.md). For Mockoon: its `README.md`, `docs/kiosk-levers.md` and the contract. Don't plan against code you haven't inspected this session.
2. Check [`constitution/hub/adr/`](../../../constitution/hub/adr/hub-adr-process.md) for ADRs on the area: follow Accepted ones; a Proposed one the plan depends on is a Risk.
3. Fill the template's Technical Context from the profiles (`## Identity`, `## Lanes`, `## Architecture and layer order`, `## Build, lint and test`, `## Test policy`) and their rule sources. Cite where each value came from. Anything unknown is marked `NEEDS CLARIFICATION`, resolved in Phase 0, or carried to Risks. Never guess a version, module or command.

## Step 5 — Rules Check (before design)

Build the Rules Check table:

- one row per relevant item in the `## Quality gates` of the profile of **every lane in scope** (kmp gates for `shared`/`android`/`ios`, mockoon gates for `mockoon`);
- plus the hub rules:
  - never-log list and the telemetry seam ([§7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security), the app's `AGENTS.md`);
  - contract additive vs breaking, consumers, installed builds, the mock mirroring the contract (§7, [§9](../../../constitution/hub/hub-constitution.md#9-api-compatibility-and-client-impact));
  - security and privacy on an unattended shared device ([§10](../../../constitution/hub/hub-constitution.md#10-security-and-privacy-rules), `security-review` skill);
  - one UI lane per session; Swift call sites broken by a `shared` change belong to the `ios` lane ([§11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy));
  - tablet rules ([§12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules), `docs/engineering/tablet-guidelines.md`);
  - timers from the session `policy`, no invented limits ([§5](../../../constitution/hub/hub-constitution.md#5-operational-invariants), [ADR-0001](../../../constitution/hub/adr/hub-adr-0001-kiosk-timers-from-session-policy.md));
  - Accepted ADRs on the area;
  - product code never references the hub ([§4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)).

Mark each row ✅, ⚠️ justified, or ❌.
- An unjustified ❌ stops the plan. Report it and ask the user to change the approach or the spec.
- A justified deviation goes to Complexity Tracking.

## Step 6 — Phase 0: `research.md`

1. Open with `## Current state (verified in code, <date>)`: how the touched area works today, per lane.
   - Use graphify first when `<app path>/graphify-out/graph.json` exists.
   - Then use the `current-state-analyzer` agent; for independent questions, read-only `Explore` agents in parallel.
   - Every fact carries `file:line` and the ref it was read on (`origin/native` or the work item branch).
   - Compare with `docs/product/features/<slug>.md`. Drift between the code and a hub doc goes in the report (its home is [`docs/engineering/sources-of-truth.md`](../../../docs/engineering/sources-of-truth.md) → Known drift; add the row only with the user's OK).
2. **Bug only** (the work item is under `<bugRoot>`): next, and before any decision, `## Root cause (verified in code, <date>)`. Trace the spec's Bug Details repro steps to the defect, with `file:line` for each link in the chain. If reading the code can't confirm it, say so and carry it to Risks; never guess a root cause.
3. Add one section per decision: `## R<n> — <decision> (FR-###, SC-###)`, with **Decision**, **Rationale**, **Alternatives considered** and **Source** (a web kiosk rule cites its ace PBI).
4. Resolve each Technical Context unknown here, or move it to Risks.
5. Quote short excerpts only, never whole files (§4).

## Step 7 — Phase 1: design artifacts

Write each file **only when it has content** ([lean exceptions](../../../constitution/hub/hub-current-decisions.md#lean-artifacts)).

- **`data-model.md`**: entities, fields, relationships, validation rules from the requirements, and state transitions (flow steps, what is cleared on exit).
- **`contracts/<name>.md`**: every interface the change touches.
  - BFF endpoints before → after: additive or breaking, consumers, behaviour for installed builds that won't update.
  - Mockoon routes, responses and levers.
  - `NavTarget` / `NavCommand` changes and `isnkiosk://` deep-link targets; State / Action / Effect shared by both UIs.
- **`quickstart.md`**: how to verify the change.
  - Prerequisites from the profiles' `## Smoke-test recipes`: the kiosk Mockoon, a tablet AVD and an iPad simulator (`create-emulator`), variants, levers.
  - Each lane's commands from `## Build, lint and test`; the agent runs them.
  - Targeted checks for the risky parts, each mapped to an FR or SC.
  - **Evidence Matrix**, when the work item touches any flow in [`quality-gates` → High-risk flows](../quality-gates/SKILL.md#high-risk-flows):

    | # | Acceptance scenario / risk | Lane | Evidence type | How to run | Pass signal | Who runs |
    |---|---|---|---|---|---|---|

    - Every high-risk scenario gets at least one row, including the unhappy paths the `quality-gates` evidence checklist names (offline, call failure, 401/403, permission denied, timeout).
    - Evidence types are limited to automated test, tablet smoke (Android tablet + iPad, landscape + portrait, same step and mock data), Mockoon-backed check (lever), design-sensor (UI lanes with `design.md`), or "not automatable" (with the reason). Use only tooling the profiles list.

After the design, re-run the Rules Check and record the post-design result.

## Step 8 — Write `plan.md`

Use [`templates/plan-template.md`](templates/plan-template.md). Keep section order; remove optional sections that don't apply.

- **Summary**: for a bug, the verified root cause (from `research.md`) and the fix in one or two sentences each.
- **Project Structure**: the work item artifacts actually written, then the real source paths to create or modify, grouped by lane and marked new or modified.
- **Branches**: the app branch created by `/speckit-specify`. When `mockoon` is in scope and Mockoon has no `<prefix>/ADO-<id>-<slug>` branch yet, propose `git -C <mock path> switch --no-track -c <branch> origin/master` with the preflight of [`speckit-specify` Step 3](../speckit-specify/SKILL.md#step-3--preflight-the-repos-then-derive-the-names-nothing-is-created-yet) (shared clone, clean tree), and run it only after the user confirms.
- **Lane Plans**: one section per lane in scope, in the order `mockoon` → `shared` → `android` → `ios` (`wrapper` only when the spec names it), with the content the template lists for each.
- **Tablet & Kiosk**: how each item in the spec's Tablet & Kiosk Behaviour is met.
- **Contract & Mock**: "None" when nothing changes. A breaking change is flagged explicitly (§7, §9).
- **Order**: phases in the profiles' layer order, each mapped to the FR/SC it delivers; usually `mockoon` → `shared` → `android` | `ios` in parallel sessions.
- **External Dependencies**: work this change needs outside the hub's repos (the real BFF implementing a contract change, another ISN app, the web kiosk). Each needs its own work item for that team; never plan its code here.
- **Risks**: include every Open Question still in the spec and every Proposed ADR the plan depends on.
- First write: `Approval Status: Pending`.

**Explicit confirmation first.** Before writing a plan section that depends on one of these, ask the user and record the answer in Approval Notes:
- a breaking contract change;
- a dependency or lockfile change (§5);
- a change to a seam another task owns: services, `KioskSession`, navigation tables, DevOptions, UI kit (kmp profile `## Architecture and layer order`).

**ADR.** When the plan decides something later work items will depend on (timer source, navigation or presentation pattern, contract convention, lane boundary, a change to a rule the web kiosk settled), propose an ADR ([`hub-adr-process.md`](../../../constitution/hub/adr/hub-adr-process.md)). Ask first; on yes, write `constitution/hub/adr/hub-adr-<NNNN>-<slug>.md` from [`hub-adr-template.md`](../../../constitution/hub/adr/hub-adr-template.md) as **Proposed**, add its row to the process file's Index, and link it under Risks. A decision scoped to this work item stays in Approval Notes.

## Step 9 — Report

- Files written or updated, and the Approval Status.
- `design.md` status (created now, existing, or missing and why).
- Rules Check summary (pre and post design), whether an Evidence Matrix was needed, and the open risks.
- Branches: the Mockoon branch created, proposed or not needed.
- Confirmations asked and ADRs proposed.
- Ask the user to review and approve `plan.md`. They edit the Approval block, or approve explicitly in chat.
- Next step: `/speckit-checklist` (optional) **before** approving, so the plan is approved with the checklist in hand instead of reset to Pending afterwards; then `/speckit-tasks` once the plan is Approved.

## Step 10 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Writes only under `<refinementDir>/` (and, after the user agrees, one Proposed ADR plus its index row). Never edits product code, `spec.md` or `pbi.md`; never commits or pushes. Its only git write is the Mockoon branch, after confirmation.
- Never invents a command, path, endpoint, timer or version. A gap is an Open Question or a Risk.
- Artifacts in English. One work item per run.

## Changes from the former kiosk command

| Former `/speckit.plan` | Here | Why |
|---|---|---|
| Wrote only `plan.md` (bugs: a `## Plan` section in the bug file) | `plan.md` plus `research.md`, `data-model.md`, `contracts/`, `quickstart.md` when they have content | Research grounded in code; every work item has its own folder |
| `## Branch`: `task/<id>-<slug>` from `origin/native`; Mockoon `feature/` from `master` | `## Branches`: the app branch from `/speckit-specify`; the Mockoon branch proposed and created only on confirmation | New branch convention |
| No rules check | Rules Check against each lane profile's `## Quality gates` and the hub rules | Same as empower |
| `## Validation` only | Validation plus an Evidence Matrix in `quickstart.md` for the high-risk flows | Absorbs validation planning |
| ADR from `decisions/adr/ADR-Template.md` | `constitution/hub/adr/hub-adr-template.md` | ADRs moved |
