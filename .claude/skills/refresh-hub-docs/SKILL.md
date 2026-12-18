---
name: refresh-hub-docs
description: Refresh the kiosk-hub docs that summarize external sources — docs/product/product-overview.md (ADO wiki page 6433 + Epic 314440), docs/product/design-reference.md + docs/product/figma/ (Figma Kiosk 2.0), docs/product/web-kiosk-reference.md (dti-vms-ace), the drift table in docs/engineering/sources-of-truth.md, and the regenerable docs/translations/ workbooks and docs/product/features/ docs. Proposal first, diffs shown, applied only on approval. Never edits the app repo, Mockoon or dti-vms-ace. Triggers - "refresh the docs", "update hub docs", "is the overview stale", "re-pull the wiki", "re-capture Figma".
---

# refresh-hub-docs

The hub links to the repo's own docs and never copies them
([`docs/engineering/sources-of-truth.md`](../../../docs/engineering/sources-of-truth.md)). The four files below are the
exception: they digest sources Claude can't read cheaply on every task. This skill re-reads those sources and
proposes updates.

## Step 0 — Pick the scope

Ask which (default: all). Show for each file its "pulled/captured/analysed" date from its header.

## Step 1 — Re-read the sources (read-only)

| Hub doc | Source | How |
|---|---|---|
| [`docs/product/product-overview.md`](../../../docs/product/product-overview.md) | ADO wiki page 6433 + Epic 314440 children | `az rest --method get --resource 499b84ac-1321-427f-aa17-267ca6975798 --url "https://dev.azure.com/isnsoftware/ISN/_apis/wiki/wikis/ISN.wiki/pages/6433?includeContent=true&api-version=7.1"` (not `az devops wiki page show`); `az boards work-item show --id 314440` + one WIQL `IN (...)` for children. Save raw output in the scratchpad. |
| [`docs/product/design-reference.md`](../../../docs/product/design-reference.md) + `docs/product/figma/` | Figma file `liRwdTApoJtMs0x2gyh7cx`, page node `15707:16324` (Kiosk 2.0) | Figma MCP (only because the user ran this skill: [hub constitution §8](../../../constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries)): `create_session`, then `get_metadata` (huge: parse the saved file for sections, 1194×834 frames and `Info Blip` / `Flow/Large Label` / `Flow/Open Question` annotations), `get_screenshot` per section and key screens; download PNGs to the scratchpad first |
| [`docs/product/web-kiosk-reference.md`](../../../docs/product/web-kiosk-reference.md) | `dti-vms-ace/` | `git -C dti-vms-ace log -1` vs the commit in the doc header; changed files under `obsidian-wiki/`, `specs/**/*kiosk*`, `.claude/skills/vms-expert/references/architecture/VMS.Ui/en-US/*/Kiosk-*.md` |
| [`docs/engineering/sources-of-truth.md`](../../../docs/engineering/sources-of-truth.md) drift table | the app repo on `origin/native` | re-check each drift row (still true? fixed?) |

If a source is unreachable (no `az login`, Figma not connected, ace not cloned), say so and skip that doc. Never
fill the gap from memory.

### Also regenerable

- `docs/translations/*.xlsx` — `python3 -I .claude/skills/kiosk-translation/scripts/strings_tables.py` from the hub
  root (`--check` writes nothing and says whether they are stale; a real run never loses translations). Run it
  whenever `origin/native` moved. Method: [`kiosk-translation`](../kiosk-translation/SKILL.md).
- `docs/product/features/*` — written by reading the code, so they go stale silently. When `origin/native` has moved,
  list the commits touching a feature's paths (`git log <sha-in-doc>..origin/native -- <paths>`) and propose edits
  only for the features that changed; update the `@ origin/native (<sha>)` line when you re-verify one. Index and
  template: [`docs/product/README.md`](../../../docs/product/README.md).

## Step 2 — Propose

Per doc, a short change list: new/removed features or rules (with Feature/PBI ids), new/changed screens and
annotations, resolved or new drift. Then the unified diff of the proposed edit. Keep each doc's structure; only
change what the source changed. Mark anything inferred. More than 2 files → the file-update plan and limits of the
[lean policy](../../../constitution/hub/hub-lean-artifact-policy.md#file-creation-limits).

## Step 3 — Apply on approval

1. **Clean start first.** Hub history is in git
   ([hub constitution §3](../../../constitution/hub/hub-constitution.md#3-what-the-hub-owns),
   [lean policy](../../../constitution/hub/hub-lean-artifact-policy.md#rules)): if `git status --porcelain` shows
   uncommitted changes in the files about to change (docs and PNGs), they have no undo. Say so and suggest the user
   commit first, or offer to copy those files to the session scratchpad; never commit for them.
2. Write only the approved docs (and replace only the approved PNGs in `docs/product/figma/`). Update each header
   date.
3. If the change adds a capability, add a [`CHANGELOG.md`](../../../CHANGELOG.md) row when the lean policy's
   [Documentation Update Rule](../../../constitution/hub/hub-lean-artifact-policy.md#documentation-update-rule) says so.

## Rules

- Read-only on `VMS.Kiosk.Mobile`, Mockoon and `dti-vms-ace`.
- Never rewrite a repo doc; a disagreement becomes a drift row in `docs/engineering/sources-of-truth.md`.
- No secrets, tokens or visitor PII in docs or screenshots
  ([hub constitution §7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security)).
- Never write a hub file without the clean-start check of Step 3.
