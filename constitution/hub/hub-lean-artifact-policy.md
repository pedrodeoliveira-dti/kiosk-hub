# Lean Documentation and Artifact Policy

## Core Rule

**This hub is lean by default.**

Create the minimum useful artifact set. Avoid duplicate explanations across
files. Prefer concise tables and checklists over prose. Do not create large
documentation trees for a small workflow change. Ask before large changes.

This applies to every skill (including the slash commands) and every ad hoc
hub change.

## Artifact Minimalism

Hub workflows generate **one primary artifact per workflow step** by default
(`spec.md`, `plan.md`, `tasks.md`, `smoke-tests.md`, `finish.md`). A second
file is created only when it meets one of these:

- it has a different audience (human reviewer vs. Claude execution context)
- it has a different lifecycle or a formal approval gate
- it will be reused independently
- it is too large to keep inside the primary artifact

Do not create a separate file that only repeats content from another
artifact, is an intermediate thought process, or can be a section in the
primary artifact instead. The work item's allowed extra files are listed in
[`hub-current-decisions.md`](hub-current-decisions.md#lean-artifacts).

Reuse the repo's Gherkin in `docs/plans/kiosk-native-rewrite/acceptance/`
instead of rewriting acceptance criteria that already exist there.

## File Creation Limits

**Default limit**: up to 2 files may be created or updated without
additional approval.

**Large update limit**: if more than 5 files would be changed, stop and ask,
verbatim:

```
This change affects more than 5 files.

I recommend applying it in smaller steps.

Do you want me to continue with the full update, or should I split it into phases?
```

Between 2 and 5 files: present a short file-update plan (file,
create/update, why) and ask for approval before editing.

## Duplication Rules

Do not repeat the same full explanation across `CLAUDE.md`, `README.md` and
skill files. Each artifact type owns one kind of content:

| Artifact | Owns |
|---|---|
| Skill file (`.claude/skills/*/SKILL.md`) | A slash command's procedure (e.g. one Spec Kit stage), or reusable rules other skills and agents load |
| Agent file (`.claude/agents/*.agent.md`) | One read-only review or analysis lens; catalog in `agents.md` |
| `docs/product/`, `docs/engineering/`, `docs/translations/` | Product and engineering reference material digested for the hub |
| The app repo's `AGENTS.md`, `.claude/architecture.md`, `docs/design-system.md`, `native-ux.md` | Code facts and conventions — the hub links to them, never copies them ([`docs/engineering/sources-of-truth.md`](../../docs/engineering/sources-of-truth.md)) |
| `constitution/hub/hub-current-decisions.md` | At-a-glance ledger of current decisions (index only) |
| `constitution/hub/*.md` | Non-negotiable hub rules and the reasoning behind them |
| `constitution/<stack>/` | Per-repo Spec Kit profile (`kmp`, `mockoon`) |
| `CLAUDE.md` | Entry point — pointers to the above, not a restatement |

When two files would otherwise say the same thing, the owning file keeps the
real content; every other file links to it.

## Documentation Update Rule

Update a global file only when its specific trigger applies:

| File | Update only if... |
|---|---|
| `README.md` | A command, agent, or skill was added, removed, or changed how it is used |
| `CHANGELOG.md` | A new command, agent, skill, hook, workflow, or major capability was created |
| `.ai/symbols.yaml` | A skill, agent or ADR was added or its description changed |
| `constitution/hub/hub-current-decisions.md` | A governance decision changed |
| `constitution/hub/hub-constitution.md` | A non-negotiable rule changed |
| `constitution/hub/hub-engineering-principles.md` | An engineering principle changed |
| `CLAUDE.md` | A global behavior rule changed |

## Lean Mode

Any skill may be invoked with these natural-language instructions:

- **`Run this in lean mode. Create the minimum files needed and ask before
  updating more than 2 files.`**
- **`Proposal only. Do not edit files yet.`** — produce a file-update plan
  and stop.
- **`Apply only the approved minimal changes.`** — after a proposal was
  reviewed, apply exactly the approved file set, nothing more.

Skills are not required to mention Lean Mode in their own files — this
policy applies hub-wide by default.

## Rules

- Do not remove or weaken safety rules or approval gates for the sake of
  being lean — see
  [`hub-constitution.md`](hub-constitution.md#6-formal-human-gates).
- Do not duplicate this policy's content into other files — link to it.
- Do not rewrite a file just to make its wording identical to another file;
  update only what actually changed.
- Before a bulk rewrite of hub files, say so and suggest committing the
  hub first, so git can undo it. Never commit for the user.
