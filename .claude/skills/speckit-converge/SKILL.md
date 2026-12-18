---
name: speckit-converge
description: After /speckit-implement <lane>, check one lane's code (VMS.Kiosk.Mobile shared / android / ios, or the kiosk Mockoon files) against the work item's spec, plan and tasks — grading every gap as missing, partial, contradicts or unrequested — then, after the user confirms, append the remaining work as a Convergence section at the end of tasks.md for /speckit-implement to finish. Never edits code, the spec or the plan. User-invoked; run on the work item's branch.
argument-hint: "<mockoon | shared | android | ios | shared+android | shared+ios | wrapper> [optional focus, e.g. a user story or FR ids]"
disable-model-invocation: true
---

# speckit-converge

Ported from empower-hub's `speckit-converge` (itself from upstream Spec Kit 1.4.5 `/speckit.converge`). The kiosk hub had no equivalent. Every repo-specific value comes from the lane's repo profile. Differences are listed at the end.

**The question it answers:** does this lane's code do what the spec, plan and tasks say, no less, no more, and nothing against them? A ticked task is not evidence; the code is.

It sits between `/speckit-implement <lane>` and `/speckit-smoke-tests <lane>`, and can be run again after `/speckit-addition`. It is not a diff tool: it looks at the code as it is now, not at git history.

## Step 1 — Locate and load

1. Parse the [lane argument](../speckit-specify/SKILL.md#lane-argument-shared-with-the-later-spec-kit-skills) and locate the work item as in the [folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. **Refuse** if `spec.md`, `plan.md` or `tasks.md` is missing, naming the skill that creates it.
3. **Refuse** if no task of this lane in `tasks.md` is `[X]`: nothing has been implemented yet; point to `/speckit-implement <lane>`.
4. Check the lane's repo is on the work item's branch (`git -C <path> branch --show-current`). If it isn't, say so and ask before going on; never switch branches here.
5. Load only what you need:
   - **spec:** FR-###, SC-### that need buildable work, user stories with their acceptance scenarios (reused repo `.feature` scenarios and new ones), edge cases, Tablet & Kiosk Behaviour, Android / iPad Parity Notes, Contract Impact, Security & Privacy Considerations, Out of Scope.
   - **plan:** the lane's section (technical decisions, the files and components it names, contract and lever changes, telemetry and analytics, Validation) and the decisions every lane shares.
   - **tasks:** every task of the lane with its ID, block, file paths and Skills & Gates block, whatever its checkbox says.
   - **`data-model.md`, `contracts/`**, when present; **`design.md`** for UI lanes (tokens, strings, test ids).
   - **Rules:** the profile's `## Quality gates` and the `## Rule sources` that match the files in scope ([repo profile](../speckit-specify/SKILL.md#repo-profile-shared-with-the-later-spec-kit-skills)); hub constitution [§4](../../../constitution/hub/hub-constitution.md#4-repository-boundary), [§7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security), [§9](../../../constitution/hub/hub-constitution.md#9-api-compatibility-and-client-impact), [§10](../../../constitution/hub/hub-constitution.md#10-security-and-privacy-rules), and for UI lanes [§12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules) with the [tablet guidelines §3](../../../docs/engineering/tablet-guidelines.md#3-checklist-for-any-ui-visible-change).

## Step 2 — Build the intent inventory

- One stable key per obligation: `FR-003`, `SC-002`, `US1/AC2`, `plan: <decision>`, `T014`, `rule: <profile gate n or §>`.
- **Code scope:** the lane's folders only (`repos.<name>.lanes`; Mockoon: `kioskScope`): the files the plan and tasks name, plus what a search for each requirement's concepts finds there. Use the repo's graphify graph first when it has one ([`CLAUDE.md`](../../../CLAUDE.md#code-exploration)). Don't audit the whole app or the other UI lane.
- Apply the focus argument, if any, by narrowing the inventory, and say so in the report.

## Step 3 — Assess the code and grade each gap

Read the code in scope and record a finding only where there is a gap:

| Gap type | Meaning |
|---|---|
| `missing` | The required work isn't in the code at all |
| `partial` | It exists but doesn't fully meet the requirement, scenario or plan decision (e.g. the error state is handled but the empty state isn't) |
| `contradicts` | The code conflicts with the spec, the plan, `design.md`, a profile quality gate or a hub rule (e.g. a hardcoded timeout instead of the session `policy`, a fixed landscape frame) |
| `unrequested` | The code does something nobody asked for. Surfaced for awareness only; never deleted here |

- **Check every task,** ticked or not, and for a fix applied over an earlier task, check the resulting behaviour.
- **Severity:**
  - **CRITICAL:** breaks a profile quality gate or a hub constitution rule (hub references, never-log list, generated services hand-edited, tablet rules); or a `missing`/`contradicts` gap that blocks a P1 story.
  - **HIGH:** `missing` or `partial` on a core requirement or acceptance scenario.
  - **MEDIUM:** `partial` on a secondary requirement; `unrequested` work with unclear reason.
  - **LOW:** polish; low-risk `unrequested` work.
- **Evidence:** each finding cites the file (and the area or lines) it is based on. Never report a gap you didn't see in the code, and never report one as fixed without reading it.
- **Out of reach for reading:** behaviour only a tablet can show (layout in landscape and portrait, keyboard, idle timers on the device, scanner, animation) is not a gap here. Note it for `/speckit-smoke-tests <lane>`. Android vs iPad parity is not judged here (one lane per run): it is `/speckit-finish`'s `parity-reviewer`.

## Step 4 — Report the findings (nothing written yet)

```markdown
## Convergence Findings — ADO-<id> · <lane>

| ID | Gap type | Severity | Source | Evidence | Remaining work |
|---|---|---|---|---|---|
| F1 | partial | HIGH | US2/AC3 | `<file>`: no empty state | Add the empty state |

Checked: <n> requirements and scenarios · <n> plan decisions · <n> tasks · <n> rules
Findings: missing <n> · partial <n> · contradicts <n> · unrequested <n> — CRITICAL <n> · HIGH <n> · MEDIUM <n> · LOW <n>
```

- **No findings:** report **"Converged — the <lane> code satisfies the spec, plan and tasks."** with the counts. Append one line to `tasks.md`'s Approval Notes, `<date> — converge <lane>: converged at <short sha>` (`git -C <path> rev-parse --short HEAD`), so `/speckit-finish` can show it; change nothing else. Next step: `/speckit-smoke-tests <lane>`.
- **Findings:** ask "Append <count> tasks to tasks.md as Convergence <n> — <lane>? (yes/no)". `tasks.md` has passed gate 2, so the user decides. On "no", stop; the findings stay in the chat.

## Step 5 — Append the Convergence section (after "yes")

The only write besides the "converged" line. Append to the **end** of `tasks.md`:

1. `## Convergence <n> — <lane> (<date>)`, where n is 1 for the first Convergence section and one more than the last otherwise. An earlier Convergence section stays as is.
2. One task per finding, CRITICAL and HIGH first, continuing from the highest task ID, in the same format as `/speckit-tasks`:

   ```markdown
   - [ ] T043 [android] [US2] Add the empty state per US2/AC3 (partial) — <exact file path>
   ```

   - The exact file path, and the impact snippet (or `Generated by` line) under every code-touching task.
   - A task a repo skill covers names that skill, as in the Skills & Gates block.
   - Follow the profile's `## Test policy`: a gap in tests becomes a test task.
   - `unrequested` becomes "Review <what> in <file>: justify it in the spec or remove it", never a silent deletion.
3. Append to the Approval Notes: `<date> — converge <lane>: Convergence <n> added, <count> tasks at <short sha> (approved in chat)`.

Never rewrite, renumber, reorder or delete existing tasks, and never touch the spec, the plan or the code.

## Step 6 — Next step

- Tasks appended: `/speckit-implement <lane> <first new task ID>` to finish them. Then run this skill again; it should find fewer gaps, or none.
- A finding that needs the spec or plan changed (the code is right and the spec is wrong, or new scope): say so instead of adding a task. Spec → `/speckit-clarify`; plan → `/speckit-plan`; new scope → its own work item.
- A finding in another lane (e.g. a Swift call site broken by `shared`): name it and point to that lane's run; never add it to this lane.
- Converged: `/speckit-smoke-tests <lane>`.

## Step 7 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Read-only on the product repos. Writes only to `tasks.md`: one Approval Notes line per run, and the Convergence section only after the user says yes.
- Never fabricates a gap or a pass; every finding cites the code.
- One work item, one lane run, one repo per run. Never commits or pushes.

## Differences from empower-hub's skill

| empower-hub | Here | Why |
|---|---|---|
| One stack repo per work item | One lane run; code scope = the lane's folders | One KMP repo with lanes ([§11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy)) |
| Stack constitution + style guide | Profile quality gates and rule sources, `design.md`, hub §4, §7, §9, §10, §12 and the tablet guidelines | No stack constitution for `kmp` or `mockoon`; tablet-only product |
| Approval Notes line `converge:` | `converge <lane>:` | `/speckit-finish` checks convergence per lane |
| Device-only behaviour left to smoke tests | Same, plus Android vs iPad parity left to `/speckit-finish` | Parity needs both lanes |
