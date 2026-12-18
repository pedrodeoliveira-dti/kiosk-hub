# kiosk-hub

Orchestration hub for the **VMS Kiosk (CheckPoint)** native app: Kotlin Multiplatform, Compose on Android tablets,
SwiftUI on iPad. It holds **no application code** — it gives Claude (and whoever reads it) one view of the product
and turns an Azure DevOps work item into a spec, a per-lane plan, tasks, an implementation, tablet evidence, a
review and a draft PR. It follows the organization of `empower-hub`, adapted to one repo with lanes.

```
kiosk-hub/                     # you are here (the hub; git repository, default branch main)
├── VMS.Kiosk.Mobile/          # app repo (GitHub): shared/ · composeApp/ (Android) · iosApp/ (iPad) · wrapper/ (legacy)
└── ../empower-hub/repos/Mockoon/    # shared Mockoon clone (Azure DevOps); only the kiosk files are in scope
```

This README is the practical guide. The rules live in [`CLAUDE.md`](CLAUDE.md) and [`constitution/`](constitution/).

**Contents**
[Quick start](#quick-start) · [Workflow at a glance](#workflow-at-a-glance) · [Which command do I use?](#which-command-do-i-use) · [The Spec Kit flow](#the-spec-kit-flow) · [Skills](#skills) · [Agents](#agents) · [Hooks](#hooks) · [Governance](#governance) · [Repository layout](#repository-layout) · [docs/](#docs--when-to-read-each-one) · [Work items](#specs--where-work-lives) · [Maintenance](#maintenance) · [FAQ](#frequently-asked-questions)

---

## Quick start

1. **Open `kiosk-hub/` in Claude Code.** Skills, agents and hooks load only from here.
2. **Check [`workspace.config.json`](workspace.config.json):** repo paths, lanes, profiles, `native` integration
   branch, protected branches, Azure DevOps streams.
3. **Run `/validate-workspace`:** both repos present, branch based on `origin/native`, clean tree, Java runtime,
   iPad simulator and tablet AVD (missing devices → `create-emulator`).
4. **Connect Azure DevOps:** enable the hub's `azure-devops` MCP server (`.mcp.json`) with `/mcp` — used by
   `/speckit-specify`, `/orchestrate-pbi`, `/speckit-finish`, `technical-refinement` and `po-*`. `az login` (org
   `isnsoftware`, project `ISN`) for sprint pulls, metrics, bug duplicate search and Mockoon PRs; `gh auth login` for
   app PRs.
5. **Start work** with `/orchestrate-pbi #<id>` (you have a work item) or `/orchestrate-feature` (you have an idea).

The local app checkout may be on any branch; native code lives on `origin/native`. `/speckit-specify` creates the
work branch from `origin/native` for you.

---

## Workflow at a glance

```
/validate-workspace                       (optional, any time — read-only health check)
        ↓
/orchestrate-feature                      lane impact, read-only          ─┐ or the fast path:
        ↓                                                                    │ /orchestrate-pbi #<id>
/speckit-specify #<id>                    branch + pbi.md + spec.md          │ runs specify → clarify →
        ↓                                                                    │ plan → tasks, pausing at
/speckit-clarify                          asks what matters                  │ the gates, stopping
        ↓                                                                    │ before implementation
/speckit-plan                             per-lane plan.md (+ /speckit-design for UI lanes)
/speckit-checklist                        optional
        ⏸ GATE 1 — human approves plan.md
        ↓
/speckit-tasks                            per-lane tasks.md
/speckit-analyze                          recommended
        ⏸ GATE 2 — human approves tasks.md
        ↓
/speckit-implement <lane>                 mockoon | shared[+android|+ios] | android | ios — one UI lane per session
/speckit-converge <lane>  ⇄ implement     recommended
/speckit-smoke-tests <lane> ⇄ /speckit-addition   tablet evidence, landscape + portrait, design-sensor
        ↓
/speckit-finish [app|mockoon]             ADO alignment → pre-flight → code review → tablet & parity → QA → finish.md
        ⏸ GATE 3 — "Ready for PR" for that repo
        ↓
/speckit-pull-request [app|mockoon]       gh pr create --draft --base native (asks first)
```

- The three gates are the hub's **only** formal human gates ([constitution §6](constitution/hub/hub-constitution.md#6-formal-human-gates)).
  Chaining skills never skips them; an override is recorded in the artifact's Approval Notes.
- Android and iOS in parallel: two sessions in the same hub, on the same approved `tasks.md` and app branch — one
  runs `/speckit-implement shared+android`, the other `/speckit-implement ios`. The lane hook keeps each session in
  its lane.

---

## Which command do I use?

| I want to… | Use |
|---|---|
| Check my setup | `/validate-workspace` |
| Take a work item from ID to a plan | `/orchestrate-pbi #<id>` |
| Find kiosk items in a sprint | `/pull-sprint-pbis` |
| Know what a change touches before editing | `/orchestrate-feature` |
| Start a spec from one work item | `/speckit-specify #<id>` |
| Remove ambiguity from a spec | `/speckit-clarify` (then `/grill-me` for depth) |
| Extract the Figma design for a work item | `/speckit-design` (run by `/speckit-plan`) |
| Plan, check, break down | `/speckit-plan`, `/speckit-checklist`, `/speckit-tasks`, `/speckit-analyze` |
| Write the code for one lane | `/speckit-implement <lane>` |
| Find what the code still misses | `/speckit-converge <lane>` |
| Collect tablet evidence | `/speckit-smoke-tests <lane>` |
| Apply a small follow-up fix | `/speckit-addition "<change>"` |
| Gate a change before PR | `/speckit-finish [app\|mockoon]` |
| Open the PR | `/speckit-pull-request [app\|mockoon]` |
| Get a commit message | `/commit-message` |
| Read the review comments on a PR | `pr-comments` |
| Fix a broken test / tiny bug in one lane | `/quick-fix "<problem>" [lane]` |
| Triage a defect | `bug-investigation` |
| Check logging, analytics and visitor PII | `/observability-review` |
| Add or remove a feature flag | `add-feature-flag` |
| Add or audit strings on both platforms | `kiosk-translation` |
| Compare a Figma flow with both apps (PDF) | `/figma-flow-parity <figma link> <feature>` |
| Create the tablet emulators | `create-emulator` |
| Seed the Development task of a PBI | `technical-refinement` |
| PO brief → functional doc → ADO | `po-functional-documentation` → `po-work-item-publish` → `po-pbi-sync` |
| Sprint metrics CSV | `kiosk-metrics` |
| Amend the constitution, principles, ledger or a profile | `/speckit-constitution "<change and why>"` |
| Refresh docs from the wiki, Figma, ace, translations | `refresh-hub-docs` |
| Detect drift in hub files | `/sync-context` |

---

## The Spec Kit flow

Every slash command is a skill in `.claude/skills/<name>/SKILL.md`. Everything repo-specific (commands, rule
sources, quality gates, repo skills, conventions, smoke recipes) comes from the profile of the lane's repo:
[`constitution/kmp/kmp-speckit-profile.md`](constitution/kmp/kmp-speckit-profile.md) or
[`constitution/mockoon/mockoon-speckit-profile.md`](constitution/mockoon/mockoon-speckit-profile.md).

| Skill | Does | Writes (under `specs/pbis/<sprint>/ADO-<id>-<slug>/`) |
|---|---|---|
| `/speckit-specify #<id>` | Fetches the work item (MCP), classifies type and lanes, creates `feature\|bugfix/ADO-<id>-<slug>` from `origin/native` (and in Mockoon when in scope), archives it verbatim, writes the spec reusing the repo's Gherkin and the web kiosk precedent | `description/pbi.md`, `description/spec.md`, `refinement/checklists/requirements.md` |
| `/speckit-clarify` | Up to 5 questions, one at a time, after checking the repo Gherkin, native-ux, the contract and the web kiosk; folds answers back; offers `/grill-me` | `description/spec.md` |
| `/speckit-design` | Figma → design scope, tokens, strings, test ids, navigation for capture, 2× baselines | `refinement/design.md`, `refinement/screenshots/` |
| `/speckit-plan` | Research in the real code, Rules Check against the profiles, one section per lane, Evidence Matrix for high-risk flows, ADR proposals. Starts `Approval Status: Pending` | `refinement/plan.md` (+ `research.md`, `data-model.md`, `contracts/`, `quickstart.md`) |
| `/speckit-checklist` | Optional "unit tests for English" | `refinement/checklists/<domain>.md` |
| `/speckit-tasks` | Refuses unless the plan is Approved. Tasks per lane, tests first, repo skill per task, UI lanes end with design-sensor + previews + tablet screenshots | `refinement/tasks.md` |
| `/speckit-analyze` | Read-only consistency check | — |
| `/speckit-implement <lane>` | Refuses unless tasks are Approved; one UI lane per session; repo skills first; phase by phase; the user commits | code in the repo; `[X]` in `tasks.md` |
| `/speckit-converge <lane>` | Code vs spec/plan/tasks; gaps become a Convergence phase | `refinement/tasks.md` |
| `/speckit-smoke-tests <lane>` | Batches from Mockoon levers to temporary `SMOKE-TEST-SETUP` code; tablet screenshots landscape + portrait, side by side; design-sensor | `refinement/smoke-tests.md`, `refinement/smoke-tests-screenshots/` |
| `/speckit-addition "<change>"` | Small follow-up: spec-impact check, approved edits, focused implementation | `spec.md`, `tasks.md`, code |
| `/speckit-finish [app\|mockoon]` | Gate 3: work item alignment, pre-flight, code review, tablet & parity, QA; verdict, out-of-code checklist, PR description | `refinement/finish.md` |
| `/speckit-pull-request [app\|mockoon]` | Shows the draft, asks, then `gh pr create --draft --base native` or `az repos pr create`. Never pushes or merges | the draft PR |
| `/speckit-constitution` | Proposes a governance amendment (semver + Sync Impact Report), applied only after sign-off | `constitution/` files |

---

## Skills

Skills are invoked as `/<name>` or loaded when relevant. The app repo's own skills (`create-feature-screen`,
`add-api-call`, `generate-previews`, `pre-flight-check`, `create-pr`, and the vendored third-party ones) appear while
working under `VMS.Kiosk.Mobile/` and are used, never copied.

| Group | Skills |
|---|---|
| Spec Kit flow | `speckit-specify`, `speckit-clarify`, `speckit-design`, `speckit-plan`, `speckit-checklist`, `speckit-tasks`, `speckit-analyze`, `speckit-implement`, `speckit-converge`, `speckit-smoke-tests`, `speckit-addition`, `speckit-finish`, `speckit-pull-request`, `speckit-constitution` |
| Orchestration & Azure DevOps | `orchestrate-pbi`, `orchestrate-feature`, `pull-sprint-pbis`, `technical-refinement`, `kiosk-metrics`, `pr-comments`, `bug-investigation` |
| PO flow (before a work item exists) | `po-functional-documentation` → `po-work-item-publish` → `po-pbi-sync` (drafts in `docs/po/<feature-slug>/`; bug drafts from `bug-investigation` publish through `po-work-item-publish`) |
| Everyday utilities | `validate-workspace`, `quick-fix`, `commit-message`, `observability-review`, `sync-context`, `grill-me`, `kiosk-graph` (one graphify graph of the hub + app repo, no LLM) |
| Methods (loaded by the flow) | `product-context`, `bdd-specification`, `quality-gates`, `qa-review`, `security-review`, `safe-refactoring`, `architecture-diagrams`, `drawio-diagram-generation` |
| Lanes & code | `android-expert`, `ios-expert` (routing to the repo's docs and skills), `add-feature-flag` (one shared `FeatureFlagProvider`), `kiosk-translation` (Android ↔ iOS key parity, `docs/translations/`) |
| Devices & design parity | `create-emulator` (tablet AVD + iPad simulator, personal rules such as a RAM cap), `figma-flow-parity` (Figma × Android × iPad PDF, fault proxy that keeps writes off STG) |
| Hub upkeep | `refresh-hub-docs` (wiki, Figma, ace, translations, feature docs; proposal first), `sync-context` |

Skill-owned scripts (standard library only) live in the skill folder: `speckit-design/scripts/pixel_diff.py`,
`create-emulator/scripts/emulators.py` (+ `emulators.json`), `kiosk-graph/scripts/build_graph.py` (runs on graphify's interpreter), `kiosk-translation/scripts/strings_tables.py`
(+ `string-features.json`), `figma-flow-parity/scripts/{fault_proxy,kiosk_mock_url,parity_report}.py`.

**Not taken from empower-hub on purpose:** `add-cross-platform-feature-flag` (the kiosk has one shared flag
provider → `add-feature-flag`), `cross-platform-translation` (→ `kiosk-translation`), `cross-platform-impact`
(→ `kiosk-impact-analyzer`), `document-projects` (the repo's own docs are the code reference → `refresh-hub-docs`
and `current-state-analyzer`), `bug-report` (→ `bug-investigation`).

---

## Agents

Catalog: [`.claude/agents/agents.md`](.claude/agents/agents.md). All are read-only; skills delegate to them.

| Agent | Backs |
|---|---|
| `kiosk-impact-analyzer` | `/orchestrate-feature`, lane classification |
| `current-state-analyzer` | `/speckit-plan` research, `docs/product/features/` |
| `code-reviewer` | `/speckit-finish` code review |
| `tablet-ux-reviewer`, `parity-reviewer` | `/speckit-finish` tablet & parity |
| `design-sensor` | `/speckit-smoke-tests` design conformance (pixel diff vs `/speckit-design` baselines) |
| `qa-reviewer` | `/speckit-finish` QA |
| `documentation-maintainer` | `/sync-context` |
| `code-refactor-planner` | `safe-refactoring` |

Only `/speckit-finish` sets the verdict.

---

## Hooks

Configured in `.claude/settings.json`; scripts in `.claude/hooks/`, resolved from `$CLAUDE_PROJECT_DIR`.

| Hook | Event | What it does |
|---|---|---|
| `enforce-one-lane-per-session.sh` | `PreToolUse` (Edit/Write/MultiEdit) | Blocks a session that wrote in `composeApp/` from writing in `iosApp/` (and vice-versa); `shared/`, Mockoon and hub files are not gated; names the one-time override |
| `run-repo-hooks.sh` | `PreToolUse` / `PostToolUse` | Runs the app repo's own `own_folders.py` guard and reminder hooks for hub sessions |
| `check-upstream-updates.sh` | `SessionStart` | Fetches each repo's integration branch, reports how far behind it is and which branch is checked out. Never pulls |
| `kiosk-graph-refresh.sh` | `SessionStart` | Rebuilds the kiosk graph (`graphify-out/graph.json`) in the background when the hub or the app repo changed; never blocks, no LLM |
| `token-log-start.sh` / `token-log-stop.sh` | `UserPromptSubmit` / `Stop` | Local per-turn token log and daily budget in `.claude/token-usage/<user>.csv` (`CLAUDE_TOKEN_DAILY_LIMIT`) |

**Permissions:** `settings.json` allows read-only `ls`/`find`/`grep`/`rg`/`git -C … status|log|diff`, simulator and
adb listing; it denies push, commit, reset, clean, stash, `git checkout native`, `rm -rf`, fastlane, notarization,
PR merge/complete, reads of secrets files and edits of `project.pbxproj`, pipelines and lockfiles.

---

## Governance

Each rule has **one owning file**; everything else links to it.

| Topic | Owner |
|---|---|
| Hard rules, boundaries, the 3 gates, contracts, MCP, lanes, tablet rules, amendment | [`constitution/hub/hub-constitution.md`](constitution/hub/hub-constitution.md) (§1–§13) |
| The *why*: 10 engineering principles | [`constitution/hub/hub-engineering-principles.md`](constitution/hub/hub-engineering-principles.md) |
| Current decisions at a glance | [`constitution/hub/hub-current-decisions.md`](constitution/hub/hub-current-decisions.md) |
| File-count limits, artifact minimalism, Lean Mode | [`constitution/hub/hub-lean-artifact-policy.md`](constitution/hub/hub-lean-artifact-policy.md) |
| Decisions that outlive one work item | [`constitution/hub/adr/`](constitution/hub/adr/hub-adr-process.md) (ADR-0001 timers from session policy, ADR-0002 orientation — both Proposed) |
| Everything repo-specific | [`constitution/kmp/`](constitution/kmp/kmp-speckit-profile.md), [`constitution/mockoon/`](constitution/mockoon/mockoon-speckit-profile.md) |
| New capability log | [`CHANGELOG.md`](CHANGELOG.md) |

---

## Repository layout

```
kiosk-hub/
├── CLAUDE.md                 entry point for Claude (pointers, not restatements)
├── README.md                 this guide
├── CHANGELOG.md              hub release notes
├── workspace.config.json     repos, lanes, profiles, branches, ADO streams, artifact roots
├── .mcp.json                 hub azure-devops MCP server (pinned)
├── constitution/
│   ├── hub/                  hub-constitution, hub-engineering-principles, hub-current-decisions, hub-lean-artifact-policy
│   │   └── adr/              hub-adr-process, hub-adr-template, hub-adr-<NNNN>-<slug>
│   ├── kmp/                  kmp-speckit-profile.md (VMS.Kiosk.Mobile lanes)
│   └── mockoon/              mockoon-speckit-profile.md (kiosk scope)
├── docs/
│   ├── product/              README.md (feature index) + features/, product-overview, web-kiosk-reference, design-reference + figma/
│   ├── engineering/          tablet-guidelines, sources-of-truth
│   ├── translations/         one .xlsx per feature + _overview.xlsx
│   └── po/                   PO drafts, created on first use
├── specs/
│   ├── pbis/                 <sprint>/ADO-<id>-<slug>/, technical-refinement/
│   └── bugs/                 <sprint>/ADO-<id>-<slug>/, drafts/
├── .claude/
│   ├── skills/               <name>/SKILL.md (+ scripts/, templates/, references/)
│   ├── agents/               *.agent.md + agents.md
│   ├── hooks/                lane lock, repo-hook forwarding, upstream check, kiosk graph refresh, token log
│   └── settings.json         permissions + hooks (settings.local.json is yours)
├── .ai/                      repo.yaml, symbols.yaml
└── VMS.Kiosk.Mobile/         the app repo (not part of the hub)
```

## docs/ — when to read each one

| File | Read it when… |
|---|---|
| `docs/product/README.md`, `docs/product/features/<slug>.md` | You change a feature: what the native app does today, status, gaps |
| `docs/product/product-overview.md` | Any functional work: business rules per journey, shared compliance data, Epic 314440 |
| `docs/product/web-kiosk-reference.md` | Any flow work: what the web kiosk settled, WRK 2.0, debts not to copy |
| `docs/product/design-reference.md` | Any UI change: Figma screens (`docs/product/figma/`, interactive `overview.html`), flows, annotations |
| `docs/engineering/tablet-guidelines.md` | **Any** UI change |
| `docs/engineering/sources-of-truth.md` | You need a repo doc, or you found drift |
| `docs/translations/` | The change adds or alters strings |
| `constitution/hub/hub-lean-artifact-policy.md` | Before creating or updating more than 2 files |
| `CHANGELOG.md` | You add a skill, agent, hook or capability |

## specs/ — where work lives

```
specs/pbis/<sprint>/ADO-<id>-<slug>/   every work item except bugs (no stack level: one repo with lanes)
specs/bugs/<sprint>/ADO-<id>-<slug>/   Bug work items
├── description/   pbi.md (verbatim work item), spec.md
└── refinement/    checklists/, design.md*, screenshots/*, research.md*, data-model.md*, contracts/*, quickstart.md*,
                   plan.md, tasks.md, smoke-tests.md, smoke-tests-screenshots/*, design-validation.json*,
                   design-sensor/* (disposable), finish.md          (* only when they have content)
specs/pbis/technical-refinement/       technical-refinement archives
specs/bugs/drafts/                     bug-investigation drafts (no ADO id yet)
docs/po/<feature-slug>/                PO drafts (before a work item exists)
```

`<id>` is the real Azure DevOps number — never invented. `<sprint>` is the work item's sprint in Azure DevOps, read by
`/speckit-specify` when the work item is started (`PI17 S1 (Dec 3 - Jan 4)` → `PI17-S1`; no sprint → `backlog`). The
work item folder goes into that sprint folder, which is created then if it doesn't exist yet. A work item that moves
to another sprint keeps its folder, and skills find it in any sprint folder. Roots come from
`workspace.config.json` (`artifacts`).

---

## Maintenance

| Task | How |
|---|---|
| Docs that digest external sources feel stale | `refresh-hub-docs` (proposal first) |
| Translation workbooks behind `origin/native` | `python3 -I .claude/skills/kiosk-translation/scripts/strings_tables.py --check`, then without `--check` |
| Hub files drift from each other or the repo | `/sync-context` (audit first, then approved fixes) |
| Added a skill, agent, hook or ADR | `CHANGELOG.md` row; `agents.md` row for an agent; regenerate `.ai/symbols.yaml` |
| Changed a governance rule | `/speckit-constitution`; edit the owning file only and keep the ledger consistent |
| No tablet emulator | `create-emulator` |

The hub is a git repository: each work item's Spec Kit files live on a hub branch with the same name as the app
branch, created by `/speckit-specify`. Skills never commit or push the hub; commit before a bulk change so it can be
undone with git.

---

## Frequently asked questions

**Why is there no stack folder under `specs/pbis/`?** Empower has one repo per stack; the kiosk has one repo with
lanes, and one work item covers several lanes.

**How does a skill know which work item I am on?** From the app repo's branch (`feature|bugfix/ADO-<id>-<slug>`),
or from `#<id>` when you pass it. The hub has no branch of its own.

**Can I run Android and iOS at the same time?** Yes: two sessions in this hub, same approved `tasks.md`, same app
branch, one lane each. The lane hook stops either from writing in the other's folder.

**A skill refused to run. Why?** Refusals name what is missing: an artifact, an approval, a protected branch, a
second UI lane in the session. Fix the cause, or give an explicit override that gets recorded.

**Does the hub write product code?** Only in the app repo or the kiosk Mockoon files: inside the flow via
`/speckit-implement` and `/speckit-addition` (plus temporary, reverted setups in `/speckit-smoke-tests`), and outside
it only via `/quick-fix` and `add-feature-flag` ([constitution §4](constitution/hub/hub-constitution.md#4-repository-boundary)).
Never on a protected branch, never referencing the hub.
