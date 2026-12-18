---
name: speckit-specify
description: Start the Spec Kit flow for ONE Azure DevOps work item of the VMS Kiosk — fetch it through the Azure DevOps MCP, classify the lanes it touches (mockoon / shared / android / ios), create the work item branch in VMS.Kiosk.Mobile from origin/native (and in Mockoon when the mockoon lane is in scope), create the same branch in the hub to hold the Spec Kit files, archive a verbatim copy of the work item, and write spec.md reusing the repo's Gherkin and the web kiosk precedent. User-invoked only; run from the hub root.
argument-hint: "#<work-item-id>"
disable-model-invocation: true
---

# speckit-specify

Ported from empower-hub's `speckit-specify` (itself from `MyIsn.iOS`, spec-kit 0.5.0) and filled with the kiosk hub's former `/speckit.specify` command and `.claude/rules/specs.md`. What changed is listed under [Changes from the former kiosk command](#changes-from-the-former-kiosk-command).

## Input

Exactly one work item: `#<digits>` (e.g. `/speckit-specify #429020`), a bare number, or an Azure DevOps `…/_workitems/edit/<id>` URL. Refuse anything else: no argument, several IDs, or free text. Ask for one ID and stop. One run = one work item = one spec, which may span several lanes.

## Paths — never hardcode them

Read `workspace.config.json` at the hub root:

| Key | Meaning |
|---|---|
| `artifacts.pbiRoot` | Root for every work item folder except bugs (`specs/pbis`) |
| `artifacts.bugRoot` | Root for `Bug` work item folders (`specs/bugs`) |
| `artifacts.unscheduledSprint` | Sprint folder for a work item with no sprint (`backlog`) |
| `artifacts.descriptionDir` | Subfolder for `pbi.md` + `spec.md` |
| `artifacts.refinementDir` | Subfolder for every other Spec Kit artifact |
| `repos.<name>.path` | Repo path, relative to the hub root; confirm presence with `ls` |
| `repos.<name>.lanes` | Lane → folder in that repo; says which repo owns a lane |
| `repos.<name>.profile` | The repo's Spec Kit profile: lanes, rule sources, gates, commands, repo skills, conventions |
| `repos.<name>.integrationBranch` | Base of every work branch: `native` (app), `master` (Mockoon) |
| `repos.<name>.protectedBranches` | Branches no skill writes on |
| `repos.Mockoon.kioskScope` | The only Mockoon paths the kiosk may change |
| `azureDevOps.streams` | Where kiosk work items live (native app: `ISN\Ninja Storm`; web kiosk: `ISN\VMS`) |

Below, `<pbiRoot>`, `<bugRoot>`, `<descriptionDir>` and `<refinementDir>` mean these resolved values. `<root>` is `<bugRoot>` for a `Bug` and `<pbiRoot>` for everything else. `<app>` is the repo that owns the `shared`, `android`, `ios` and `wrapper` lanes (VMS.Kiosk.Mobile); `<mock>` is the repo that owns `mockoon`.

### Folder contract (shared with the later Spec Kit skills)

```
<root>/<sprint>/ADO-<id>-<slug>/
├── <descriptionDir>/
│   ├── pbi.md                verbatim copy of the work item              /speckit-specify
│   └── spec.md               the specification                           /speckit-specify, /speckit-clarify
└── <refinementDir>/          every other artifact, for this work item only
    ├── checklists/           requirements.md (/speckit-specify); <domain>.md (/speckit-checklist)
    ├── design.md, screenshots/ (Figma baselines)                         /speckit-design
    ├── plan.md, research.md, data-model.md, quickstart.md, contracts/    /speckit-plan
    ├── tasks.md                                                          /speckit-tasks
    ├── design-validation.json, design-sensor/ (disposable captures)      design-sensor agent
    ├── smoke-tests.md, smoke-tests-screenshots/                          /speckit-smoke-tests
    └── finish.md                                                         /speckit-finish
```

**Sprint folder.** Every work item folder sits inside the folder of its sprint. When a work item is started, this skill:

1. **Reads the sprint** from the fetched work item's `System.IterationPath`: take the last segment, drop the trailing date range `(…)`, and replace each run of spaces with `-`. `ISN\Ninja Storm\PI17 S1 (Dec 3 - Jan 4)` → `PI17-S1`; web `ISN\VMS\PI 16\PI16 SP5 (Nov 17 - Dec 2)` → `PI16-SP5`. When the last segment names no sprint (the project, the team root or a PI node, e.g. `ISN\Ninja Storm`), the sprint is `<unscheduledSprint>`.
2. **Uses the sprint folder when it exists** (`<root>/<sprint>/`): the work item folder is created inside it.
3. **Creates the sprint folder when it doesn't** (`mkdir -p <root>/<sprint>`, in [Step 6](#step-6--write-descriptiondirpbimd-verbatim-copy)), then carries on with the work item as usual.

Sprint folders exist only for sprints that have a started work item: never create one ahead of time or for another sprint. The sprint is fixed when the folder is created: a work item that moves to another sprint keeps its folder, because the locator below finds it in any sprint folder. Moving it by hand is safe, since no skill depends on the sprint name.

There is no stack level (one product repo with lanes) and no "active feature" state file. The hub is a git repository: its Spec Kit files for the work item live on a hub branch with the same name as the product branch (Step 5). Optional files exist only when they have content ([lean exceptions](../../../constitution/hub/hub-current-decisions.md#lean-artifacts)). Hub artifacts are never committed to a product repo ([hub constitution §4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)).

The work item branch is `<prefix>/ADO-<id>-<slug>`, the same name in `<app>`, in `<mock>` when it has one, and in the hub (`<hub>`, the hub root `.`, based on its default branch `origin/HEAD`, today `origin/main`). Every later Spec Kit skill locates its work item the same way:

1. **Work item id.** Take `#<id>` if the skill got one. Otherwise read `git -C <app path> branch --show-current` and match `^(feature|bugfix)/ADO-([0-9]+)-[a-z0-9-]+$`; if that fails, try `<mock path>`'s current branch with the same regex. If both fail, refuse and point to `/speckit-specify #<id>` (or ask the user for `#<id>`). When a given `#<id>` differs from the id on the app branch, warn: code read from the repo belongs to another work item.
2. **Folder.** Glob `<pbiRoot>/*/ADO-<id>-*/` and `<bugRoot>/*/ADO-<id>-*/` (any sprint folder). Exactly one folder must match across both roots; otherwise refuse and list what was found.
3. **Lanes in scope** = the rows marked in scope in the spec's `## Scope` table, and, once they exist, the lane sections of `plan.md`. Each lane resolves to its repo and profile as in the [lane argument](#lane-argument-shared-with-the-later-spec-kit-skills).

### Lane argument (shared with the later Spec Kit skills)

Lane-scoped skills (`/speckit-implement`, `/speckit-converge`, `/speckit-addition`, `/speckit-smoke-tests`) take one lane run per invocation ([hub constitution §11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy)):

```
mockoon | shared | android | ios | shared+android | shared+ios | wrapper
```

- **Never `android` and `ios` together.** Refuse `android+ios` or any other combination outside the grammar. `wrapper` only when the spec's Scope names it.
- **In scope only.** The lane must be in scope for the work item (locator rule 3); otherwise refuse and point to `/speckit-clarify` (spec) or `/speckit-plan` (plan).
- **No argument:** propose the next open lane in the plan's order and ask.
- **Resolution:** lane → the repo whose `repos.<name>.lanes` contains it → that repo's `path`, `profile`, `integrationBranch` and `protectedBranches`; the lane's folder is `lanes.<lane>`. `shared+android` and `shared+ios` resolve to one repo (`<app>`) and two folders.
- **One UI lane per session** is enforced by [`.claude/hooks/enforce-one-lane-per-session.sh`](../../hooks/enforce-one-lane-per-session.sh) (`PreToolUse` on Edit/Write): the first write under `composeApp/`, `iosApp/` or `wrapper/` locks the session to that lane, and a write in another UI lane is denied. `shared/`, Mockoon and hub files are never gated. Switching lanes in the same session needs the user's explicit confirmation (the hook's message says how); the normal path is a parallel session on the same app branch.

`/speckit-finish` and `/speckit-pull-request` work per repo instead: `app` (VMS.Kiosk.Mobile, every lane on its branch) or `mockoon`.

### Repo profile (shared with the later Spec Kit skills)

Spec Kit skills stay repo-agnostic: every repo-specific rule, command, skill name or path comes from the profile of the lane's repo (`repos.<name>.profile`: `constitution/kmp/kmp-speckit-profile.md`, `constitution/mockoon/mockoon-speckit-profile.md`). Each profile uses these sections, in this order, so skills can cite them by name:

| Section | Used for |
|---|---|
| `## Identity` | Integration and protected branches, hosting, PR tool and template, PR title, branch types, source roots |
| `## Lanes` | Each lane the repo owns: folder, what it holds, lane-specific notes |
| `## Rule sources` | Files to read before planning, implementing or reviewing |
| `## Quality gates` | The numbered rules checked by plan, analyze, implement and finish |
| `## Architecture and layer order` | Task ordering and plan structure |
| `## Build, lint and test` | Who runs them (the agent, on every lane) and the exact commands per lane |
| `## Test policy` | Framework, location, naming, and when tests are written |
| `## Repo skills` | Which repo (or hub) skill covers each task type |
| `## Localization`, `## Feature flags`, `## Commit messages` | Repo conventions |
| `## Agent protocol` | Hooks and pre-work the repo expects from agents |
| `## Smoke-test recipes` | Mock, levers, devices, temporary-code marker, variants |
| `## Out-of-code checklist` | Changed paths that need an action outside the code |
| `## Open questions` | Contradictions and unconfirmed facts; never resolve them by guessing |

- **The repo's own documentation wins** over the profile on conflict (hub constitution §4). A profile that looks stale is reported, not silently corrected.
- **Commands** in a profile are relative to the repo root: run them from there (`cd <repo path> && <command>`, or the subfolder the profile names, e.g. `iosApp/`), never from the hub root. A command that can't start (e.g. no Java runtime, no Xcode) is reported as `Not run` with the reason, never as a pass ([hub constitution §5](../../../constitution/hub/hub-constitution.md#5-operational-invariants)).
- **Native code is on `origin/native`.** When the app checkout is on another branch, read with `git -C <app path> show origin/native:<path>`.
- **No stack constitution** exists for `kmp` or `mockoon` today (the app's `AGENTS.md` and `REVIEW.md` play that role). If one is added under `constitution/<stack>/` and named in the profile's `## Rule sources`, skills that check rules check its principles alongside `## Quality gates`.

### Hub commit message (shared with the Spec Kit skills)

Every `speckit-*` skill ends with this step, after its report and next-step line, so each run's artifacts stay organized as commits on the work item's hub branch. It covers **hub files only**: product repo commits happen in `/speckit-implement` (and `/speckit-addition`), phase by phase, when product files really change.

1. **Anything to commit?** Run `git status --porcelain` at the hub root. If this run changed no hub file (e.g. `/speckit-analyze` with no edits applied, or a run that stopped before writing), skip the step without asking.
2. **Hub branch.** `git branch --show-current` should be the work item's branch (the same name as the product branch). If it isn't, say so in the question: the commit would land on that other branch.
3. **Ask** with `AskUserQuestion`: "Do you want a commit message for the hub changes of this run?", with **Yes** and **No**. On No, end the run.
4. **On Yes,** invoke the `commit-message` skill with `hub` and the context: the skill just run, `ADO-<id>`, and what changed (e.g. `hub --context="/speckit-plan ADO-429062: plan.md, research.md, data-model.md"`). If the skill doesn't load, read [`../commit-message/SKILL.md`](../commit-message/SKILL.md) and follow it. It prints the **title** and **description** for the changes and the explicit paths to stage: the work item folder plus any other hub file this run changed (`[HUB]` docs, translation workbooks). Unrelated uncommitted hub changes are listed as excluded.
5. Never stage, commit or push the hub. The user commits.

## Step 1 — Fetch the work item (Azure DevOps MCP, read-only)

Use the `wit_work_item` tool of the hub's `azure-devops` MCP server (`.mcp.json`, pinned to `@azure-devops/mcp@2.11.0`; tool names change between package versions). If the server isn't connected, stop and tell the user to enable it with `/mcp`. Do not fall back to another channel ([hub constitution §8](../../../constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries)).

| Call | Purpose |
|---|---|
| `action: "get"`, `id`, `project: "ISN"`, `expand: "All"` | All fields and relations |
| `action: "list_comments"`, `workItemId`, `project: "ISN"`, `top: 200` | Comments. Repeat with `continuationToken` until none is returned |
| `action: "list_revisions"`, `workItemId`, `project: "ISN"`, `top: 50`, `skip` | History. Page with `skip` += 50 until a page returns fewer than 50 |
| `action: "get_batch"`, `ids`, `project: "ISN"`, `fields: ["System.Title","System.WorkItemType","System.State","System.Tags"]` | Title, type and state of every related item (parent, children, related, duplicates) |

If any call fails, report the error and stop. Never fill a gap from memory or assumption. Nothing has been created yet.

## Step 2 — Classify type and lanes

**Type → branch prefix and root**

| `System.WorkItemType` | Prefix | Root |
|---|---|---|
| `Bug` | `bugfix` | `<bugRoot>` |
| `Mobile Engineering PBI`, `Product Backlog Item`, `User Story`, `Task`, `Spike` | `feature` | `<pbiRoot>` |
| `Feature`, `Epic` | Refuse: too large for one spec. Ask the user to run `/speckit-specify` on a child work item instead | — |
| Anything else | Ask the user | — |

The app repo's `create-pr` accepts only `feature/` and `bugfix/` (kmp profile `## Identity` → Branch types), so a Spike or Task uses `feature/`.

- **A standard child Task** (its title is one of `azureDevOps.streams.native.childTasks`: Development, Code Review, Design Review, Create Test Plan, QA Test) belongs to its parent PBI. Say so and offer to run on the parent instead.
- **Area.** A work item under the `web` stream's area (`ISN\VMS`) is a web kiosk item, not native work. Warn and ask before continuing; it may still be the right precedent to cite.

**Lanes.** Collect every lane the signals point to (a work item may span several). Matching ignores case.

| # | Signal | Example |
|---|---|---|
| 1 | Title prefix | `[Android]` / `Android:`, `[iOS]` / `iOS:`, `[Mockoon]` / `Mockoon:` |
| 2 | Tags (`System.Tags`) | `Android`, `iOS`, `Mockoon` |
| 3 | Description and acceptance criteria | Screen names (`screen-map/screens.yaml` ids, feature names), "shared", an endpoint, response or lever, "wrapper" |
| 4 | Child tasks (from `get_batch`) | Titles or tags naming a platform or Mockoon |
| 5 | Impact analysis | The Impact Matrix of `/orchestrate-feature` when it ran in this session (or the user pastes it). When 1–4 are inconclusive, run the [`kiosk-impact-analyzer`](../../agents/kiosk-impact-analyzer.agent.md) agent (read-only) on the title and description |

- A platform prefix limits the UI lanes to that platform; `shared` is in scope too when logic, state or navigation changes.
- No platform signal on a visitor-facing change: propose `shared` + `android` + `ios`, since the same step must behave the same on both tablets ([hub constitution §12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules)).
- `mockoon` is in scope only when the contract, a route, a response or a lever must change. When unsure, mark it **to confirm** and let `/speckit-plan` decide (no Mockoon branch yet).
- `wrapper` only when the work item names it (hub constitution §2).
- Never derive lanes from `System.AreaPath`: it names a team.
- **When the result spans more than one lane or is ambiguous, confirm it** with `AskUserQuestion` before the pause point: the proposed lane set first, with the signal it came from.

## Step 3 — Preflight the repos, then derive the names (nothing is created yet)

Repos involved: `<app>` when any of `shared`, `android`, `ios`, `wrapper` is in scope; `<mock>` when `mockoon` is in scope (not when it is only "to confirm").

1. **Presence and clean tree.** `ls <repo path>`, then `git -C <repo> status --porcelain --untracked-files=no` must be empty. Otherwise stop and tell the user. Never stash, reset or clean on the user's behalf. The current branch doesn't block (the new branch starts from `origin/<integrationBranch>`), but show it.
2. **Mockoon is a shared clone** (with empower-hub). If it is on a branch other than `master`, it may be another hub's work in progress: show the branch and ask before switching.
3. **Fetch.** `git -C <repo> fetch origin` for each repo involved. This only updates remote-tracking refs. If a local `<integrationBranch>` exists and is ahead of `origin/<integrationBranch>` (`git -C <repo> rev-list --count origin/<b>..<b>` > 0), stop and ask: those commits would not be on the new branch.
4. **Slug.** Build it from the title with the platform prefix removed. Lowercase it, transliterate accents, and turn every run of non-alphanumerics into `-`. Drop `a`, `an`, `the`, `of`, `for`, `to`, `in`, `on`, `and`, `with`. Keep at most 40 characters, cutting at a word boundary. The slug must stay descriptive: `checkout-multi-select-confirmation`, not `bug`.
5. **Names.**
   - Branch: `<prefix>/ADO-<id>-<slug>`, identical in every repo involved. It must match `^(feature|bugfix)/ADO-[0-9]+-[a-z0-9-]+$`.
   - Folder: `<root>/<sprint>/ADO-<id>-<slug>/`, with `<sprint>` from the [sprint folder rule](#folder-contract-shared-with-the-later-spec-kit-skills).
6. **Hub.** Resolve the hub's base with `git symbolic-ref --short refs/remotes/origin/HEAD` (`origin/main`) and run `git fetch origin`. Uncommitted hub changes carry over to the new hub branch, so when the hub is not on its default branch or `git status --porcelain` is not empty, show the branch and the changed paths at the pause point and ask before switching: they may belong to another work item. Never stash, reset or clean them.
7. **Collisions.** Stop and ask if the branch exists locally (`git rev-parse --verify --quiet refs/heads/<branch>`) or remotely (`refs/remotes/origin/<branch>`) in any repo involved or in the hub, or if any folder `<pbiRoot>/*/ADO-<id>-*/` or `<bugRoot>/*/ADO-<id>-*/` already exists (an existing spec is updated with `/speckit-clarify`, not re-created).

## Step 4 — Pause point (mandatory)

Show this summary before creating anything:

```
## ADO-<id> fetched
Title: <title>                     Type: <type> → <prefix>/
State: <state>                     Area: <area> (<stream>)
Lanes: <lanes in scope> [mockoon: to confirm] (from <title prefix | tags | description | child tasks | impact analysis | user>)
Comments: <n>   Revisions: <n>   Related items: <n>
Branch: <branch>
  VMS.Kiosk.Mobile from origin/native   [Mockoon from origin/master]   kiosk-hub from origin/main
  Hub now on: <branch> [uncommitted: <n> paths — carried to the new branch]
Folder: <root>/<sprint>/ADO-<id>-<slug>/   (sprint from <System.IterationPath>)
```

Offer three options: **Continue**, **Review data** (show every fetched field, then ask again), **Cancel** (nothing has been created). A different slug, sprint folder or lane set from the user counts as Continue with that value; re-run Step 3 first (preflight for a repo that joins, collision check for a new slug).

## Step 5 — Create the branches (before any file)

One repo at a time, the app first, the hub last:

```bash
git -C <app path> switch --no-track -c <branch> origin/<app integrationBranch>     # origin/native
git -C <mock path> switch --no-track -c <branch> origin/<mock integrationBranch>   # origin/master — only when mockoon is in scope
git switch --no-track -c <branch> origin/<hub default branch>                      # hub root, origin/main — always
```

- `--no-track` keeps the new branch from tracking the base branch. When `mockoon` is the only lane in scope, only Mockoon and the hub get a branch.
- The hub branch always gets the same name as the product branch, and every file of Steps 6–9 (and of the later Spec Kit skills) is written on it. If git refuses the hub switch because uncommitted hub changes conflict with the base, report it and stop before writing any file; the product branches stay.
- Never `git checkout native`; never push, commit or stage.
- If a later command fails, report it and leave the branches already created alone. Offer to delete them (`git -C <app path> switch -` then `git -C <app path> branch -d <branch>`), but only with approval.
- A Mockoon lane confirmed later gets its branch from `/speckit-plan` or `/speckit-implement mockoon`, created only after the user confirms.

## Step 6 — Write `<descriptionDir>/pbi.md` (verbatim copy)

First the folders: if `<root>/<sprint>/` is missing, create it; then create `<root>/<sprint>/ADO-<id>-<slug>/<descriptionDir>/` inside it ([sprint folder rule](#folder-contract-shared-with-the-later-spec-kit-skills)). Say in the Step 10 report whether the sprint folder already existed or was created.

A faithful copy of the work item. It is the only hub artifact that keeps the source language, so do not translate it. Convert the work item's HTML to Markdown, keeping headings, lists, tables and links. Keep text exactly as written, including typos.

```markdown
# ADO-<id>: <System.Title>

> Verbatim copy of Azure DevOps work item <id>, fetched <ISO timestamp> by `/speckit-specify`.
> Source language preserved. Email addresses omitted; secrets redacted as `[REDACTED: <kind>]`.

| Field | Value |
|---|---|
| Link | https://dev.azure.com/isnsoftware/ISN/_workitems/edit/<id> |
| Type / State / Reason | … |
| Area / Iteration | … |
| Priority / Effort / Value Area | … (only fields that have a value) |
| Tags | … or — |
| Assigned To / Created By / Changed By | display names only |
| Created / Changed | … |

## Description
## Acceptance Criteria
## Repro Steps / System Info   (Bug only, when present)
## Other Fields                (every remaining non-empty field: name | value)
## Relations                   (parent, children, related, duplicates: id, type, title, state; hyperlinks; Git/PR links)
## Attachments                 (name + URL; never downloaded)
## Comments                    (oldest first: ### <author> — <date>, then the text)
## History                     (one row per revision: Rev | Date | Changed By | Changed fields as old → new)
```

- Use a section only when the work item has data for it.
- Images and attachments stay as links. Azure DevOps URLs need a login to open.
- History: skip bookkeeping fields (`System.Rev`, `System.Watermark`, `System.AuthorizedDate`, `System.RevisedDate`, `System.PersonId`, `System.AuthorizedAs`). Show scalar changes inline as `old → new`. For a rich-text field (Description, Acceptance Criteria, Repro Steps, comment text in `System.History`), write `changed`. Then add the full new value in a `<details><summary>Rev <n> — <field></summary>` block under the table.
- Redact anything on the never-log list ([hub constitution §7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security)) wherever it appears, and say how many were redacted.

## Step 7 — Gather context (read-only, before writing the spec)

Many kiosk work items re-implement behaviour the web kiosk or the repo already settled. Reuse it before writing anything new, cite where it was decided, and never re-decide it silently ([Principle 10](../../../constitution/hub/hub-engineering-principles.md#principle-10-reuse-settled-behaviour-before-re-deciding-it)).

| Source | Take |
|---|---|
| [`docs/product/product-overview.md`](../../../docs/product/product-overview.md) | Business rules of the journey involved; the Feature number cited there |
| `docs/product/features/<slug>.md` (index: [`docs/product/README.md`](../../../docs/product/README.md)) | When the work changes something the app already does: its Status, Business rules and Gaps say what the native app really does today and which web / Figma / contract differences are known |
| [`docs/product/web-kiosk-reference.md`](../../../docs/product/web-kiosk-reference.md), then `dti-vms-ace/specs/**/*kiosk*` | Rules the web kiosk already decided: grep the ADO id, the screen and the behaviour; cite the ace PBI id. `dti-vms-ace` is read-only; its path is `references.dti-vms-ace.path` in `workspace.config.json` (check with `ls`), otherwise ask the user for its path once; if it isn't available, use the digest and say so in the report |
| App repo `docs/plans/kiosk-native-rewrite/acceptance/*.feature` and `screen-map/screens.yaml`, read with `git -C <app path> show origin/native:<path>` | Scenarios that already describe the screens and flows involved: cite them by file and scenario name instead of rewriting them |
| [`docs/product/design-reference.md`](../../../docs/product/design-reference.md) | Figma section and node of each screen involved; designer annotations |
| [`docs/engineering/sources-of-truth.md`](../../../docs/engineering/sources-of-truth.md) → Known drift | Drift already recorded for the area |
| `<bugRoot>/drafts/` (Bug only) | A `bug-investigation` draft that cites this id: repro, severity, cause hypothesis |

If the work touches QuickCheck statuses, requirement types or the ISN ID barcode, another ISN app may need a matching work item ([hub constitution §9](../../../constitution/hub/hub-constitution.md#9-api-compatibility-and-client-impact)): say so in the spec's Contract Impact.

## Step 8 — Write `<descriptionDir>/spec.md`

Start from [`templates/spec-template.md`](templates/spec-template.md) and fill it from `pbi.md` and Step 7. Do not fetch again. Keep section order. Remove optional sections that don't apply instead of writing "N/A" (only Tablet & Kiosk Behaviour may say "N/A — no UI"). Write in English, even when the work item isn't.

- **Product only: WHAT and WHY.** No languages, frameworks or code structure. Request/response fields, types, package paths and code precedents belong in `plan.md`. Write for a non-technical stakeholder.
- **Scope**: one row per lane (`mockoon`, `shared`, `android`, `ios`; `wrapper` only when named), with in scope yes / no / to confirm, the impact in behaviour terms, and the Step 2 signal. This table is what later skills read as the lanes in scope.
- **User stories**: prioritize them (P1 first). Each must be independently testable. Under each story, list **Reused from the repo** scenarios (`acceptance/<file>.feature` — "<scenario>") first, then **New** Given/When/Then scenarios only for behaviour neither the repo nor the web precedent covers, in the repo's Gherkin style (`bdd-specification` skill). Quote on-screen copy exactly as its source has it.
- **Requirements** (`FR-###`): each must be testable. **Success criteria** (`SC-###`): measurable and technology-agnostic.
- **Never guess** (hub constitution §5): no invented copy, timers, numeric limits (timeouts, retries, page sizes) or endpoints. Timers come from the session `policy` ([ADR-0001](../../../constitution/hub/adr/hub-adr-0001-kiosk-timers-from-session-policy.md)); a number that isn't there is an Open Question. An assumption is allowed only with a source: `[Source: ADO-<id> — <field | comment by <name>, <date> | Rev <n>>]`, `[Source: web kiosk ADO-<ace id>]`, `[Source: acceptance/<file>.feature — "<scenario>"]`, `[Source: docs/product/features/<slug>.md]`. Everything unsourced becomes either:
  - `[NEEDS CLARIFICATION: …]`, at most 3, and only where the answer changes scope, security/privacy or UX, in that priority; or
  - an entry under **Open Questions**, with its owner (PO, native team, BFF team, design).
- **Bug Details** (`Bug` only; remove the section otherwise): current and expected behaviour, repro steps and environment (device, OS, build variant, location, mock or STG), from `pbi.md`'s Repro Steps / System Info and any `bug-investigation` draft. A missing piece goes to Open Questions.
- **Figma User Flow**: required when `android` or `ios` is in scope, because `/speckit-design` reads it. Figma links (file and nodes from `docs/product/design-reference.md` or the work item), the Screen Flow paragraph, and one **Design Scope** block per screen with each element marked `new` or `modified — <what changes>`. No Figma for the change: say so and add an Open Question for design. Omit the section only for work with no UI.
- **Tablet & Kiosk Behaviour**: landscape and portrait, keyboard, idle/timeout, and what happens to visitor data when the flow ends, is cancelled or times out ([`docs/engineering/tablet-guidelines.md` §3](../../../docs/engineering/tablet-guidelines.md)).
- **Contract Impact**: only when the BFF contract (`VmsKiosk_v1.yaml`), a Mockoon route or a lever is touched. Name the endpoint only to identify it; say additive or breaking in behaviour terms, the consumers (hub constitution §9), how an installed build that hasn't updated copes, and which states need a lever.
- **Android / iPad Parity Notes**: when `android` or `ios` is in scope — what must be identical, and any accepted platform-convention difference.
- **Security & Privacy Considerations**: only when the work touches the Auth0 session or heartbeat, the `X-ISN-Account` blob, visitor PII and its lifetime, the camera/scanner, `isnkiosk://` deep links, DevOptions / network inspector / agent bridge, or logging and analytics ([hub constitution §10](../../../constitution/hub/hub-constitution.md#10-security-and-privacy-rules), `security-review` skill). State in behaviour terms what must never be shown, stored, logged or sent. `/speckit-finish` verifies each item.

## Step 9 — Quality check: `<refinementDir>/checklists/requirements.md`

Write the checklist below, then check the spec against each item:

```markdown
# Specification Quality Checklist: ADO-<id> <title>
**Created**: <date> · **Spec**: ../../<descriptionDir>/spec.md

## Content Quality
- [ ] No implementation details (languages, frameworks, request/response fields, package paths)
- [ ] Focused on visitor and guard value; readable by non-technical stakeholders
- [ ] All mandatory sections completed
## Requirement Completeness
- [ ] No [NEEDS CLARIFICATION] markers remain
- [ ] Requirements are testable and unambiguous
- [ ] Success criteria are measurable and technology-agnostic
- [ ] All acceptance scenarios are defined; edge cases identified
- [ ] Scope is clearly bounded; every assumption cites its source
- [ ] No invented copy, timers, numeric limits or endpoints
## Kiosk Coverage
- [ ] Every lane has a Scope row with its source
- [ ] Repo scenarios and web kiosk precedent were checked; reused ones are cited, not rewritten
- [ ] Figma User Flow with a Design Scope block is present when android or ios is in scope
- [ ] Tablet & Kiosk Behaviour covers orientation, keyboard, idle/timeout and visitor data (or "N/A — no UI")
- [ ] Android / iPad Parity Notes present when a UI lane is in scope
## Feature Readiness
- [ ] Every functional requirement maps to at least one acceptance scenario
- [ ] User stories cover the primary flows
## Notes
```

- **An item fails** (other than open clarifications): fix the spec, then re-check, up to 3 rounds. If items still fail after 3 rounds, list them under Notes and warn the user.
- **`[NEEDS CLARIFICATION]` markers remain**:
  - Ask about all of them together.
  - Use `AskUserQuestion` when the answer is a bounded choice, with up to 3 suggested answers and their implications.
  - Replace each marker with the answer and re-check.
  - If the user can't answer one, move it to Open Questions with its owner.
- Tick the checklist to match the final state.

## Step 10 — Report

- Branches created: repo, name and base (`origin/native`, `origin/master`, hub `origin/main`).
- The three file paths, and the sprint folder: existing or created.
- Lanes in scope and where each came from; any lane left "to confirm".
- Scenarios reused from the repo and web kiosk rules reused (counts), and whether `dti-vms-ace` was searched.
- Checklist result.
- Counts copied into `pbi.md` (comments, revisions, redactions).
- Next step: `/speckit-clarify`, always. Its scan covers the kiosk risk areas this skill doesn't ask about (idle and visitor data, portrait, parity, contract, flags, sensitive flows), and it ends in a few lines when nothing is worth asking.

## Step 11 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Never commit, push, stage or open a PR, in the product repos or the hub; the user commits the hub files. In the product repos this skill only creates the branch; it writes no files there.
- Create nothing before **Continue** at the pause point, and create the branches before any folder or file.
- Never invent a work item field, lane, ID, copy, timer or answer. A gap is an Open Question.
- One work item per run; all its lanes in one spec.
- The spec is the hub's source of truth for the work item; when it diverges from Azure DevOps, the PO is told and the work item is never edited from here (see [`speckit-clarify`](../speckit-clarify/SKILL.md)).

## Changes from the former kiosk command

| Former `/speckit.specify` | Here | Why |
|---|---|---|
| Asked for type and ID; accepted a Feature | Exactly one `#<id>`, fetched through the MCP; Feature/Epic refused | Every run is tied to one work item small enough for one spec |
| `specs/<pbis\|features\|bugs>/<id>-<slug>/spec.md`; a bug was a single file | `<root>/<sprint>/ADO-<id>-<slug>/` with `description/` and `refinement/` | One folder contract for every later skill; grouped by sprint since 2026-12-10 |
| No branch; `/speckit.implement` proposed `task/<id>-<slug>` | Creates `feature\|bugfix/ADO-<id>-<slug>` from `origin/native` (and Mockoon `origin/master` when in scope), and the same branch in the hub from `origin/main` | The app's `create-pr` accepts only these types; the branch locates the work item; since 2026-12-18 the hub is git and its Spec Kit files sit on the matching hub branch |
| `pbi.md` archived by `/orchestrate-pbi` via `az boards` | Verbatim `pbi.md` with comments and history, via the hub MCP | Hub constitution §8; history required |
| Lanes from the Impact Matrix or asked | Classified from title, tags, description, child tasks and impact analysis; confirmed when they span lanes | Same signals, recorded with their source |
| Next: `/speckit.clarify` only with Open Questions | `/speckit-clarify` always | Its scan covers the kiosk risk areas |
| `.claude/rules/specs.md` | Spec content rules here; Open Question resolution and Azure DevOps drift in `/speckit-clarify`; no invented limits and hub artifacts never committed in the constitution | The rules file was removed |
