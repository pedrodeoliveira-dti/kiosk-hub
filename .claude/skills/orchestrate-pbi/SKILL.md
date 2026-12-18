---
name: orchestrate-pbi
description: Fast path for one Azure DevOps work item of the VMS Kiosk — runs the Spec Kit skills in order (specify → clarify → plan, with /speckit-design for UI lanes → tasks → analyze), checks the kiosk context the spec must draw on (product overview, repo Gherkin and screen map, web kiosk precedent, other ISN apps), stops at every pause and formal gate, then hands off implementation lane by lane only after explicit confirmation.
argument-hint: "#<work-item-id>"
disable-model-invocation: true
---

# orchestrate-pbi

Single entry point for "take this kiosk work item and get it ready to implement." It chains the `speckit-*` skills so the user doesn't have to type each one, and adds the kiosk context checks a spec has to draw on.

**Chaining never skips a pause or a gate.** Each skill's own confirmations still apply, and the two formal gates below stop the chain ([hub constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)).

**How each step runs.** The `speckit-*` skills are user-invoked only, so for each step read `.claude/skills/<skill>/SKILL.md` and follow it exactly, as if the user had typed the command. Before each step, tell the user which skill you're running.

## Step 1 — Work item and workspace

- Take the ID from the argument: `#<id>`, a bare number, or a `dev.azure.com/…/_workitems/edit/<id>` URL (extract `<id>`). Ask if it's missing. Exactly one work item per run. It covers every lane it touches (`mockoon`, `shared`, `android`, `ios`; `wrapper` only if the work item names it), so there is no second run per platform.
- Read `workspace.config.json` and `ls` each repo path. A missing repo is reported, never described ([hub constitution §2](../../../constitution/hub/hub-constitution.md#2-repository-scope)); a missing Mockoon blocks only a work item with the `mockoon` lane.
- `/speckit-specify` fetches through the hub's `azure-devops` MCP server ([hub constitution §8](../../../constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries)). `/validate-workspace` reports whether it is connected.

## Step 2 — Specify

Follow [`speckit-specify`](../speckit-specify/SKILL.md) with `#<id>`. It:

- fetches the work item, its comments, history and related items through the Azure DevOps MCP, read-only;
- refuses a Feature or Epic (too large for one spec). Show the children it fetched (id, type, title, state) so the user can pick one, then restart with that child's `#<id>`;
- classifies the type and the lanes in scope (the spec's `## Scope` table), asking when unsure;
- pauses for **Continue / Review / Cancel**;
- creates the branch `feature/` or `bugfix/ADO-<id>-<slug>` in each repo involved (VMS.Kiosk.Mobile from `origin/native`; Mockoon from `origin/master` when the `mockoon` lane is in scope), then archives the work item verbatim in `description/pbi.md` and writes `description/spec.md` and the quality checklist.

If an `/orchestrate-feature` Impact Matrix for this change exists in the conversation, hand it to the skill as the lane source.

Stop if the user cancels or the skill refuses. If it refuses because the branch or the work item folder already exists, the work item was started before: show which artifacts exist (`spec.md`, `plan.md`, `tasks.md` and their approval status) and offer to resume at the first one that is missing or not approved.

## Step 3 — Kiosk context check

`speckit-specify` gathers the kiosk context before it writes the spec ([its Step 7](../speckit-specify/SKILL.md#step-7--gather-context-read-only-before-writing-the-spec)). Before clarifying, check that the spec drew on each of these, and read any it skipped:

| Source | The spec should show |
|---|---|
| `docs/product/product-overview.md` | The business rules of the journey involved and the Feature number cited there |
| `docs/product/features/<slug>.md` | What the native app does today, when the work changes an existing feature |
| The repo's `acceptance/*.feature` and `screen-map/` (on `origin/native`) | Reused scenarios, cited by file and name, not rewritten |
| `docs/product/web-kiosk-reference.md` and `dti-vms-ace` (read-only) | Web kiosk rules reused with their PBI id: many kiosk work items are web PBIs whose rules the native app inherits. ace not available → the spec says so |
| Other ISN apps ([`product-context`](../product-context/SKILL.md)) | If the item touches QuickCheck status, requirement types or the ISN ID barcode, a note that another ISN app may need a matching work item ([hub constitution §9](../../../constitution/hub/hub-constitution.md#9-api-compatibility-and-client-impact)) |

Carry what's missing into Step 4 as questions or sourced facts, never as silent spec edits.

## Step 4 — Clarify (always)

Follow [`speckit-clarify`](../speckit-clarify/SKILL.md) on every work item. `speckit-specify` already asked about its own `[NEEDS CLARIFICATION]` markers; clarify's scan covers the risk areas it doesn't (tablet and kiosk behaviour, parity, contract and levers, sensitive flows), plus the gaps from Step 3. When nothing is worth asking, it ends in a few lines. A `/grill-me` session, when offered, is the user's choice.

## Step 5 — Plan, optional checklist → **Gate 1**

1. Follow [`speckit-plan`](../speckit-plan/SKILL.md). When a UI lane (`android`, `ios`) is in scope it runs [`speckit-design`](../speckit-design/SKILL.md) first (Figma → `refinement/design.md` + baselines).
2. Offer [`speckit-checklist`](../speckit-checklist/SKILL.md) (optional) **now, before approval**, so the plan is approved with it in hand; run it only if the user wants it.

**Stop.** `plan.md` is `Pending`. Ask the user to approve it or request changes. Continue only once it's `Approved`, or after an explicit override, which `speckit-tasks` records in Approval Notes.

## Step 6 — Tasks and analysis → **Gate 2**

1. Follow [`speckit-tasks`](../speckit-tasks/SKILL.md).
2. Follow [`speckit-analyze`](../speckit-analyze/SKILL.md) (read-only). If it reports CRITICAL findings, show them and let the user decide which skill fixes them.

**Stop.** `tasks.md` is `Pending`. Ask the user to approve it.

## Step 7 — Hand-off to implementation

**Stop and ask** for explicit confirmation before implementing. This is the first step that touches product code; don't skip the pause even if the original request sounded like "do it end to end".

Suggest the lane order from the approved plan, for example:

```
/speckit-implement mockoon           # only when the contract or a lever changes
/speckit-implement shared+android    # this session
/speckit-implement ios               # a parallel session, on the same hub and the same app branch
```

One UI lane per session ([hub constitution §11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy); the lane hook enforces it). On "yes", follow [`speckit-implement`](../speckit-implement/SKILL.md) for the lane the user picks. It stops after every phase, prints a commit message with `commit-message`, and the user commits. Afterwards the next steps are the user's, one at a time:

- `/speckit-converge <lane>` (recommended), then `/speckit-implement <lane>` on any Convergence phase it adds;
- `/speckit-smoke-tests <lane>`, with `/speckit-addition <lane>` for the fixes it finds;
- `/speckit-finish [app|mockoon]` (gate 3, per repo);
- `/speckit-pull-request [app|mockoon]`.

The work item's hub files (spec, plan, tasks and later evidence) live on the hub branch `/speckit-specify` created, with the same name as the app branch. Each `speckit-*` skill it runs ends by asking whether you want a hub commit message for that run's files ([hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills)), so each artifact can be its own commit; the user commits, and no skill commits or pushes the hub.

## Rules

- Never commit, push, deploy or create a PR from this skill; never `git checkout native`.
- Never skip a skill's own refusal, pause or gate; a refusal stops the chain and is reported as-is.
- Never fabricate a work item field, lane, repo path or answer. An empty description is reported as empty, never padded.
- One work item per run; one UI lane per implementation session.
