---
name: commit-message
description: Print a ready-to-paste commit message for the current changes in one VMS Kiosk product repo — VMS.Kiosk.Mobile (kmp profile convention - one Conventional Commits line of at most 100 characters, no body, no work-item number, no AI trailer) or the kiosk Mockoon files (mockoon profile) — with the explicit paths to stage. Never stages or commits. Called by /speckit-implement after each approved phase; also usable directly ("commit message for the iOS changes", "/commit-message mockoon").
argument-hint: "[app | mockoon | <lane>] [--type=<type>] [--scope=<scope>] [--context=\"<why>\"]"
---

# commit-message

Ported from empower-hub's skill of the same name. It only prints a message; the user always commits. Product repos only: the hub is not a git repository ([hub constitution §3](../../../constitution/hub/hub-constitution.md#3-what-the-hub-owns)), so there is no hub target.

## Step 1 — Pick the repo and its convention

1. **Repo**, in order:
   - the argument: `app` (VMS.Kiosk.Mobile), `mockoon`, a lane (mapped to its repo through `workspace.config.json` → `repos.<name>.lanes`), or a repo name;
   - the lane `/speckit-implement` (or `/speckit-addition`, `/quick-fix`) just worked on, from the conversation;
   - the only repo with uncommitted changes, checking each repo in `workspace.config.json`;
   - otherwise ask, listing the repos that have changes.

   `hub` or "the hub's files": say the hub is not a git repository and has nothing to commit, then stop. Resolve the repo's path from `workspace.config.json` and confirm it with `ls`.
2. **Convention:** the repo profile's `## Commit messages`, which owns it:
   - **VMS.Kiosk.Mobile:** [kmp profile](../../../constitution/kmp/kmp-speckit-profile.md#commit-messages), taken from the app's `AGENTS.md` § Commit Convention, which overrides any default or harness commit formatting.
   - **Mockoon:** [mockoon profile](../../../constitution/mockoon/mockoon-speckit-profile.md#commit-messages). The repo documents no convention: use what the profile says and state in the output that it is undocumented.

## Step 2 — Read the changes

- `git -C <repo> status --porcelain`, `git -C <repo> diff`, `git -C <repo> diff --cached`, and the untracked files.
- **What the message covers:** the files the session changed, e.g. the phase `/speckit-implement` just finished. Untracked files only when they belong to that work. In Mockoon, only `kioskScope` paths: anything else belongs to another project and is listed as excluded.
- **Smoke-test leftovers:** a line carrying the profile's temporary-code marker (`## Smoke-test recipes`) in the diff stops the skill. Report the file and line; it must be reverted, never committed ([hub constitution §4](../../../constitution/hub/hub-constitution.md#4-repository-boundary)).
- If nothing changed, say so and stop.
- **Intent:** take it from the conversation (the phase and tasks just done). Without context, do a quick review of the diff.

## Step 3 — Compose

- **VMS.Kiosk.Mobile:** one line, `<type>(<scope>): <description>`, the whole message ≤ 100 characters. No body, no work-item number, no AI attribution trailer. Type and scope from the profile's lists; the scope is the module or feature area (`shared`, `android`, `ios`, …). Add the `BREAKING CHANGE:` footer only for an incompatible API change, as the profile says. Explanations belong in the PR, not the commit.
- **Mockoon:** the profile's `<type>: <description>`.
- Infer the type from the change (new behaviour → `feat`, fix → `fix`, tests only → `test`, a move or rename → `refactor`…); `--type` and `--scope` override.
- **Never mention the hub:** no `kiosk-hub`, `.claude`, `specs/`, task IDs or skill names. Product history must stand on its own (hub constitution §4).
- Never include secrets or visitor data ([hub constitution §7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security)).

## Step 4 — Output

- The message as one plain copy-paste block.
- The files it covers, with `+/-` line counts, and the staging command with explicit paths: `git -C <repo> add -- <path> <path> …`. Never `git add -A` or `git add .` (profile → `## Commit messages`).
- Then stop: don't stage, don't commit, don't ask whether to commit.
