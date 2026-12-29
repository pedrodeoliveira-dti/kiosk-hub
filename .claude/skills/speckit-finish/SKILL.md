---
name: speckit-finish
description: Close one repo of a VMS Kiosk work item (app = VMS.Kiosk.Mobile, every lane on its branch; or mockoon) and set the hub's third gate — work item alignment (live Azure DevOps vs pbi.md and spec.md), the repo's pre-flight / Mockoon checks, code review, tablet & parity review, QA traceability against the spec and smoke tests — then write refinement/finish.md with that repo's Ready for PR / Not Ready verdict, an out-of-code checklist and the PR description, plus a design review PDF of the screenshots when the verdict is Ready for PR and a UI lane changed. Findings only; fixes become /speckit-addition prompts. User-invoked; run on the work item's branch after /speckit-smoke-tests.
argument-hint: "[app | mockoon] [optional: narrow the scope, e.g. 'skip code review']"
disable-model-invocation: true
---

# speckit-finish

Ported from empower-hub's `speckit-finish` (itself from `MyIsn.iOS`). It absorbs the kiosk hub's former `/speckit.review` command. Its verdict is the hub's third formal gate ([hub constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)), one per repo, recorded in `finish.md`. Every repo-specific value comes from the repo's profile. Differences are listed at the end.

**This skill never edits product code.** Fixes go through `/speckit-addition <lane>`.

## Step 1 — Context

1. **Repo.** The argument picks one repo per run: `app` (VMS.Kiosk.Mobile, every lane changed on its branch) or `mockoon`. With no argument, use the only repo whose lanes are in scope; when both are, ask. Resolve its `path`, `integrationBranch` and `profile` from `workspace.config.json` ([lane argument](../speckit-specify/SKILL.md#lane-argument-shared-with-the-later-spec-kit-skills)).
2. Locate the work item as in the [folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills). Require `spec.md`, `plan.md` and `tasks.md`. Open tasks of this repo's lanes (not `[X]` and not explicitly deferred) are each a blocking finding.
3. Read the rest:
   - `quickstart.md` (Evidence Matrix);
   - `checklists/` (open items are findings);
   - `smoke-tests.md`, this repo's lane sections, the Android vs iPad table and the Design conformance tables:
     - open failures are blocking;
     - a missing section for a changed lane is a blocking finding unless the user explicitly accepts the risk; recommend `/speckit-smoke-tests <lane>`.
4. **The real changes:**
   - the repo must be on the work item's branch; otherwise say so and ask;
   - `git -C <path> fetch origin <integrationBranch>` (read-only; say so if offline);
   - `git -C <path> diff origin/<integrationBranch>...HEAD --stat`, `git -C <path> log origin/<integrationBranch>..HEAD --oneline` and `git -C <path> rev-parse HEAD`;
   - classify every changed file by lane (`repos.<name>.lanes`). Mockoon: a file outside `kioskScope` is a 🔴 Must Fix.

   Everything below is grounded in this diff. Never report a change that isn't there.
5. **Hub boundary:** any comment, string, test name or repo doc in the diff that cites the hub (`kiosk-hub`, `.claude`, `specs/`, a spec or a task), a committed hub artifact (`smoke-tests.md`, `finish.md`, screenshots) or a `SMOKE-TEST-SETUP` leftover is a 🔴 Must Fix ([hub constitution §4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)).
6. **Convergence:** for each changed lane, find the last `converge <lane>:` line in `tasks.md`'s Approval Notes and record it in the header. If there is none, or code was committed after the sha it names, recommend `/speckit-converge <lane>`. This is a 🟡 Should Fix, not a blocker.

The user's argument may narrow the scope, e.g. "skip the code review". Honor it, and record the reduced scope in the verdict.

**Stage flow.** The stages run in order. When a stage ends with a blocker (Stage 0 🔴, Stage 1 `Failed`, a 🔴 in Stage 2 or 3), ask with `AskUserQuestion`: **Stop here (Recommended)** or **Continue the remaining stages** for a complete picture. If the user stops, write `finish.md` with the stages run so far, the later ones `Not run`, and the verdict **Not Ready for PR**.

## Step 2 — Stage 0: work item alignment (Azure DevOps MCP, read-only)

Checks that nothing in the work item was left behind between Azure DevOps, `pbi.md` and `spec.md`. It runs first because a gap found here changes what the later stages review. It is per work item, so both repos' runs repeat it.

1. **Fetch the live work item** with the `wit_work_item` tool of the hub's `azure-devops` MCP server, using the same calls as [`/speckit-specify` Step 1](../speckit-specify/SKILL.md#step-1--fetch-the-work-item-azure-devops-mcp-read-only): `get` (`expand: "All"`), `list_comments` and `list_revisions`. Only revisions after the `fetched <ISO timestamp>` line in `pbi.md` matter.
   - If the server isn't connected, ask the user to enable it with `/mcp` and wait. If they decline, record Stage 0 as `Not run` and treat it as a blocking finding unless the user explicitly accepts the risk. Never fall back to `pbi.md` alone and call it a pass.
   - Never write to Azure DevOps or edit `pbi.md` ([hub constitution §8](../../../constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries)).
2. **Snapshot drift:** compare the live Title, Description, Acceptance Criteria, Repro Steps / System Info (bugs) and comments with `pbi.md`. Any requirement-bearing change after the snapshot, such as a new or reworded acceptance criterion or a comment that settles behaviour, is a finding. Name the revision or comment, with its date.
3. **Coverage:** split the live Description, Acceptance Criteria, Repro Steps and requirement-bearing comments into individual requirements, keeping the source wording. Map each one to `spec.md`:
   - `covered`: an FR, SC or acceptance scenario (reused or new) says it. Cite the ID.
   - `excluded`: Out of Scope, Assumptions or the Clarifications log records it on purpose. Cite the line.
   - `missing`: nothing in `spec.md` covers it, or the spec says something different.

   Match on meaning, not wording: `pbi.md` keeps the source language and `spec.md` is in English.
4. **Grading:** a `missing` requirement or a requirement-bearing drift is a 🔴 Must Fix. A drift that changes no requirement (e.g. a typo fix or a state change) is 🟢.
5. **If there is any 🔴:** list the gaps, each with a ready-to-paste `/speckit-addition <lane> "<add or amend FR/scenario X in spec.md from ADO <source>, then implement it in <area>>"` prompt. Say plainly when a gap looks like new scope: `/speckit-addition` will stop and ask for its own work item. When the drift came from Azure DevOps, note that `pbi.md` predates it. Then apply the stage flow.

## Step 3 — Stage 1: mechanical checks

The agent runs them (profile `## Build, lint and test`), from the repo root, and quotes the trimmed real output with the command that produced it.

- **app:** every step of the repo's `pre-flight-check` skill (read `<path>/.claude/skills/pre-flight-check/SKILL.md`) with its exact commands, which avoid paths the repo's deny rules block, plus `./gradlew :composeApp:testInternalDebugUnitTest` (profile → Pre-PR gate) and the profile's Coverage gate, so the PR checklist's coverage item rests on a real result.
  - A `SKIPPED` step is not a pass: list it. It blocks when it covers a lane that changed (e.g. the iOS app build with `iosApp/` changed), unless the user accepts it on record.
  - The lockfile-drift step regenerates the lockfiles and, on drift, leaves them in the working tree (the skill's own behaviour). Report it as `Failed` with the files; never commit or restore them for the user.
- **mockoon:** the profile's `## Quality gates` with its `## Build, lint and test` commands: every changed environment file is valid JSON; the merge check exits 0 (output to the scratchpad, never the repo); the kiosk environment starts on port 3002; each changed lever answers as the Mockoon repo's `docs/kiosk-levers.md` says (`curl`, status and body quoted); the contract copy matches `specs/VMS-Kiosk/VmsKiosk_v1.yaml`.

Results are `Passed`, `Failed`, `Skipped` or `Not run`; never claim one that didn't happen ([hub constitution §5](../../../constitution/hub/hub-constitution.md#5-operational-invariants)). A `Failed` step makes the verdict **Not Ready for PR**.

## Step 4 — Stage 2: code review

- **Code review**, two passes on the same diff range (`origin/<integrationBranch>...HEAD`), findings merged and deduplicated:
  - **[`code-reviewer`](../../agents/code-reviewer.agent.md) agent:** give it the work item folder, the repo path, the diff range, the lanes in the diff and the profile. It applies the repo's `.claude/agents/Code-Reviewer.md` as its lens and, when the diff touches auth/session, tokens or the `X-ISN-Account` blob, the scanner or visitor data, the repo's `.claude/agents/Security-Review.md` together with the hub's [`security-review`](../security-review/SKILL.md) skill.
  - **The built-in `code-review` skill** on the repo for correctness bugs. Effort `medium`; `high` when a contract, auth/session or the `shared` public API changed.
- **Quality gates:** check every item of the profile's `## Quality gates` (for the app: the `AGENTS.md` conventions — folder scheme, one declaration per file, `@Redacted`, telemetry classification, analytics name limits, no hand-edited generated services, strings per screen, design-system tokens, flags and lockfiles), as PASS or FAIL with `file:line` evidence.
- **Repo skills:** check that tasks listed in the Skills & Gates block went through their skill.
- **UI changes:** check them against the repo's `docs/design-system.md`. A value it doesn't document is an open question, not a failure. Collect every design-system deviation (repo `docs/design-system.md` §5) for the PR description.
- **Mockoon:** the mock never answers a shape the contract doesn't declare; a contract change states additive or breaking and names its consumers (hub constitution [§7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security), [§9](../../../constitution/hub/hub-constitution.md#9-api-compatibility-and-client-impact)).
- **Sort the findings:** 🔴 Must Fix · 🟡 Should Fix · 🟢 Looks Good.

## Step 5 — Stage 3: tablet & parity (UI lanes only)

`N/A` when neither `android` nor `ios` changed (Mockoon, `shared` only).

- **[`tablet-ux-reviewer`](../../agents/tablet-ux-reviewer.agent.md) agent:** the diff and the `smoke-tests.md` screenshots against the [tablet guidelines §3](../../../docs/engineering/tablet-guidelines.md#3-checklist-for-any-ui-visible-change) and the repo's `native-ux.md`.
- **[`parity-reviewer`](../../agents/parity-reviewer.agent.md) agent:** when both UI lanes changed, or one changed and the other already implements the screen. A difference that isn't a platform convention is a finding ([hub constitution §12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules)).
- **Design conformance:** read the `## Design conformance` tables in `smoke-tests.md`.
  - An iPad target below 98% whose deviation is a real layout, token or copy difference (not font rendering or live data) is 🔴.
  - A missing run for a screen that has a `design.md` is 🟡 unless the user accepts it (recorded).
  - Android is advisory: judge the layout, not the percentage.

## Step 6 — Stage 4: QA and spec

- **[`qa-reviewer`](../../agents/qa-reviewer.agent.md) agent**, with the [`qa-review`](../qa-review/SKILL.md) method: give it the work item folder, the repo path and the diff range.
  - Trace every acceptance scenario (reused repo Gherkin and new) and buildable SC to real evidence: Stage 1 tests or `smoke-tests.md`. Check every Evidence Matrix row.
  - UI lanes: landscape, Android tablet and iPad, real taps; agent-bridge actions aren't proof of a tap.
  - Verify each item of the spec's Security & Privacy Considerations with the `security-review` lens, and flag undocumented drift from the spec.
- **Process checklist**, written in `finish.md`:

  ```
  [ ] scope  [ ] ACs  [ ] tasks  [ ] evidence (landscape, both platforms)  [ ] observability  [ ] repo docs  [ ] risks
  ```

  - **tasks:** every task of this repo's lanes ticked or deferred;
  - **observability:** telemetry and analytics updates the plan named are done (profile quality gates);
  - **repo docs:** updated when behaviour they describe changed (app: `docs/feature-flags.md`, `docs/design-system.md`, `.claude/architecture.md`; Mockoon: `docs/kiosk-levers.md`);
  - **risks:** recorded in `finish.md`.
- **Coverage gaps:** a scenario with no evidence is a gap. It blocks unless the user explicitly accepts the risk; record the acceptance.

## Step 7 — Verdict

**Ready for PR** only when all of these hold:
- Stage 0 ran against the live work item and every requirement is `covered` or `excluded`, or the user accepted each gap on record;
- Stage 1 passed with real results, and no blocking `Skipped` step is left unaccepted;
- no 🔴 Must Fix in Stages 1–3;
- every acceptance scenario has evidence or a recorded risk acceptance, in landscape on both platforms for the UI lanes that changed;
- no open smoke-test failure;
- every task of this repo's lanes is done or explicitly deferred;
- checklists are complete, or the user proceeded past them on record.

Otherwise the verdict is **Not Ready for PR — <reasons>**. The verdict covers this repo only; it never approves the other one (§6).

## Step 8 — Write `<refinementDir>/finish.md`

One file per work item, one verdict per repo reviewed. On every run, rewrite this repo's verdict and sections and the shared Stage 0, keeping a one-line history of this repo's earlier verdicts; never change the other repo's sections.

```markdown
# Finish: ADO-<id> <title>

## Verdict — VMS.Kiosk.Mobile
**Verdict**: Ready for PR | Not Ready for PR — <reasons>
**Date**: <date> · **Branch**: <branch> · **Head**: <short sha> · **Lanes**: <changed lanes>
**Scope**: full | <what the user narrowed>
**Converge**: <lane — date, converged | Convergence n added, at sha | not run>, …
**Previous verdicts**: <date — verdict>, …
**PR**: <url, added by /speckit-pull-request>

## Verdict — Mockoon
(same fields, when Mockoon was reviewed)

## Stage 0 — Work item alignment
**ADO Rev**: <live rev> · **pbi.md snapshot**: <fetched timestamp> · **Drift**: none | <revs/comments>
| Work item requirement (source wording) | Source | spec.md | Status |

## <repo> — review
### Stage 1 — Mechanical
| Check | Command | Result |
#### Key output
### Stage 2 — Code review
🔴 Must Fix · 🟡 Should Fix · 🟢 Looks Good
| Quality gate | Status | Evidence |
### Stage 3 — Tablet & parity
### Stage 4 — QA and spec
| Scenario / SC / Evidence row | Lane | Evidence | Status |
<process checklist>
### Risk acceptances and overrides
### A. Out-of-code changes
### B. Pull request description
```

The verdict heading uses the repo's name in `workspace.config.json` (`VMS.Kiosk.Mobile`, `Mockoon`); `/speckit-pull-request` reads that line.

**A. Out-of-code changes.**
- Match the diff against the profile's `## Out-of-code checklist`.
- List only the categories the diff actually touches, as `- [ ]` items naming the specific flag, file, route or lever.
- Add the cross-repo dependency when there is one: the app relies on a new or changed Mockoon route or lever (the Mockoon PR, and its deployment from `master`), or the reverse. Add the plan's External Dependencies (e.g. the real BFF implementing a contract change), each with its work item.
- If nothing applies, write "No out-of-code changes detected". Note that this list is pasted into the PR or work item by hand.

**B. Pull request description** (no hub paths or references anywhere in it, §4):
- **App:** the repo's `create-pr` output format (read `<path>/.claude/skills/create-pr/SKILL.md`), which follows `.github/pull_request_template.md` (profile `## Identity`), at most 4000 characters:
  - **Title:** Conventional Commits `<type>(<scope>): <description>`, ≤ 100 characters (profile → PR title).
  - **Work Item:** `AB#<id>`, the ID from the branch, never guessed (the *Require Work Item* check needs it; a bare `#<id>` links a GitHub issue).
  - **Description:** 2–6 short bullets from the spec's summary and the actual diff. **No commit list**: GitHub shows the commits.
  - **Root Cause / Solution:** `bugfix/` branches only: the root cause from `research.md`'s "Root cause (verified in code)" section, the solution from the plan's Summary and the actual diff.
  - **Pre-flight Results:** the Stage 1 table: gates run and gates skipped.
  - **Links:** the work-item URL; a Figma link only if one appears in the artifacts.
  - **Testing Steps:** from the acceptance scenarios, grouped by story, with the mock lever each needs.
  - **Shared Components:** only when the diff touches the shared component paths `create-pr` names, with their consumers; never "verified" without evidence.
  - **Screenshots and Recordings** (UI only): an Android vs iPad table, one row per screen and state, cells left for the author to attach images. Under the body block in `finish.md` (outside the PR text), map each cell to its file in `smoke-tests-screenshots/`.
  - **Design-system deviations:** one line each from Stage 2, in `create-pr`'s format; omit the section when there are none.
  - **Checklist:** copied verbatim from the template, boxes unticked (`create-pr`); note beside it in `finish.md` which items the evidence supports.
- **Mockoon** (no template): title `<type>: <description>` per its profile's `## Commit messages` (convention not documented: say so); Description, Testing Steps (the `curl` per lever) and the work item, linked with `--work-items <id>`.

## Step 9 — Fixes and wrap-up

- For each 🔴 and 🟡 finding (Stage 0 gaps first), give a ready-to-paste `/speckit-addition <lane> "<what to change and where>"` prompt. Recommend only; don't invoke it.
- **Design review PDF** (app, **Ready for PR** only, when `android` or `ios` changed and `refinement/smoke-tests-screenshots/` has images): run `python3 -I .claude/skills/speckit-finish/scripts/design_review_pdf.py <work item folder>` and give the user the path it prints (`refinement/design-review-ADO-<id>.pdf`), to send to design review. It holds the cover (title, verdict, head), one Android vs iPad page per row of the §B screenshot map, the Figma baselines and the other landscape evidence (no portrait, `finding-*` or STG captures). The hub's `.gitignore` ignores `*.pdf`: never commit or attach it to the PR. If the script fails (e.g. no `sips` off macOS), say so and go on; the verdict does not depend on it.
- **Ready for PR:** say exactly "All stages passed. You can now run `/speckit-pull-request <app|mockoon>`."
- **Not Ready:** list the blockers and stop. Re-run `/speckit-finish <app|mockoon>` after the fixes.
- Remind the user to work through section A. When the other repo also changed, remind them it needs its own `/speckit-finish`.

## Rules

- Writes only `<refinementDir>/finish.md` and, when Ready for PR with a UI lane, the gitignored `<refinementDir>/design-review-ADO-<id>.pdf`. Never edits code, `pbi.md` or `spec.md`, never writes to Azure DevOps, never commits or pushes, never opens the PR. The only working-tree change it can cause is the pre-flight lockfile regeneration, which is reported and left to the user.
- Never fabricates a result, an ID, a link or a commit. Never runs an automated security scanner (§5). One repo per run.

## Differences from empower-hub's skill

| empower-hub | Here | Why |
|---|---|---|
| One stack repo per work item | `app` or `mockoon` per run; one `## Verdict — <repo>` per repo in the same `finish.md` | Gate 3 is per repo ([§6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates)) |
| Stage 1 from the profile, user or agent | The app's `pre-flight-check` steps + `:composeApp:testInternalDebugUnitTest` + coverage, run by the agent; `SKIPPED` is never a pass | Former `/speckit.review` Stage 1 |
| Code review with the hub lens and the style guide | Plus the repo's `Code-Reviewer.md` and `Security-Review.md` lenses, `AGENTS.md` conventions via the profile, design-system deviations | The repo owns its review rules (`REVIEW.md`) |
| QA stage + `cross-platform-reviewer` for sibling work items | Stage 3 tablet & parity (`tablet-ux-reviewer`, `parity-reviewer`, design conformance) and Stage 4 QA with the process checklist | Tablet-only, both platforms in one repo |
| Continue after a failed stage | Ask, with "Stop here" recommended | Former `/speckit.review` stopped at the first failing stage |
| PR description from the hub template | The repo's `create-pr` format: no commit list, Pre-flight Results, Android vs iPad screenshot table, design-system deviations, ≤ 100-character Conventional Commits title | The repo wins (§4) |
