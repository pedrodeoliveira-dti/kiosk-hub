<!--
  SYNC IMPACT REPORT
  ==================
  Version: 1.0.0 → 1.1.0 (MINOR: the hub is now a git repository)
  Requested by: Wagner Duarte, in chat, 2026-12-18
  Modified sections:
    - §3: "not a git repository" → git repository (default branch main);
      one hub branch per work item, same name as the product branch,
      created by /speckit-specify; the user commits and pushes, no skill does
  Removed: none
  Dependent files:
    ✅ hub-current-decisions.md, hub-lean-artifact-policy.md
    ✅ skills speckit-specify, speckit-implement, speckit-pull-request,
       orchestrate-pbi, commit-message, speckit-constitution, sync-context,
       refresh-hub-docs, kiosk-translation; agent documentation-maintainer
    ✅ CLAUDE.md, README.md, CHANGELOG.md, .ai/symbols.yaml
  Deferred TODOs: RATIFICATION_DATE
-->
<!--
  SYNC IMPACT REPORT
  ==================
  Version: unversioned → 1.0.0 (first version line; restructured to the
    empower-hub layout, which is the reference model for ISN hubs)
  Requested by: Pedro de Oliveira, in chat, 2026-12-04
  Modified sections:
    - Layout: constitution/KIOSK-HUB-CONSTITUTION.md → constitution/hub/
      hub-constitution.md; numbering follows empower-hub §1–§11, then
      §12 Tablet-Only Product Rules (kiosk only) and §13 Amendment
    - Commands: .claude/commands/speckit.* → speckit-* skills; /speckit.review
      → /speckit-finish (gate 3 verdict in finish.md); /speckit.validate →
      /speckit-smoke-tests; pr-evidence.md → smoke-tests.md + finish.md
    - Work item folders: specs/<pbis|features|bugs>/<id>-<slug>/ →
      specs/pbis|bugs/ADO-<id>-<slug>/{description,refinement}/ (no stack
      level: one product repo with lanes); PO drafts in docs/po/
    - Branches: task/<id>-<slug> → feature|bugfix/ADO-<id>-<slug>
      (task/ is not a type the app repo's create-pr accepts)
    - §4: + /speckit-addition, /speckit-smoke-tests (temporary edits),
      /quick-fix and add-feature-flag as the only writers of product code
    - §8: the hub registers its own azure-devops MCP server (.mcp.json);
      /speckit-specify needs it (was: az boards only)
    - ADRs moved to constitution/hub/adr/
  Removed: none (every rule of the unversioned text is kept)
  Dependent files:
    ✅ constitution/hub/hub-engineering-principles.md — 1.0.0
    ✅ constitution/hub/hub-current-decisions.md, hub-lean-artifact-policy.md
    ✅ constitution/kmp/, constitution/mockoon/ profiles
    ✅ workspace.config.json, skills, agents, CLAUDE.md, README.md, .ai/
  Deferred TODOs: RATIFICATION_DATE
-->

# VMS Kiosk Hub Constitution

## 1. Purpose

**kiosk-hub** orchestrates AI-assisted engineering work for the VMS Kiosk
(CheckPoint) native app. It holds **no product source code**. It turns an
Azure DevOps work item into a spec, a per-lane plan, tasks, an
implementation, a reviewed result and a draft PR, coordinating one Kotlin
Multiplatform repository (and the kiosk part of Mockoon) rather than
replacing either.

Nothing here is generic engineering advice: every rule exists to make a
`speckit-*` skill, agent or artifact enforceable.

## 2. Repository Scope

| Repository | Lanes | Git host | Integration branch |
|---|---|---|---|
| `VMS.Kiosk.Mobile` | `shared` (`shared/`), `android` (`composeApp/`), `ios` (`iosApp/`), `wrapper` (`wrapper/`) | GitHub | `native` |
| `Mockoon` | `mockoon` (kiosk files only: `workspace.config.json` → `kioskScope`) | Azure DevOps | `master` |

Paths, lanes, profiles, integration and protected branches come from
`workspace.config.json`; never hardcode a path. Whether a repo is cloned is
checked live with `ls <path>`; never write analysis about a repo that is not
on disk.

- `wrapper` is the legacy WebView kiosk released from `master`. It is out of
  scope unless the work item names it.
- The Mockoon repo is shared with other projects: touch only the kiosk files
  listed in `kioskScope`.
- `dti-vms-ace` (the VMS web hub) is a **read-only reference**: skills read
  its wiki, business-rule docs and specs to reuse decisions the web kiosk
  already made; nothing writes to it.

## 3. What the Hub Owns

- workflow orchestration (`.claude/skills/`, which holds every slash
  command, `.claude/agents/`, `.claude/hooks/`)
- durable artifacts (`specs/pbis/`, `specs/bugs/`: one folder per work item;
  `docs/po/`: PO drafts before a work item exists)
- product and engineering documentation (`docs/product/`,
  `docs/engineering/`, `docs/translations/`)
- governance: this constitution, `hub-engineering-principles.md`, the
  decisions ledger, the lean artifact policy and the ADRs (`adr/`) in
  `constitution/hub/`, and each repo's Spec Kit profile in
  `constitution/<stack>/` (`kmp`, `mockoon`)

The hub does **not** own: product source code, deployment, CI/CD, secrets,
signing, infrastructure, release approval, or a repository's own
code-review process. `/speckit-finish` checks an implementation against the
spec, plan and tasks; it does not replace the repository's review.

The hub is a **git repository** (default branch `main`). Each work item's
hub artifacts live on a hub branch with the same name as its product branch
(`feature|bugfix/ADO-<id>-<slug>`), created by `/speckit-specify`. The user
commits and pushes hub changes; no skill does. A skill that rewrites a hub
file in bulk says so before writing.

## 4. Repository Boundary

- `/speckit-implement` may modify a product repository only when explicitly
  invoked, for one lane run (see [Section 11](#11-lane-autonomy)), and only
  against an approved `tasks.md` (see [Section 6](#6-formal-human-gates)).
  `/speckit-addition` may do the same for a small follow-up change, after
  the user approves its `spec.md` and `tasks.md` edits.
- Exactly two skills may write product code outside the Spec Kit flow,
  each in one lane per run and only after the user approves the change:
  `/quick-fix` (a broken test, build error or narrow bug within its
  eligibility limits — no contract, auth/session, scanner, visitor-data,
  UI-style, CI or dependency change) and `add-feature-flag` (one flag in
  the shared `FeatureFlagProvider`, read by both apps). Neither satisfies or
  replaces a formal gate.
- `/speckit-smoke-tests` may make **temporary** edits in the app repo (and
  the kiosk Mockoon files) to reach a test state: each batch approved by the
  user first, every app-code line marked with the profile's marker,
  reverted before the next batch, never committed.
- No skill writes on a protected branch (`protectedBranches` in
  `workspace.config.json`: `master`, `native`, `native-release`, `release/*`
  for the app; `master`, `main` for Mockoon) or runs `git checkout native`.
  Work branches start from `origin/<integrationBranch>`.
- **The repository wins over the hub.** The app's `AGENTS.md`,
  `.claude/architecture.md`, `docs/design-system.md` and
  `docs/plans/kiosk-native-rewrite/native-ux.md` override hub-level
  assumptions for anything inside the repo. When they disagree with a hub
  doc, follow the repo and record the drift in
  [`docs/engineering/sources-of-truth.md`](../../docs/engineering/sources-of-truth.md).
- The repo's own skills (`create-feature-screen`, `add-api-call`,
  `generate-previews`, `pre-flight-check`, `create-pr`) are preferred over
  hand-written code.
- The hub must not copy product source code into hub artifacts beyond a
  short excerpt needed to explain a finding — never whole files.
- **Product code never references the hub.** No comment, string, test name
  or repo doc in `VMS.Kiosk.Mobile` or `Mockoon` may cite `kiosk-hub`, its
  `.claude/`, `docs/`, `specs/` or `constitution/`, or a hub artifact. Hub
  artifacts (`smoke-tests.md`, `finish.md`, screenshots) are never committed
  to a product repo. `/speckit-implement` and `/speckit-finish` check this.

## 5. Operational Invariants

Any skill **must refuse to proceed**, and say what is missing, when:

- a required artifact is missing (no `plan.md` for `/speckit-tasks`, no
  `tasks.md` for `/speckit-implement`)
- a required approval is missing — unless the user gives an explicit,
  in-the-moment override, which is recorded in the artifact's Approval
  Notes, never silently applied
- it would invent architecture, endpoints, copy, timers, numeric limits or
  business rules — the gap becomes an Open Question instead (timers come
  from the session `policy`: [ADR-0001](adr/hub-adr-0001-kiosk-timers-from-session-policy.md))
- it would write on a protected branch, or write in both UI lanes
  (`android` and `ios`) in one session
- `/speckit-pull-request` is requested without a `Ready for PR` verdict for
  that repo in the work item's `finish.md` — the user may still proceed, but
  only after an explicit warning (see [Section 6](#6-formal-human-gates))
- a validation result would be reported as passed without it having run (or
  been reported by the user) — a step that could not run is `Not run` with
  the reason
- it would read or print `shared/secrets/*.properties`, `local.properties`,
  `google-services.json`, `GoogleService-Info.plist`, keystores, `*.p12` or
  `*.mobileprovision`, or edit `project.pbxproj`
- product code would be written into the hub
- it would change CI/CD (`azure-pipelines*.yml`), signing, secrets,
  infrastructure or release configuration
- it would add, remove or bump a dependency, or write lockfiles, without the
  approved plan saying so
- it would commit, push, deploy or create a PR as a side effect —
  `/speckit-pull-request` shows the draft and asks before it runs
  `gh pr create` or `az repos pr create`
- it would run, invoke or simulate an automated security scanner — security
  review is manual
- hub content would be written in a language other than English (`pbi.md`
  keeps the work item's source language verbatim)

**The hub must not create excessive artifacts by default.** See
[`hub-lean-artifact-policy.md`](hub-lean-artifact-policy.md).

## 6. Formal Human Gates

| Gate | Required Before | Artifact | Required Status |
|---|---|---|---|
| 1 Plan approval | `/speckit-tasks` | `plan.md` | `Approval Status: Approved` |
| 2 Tasks approval | `/speckit-implement` | `tasks.md` | `Approval Status: Approved` |
| 3 Review verdict | `/speckit-pull-request` | `finish.md` (`/speckit-finish`) | `Ready for PR` for that repo |

**No other formal gates are introduced.** Gate 3 is per PR: one verdict for
the app repo (all lanes on its branch) and one for Mockoon when it changed.
Approving one repo's verdict never approves the other's.

A decision made outside these gates is still recorded where it belongs: a
scope or approach decision in `plan.md`'s Approval Notes, a task-level
decision in `tasks.md`'s Approval Notes, a review finding or risk acceptance
in `finish.md`, a spec ambiguity resolution in the spec's Clarifications or
Open Questions.

## 7. Third-Party Contracts, Observability, and Security

- The kiosk BFF contract is `Mockoon/specs/VMS-Kiosk/VmsKiosk_v1.yaml`; the
  mock never answers with a shape the contract does not declare. A plan
  states whether a contract change is **additive or breaking**, which
  consumers it affects and which levers in `Mockoon/docs/kiosk-levers.md`
  change. `/speckit-plan` and `/speckit-finish` flag a breaking change
  explicitly.
- Generated API services under `shared/.../kiosk/services/` are regenerated
  by script, never edited by hand.
- Analytics and logging follow the app's `AGENTS.md` (MVI telemetry
  classification, `@Redacted` fields, Firebase name limits). These
  conventions live in the repo, not in a hub doc.
- **Never log** passwords, OTP codes, tokens, Authorization headers,
  `X-ISN-Account` blobs, secrets or visitor PII — in product code or in a
  hub artifact's own examples and screenshots.

## 8. MCP and External Tooling Boundaries

The hub registers its own `azure-devops` MCP server in `.mcp.json`, pinned
to a package version (org `isnsoftware`, project `ISN`). It is **opt-in
tooling**: every use starts from a skill the user invoked; nothing calls it
silently.

- `/speckit-specify` (and `/orchestrate-pbi`, which runs it) requires it to
  fetch the work item, read-only. `/speckit-finish` re-reads the live work
  item with it, read-only.
- `technical-refinement` and the `po-*` skills use it only when the user
  invokes them, and write to Azure DevOps only after explicit confirmation.
- `pull-sprint-pbis`, `kiosk-metrics` and `bug-investigation`'s duplicate
  search query Azure DevOps with the `az boards` CLI.
- `/speckit-pull-request` creates PRs with `gh pr create` (app, GitHub) or
  `az repos pr create` (Mockoon), after explicit confirmation — never
  through an MCP server.
- The app repo registers Serena and the `isn-agent-bridge` MCP in its own
  `.mcp.json`; the hub does not register them. The Figma MCP (claude.ai
  connector) is used by `/speckit-design`, `figma-flow-parity` and
  `refresh-hub-docs` when the user runs them.

## 9. API Compatibility and Client Impact

A change to the kiosk contract, a Mockoon route or lever, or any behavior
the app depends on must name the consumers it affects: the native app
(both platforms), the legacy wrapper/web kiosk where it shares the BFF, and
any other ISN app that shares the data (QuickCheck statuses, requirement
types, ISN ID barcode).

An additive change (a new optional field) carries materially different
risk from a breaking one (a removed field, a changed status code) —
`plan.md` states which it is, per
[Section 7](#7-third-party-contracts-observability-and-security). Installed
kiosk builds cannot update instantly: a contract change keeps working for a
version that has not updated, or `plan.md` states the flag or rollout that
covers it. The kiosk Mockoon must mirror the contract the app will receive;
a mock that drifts from the contract is a defect in the hub's validation
story.

## 10. Security and Privacy Rules

The kiosk is an **unattended, shared device** used by visitors who are not
its owner. Security and privacy are considered for every change, with extra
care for: the Auth0 session and its heartbeat, the `X-ISN-Account` blob,
visitor PII and how long it lives, the camera/scanner, `isnkiosk://` deep
links, DevOptions, the network inspector and the agent bridge (kept out of
release builds), secrets files, logging and analytics.

The never-log list in
[Section 7](#7-third-party-contracts-observability-and-security) applies
identically to hub artifacts and runtime logs. Security review is manual and
spec-driven (`security-review` skill): record verified / not verified /
unable to verify, never a guess.

## 11. Lane Autonomy

One work item usually spans several lanes of one repository (and sometimes
the kiosk Mockoon files). It is planned once in the hub and executed per
lane.

- **Plans and specs are shared; execution is per lane.** `plan.md` and
  `tasks.md` have one section per lane in scope. Order is almost always
  `mockoon` (if the contract or a lever changes) → `shared` → `android` and
  `ios`.
- **One UI lane per session.** A session never writes in both `android`
  (`composeApp/`) and `ios` (`iosApp/`); parallel work uses parallel
  sessions on the same hub and the same app branch (enforced by
  `.claude/hooks/enforce-one-lane-per-session.sh`). `shared` is implemented
  in the same run as the first UI lane, or on its own. A Swift call site
  broken by a `shared` change is part of the `ios` lane's tasks, never
  silently patched.
- **Lane-scoped skills take one lane run at a time.** `/speckit-implement`,
  `/speckit-converge`, `/speckit-addition` and `/speckit-smoke-tests` take a
  lane argument (`mockoon`, `shared`, `android`, `ios`, `shared+android` /
  `shared+ios`, or `wrapper` when the spec's Scope names it). `/speckit-finish` and `/speckit-pull-request` work per
  repo: the app (every lane on its branch) or Mockoon.
- **No fourth formal gate.** The three gates in
  [Section 6](#6-formal-human-gates) cover every lane of the work item;
  gate 3 is per repo.
- **Android and iPad parity is checked, not assumed** — by `/speckit-finish`
  with the `parity-reviewer` agent.
- **A lane ships ahead of another only when compatibility is addressed**,
  per [Section 9](#9-api-compatibility-and-client-impact).

## 12. Tablet-Only Product Rules

The app ships only to Android tablets (smallest width ≥ 600dp) and iPad
(`TARGETED_DEVICE_FAMILY = 2`).

- **Landscape first, portrait must fill.** iPadOS 26 and Android 16 ignore
  an app's orientation lock on large screens, so a layout uses the window
  size, never a fixed landscape frame (repo `native-ux.md` §5;
  [ADR-0002](adr/hub-adr-0002-tablet-orientation.md)).
- **No phone assumptions:** no phone-only previews, no phone simulators or
  emulators in validation, no compact-width layouts as the default.
- **Unattended shared device.** Visitor data never outlives the visitor's
  flow: no visitor PII in logs, caches or analytics, and a flow left idle
  returns home on the session `policy` timers (from the BFF, never
  hardcoded).
- **Parity:** the same step on Android and iPad behaves the same unless the
  difference is a platform convention (repo `native-ux.md` §1, §3). A
  non-convention difference is a review finding.
- **Proof is side by side:** screenshots of every touched screen on an
  Android tablet and an iPad, same step, same mock data, in landscape and
  portrait (repo `native-ux.md` §6).

Checklists: [`docs/engineering/tablet-guidelines.md`](../../docs/engineering/tablet-guidelines.md).

## 13. Amendment and Precedence

This constitution and
[`hub-engineering-principles.md`](hub-engineering-principles.md) govern how
work is done in this hub. Changes to either are deliberate and visible
(`/speckit-constitution`), never edits made in passing.

- **Constitution wins over engineering principles.** If the two disagree,
  this document is authoritative.
- **Product repository documentation wins for implementation details
  inside that repository** ([Section 4](#4-repository-boundary)). This
  constitution governs the hub's process, not the repo's engineering
  standards.
- **Hard rules are not waivable by convenience.** A gate override
  ([Section 6](#6-formal-human-gates)) is the one built-in exception, and it
  is always recorded.

[`hub-current-decisions.md`](hub-current-decisions.md) is the day-to-day
ledger this constitution is checked against by `/sync-context`; a change
here keeps the ledger consistent in the same pass. Decisions that outlive
one work item are ADRs in [`adr/`](adr/hub-adr-process.md): written as
Proposed by the hub, accepted by a person, never edited after the fact
(superseded instead).

> **Open Question:** No owner or approval authority is defined yet for
> amending this constitution or accepting ADRs. Until it is, a change to a
> governing document needs explicit sign-off from whoever owns the kiosk hub
> initiative.

**Version**: 1.1.0 | **Ratified**: TODO(RATIFICATION_DATE) | **Last amended**: 2026-12-18
