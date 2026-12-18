---
name: commit-message
description: Print a ready-to-paste commit message for the current changes in one VMS Kiosk repo — VMS.Kiosk.Mobile (kmp profile convention - one Conventional Commits line of at most 100 characters, no body, no work-item number, no AI trailer), the kiosk Mockoon files (mockoon profile) or the hub itself (a work item's Spec Kit files on its hub branch) — with the explicit paths to stage. Never stages or commits. Called by /speckit-implement after each approved phase and, for hub files, at the end of every speckit-* skill when the user wants a hub commit message; also usable directly ("commit message for the iOS changes", "/commit-message mockoon").
argument-hint: "[app | mockoon | hub | <lane>] [--type=<type>] [--scope=<scope>] [--context=\"<why>\"]"
---

# commit-message

Ported from empower-hub's skill of the same name. It only prints a message; the user always commits. The hub is a target too ([hub constitution §3](../../../constitution/hub/hub-constitution.md#3-what-the-hub-owns)): its work item files live on a hub branch with the same name as the product branch.

## Step 1 — Pick the repo and its convention

1. **Repo**, in order:
   - the argument: `app` (VMS.Kiosk.Mobile), `mockoon`, a lane (mapped to its repo through `workspace.config.json` → `repos.<name>.lanes`), or a repo name;
   - the lane `/speckit-implement` (or `/speckit-addition`, `/quick-fix`) just worked on, from the conversation;
   - the only repo with uncommitted changes, checking each repo in `workspace.config.json`;
   - otherwise ask, listing the repos that have changes.

   `hub` or "the hub's files": the hub root (`.`). Resolve any other repo's path from `workspace.config.json` and confirm it with `ls`.
2. **Convention:** the repo profile's `## Commit messages`, which owns it:
   - **VMS.Kiosk.Mobile:** [kmp profile](../../../constitution/kmp/kmp-speckit-profile.md#commit-messages), taken from the app's `AGENTS.md` § Commit Convention, which overrides any default or harness commit formatting.
   - **Mockoon:** [mockoon profile](../../../constitution/mockoon/mockoon-speckit-profile.md#commit-messages). The repo documents no convention: use what the profile says and state in the output that it is undocumented.
   - **Hub:** no documented convention; its history uses Conventional Commits (`feat(kiosk-graph): …`, `chore(workspace): …`), so say the convention is taken from history. A hub message has a **title and a description** (Step 3). The "never mention the hub" rule of Step 3 does not apply here.

## Step 2 — Read the changes

- `git -C <repo> status --porcelain`, `git -C <repo> diff`, `git -C <repo> diff --cached`, and the untracked files.
- **What the message covers:** the files the session changed, e.g. the phase `/speckit-implement` just finished. Untracked files only when they belong to that work. In Mockoon, only `kioskScope` paths: anything else belongs to another project and is listed as excluded.
- **Smoke-test leftovers:** a line carrying the profile's temporary-code marker (`## Smoke-test recipes`) in the diff stops the skill. Report the file and line; it must be reverted, never committed ([hub constitution §4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)).
- If nothing changed, say so and stop.
- **Intent:** take it from the conversation (the phase and tasks just done). Without context, do a quick review of the diff.

## Step 3 — Compose

- **VMS.Kiosk.Mobile:** one line, `<type>(<scope>): <description>`, the whole message ≤ 100 characters. No body, no work-item number, no AI attribution trailer. Type and scope from the profile's lists; the scope is the module or feature area (`shared`, `android`, `ios`, …). Add the `BREAKING CHANGE:` footer only for an incompatible API change, as the profile says. Explanations belong in the PR, not the commit.
- **Mockoon:** the profile's `<type>: <description>`.
- **Hub** (called with `hub`, usually by the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills) at the end of a `speckit-*` skill):
  - **Title:** `<type>(ADO-<id>): <what this run produced>`, at most 72 characters. `docs` for Spec Kit artifacts (spec, plan, tasks, checklists, evidence, `finish.md`); `feat`/`fix`/`chore` for hub skills, agents or config. Scope: the work item, or the hub area (`speckit-specify`, `constitution`) when no work item is involved.
  - **Description:** after a blank line, 2–6 short bullets: the skill that produced the change, each artifact created or changed (path relative to the work item folder) and the decision it records (e.g. lanes in scope, gate status `Pending`/`Approved`, verdict). No secrets or visitor data.
- Infer the type from the change (new behaviour → `feat`, fix → `fix`, tests only → `test`, a move or rename → `refactor`…); `--type` and `--scope` override.
- **Never mention the hub:** no `kiosk-hub`, `.claude`, `specs/`, task IDs or skill names. Product history must stand on its own (hub constitution §4).
- Never include secrets or visitor data ([hub constitution §7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security)).

## Step 4 — Output

- The message as one plain copy-paste block (for the hub: title, blank line, description).
- The files it covers, with `+/-` line counts, and the staging command with explicit paths: `git -C <repo> add -- <path> <path> …`. Never `git add -A` or `git add .` (profile → `## Commit messages`).
- Then stop: don't stage, don't commit, don't ask whether to commit.
