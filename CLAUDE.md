# CLAUDE.md — VMS Kiosk Hub

Orchestration hub for the **VMS Kiosk (CheckPoint)** app: a Kotlin Multiplatform app that runs **only on tablets**
(Android tablets and iPad, landscape first). The hub holds **no product code**. It turns an Azure DevOps work item
into a spec, a per-lane plan, tasks, an implementation, tablet evidence, a review and a draft PR. It follows the
organization of `empower-hub`, adapted to one repo with lanes.

```
kiosk-hub/                     # you are here (not a git repository)
├── VMS.Kiosk.Mobile/          # KMP monorepo (GitHub): shared/ + composeApp/ (Android) + iosApp/ (iPad) + wrapper/ (legacy)
└── ../empower-hub/repo/Mockoon/    # shared Mockoon clone; the kiosk touches only its kiosk files
```

**`workspace.config.json`** is the only source for repo paths, lanes, profiles, integration branches and protected
branches. Never hardcode `../<repo>`. Check a repo is present with `ls <path>` before saying anything about it.

Read `constitution/hub/hub-constitution.md` (rules) and `constitution/hub/hub-engineering-principles.md` (the why)
before substantive work. Check `constitution/hub/adr/` for decisions that already bind the area you touch.

**Lean Artifact Policy**: this hub is lean by default. Ask before creating or updating more than 2 files unless the
user explicitly requested a broad update. See `constitution/hub/hub-lean-artifact-policy.md`. Current decisions at a
glance: `constitution/hub/hub-current-decisions.md`.

**Hub Release Notes**: whenever a hub command, agent, skill, hook, workflow or major capability is created, add a
row to `CHANGELOG.md` in the same change (Date, Functionality, Created By, Documentation link) and regenerate
`.ai/symbols.yaml`. Skip typo or wording-only edits.

## What is different from empower-hub

- **One repo, lanes instead of stacks.** Android and iOS live in the same repo. The unit of isolation is the
  **lane**: `shared` (`shared/`), `android` (`composeApp/`), `ios` (`iosApp/`), `mockoon` (kiosk Mockoon files) and
  `wrapper` (legacy WebView app, out of scope unless the work item names it). One work item spans several lanes;
  plans and tasks split by lane; order is almost always `mockoon` → `shared` → `android` and `ios`.
- **Integration branch is `native`, not `master`.** `master` ships the legacy wrapper. Work branches
  (`feature/ADO-<id>-<slug>`, `bugfix/ADO-<id>-<slug>`) start from `origin/native`; PRs target `native` on GitHub,
  linked with `AB#<id>`. Never `git checkout native`.
- **The hub is not a git repository.** Skills locate the work item from the app repo's branch (or an explicit
  `#<id>`); there is no hub branch and no hub commit.
- **Tablet only.** Every UI change is judged against `docs/engineering/tablet-guidelines.md`: landscape first,
  landscape only (ADR-0002), no phone layouts, side-by-side Android + iPad evidence in landscape.
- **The repo is the source of truth for code facts.** `VMS.Kiosk.Mobile/AGENTS.md`, `.claude/architecture.md`,
  `docs/design-system.md`, `docs/plans/kiosk-native-rewrite/` win over anything in this hub. The hub links to them;
  it never copies them. Map and known drift: `docs/engineering/sources-of-truth.md`.
- **Repo hooks don't fire from a hub session.** The hub re-applies the repo's secret/`project.pbxproj` deny rules
  and forwards the repo's own hooks (`.claude/hooks/run-repo-hooks.sh`). Repo skills (`create-feature-screen`,
  `add-api-call`, `generate-previews`, `pre-flight-check`, `create-pr`) surface while working under the repo path:
  use them instead of hand-coding.
- **Web kiosk precedent.** The shipping kiosk is the VMS.Ui web module, documented in `dti-vms-ace` (read-only).
  Before specifying a flow, read `docs/product/web-kiosk-reference.md` and search `dti-vms-ace/specs/**/*kiosk*` (path: `workspace.config.json` → `references`).

## Workspace Rules

- **Hard rules** (full text: `constitution/hub/hub-constitution.md` §4–§5): no product code in the hub; no commit,
  push, PR, deploy or `git checkout native` as a side effect of a workflow step; no changes to CI/CD, signing,
  secrets, `project.pbxproj` or release config; never read `shared/secrets/*.properties`, `google-services.json`,
  `GoogleService-Info.plist` or keystores; hub artifacts in English; unknowns go to Open Questions, never guessed;
  product code never references the hub.
- **No multi-lane edits without a plan.** Run `/orchestrate-feature` before touching more than one lane for the
  same piece of work. One UI lane per session (enforced by a hook).

## Feature Workflow

**Fast path:** `/orchestrate-pbi #<id>` runs steps 2–5, pausing at the plan and tasks gates, and asks before
handing off to implementation. With no work item yet, draft one with `po-functional-documentation` and create it
with `po-work-item-publish` first.

1. `/orchestrate-feature` — lane impact analysis (read-only)
2. `/speckit-specify #<id>` — fetch the work item (Azure DevOps MCP), create the branch in the app repo (and Mockoon
   when the `mockoon` lane is in scope), write `pbi.md` + `spec.md` under `specs/pbis/<sprint>/ADO-<id>-<slug>/`
   (bugs: `specs/bugs/<sprint>/…`; `<sprint>` from the work item's iteration, e.g. `PI17-S1`)
3. `/speckit-clarify` — resolve ambiguity (offers `/grill-me`)
4. `/speckit-plan` — per-lane plan; runs `/speckit-design` (Figma → `design.md` + baselines) for UI lanes
   - `/speckit-checklist` (optional)
        ⏸ **Gate 1** — approve `plan.md`
5. `/speckit-tasks` — per-lane tasks
   - `/speckit-analyze` (recommended)
        ⏸ **Gate 2** — approve `tasks.md`
6. `/speckit-implement <lane>` — one UI lane per session (`shared` may go with the first UI lane); the user commits
   - `/speckit-converge <lane>` (recommended)
7. `/speckit-smoke-tests <lane>` — tablet evidence in landscape, design-sensor; `/speckit-addition` for fixes
8. `/speckit-finish [app|mockoon]` — work item alignment, pre-flight, code review, tablet & parity, QA → `finish.md`
        ⏸ **Gate 3** — `Ready for PR` for that repo
9. `/speckit-pull-request [app|mockoon]` — draft PR (`--base native`) after confirmation

Everything repo-specific comes from `constitution/<stack>/<stack>-speckit-profile.md` (`kmp`, `mockoon`). The three
gates are the hub's only formal human gates (constitution §6). Small, single-lane fix with no new acceptance
criteria: `/quick-fix "<problem>" [lane]`. Health check: `/validate-workspace`.

## Sources of Truth

Before any non-trivial analysis or change, read what's relevant:

- `docs/product/README.md` — what each feature does in the native code today (status, gaps, cross-feature findings);
  `docs/product/features/<slug>.md` before changing a feature
- `docs/product/product-overview.md` — what CheckPoint is and the business rules per journey. Read it before
  specifying any flow
- `docs/product/web-kiosk-reference.md` — rules the web kiosk already settled, WRK 2.0, debts not to copy
- `docs/product/design-reference.md` — Figma Kiosk 2.0 screens, flows, designer annotations
- `docs/engineering/tablet-guidelines.md` — **mandatory** before UI changes
- `docs/engineering/sources-of-truth.md` — where each repo fact lives, and known drift
- `docs/translations/` — one translation workbook per feature (`kiosk-translation`)
- `README.md` — practical walkthrough of skills, agents and hooks

**ADO areas:** native app work lives in `ISN\Ninja Storm` (Epic 429005), not `ISN\VMS` (web kiosk). See
`workspace.config.json` → `azureDevOps.streams`.

## Code Exploration

The native code is on `origin/native`; when the checkout is on another branch, read it with
`git -C VMS.Kiosk.Mobile show origin/native:<path>`. Before grepping the app repo or the hub docs, query the **kiosk
graph**: one graphify graph of the hub docs and the app repo (code, Markdown, Gherkin, Android/iOS strings), built
with no LLM at `graphify-out/graph.json`, also reachable as `VMS.Kiosk.Mobile/graphify-out/graph.json`, and refreshed
in the background at session start. Use `graphify query "<symbol or heading>"`, `graphify explain "<Symbol>"` or
`graphify path "A" "B"`, then read only the lines it points to. It reflects the checked-out branch, so confirm
native facts on `origin/native`. **Enforced:** the `graphify-first.py` hook denies the first grep / rg / find / Grep / Glob on
`VMS.Kiosk.Mobile` of each request (and of each subagent) until a `graphify query|explain|path` has run; hub
artifacts, logs and the scratchpad are not gated. The graph refreshes in the background at session start and at the
end of every turn (`kiosk-graph-refresh.sh`, only when something changed). Details: `kiosk-graph` skill. A hub session does not load the MCP servers
the repo registers (Serena, `isn-agent-bridge`); they are not registered here by design (constitution §8).

## Available Agents

See `.claude/agents/agents.md`. The one to know first: **kiosk-impact-analyzer**, behind `/orchestrate-feature`.

## Layout

| Path | Purpose |
|---|---|
| `constitution/hub/` | Hub constitution, engineering principles, decisions ledger, lean artifact policy, ADRs (`adr/`) |
| `constitution/<stack>/` | Per-repo Spec Kit profile: `kmp/` (VMS.Kiosk.Mobile lanes), `mockoon/` (kiosk scope) |
| `docs/product/` | What the product is and does: feature index (`README.md`) + `features/`, product overview, web kiosk reference, design reference + `figma/` |
| `docs/engineering/` | How it's built and checked: tablet guidelines, sources of truth (incl. drift table) |
| `docs/translations/` | Translation workbooks, one `.xlsx` per feature + `_overview.xlsx` |
| `docs/po/` | PO drafts before a work item exists (`<feature-slug>/`), created on first use of `po-functional-documentation` |
| `specs/pbis/`, `specs/bugs/` | One folder per sprint (`PI17-S1`, `backlog`; created when its first work item is started), holding one folder per work item: `ADO-<id>-<slug>/description/` (`pbi.md`, `spec.md`) and `refinement/` (plan through `finish.md`); `technical-refinement/`, `bugs/drafts/` |
| `CHANGELOG.md` | Hub release notes |
| `.ai/` | LLM navigation index (`repo.yaml`, `symbols.yaml`) |
| `.claude/skills/` | Every slash command (the `speckit-*` flow, orchestration, utilities) and the method, lane and device skills; skill-owned scripts live in `<skill>/scripts/`. There is no `.claude/commands/` |
| `.claude/agents/` | Read-only analysis and review lenses (`*.agent.md`, catalog `agents.md`) |
| `.claude/hooks/` | lane lock, repo-hook forwarding, upstream check, kiosk graph refresh and graph-first gate, token usage log |
