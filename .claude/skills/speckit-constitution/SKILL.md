---
name: speckit-constitution
description: Propose, and only after explicit sign-off apply, an amendment to the VMS Kiosk hub's governance — the hub constitution, engineering principles, decisions ledger, lean artifact policy, ADR process, or a repo's Spec Kit profile (kmp, mockoon) — with a semver bump, a Sync Impact Report and the dependent skills, agents, hooks and docs kept in sync. Never edits a product repo. User-invoked.
argument-hint: "\"<the change and why>\""
disable-model-invocation: true
---

# speckit-constitution

Ported from empower-hub's `speckit-constitution` (itself from `MyIsn.iOS`). The kiosk hub had no equivalent. It amends the **hub's** governance in `constitution/hub/` and the repo profiles in `constitution/<stack>/` that every `speckit-*` skill reads. Product repos own their in-repo rules (`AGENTS.md`, `REVIEW.md`, `.claude/architecture.md`, `docs/design-system.md`, `native-ux.md`; Mockoon's `docs/kiosk-levers.md`); this skill never edits them.

Changes to governing documents are deliberate and visible, never silent edits in passing ([hub constitution §13](../../../constitution/hub/hub-constitution.md#13-amendment-and-precedence)). No owner or approval authority is defined yet (§13 Open Question): until one is, an amendment needs explicit sign-off from whoever owns the kiosk hub initiative, named in chat.

## Step 1 — Classify the change

| Target | File | Versioned? |
|---|---|---|
| Hub constitution | `constitution/hub/hub-constitution.md` | Yes (semver) |
| Engineering principles | `constitution/hub/hub-engineering-principles.md` | Yes (semver) |
| Decisions ledger | `constitution/hub/hub-current-decisions.md` | No; it's an index and must match the documents above |
| Lean artifact policy | `constitution/hub/hub-lean-artifact-policy.md` | No; keep the ledger's Lean Artifacts section consistent |
| ADR process and template | `constitution/hub/adr/hub-adr-process.md`, `hub-adr-template.md` | No. ADRs themselves are never amended: a changed decision is a new ADR and the old one is superseded ([process](../../../constitution/hub/adr/hub-adr-process.md)) |
| Repo profile | `constitution/kmp/kmp-speckit-profile.md`, `constitution/mockoon/mockoon-speckit-profile.md` | No; update its "Facts read … on <date>" line |

- **No stack constitution** exists for `kmp` or `mockoon` today. If one is added under `constitution/<stack>/`, it is versioned per its own Governance section and its repo team's lead is the approver ([repo profile contract](../speckit-specify/SKILL.md#repo-profile-shared-with-the-later-spec-kit-skills)).
- **Profile change driven by a repo change:** cite the repo file and commit it came from (`git -C <path> show origin/<integrationBranch>:<file>`; app `origin/native`).
- **Repo rule wrong at the source:** say so, point to the drift table in [`docs/engineering/sources-of-truth.md`](../../../docs/engineering/sources-of-truth.md), and stop. The fix belongs to that repo's team (§4: the repository wins).

## Step 2 — Draft

1. Read the current text of every target, including the Sync Impact Report comment at the top of a versioned document (the 1.0.0 report in `hub-constitution.md` is the model).
2. Draft the exact edits.
   - Each rule is declarative and testable, with its rationale.
   - Keep the section numbering stable: skills, agents and docs cite "hub constitution §N" and its anchors. A renumbering is a MAJOR change and every citation is a dependent.
   - Never weaken a hard rule for convenience (§13). A missing fact is `TODO(<FIELD>)` plus an entry in the report.
3. **Version bump:**
   - **MAJOR:** a rule is removed or redefined incompatibly, or sections are renumbered.
   - **MINOR:** a rule or section is added, or guidance is materially expanded.
   - **PATCH:** wording, clarification, links.
   - If the bump is ambiguous, explain your reasoning before choosing.

## Step 3 — Dependent files

Search the hub (excluding the product repo folders) for every file that restates or relies on the changed rule:

| Changed area | Usually affects |
|---|---|
| Product-repo edits, operational invariants (§4, §5) | `speckit-implement`, `speckit-addition`, `speckit-smoke-tests`, `quick-fix`, `add-feature-flag`, `.claude/settings.json` (deny rules), `.claude/hooks/run-repo-hooks.sh` |
| Gates (§6) | `speckit-plan`, `speckit-tasks`, `speckit-implement`, `speckit-finish`, `speckit-pull-request`, `orchestrate-pbi`, the ledger's Gates section, `README.md` |
| Contracts, security (§7, §9, §10) | the profiles' `## Quality gates`, `code-reviewer`, `qa-reviewer`, `security-review`, `speckit-plan`, `speckit-finish` |
| MCP and tooling (§8) | `.mcp.json`, `speckit-specify`, `speckit-finish`, `technical-refinement`, `po-*`, `orchestrate-pbi`, `pull-sprint-pbis`, `kiosk-metrics`, `bug-investigation`, the ledger |
| Lane autonomy (§11) | `.claude/hooks/enforce-one-lane-per-session.sh`, the lane argument in `speckit-specify`, the lane-scoped skills, `workspace.config.json` (lanes), `README.md` |
| Tablet rules (§12) | `docs/engineering/tablet-guidelines.md`, `tablet-ux-reviewer`, `parity-reviewer`, `design-sensor`, `speckit-smoke-tests`, `qa-review`, the ADRs it cites |
| Lean policy | the ledger, the folder contract in `speckit-specify`, skills that write extra artifacts |
| A profile section's name or meaning | the repo profile format in `speckit-specify` and every `speckit-*` skill and agent citing that section |
| Branches, protected branches, integration branch | `workspace.config.json`, the profiles' `## Identity`, `speckit-specify`, `speckit-implement`, `speckit-pull-request`, `.claude/settings.json` |

Also check `CLAUDE.md`, `README.md`, `.claude/agents/*.agent.md` and `agents.md`, `.ai/symbols.yaml`, the other `constitution/hub/` files and the ledger. Mark each file **update** or **unaffected**.

## Step 4 — Sync Impact Report and sign-off

Show the whole proposal:

```
Sync Impact Report
Version: <old> → <new> (<bump> — <why>)
Requested by: <name>, in chat, <date>
Modified rules: <§ / old title → new title>
Added: … · Removed: …
Dependent files: <path — update | unaffected>
Deferred TODOs: …
```

Then ask for explicit sign-off: who approves (the owner of the kiosk hub initiative, by name), and "Apply this amendment? (yes/no)". Edit nothing before a "yes" naming the approver.

## Step 5 — Apply the approved amendment

1. Edit the targets.
   - For a versioned document, update the version and dates (`**Version**`, `**Last amended**`) and prepend the Sync Impact Report as an HTML comment, including the approver and date.
   - Keep the ledger consistent in the same pass (§13).
2. Update the dependent files marked **update**. Follow the [lean policy](../../../constitution/hub/hub-lean-artifact-policy.md#file-creation-limits): above 5 files, ask whether to continue or split into phases.
3. Report what changed, file by file. The Sync Impact Report comment is the amendment's record; Step 6 offers the hub commit message and the user commits. If the amendment creates a new skill, agent, hook or workflow, add its `CHANGELOG.md` row too.

## Step 6 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Never edits product repos, CI/CD, secrets or release configuration.
- Never applies without the explicit sign-off of a named approver.
- Never leaves dependent files silently out of date: each one is updated or listed as pending.
- **Scope guard.** Does only governance work. Any other request in the input (a feature, code, a refactor, a build) is left undone and listed under **Next Actions** in the report, with the skill that handles it (e.g. `/speckit-specify`). Ask when it's unclear whether something is governance.

## Differences from empower-hub's skill

| empower-hub | Here | Why |
|---|---|---|
| Stack profiles for `ios`, `android`, `mockoon`; an iOS stack constitution | Repo profiles for `kmp` and `mockoon`; no stack constitution today | One KMP repo with lanes |
| Approver per §12 Open Question | Approver per §13 Open Question: the owner of the kiosk hub initiative, named in chat | Kiosk numbering (§12 is the tablet rules) |
| Commit message for the hub at the end | Same, offered in Step 6 (`commit-message hub`), the user commits; the Sync Impact Report stays the amendment's record | The hub is a git repository since 2026-12-18 |
| Dependent table for two apps and the one-repo hook | Adds the lane hook, `workspace.config.json`, tablet rules and the deny rules in `.claude/settings.json` | Lanes, tablets and the forwarded repo rules |
