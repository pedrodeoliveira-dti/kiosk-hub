# Current Hub Decisions

At-a-glance ledger of the kiosk hub's current governance decisions. It is an
index, not a second narrative: for the *why*, follow each link to the owning
file. Other docs link here instead of restating a rule. Keep it concise.

## Operating Model

- The hub holds no product source code; code changes happen only in
  `VMS.Kiosk.Mobile` (lanes `shared`, `android`, `ios`, `wrapper`) and the
  kiosk files of `Mockoon` (lane `mockoon`).
- Repo paths, lanes, profiles and branches come from `workspace.config.json`;
  presence is checked live with `ls`, never assumed.
- Hub artifacts are written in English (`pbi.md` keeps the work item's
  source language).
- Specs, plans, tasks and evidence live once, in this hub:
  `specs/pbis/<sprint>/ADO-<id>-<slug>/{description,refinement}/` (bugs under
  `specs/bugs/<sprint>/`), grouped by the work item's Azure DevOps sprint
  when `/speckit-specify` creates the folder (`PI17-S1`; `backlog` when
  unscheduled; since 2026-12-10). There is no stack level: one product repo
  with lanes. PO
  drafts made before a work item exists live in `docs/po/<feature-slug>/`.
- The hub is **not a git repository**. A work item is located by the app
  repo's branch (`feature|bugfix/ADO-<id>-<slug>`) or an explicit `#<id>`.
- Governance lives in `constitution/`: hub-wide in `constitution/hub/`, per
  repo in `constitution/<stack>/` (`kmp`, `mockoon`), files named
  `<scope>-<name>.md`.
- `dti-vms-ace` is a read-only reference for web kiosk precedent.

See [`hub-constitution.md`](hub-constitution.md) §2–§4.

## Lean Artifacts

- One primary artifact per workflow step; ask before creating or updating
  more than 2 files; stop and ask above 5.
- Spec Kit exception: under a work item's `refinement/`, `plan.md` may come
  with `research.md`, `data-model.md`, `quickstart.md` and `contracts/`;
  `/speckit-design` keeps `design.md` and `screenshots/` (Figma baselines);
  the `design-sensor` agent keeps `design-validation.json`; smoke tests keep
  `smoke-tests.md` plus `smoke-tests-screenshots/`; `design-sensor/` captures
  are disposable. Each
  is written only when it has content; later skills read them.

See [`hub-lean-artifact-policy.md`](hub-lean-artifact-policy.md).

## Repo Profiles and Lanes

- Everything repo-specific in the `speckit-*` skills (rule sources, lanes,
  quality gates, commands, repo skills, conventions, smoke-test recipes)
  comes from `constitution/<stack>/<stack>-speckit-profile.md`, registered in
  `workspace.config.json`. The repo's own docs win on conflict
  (constitution §4).
- A lane maps to one repo and its profile: `shared`, `android`, `ios`,
  `wrapper` → `kmp`; `mockoon` → `mockoon`.
- The agent runs builds and tests on every lane. Results are recorded only
  when they actually ran (constitution §5).

See [`.claude/skills/speckit-specify/SKILL.md`](../../.claude/skills/speckit-specify/SKILL.md#repo-profile-shared-with-the-later-spec-kit-skills).

## Gates

- Three formal human gates only: `plan.md` approved before
  `/speckit-tasks`, `tasks.md` approved before `/speckit-implement`, a
  `Ready for PR` verdict in `finish.md` before `/speckit-pull-request`.
- Gate 3 is per repo (app, Mockoon).

See [`hub-constitution.md#6-formal-human-gates`](hub-constitution.md#6-formal-human-gates).

## Lanes and Branches

- No multi-lane edits without a plan (`/orchestrate-feature`).
- One UI lane per session (`android` or `ios`), enforced by a `PreToolUse`
  hook; parallel platforms use parallel sessions on the same hub and app
  branch. `shared` goes with the first UI lane or alone.
- Branches: `feature/ADO-<id>-<slug>` (PBI, Task, Spike) and
  `bugfix/ADO-<id>-<slug>` (Bug), created by `/speckit-specify` in
  `VMS.Kiosk.Mobile` from `origin/native` — and in Mockoon from
  `origin/master` when the `mockoon` lane is in scope. Never pushed by a
  skill; never `git checkout native`.

See [`hub-constitution.md#11-lane-autonomy`](hub-constitution.md#11-lane-autonomy)
and [`.claude/hooks/enforce-one-lane-per-session.sh`](../../.claude/hooks/enforce-one-lane-per-session.sh).

## Tablet Rules

- Landscape only (ADR-0002, Accepted 2026-12-17); no phone layouts or
  devices; visitor data never outlives the flow; timers from the session
  `policy`; evidence side by side, Android tablet + iPad, in landscape.
- Search Picker is a centred modal on both tablets (ADR-0003, Accepted
  2026-12-18): Android dialog 596 dp, iPad `.form` sheet ~580 pt.

See [`hub-constitution.md#12-tablet-only-product-rules`](hub-constitution.md#12-tablet-only-product-rules),
[ADR-0001](adr/hub-adr-0001-kiosk-timers-from-session-policy.md),
[ADR-0002](adr/hub-adr-0002-tablet-orientation.md),
[ADR-0003](adr/hub-adr-0003-search-picker-centred-modal.md).

## Compatibility, Security, and Decisions

- A contract or mock change names affected consumers and states additive vs.
  breaking; installed builds keep working.
- Security review is manual; the never-log list applies to hub artifacts too.
- Decisions that outlive one work item are ADRs; ADRs are superseded, never
  edited.

See [`hub-constitution.md`](hub-constitution.md) §7, §9, §10 and
[`adr/hub-adr-process.md`](adr/hub-adr-process.md).

## MCP and Tooling

- MCP is opt-in tooling: every use starts from a skill the user invoked.
- `/speckit-specify` (and `/orchestrate-pbi`) fetches the work item through
  the hub's `azure-devops` MCP server (`.mcp.json`, pinned), read-only;
  `/speckit-finish` re-reads it, read-only.
- `technical-refinement` and `po-*` use it only when invoked, and write to
  Azure DevOps only after explicit confirmation; `pull-sprint-pbis`,
  `kiosk-metrics` and `bug-investigation`'s duplicate search use the
  `az boards` CLI.
- PRs: `gh pr create --draft --base native` (app) or `--base master`
  (Mockoon, on GitHub), after explicit confirmation, never through an MCP server.

See [`hub-constitution.md#8-mcp-and-external-tooling-boundaries`](hub-constitution.md#8-mcp-and-external-tooling-boundaries).

## Who Writes Product Code

- Inside the Spec Kit flow only `/speckit-implement` and `/speckit-addition`
  write product code; `/speckit-smoke-tests` edits are temporary, approved per
  batch, reverted and never committed.
- Outside it, exactly two narrow exceptions, one lane per run, after the
  user approves the change: `/quick-fix` and `add-feature-flag`. Neither
  satisfies a gate.

See [`hub-constitution.md#4-repository-boundary`](hub-constitution.md#4-repository-boundary).

## Code Exploration

- Check `VMS.Kiosk.Mobile/graphify-out/graph.json` and use `graphify query`
  before grepping the app repo. Native code is on `origin/native`; read it
  with `git show origin/native:<path>` when the checkout is elsewhere.

See [`CLAUDE.md`](../../CLAUDE.md#code-exploration).

## Release Notes

- New command, agent, skill, hook, workflow or major capability → entry in
  `CHANGELOG.md` in the same change.

See [`CHANGELOG.md`](../../CHANGELOG.md).

## Deferred Decisions

- Owner / approver for amending the constitution and accepting ADRs
  (constitution §13).
- Repo orientation drift: ADR-0002 settled landscape only for the hub; the
  repo's `native-ux.md` §5, iPad `Info.plist` and `KioskOrientation` still
  allow portrait and need a repo work item.
