---
name: technical-refinement
description: Refine a native CheckPoint (VMS Kiosk) PBI — validate it, ground it in the real KMP code per lane (mockoon / shared / android / ios), and draft a starting-direction description for its Development task(s) in Azure DevOps, written only after explicit per-item approval. Use for "refine PBI 429020", "technical refinement", "fill the dev task for this PBI", "seed the tasks for this kiosk PBI".
---

# technical-refinement

A light starting direction for whoever picks up the task — not a spec (that's `/orchestrate-pbi` → `/speckit.*`).
Uses the `az` CLI only (constitution §8). Every ADO write needs the user's explicit approval for that item.

## How native kiosk work is structured in ADO (observed 2026-11-26)

- Current: area `ISN\Ninja Storm`, Epic 429005 "CheckPoint Native App" → Feature (e.g. 429008 "CheckPoint App - UI/UX
  Improvements") → `Mobile Engineering PBI` (e.g. 429020 "… : Check- In") → standard child `Task`s:
  **Development**, Code Review, Design Review, Create Test Plan, QA Test. Refinement writes to **Development** only.
- AI Day pattern (`ISN\Mobile Engineering`, PBI 415800): one `Task` per lane pair, titled `[<plan id>] <screen>
  (shared + Android)` and `[<plan id>i] <screen> (iOS)`, tags `ai-day` + group. If the user wants per-lane tasks,
  follow this naming and the body sections below — they are the team's proven shape.

## Step 0 — Auth

`az account show`; if it fails, ask for `az login`.

## Step 1 — Read the PBI

```bash
az boards work-item show --id <id> --org https://dev.azure.com/isnsoftware --expand all -o json
```

Title, type, state, tags, description, acceptance criteria, parent, children (`relations`, `Hierarchy-Forward`).

## Step 2 — Validate

- Description and AC both empty → stop; nothing to refine from.
- Not native-app work (pure web VMS.Ui/VMS.Api, area `ISN\VMS`) → say so; the native hub doesn't refine it.
- Frame the change around its root cause, not the symptom; if grounding can't find the cause, say so.
- Note real ambiguity (copy, timers, contract fields) as questions; don't block on minor gaps.

## Step 3 — Find the target task(s)

Fetch the children in one call:

```bash
az boards query --org https://dev.azure.com/isnsoftware --project ISN -o json --wiql \
 "SELECT [System.Id],[System.Title],[System.WorkItemType],[System.State],[System.Tags],[System.Description] FROM WorkItems WHERE [System.Id] IN (<child ids>)"
```

- A `Task` titled `Development` → the target.
- AI Day-style lane tasks (`(shared + Android)` / `(iOS)`) → one target per task, refined independently.
- No Development task → ask whether to create one (`az boards work-item create --type Task --title Development
  --area <PBI area> --iteration <PBI iteration>` then `az boards work-item relation add --relation-type parent`)
  — only on explicit yes.
- Two candidates for the same role → ask which is live.

## Step 4 — Ground each lane in the real code

Resolve `VMS.Kiosk.Mobile` from `workspace.config.json`. Native code is on `origin/native`; if the checkout is on
`master`, read with `git -C <repo> show origin/native:<path>` and list with `git -C <repo> ls-tree -r --name-only
origin/native <dir>`. If `graphify-out/graph.json` exists, query it first.

Read, in order: `AGENTS.md` (folder scheme, owned seams), `docs/plans/kiosk-native-rewrite/screen-map/` and the matching
`acceptance/*.feature`, then the actual files. Read whole files, not grep lines; follow the data flow from the screen
back to the ViewModel rule or service that controls the behaviour.

| Lane | Where changes land |
|---|---|
| mockoon | `<Mockoon>/specs/VMS-Kiosk/VmsKiosk_v1.yaml`, `mockoon-configs/kiosk/vms-kiosk.json`, `docs/kiosk-levers.md` |
| shared | `shared/src/commonMain/kotlin/com/isn/vms/kiosk/<group>/<screen>/` (State, Action, Effect, ViewModel, rules), services (regenerated, never hand-edited), `navigation/`, commonTest |
| android | `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/<group>/<screen>/`, `strings_<group>_<screen>.xml`, `ui/nav/` |
| ios | `iosApp/iosApp/Screens/<Group>/<Screen>/`, `Resources/Strings/<Group><Screen>.xcstrings`, `Router.swift` |

Also check the web kiosk precedent (`docs/web-kiosk-reference.md`, `dti-vms-ace/specs/**/*kiosk*`) and the Figma
capture (`docs/design-reference.md`) for the screens involved. Never copy one lane's findings into another.

## Step 5 — Draft the body

Use the team's AI Day task shape (plain text sections, English, terse). Delete any section grounding doesn't support.

```markdown
<One or two sentences: what changes and why, per the PBI.>

Lanes: mockoon | shared | android | ios (only those with evidence)

Owns (touch nothing else):
- <real folders/files from Step 4, per lane>

Seams owned by other work (do not edit): <only if grounding found one, e.g. navigation tables, UI kit, services>

Waits on: <predecessor work items, if any>

Read first:
- AGENTS.md and .claude/architecture.md
- docs/plans/kiosk-native-rewrite/screen-map/screens.yaml (<screen> entry), requirements.md (<section>)
- docs/plans/kiosk-native-rewrite/acceptance/<file>.feature
- Mockoon docs/kiosk-levers.md (levers for this screen)
- docs/design-system.md, native-ux.md (UI work)

Repo skills: add-api-call | create-feature-screen | generate-previews (only those that apply)

Risks / open questions:
- <real uncertainty: contract gap, copy, timer, WRK 2.0 shape, parity>

Done criteria: the levers for this screen pass on the Android tablet emulator and the iPad simulator (landscape and
portrait), acceptance scenarios <list> pass, pre-flight green, PR to `native` linked with AB#<id> and evidence.
```

## Step 6 — Confirm

Show every draft, labelled with task id and lane, exactly as it will be written. Each draft needs its own explicit
approval. If the task already has a description, ask before replacing it (offer append instead).

## Step 7 — Write (approved items only)

```bash
az boards work-item update --id <task id> --org https://dev.azure.com/isnsoftware \
  --description "<approved body as HTML or markdown>"
```

Double-check the id/lane pairing before each call. Report the exact error on failure; don't retry silently.

## Step 8 — Archive

After each successful write, create or append `specs/technical-refinement/<task id>-<slug>.md`:

```markdown
# [<task id>] <task title>
- Parent PBI: <id> — <title>
- Lanes: …
- ADO: https://dev.azure.com/isnsoftware/ISN/_workitems/edit/<task id>
- Refined on: <today>

## Code grounding
- <file / symbol found, one per bullet>

## Content written
<verbatim body>
```

Existing file → append a dated section. This step only runs after a real write.

## Rules

- No invented files, endpoints, copy, timers or criteria: remove the bullet instead.
- No ADO write without per-item approval; never touch State, Area, Iteration, assignment or estimates.
- English only.
- Don't run the `speckit.*` pipeline from here; point to `/orchestrate-pbi` if the user wants a full spec.
