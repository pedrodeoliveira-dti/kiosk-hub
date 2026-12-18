---
name: sync-context
description: Audit the kiosk hub for drift — hub files vs each other and the governance ledger, the kmp and mockoon profiles vs the repos (VMS.Kiosk.Mobile on origin/native, the kiosk Mockoon files), and the known-drift table in docs/engineering/sources-of-truth.md — then apply only the fixes the user approves. Docs digested from external sources are refreshed by refresh-hub-docs, not here.
argument-hint: "[optional focus, e.g. governance, skills, profiles, kmp, mockoon, sources-of-truth]"
allowed-tools: Read, Glob, Grep, Edit, Bash(ls:*), Bash(find:*), Bash(git -C * log:*), Bash(git -C * status:*), Bash(git -C * show:*), Bash(git -C * ls-tree:*)
---

# sync-context

Drift-control skill. **Audit first: every run produces a drift report and stops. It never edits a file before the user approves.**

## What it reads

- [`constitution/hub/hub-current-decisions.md`](../../../constitution/hub/hub-current-decisions.md) — the ledger everything else is checked against
- `constitution/**/*.md` (hub rules, ADRs, the `kmp` and `mockoon` profiles), `CLAUDE.md`, `README.md`
- `docs/engineering/` (`sources-of-truth.md`, `tablet-guidelines.md`) and the indexes `docs/product/README.md`, `docs/translations/README.md`
- `.claude/agents/` (+ `agents.md`), `.claude/skills/*/SKILL.md`, `.claude/hooks/`, `.claude/settings.json`, `.mcp.json`
- `workspace.config.json`, `.ai/repo.yaml`, `.ai/symbols.yaml`, `CHANGELOG.md`
- The product repos, read-only, paths from `workspace.config.json` (`ls` first): VMS.Kiosk.Mobile on `origin/native` (`git -C <path> show origin/native:<file>`, `git -C <path> ls-tree -r --name-only origin/native <dir>`; `graphify query` first when `graphify-out/graph.json` exists), Mockoon's `kioskScope` files on `origin/master`. Only to verify hub claims. Use the remote-tracking refs as they are and give their commit and date in the report; never fetch.

If an argument is given, audit only that area.

## Audit checks

**A. Hub-internal drift**

| Check | Finding if... |
|---|---|
| Broken links / referenced files | a path or anchor in `CLAUDE.md`, `README.md`, a skill, an agent or a doc does not exist |
| Catalog vs. disk | an agent or skill exists but is missing from `agents.md` / `README.md` / `.ai/symbols.yaml`, or is listed but absent; a `symbols.yaml` description that no longer matches the file's frontmatter |
| Release notes | a skill, agent or hook exists with no `CHANGELOG.md` row |
| Ledger vs. rules | a rule in the ledger contradicts the constitution, a skill, a hook or `settings.json` (e.g. the lane hook vs [§11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy), the deny list vs [§5](../../../constitution/hub/hub-constitution.md#5-operational-invariants)) |
| Config vs. rules | `workspace.config.json` repos, lanes, `protectedBranches`, `integrationBranch` or `kioskScope` differ from [§2](../../../constitution/hub/hub-constitution.md#2-repository-scope) / [§4](../../../constitution/hub/hub-constitution.md#4-repository-boundary) or the profiles' `## Identity` and `## Lanes` |
| Duplicated rules | the same governance rule is restated in full in more than one file (the owning file per [`hub-lean-artifact-policy.md`](../../../constitution/hub/hub-lean-artifact-policy.md) keeps it; others should link) |
| Workflow consistency | `CLAUDE.md` / `README.md` workflow steps, gate names, lane grammar or branch convention (`feature\|bugfix/ADO-<id>-<slug>`) differ from the `speckit-*` skills; a file still names something that no longer exists (`.claude/commands/`, `/speckit.validate`, `/speckit.review`, `pr-evidence.md`, `task/` branches, old `docs/` or `constitution/` paths, a removed skill such as `pbi-clarification`) |
| Language | a hub artifact is not in English (`pbi.md` keeps the work item's language) |

**B. Hub-vs-reality drift**

| Check | Finding if... |
|---|---|
| [`constitution/kmp/kmp-speckit-profile.md`](../../../constitution/kmp/kmp-speckit-profile.md) | its lanes, rule sources, commands, quality gates, repo skills, PR template or commit convention differ from the app's `AGENTS.md`, `.claude/skills/`, `.github/pull_request_template.md` on `origin/native`; or the commit in its "Facts read … at `origin/native`" line is older than `git -C <path> log -1 origin/native` and the files it cites changed since (`git -C <path> log <sha>..origin/native -- <files>`) |
| [`constitution/mockoon/mockoon-speckit-profile.md`](../../../constitution/mockoon/mockoon-speckit-profile.md) | its commands, kiosk scope or levers differ from the Mockoon repo (`README.md`, `docs/kiosk-levers.md`, `specs/VMS-Kiosk/VmsKiosk_v1.yaml`, `scripts/merge-configs.js`) |
| [`docs/engineering/sources-of-truth.md`](../../../docs/engineering/sources-of-truth.md) — maps | a "Read" path no longer exists on `origin/native` or in Mockoon, or a repo doc, skill or agent exists that the map omits |
| `docs/engineering/sources-of-truth.md` — Known drift | a row the repos have since fixed (**Stale**: propose removing it or marking it resolved), or a drift this audit found with no row (**Incomplete**) |
| [`docs/engineering/tablet-guidelines.md`](../../../docs/engineering/tablet-guidelines.md) §1 | the targets differ from the repo's configuration |

Classify every finding **Stale** (says something now false) or **Incomplete** (true but missing something). Do not report stylistic differences.

**Depth.** For an area with many claims to verify (a profile, the drift table), run the [`documentation-maintainer`](../../agents/documentation-maintainer.agent.md) agent on that area and merge its findings into the report. It proposes only.

**Not here.** The docs that digest external sources are refreshed by [`refresh-hub-docs`](../refresh-hub-docs/SKILL.md), not re-derived by this skill: `docs/product/product-overview.md` (ADO wiki), `design-reference.md` + `figma/` (Figma), `web-kiosk-reference.md` (`dti-vms-ace`), `docs/product/features/*` (from the code) and `docs/translations/*` (from the app's string files). When one looks stale (its header date or `origin/native` commit is older than its source's last change), report it once under **Refresh Needed** and name the `refresh-hub-docs` scope to run.

## Output

```markdown
# Drift Report

## Summary
<n> findings — <n> stale, <n> incomplete. Areas audited: ... · origin/native @ <sha> (<date>) · Mockoon origin/master @ <sha> (<date>)

## Findings
| # | Type | File | Evidence | Proposed fix |
|---|---|---|---|---|

## Refresh Needed
- <doc> — <why it looks stale> → `refresh-hub-docs` (<scope>)

## Not Checked
- <anything skipped, e.g. a repo not cloned>

## Approval Required
Reply with the finding numbers to apply (e.g. "1, 3") or "all".
```

## Applying fixes

Only after approval, and only the approved findings:

- Respect the lean limits: more than 2 files → show the file list and confirm; more than 5 → ask to split into phases.
- Show each change as old → new text before writing it. Hub history is in git ([hub constitution §3](../../../constitution/hub/hub-constitution.md#3-what-the-hub-owns)): uncommitted hub changes have no undo, so before a bulk fix suggest the user commit first; never commit for them.
- Fix the **owning** file; replace duplicates with a link.
- Never rewrite `constitution/` (hub rules, ADRs, profiles) or past `CHANGELOG.md` rows automatically: report them and propose wording only. A constitution change goes through `/speckit-constitution`; ADRs are superseded, never edited.
- Documentation Update Rule applies: touch a global file only if its trigger fired.

## Rules

- Read-only on product repos. Never invent evidence: if a repo is not cloned, list it under **Not Checked**.
- A conflict between a doc and the ledger or constitution is reported, never resolved by picking a winner.
- Do not commit or push.
