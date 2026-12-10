---
name: validate-workspace
description: Read-only health check of the VMS Kiosk workspace before spec, plan or implementation work — VMS.Kiosk.Mobile and the kiosk Mockoon present, branch (protected? based on native?), native code checked out, clean, behind upstream — plus the Java runtime, iPad simulators and tablet emulators, gh/az/jq/swiftlint, and whether the hub azure-devops MCP is connected.
allowed-tools: Read, Bash(ls:*), Bash(test:*), Bash(git -C * rev-parse:*), Bash(git -C * status:*), Bash(git -C * branch:*), Bash(git -C * rev-list:*), Bash(git -C * merge-base:*), Bash(xcrun simctl list:*), Bash(adb devices:*), Bash(emulator -list-avds:*), Bash(command -v:*), Bash(/usr/libexec/java_home:*)
---

# validate-workspace

A read-only **gate**, not a content-producing stage. It writes no files and never runs `git fetch`, `pull`, `checkout`, `switch` or `clean` (the SessionStart hook `check-upstream-updates.sh` already fetches each integration branch).

## Step 1 — Resolve repos

Read `workspace.config.json`: `path`, `integrationBranch`, `protectedBranches` and `lanes` per repo. Every repo path comes from there; never hardcode `../<repo>`.

## Step 2 — Check each repo

| Check | How | Result |
|---|---|---|
| Present | `ls <path>`, `test -e <path>/.git` | `OK` / `MISSING` (not cloned) / `NOT A GIT REPO` |
| Branch | `git -C <path> rev-parse --abbrev-ref HEAD` | name; `PROTECTED` if it matches `protectedBranches` (`release/*` is a pattern) |
| On integration base | `git -C <path> merge-base --is-ancestor origin/<integrationBranch> HEAD`; if yes, `git -C <path> rev-list --count HEAD..origin/<integrationBranch>` | `yes (<n> behind origin/<integrationBranch>)` / `no`. For VMS.Kiosk.Mobile, "no" usually means a branch off `master` (the legacy wrapper) |
| Native code (VMS.Kiosk.Mobile only) | `test -d <path>/composeApp && test -d <path>/shared` | `yes` / `no` |
| Work item | the branch matches `^(feature\|bugfix)/ADO-([0-9]+)-[a-z0-9-]+$` | `ADO-<id>` / `—` (informational: the Spec Kit skills locate the work item from it, see [`speckit-specify`](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills)) |
| Tree | `git -C <path> status --short` | `CLEAN` / `DIRTY (<n> files)`. Mockoon is shared with other projects: say how many changed paths are outside `kioskScope` |
| Behind upstream | `git -C <path> rev-list --count HEAD..@{u}` (skip if no upstream) | `<n> behind` / `up to date` / `no upstream` |
| Graph | `ls <path>/graphify-out/graph.json` | `present` / `absent` (informational) |

Never invent output for a repo that is not on disk: report it `MISSING`.

## Step 3 — Tooling

| Check | How | Result | Needed by |
|---|---|---|---|
| Java runtime | `test -x "$JAVA_HOME/bin/java"`, else `/usr/libexec/java_home` | `java ok` / `NO JAVA`: Gradle can't start, so every agent-run build, lint and test on `shared` and `android` (and the iOS framework link) fails. Give the fix from the kmp profile's [`## Build, lint and test`](../../../constitution/kmp/kmp-speckit-profile.md#build-lint-and-test) → Prerequisites | every app lane |
| iPad simulators | `xcrun simctl list devices available`, iPad entries only | names / `none` | `ios` lane, smoke tests, design-sensor |
| Tablet AVDs and devices | `emulator -list-avds`, `adb devices` | names / `none`. Only tablet AVDs count ([`tablet-guidelines.md` §2](../../../docs/engineering/tablet-guidelines.md#2-reference-devices-for-validation)); no phone devices in validation | `android` lane, smoke tests |
| CLIs | `command -v gh az jq swiftlint xcodebuild` | `ok` / `missing` per tool | `gh`: app PRs and `pr-comments`; `az`: `az boards` skills and Mockoon PRs; `jq`: the hub's hooks; `swiftlint`: `ios` lint (skipped, not failed, when missing); `xcodebuild`: `ios` builds |
| Azure DevOps MCP | `.mcp.json` registers `azure-devops`, and its tools (`wit_work_item`, …) are available in this session | `connected` / `not connected`: enable it with `/mcp` | `/speckit-specify`, `/orchestrate-pbi`, `/speckit-finish` Stage 0, `technical-refinement`, `po-*` ([hub constitution §8](../../../constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries)) |

No iPad simulator or no tablet AVD → offer the [`create-emulator`](../create-emulator/SKILL.md) skill: it creates the missing one with the project's specs and the developer's own rules.

## Step 4 — Report

```markdown
# Workspace Validation

| Repo | Present | Branch | On integration base | Native code | Work item | Tree | Upstream | Graph |
|---|---|---|---|---|---|---|---|---|

Tooling: Java <ok / NO JAVA> · iPad simulators <names or none> · tablet AVDs / adb <names or none> ·
gh / az / jq / swiftlint / xcodebuild <ok / missing> · azure-devops MCP <connected / not connected>

## Verdict
READY / READY WITH WARNINGS / NOT READY

## Action Needed
- <one line per problem, with the exact command the user can run>
```

Example actions: a work branch is created by `/speckit-specify #<id>` (by hand: `git -C <path> switch --no-track -c feature/ADO-<id>-<slug> origin/native`); no tablet device → `create-emulator`; MCP not connected → `/mcp`.

Verdict rules:

- **NOT READY** — a repo needed for the work is `MISSING` or `NOT A GIT REPO`, or VMS.Kiosk.Mobile has no native code checked out and the work is native.
- **READY WITH WARNINGS** — a repo is `DIRTY`, behind upstream, not on its integration base, or on a `PROTECTED` branch (the last matters before `/speckit-implement` and `/quick-fix`, which refuse to write there); no iPad simulator or no tablet AVD; `NO JAVA`.
- **READY** — everything present and clean.

The graph, the CLIs and the Azure DevOps MCP are informational: they never change the verdict, but each missing one gets an Action Needed line.

## Rules

- Read-only: no `git fetch`, `pull`, `checkout`, `switch` or `clean`. Offer the command; let the user run it.
- Only the repos in scope for the user's task can make the verdict `NOT READY`: a missing Mockoon does not block a UI-only change.
- Lean: stop after the report. Do not propose follow-up files.
