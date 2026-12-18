---
name: speckit-analyze
description: Read-only consistency check across one VMS Kiosk work item's spec.md, plan.md, design.md and tasks.md before implementation — duplication, ambiguity, underspecification, profile quality gates and hub rules, requirement and per-lane coverage, design.md coverage of UI tasks, Evidence Matrix coverage and field constraints, with severities. Writes no file. User-invoked; run after /speckit-tasks, before approving tasks.md.
argument-hint: "[optional focus, e.g. android lane]"
disable-model-invocation: true
---

# speckit-analyze

Ported from empower-hub's `speckit-analyze` (itself from `MyIsn.iOS`, spec-kit 0.5.0), with kiosk lane and design passes. New in the kiosk hub: there was no former kiosk command.

**Strictly read-only:** it writes no file. It may offer remediation edits, but applies none without the user's explicit approval. Changing a rule is never done here: use `/speckit-constitution` (hub rules and profiles) or the repo's own process.

## Step 1 — Locate and load

1. Locate the work item and its lanes as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills); resolve each lane's profile as in the [lane argument](../speckit-specify/SKILL.md#lane-argument-shared-with-the-later-spec-kit-skills).
2. **Abort** if `spec.md`, `plan.md` or `tasks.md` is missing, naming the skill that creates it.
3. Load only what you need:
   - **spec:** Scope table, user stories (reused and new scenarios), FR/SC, edge cases, Tablet & Kiosk Behaviour, Contract Impact, Parity Notes, Clarifications, Open Questions.
   - **plan:** Technical Context, Rules Check, Branches, lane sections, Contract & Mock, Order, Risks.
   - **design.md** (UI lanes): Extraction Scope, §2 tokens, §4 states, §7 strings, §8 test ids, §9 navigation.
   - **tasks:** IDs, lane sections, lane and story tags, `[P]`, file paths, the Skills & Gates block.
   - **quickstart.md:** its Evidence Matrix, when present.
   - **data-model.md:** entities and constrained fields, when present.
   - **profiles** of every lane in scope: `## Quality gates`, `## Repo skills`, `## Test policy`, `## Architecture and layer order`.
   - **hub rules:** [hub constitution](../../../constitution/hub/hub-constitution.md) §4, §5, §7, §9, §10, §11, §12.

## Step 2 — Build internal models

1. **Requirements inventory**, keyed by FR/SC. Include only SCs that need buildable work, not post-launch KPIs.
2. **Story inventory.**
3. **Lane inventory:** the lanes in the spec's Scope, the plan's lane sections and the tasks' lane sections.
4. **Task → requirement map**, by explicit reference or by keyword.
5. **Rule set:** each lane profile's quality gates and the hub rules above.

## Step 3 — Detection passes (at most 50 findings; summarize the overflow)

| Pass | Looks for |
|---|---|
| A. Duplication | Near-duplicate requirements or tasks; a new scenario that rewrites one the spec cites as reused |
| B. Ambiguity | Vague adjectives without a measure (fast, clear, intuitive); leftover placeholders (TODO, ???, `<…>`); a timer or limit given as a number instead of the session `policy` |
| C. Underspecification | Requirements without a measurable outcome, stories without acceptance scenarios, tasks naming files or components the plan never mentions |
| D. Rule alignment | Plan or tasks that break a lane profile's quality gate or a hub rule; a task that hand-writes something a repo skill covers; tests not before the code they cover; a task that writes in both `android` and `ios`; a task in `wrapper` the spec doesn't name; a breaking contract, dependency or owned-seam change with no confirmation in Approval Notes |
| E. Coverage gaps | Requirements with no task, tasks with no requirement, buildable SCs not reflected in tasks |
| F. Inconsistency | Terminology drift; entities in the plan but not the spec; ordering contradictions (a UI task before the shared ViewModel or service it needs, `<Screen>TestTags` after a UI task, `shared` after a UI lane); a contract change with no `mockoon` lane or lever |
| G. Evidence coverage | High-risk scenarios with no Evidence Matrix row; automated rows with no task; manual rows not left for `/speckit-smoke-tests` |
| H. Field constraints | Only when `data-model.md` exists. Constrained fields (length, required, allowed values, validation, type-carried) with no task citing `data-model.md` `Entity.field`; citations to a field that doesn't exist; task text that contradicts the field's definition |
| I. Lane coverage | A lane in the spec's Scope with no plan section or no tasks, or the reverse; a lane without its validation task; a UI lane without its closing tasks (design-sensor, tablet previews in landscape + portrait, tablet screenshots on both platforms, keyboard and idle check) |
| J. Design coverage | Only for UI lanes. `design.md` missing; a UI task citing no `design.md` section; a §8 test id with no `<Screen>TestTags` task; a §7 string with no strings task on Android or on iOS; a §4 state no task implements |

## Step 4 — Severity

| Severity | When |
|---|---|
| **CRITICAL** | Breaks a profile quality gate or a hub constitution rule; a core artifact is missing; a requirement with zero coverage blocks baseline functionality; a lane in scope with no tasks; a task that writes in both UI lanes |
| **HIGH** | Duplicate or conflicting requirement; ambiguous security or visitor-data attribute; untestable acceptance scenario; high-risk scenario with no evidence; a UI lane missing `design.md` or its closing tasks; a lane without its validation task; a constrained field with no citation, an unresolved citation, or task text that contradicts `data-model.md` |
| **MEDIUM** | Terminology drift; missing non-functional task coverage; underspecified edge case; a UI task without a `design.md` citation |
| **LOW** | Wording or style; minor redundancy |

## Step 5 — Report (chat only)

```markdown
## Specification Analysis Report — ADO-<id>

| ID | Category | Severity | Location(s) | Summary | Recommendation |
|---|---|---|---|---|---|

**Coverage**: | Requirement | Has task? | Task IDs | Notes |
**Lane coverage**: | Lane | Spec Scope | Plan section | Tasks | Validation task | UI closing tasks |
**Rule alignment issues**: …
**Unmapped tasks**: …
**Field coverage** (only with `data-model.md`): | Entity.field | Constraint | Citing tasks |
**Metrics**: requirements, tasks, coverage %, lanes covered, ambiguities, duplications, critical issues
```

- Finding IDs are stable and start with the category letter (`A1`, `D3`, `I2`…).
- A clean run still reports the coverage numbers.

## Step 6 — Next actions

- **CRITICAL findings:** resolve them before `/speckit-implement`.
  - The spec → `/speckit-clarify` or a direct edit.
  - The plan → `/speckit-plan`, which updates it in place.
  - The design → `/speckit-design`.
  - The tasks → `/speckit-tasks` (update in place) or a direct edit.
  - An approved artifact that changes materially goes back to `Pending`.
- **Lower severities only:** the user may proceed. Suggest the improvements.
- **Last:** ask "Suggest concrete remediation edits for the top N issues?" Never apply them automatically.

## Step 7 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Never fabricates a finding; every finding cites the exact location. Deterministic: rerunning on the same files gives the same IDs and counts.
