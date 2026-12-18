---
name: speckit-checklist
description: Write a requirement-quality checklist ("unit tests for English") for one VMS Kiosk work item — checks that the spec and plan are complete, clear, consistent and measurable for a domain such as tablet layout, kiosk idle, visitor data, Android/iPad parity, accessibility or the contract, not that the code works. Writes refinement/checklists/<domain>.md; /speckit-implement stops on unchecked items. User-invoked; run after /speckit-plan, ideally before approving it.
argument-hint: "[focus, e.g. tablet, kiosk-idle, visitor-data, parity, accessibility, contract]"
disable-model-invocation: true
---

# speckit-checklist

Ported from empower-hub's `speckit-checklist` (itself from `MyIsn.iOS`, spec-kit 0.5.0), with kiosk domains. New in the kiosk hub: there was no former kiosk command.

**A checklist tests the requirements, not the implementation.**
- Wrong: "Verify the inactivity modal appears".
- Right: "Is it specified which session `policy` timer starts the inactivity warning, and what counts as activity? [Clarity, Spec §Tablet & Kiosk Behaviour]".

If the spec is code written in English, the checklist is its unit-test suite.

**The reviewer owns the boxes.** `[x]` means a reviewer judged that the requirement meets the criterion. It never means the work is done. This skill writes every item unchecked and never ticks one. An agent evaluates items only when the reviewer asks it to. The one exception in `checklists/` is `requirements.md`, the spec-quality checklist that `/speckit-specify` writes and ticks and `/speckit-clarify` re-ticks; this skill never touches it.

**Best run before approving `plan.md`**, so the reviewer approves the plan with the checklist in hand. Run after approval, a gap it surfaces sends the plan back to Pending.

## Step 1 — Locate and load

1. Locate the work item and its lanes as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills).
2. **Refuse** if `<refinementDir>/plan.md` is missing; point to `/speckit-plan`.
3. Load only what you need: `spec.md`, `plan.md`, and `design.md`, `tasks.md`, `quickstart.md` and `contracts/` when present.

## Step 2 — Clarify intent (at most 3 questions, then up to 2 follow-ups)

1. Read the signals in the argument, the spec and the plan (lanes in scope, sections filled), and group them into at most 4 focus areas.
2. Ask only what changes the checklist, with `AskUserQuestion` and a recommended option first. Typical questions:
   - Focus area (domains below).
   - Depth: lightweight pre-review or formal gate.
   - Audience: author, reviewer or QA.
   - Explicit exclusions.
3. Ask at most 2 follow-ups, only when two or more scenario classes remain unclear. Never more than 5 questions in total.
4. **Defaults** when the user doesn't answer:
   - Depth: Standard.
   - Audience: Reviewer.
   - Focus: the top 2 areas.

**Kiosk domains** (file name → what the requirements must pin down):

| Domain | Requirements to check |
|---|---|
| `tablet` | Landscape and portrait for every screen in scope, keyboard in both orientations, touch targets, multi-window ([hub constitution §12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules), [`docs/engineering/tablet-guidelines.md`](../../../docs/engineering/tablet-guidelines.md)) |
| `kiosk-idle` | Which session `policy` timer applies, what counts as activity, behaviour of modals, courses and late responses ([ADR-0001](../../../constitution/hub/adr/hub-adr-0001-kiosk-timers-from-session-policy.md)) |
| `visitor-data` | What is cleared on completion, cancel and timeout; what an unattended tablet may show; nothing visitor-specific logged or cached ([hub constitution §10](../../../constitution/hub/hub-constitution.md#10-security-and-privacy-rules)) |
| `parity` | What must be identical on Android and iPad, and which differences are accepted platform conventions |
| `accessibility` | Screen reader labels, large text, focus order, contrast for new controls |
| `contract` | Additive vs breaking, consumers, installed builds, levers for every state ([hub constitution §9](../../../constitution/hub/hub-constitution.md#9-api-compatibility-and-client-impact)) |
| `security` | Session and heartbeat, `X-ISN-Account`, camera/scanner, deep links, DevOptions out of release (`security-review`) |
| `copy` | Every new visitor-facing string listed with its source and ready for translation (`kiosk-translation`) |
| `states` | Loading, empty, offline, call failure, 401/403, permission denied for every screen in scope |

## Step 3 — Write `<refinementDir>/checklists/<domain>.md`

Name the file after the focus, e.g. `tablet.md`, `kiosk-idle.md`, `visitor-data.md`, `parity.md`.

- **New file:** IDs start at `CHK001`.
- **Existing file:** append, continuing the numbering. Never delete or rewrite existing items.

```markdown
# <Domain> Checklist: ADO-<id> <title>

**Purpose**: <what this checklist validates> · **Created**: <date> · **Spec**: ../../<descriptionDir>/spec.md
**Depth**: <…> · **Audience**: <…>
**Ownership**: reviewer-owned. `[x]` = the reviewer judged the requirement good enough, not "work done". `/speckit-implement` only reads the boxes.

## <Category>
- [ ] CHK001 <question about the requirement> [<Dimension>, Spec §<FR/SC/section>]
```

**Categories:**
- Requirement Completeness
- Clarity
- Consistency
- Acceptance Criteria Quality
- Scenario Coverage
- Edge Case Coverage
- Non-Functional Requirements
- Dependencies & Assumptions
- Ambiguities & Conflicts

**Item rules:**
- **Shape.** Each item is a question about what is written, missing, ambiguous or conflicting. Tag it with the quality dimension and a reference (`Spec §…`, `Plan §…`, `Design §…`), or with `[Gap]`, `[Ambiguity]`, `[Conflict]`, `[Assumption]`.
- **Traceability.** At least 80% of items carry a reference.
- **Size.** Soft cap of 40 items. Merge more than 5 low-impact edge cases into one item.
- **Forbidden.** Items that test behaviour: "Verify…", "Test…", "Confirm…", "Check that it renders/loads/taps", and anything naming frameworks, APIs or classes.

**Kiosk examples:**
- "Is the portrait layout specified for every screen in scope, given Figma has only landscape frames? [Gap, Spec §Tablet & Kiosk Behaviour]"
- "Is it defined what the next visitor sees if the previous one walks away mid-flow? [Coverage, Spec §Tablet & Kiosk Behaviour]"
- "Does every timer in the spec cite the session `policy` instead of a number? [Clarity]"
- "Are the accepted Android / iPad differences listed, and is everything else required to match? [Consistency, Spec §Android / iPad Parity Notes]"
- "Is behaviour defined for an installed kiosk build that receives the old response shape? [Gap, Plan §Contract & Mock]"
- "Is the outcome after the camera permission is denied specified? [Edge Case]"
- "Is every new visitor-facing string quoted with its source? [Completeness]"

## Step 4 — Report

- The file path, item count, and whether it was created or appended.
- The focus areas, depth and audience.
- Next steps:
  1. Work through the unchecked items by editing the spec or plan; `/speckit-clarify` helps.
  2. Approve `plan.md` (gate 1), if it isn't yet.
  3. `/speckit-tasks`.
- `/speckit-implement` stops while any checklist has unchecked items, unless the user explicitly proceeds.

## Step 5 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Writes only under `<refinementDir>/checklists/`. Never edits the spec, plan or code.
- Every generated item is `[ ]`. Never ticks a box, unless the reviewer explicitly asks for help evaluating items.
- Never invents requirements; an item points at what is or isn't written. Artifacts in English.
