---
name: kiosk-graph
description: Build, refresh and query the kiosk graph — one graphify knowledge graph over the hub docs and VMS.Kiosk.Mobile (Kotlin, Swift, Markdown, Gherkin scenarios, Android/iOS strings), built with no LLM and refreshed in the background at session start. Use it before grepping the app repo or the hub docs - "where is X", "what calls Y", "which docs or scenarios mention Z", "which screens use this string", "what does this change affect" - and when the graph is missing or stale. Triggers - "graph", "graphify", "rebuild the graph", "query the graph", "is the graph up to date".
allowed-tools: Read, Grep, Bash(graphify:*), Bash(ls:*), Bash(jq:*)
---

# kiosk-graph

One graph for the whole workspace, so a question costs a ~1-2k-token query that points at file and line instead of
rounds of grep and whole-file reads. Built by [`scripts/build_graph.py`](scripts/build_graph.py) with graphify's own
AST and Markdown extractors plus two small parsers of its own: **zero LLM tokens**.

| Where | What |
|---|---|
| `graphify-out/graph.json` (hub root, gitignored) | The graph: hub docs + the app repo, node paths relative to the hub (`VMS.Kiosk.Mobile/shared/...`) |
| `graphify-out/kiosk-graph-state.json` | What it was built from (app branch and commit), counts, exclusions, whether Mockoon is in |
| `graphify-out/GRAPH_REPORT.md` | God nodes, communities, surprising links. About 150 KB: grep it, never read it whole |
| `graphify-out/graph.html`, `graphify-out/GRAPH_TREE.html` | For people, in a browser: the community map (one bubble per community, since the graph is past graphify's 5000-node limit) and the folder → file → symbol tree. Not for Claude: query instead |
| `graphify-out/.graphify_labels.json` | Community names (dominant folder, e.g. `shared: featureflags`). graphify's HTML export reads names from here, not from `graph.json` |
| `<app repo>/graphify-out/` | Symlinks to the graph, report, state and both HTML views, hidden by the repo's local `.git/info/exclude`. Nothing in the app repo is committed or tracked |

Because of the symlinks, every hub rule that says "if `<repo>/graphify-out/graph.json` exists, use `graphify query`
first" uses this graph, and a session opened inside the app repo sees the same graph, hub docs included.

## What is in it

| Content | How it is linked |
|---|---|
| App code: `shared/`, `composeApp/`, `iosApp/`, `buildSrc/`, scripts, Gradle; hub scripts | graphify AST: `contains`, `method`, `calls`, `imports`, `implements`, `inherits` |
| Every Markdown file in the hub and the app repo | Headings, links between docs, and code-span mentions (`` `KioskSession` ``) as `references` edges to the code that defines them |
| Gherkin `*.feature` (app `docs/plans/kiosk-native-rewrite/acceptance/`) | Feature → scenario (`contains`); `@screen-`, `@req-`, `@lane-`, `@task-` tags (`tagged_with`); quoted copy → the string key that holds it (`mentions_copy`, distinctive copy only) |
| Android `values/strings*.xml`, iOS `*.xcstrings` | One node per key with its English text; Android ↔ iOS key parity (`same_string_key`); code file → key (`uses_string`) |

**Out on purpose:** the `wrapper` lane, CI pipelines, secrets and Firebase configs, asset-catalog `Contents.json`,
images, PDFs, spreadsheets, HTML (the full list is `EXCLUDE_GLOBS` in the script and `excluded` in the state file).
**Not in yet:** Mockoon (outside the hub root), Azure DevOps, Figma. **No prose meaning:** business rules written in
sentences are findable by their heading, not as concepts. A semantic (LLM) layer would add that at a one-time cost of
roughly 0.7M tokens; it is not part of this skill, so never start one without the user asking for it.

## Freshness

- The `SessionStart` hook [`kiosk-graph-refresh.sh`](../../hooks/kiosk-graph-refresh.sh) runs the build with
  `--if-stale` in the background: about 0.2 s when nothing changed, about 30 s when the app repo or the hub changed
  (branch switch, edits, commits; graph and both HTML views), about 1-2 min for the very first build. Log:
  `graphify-out/kiosk-graph-build.log`.
- The graph reflects the app repo's **checked-out working tree**, not `origin/native`. For facts about the native
  code, confirm on `origin/native` (`git -C <repo> show origin/native:<path>`), as the hub rules require.
- Rebuild or inspect by hand, from the hub root:

```bash
PY="$(head -1 "$(command -v graphify)" | sed 's/^#!//')"
"$PY" -I .claude/skills/kiosk-graph/scripts/build_graph.py            # build now
"$PY" -I .claude/skills/kiosk-graph/scripts/build_graph.py --status   # what it covers, and "stale": true|false
```

## Querying

Run from the hub root, or from inside the app repo (same graph).

| Need | Command |
|---|---|
| Orient on a topic | `graphify query "<terms>" --budget 1500` |
| One symbol: callers, owners, docs and tests that mention it | `graphify explain "<Symbol>"` |
| How two things connect | `graphify path "<A>" "<B>"` |
| What a change would affect | `graphify affected "<Symbol>"` |
| Start from a file | `graphify query "<terms>" --seed <path>` |
| Architectural hubs | `graphify god-nodes --top 15` |

- Seed queries with **names the graph holds**: class and function names (`SessionSignoutViewModel`,
  `FeatureFlagProvider`), string keys (`checkin_review_cancel_keep`), doc headings. Plain English words ("out",
  "check") match generic nodes and waste the budget. For one exact name, a screen tag (`@screen-check-out`) or a string
  key, prefer `explain`: `query` splits the name into words.
- A result is a pointer, not the answer: read only the lines it names. A name that matches several nodes exits with
  code 3 and lists the candidates: pick one and ask again.
- Results carry hub-relative paths. From inside the app repo, drop the `VMS.Kiosk.Mobile/` prefix.
- A missing node is not proof of absence (a file can fail to parse, and Mockoon is not in): fall back to grep before
  you claim something does not exist.

## Rules

- The script writes only under the hub's `graphify-out/`, the app repo's `graphify-out/` symlinks and one line of the
  app repo's local `.git/info/exclude`. It never stages, commits or edits product files.
- Widen exclusions in `EXCLUDE_GLOBS`; never narrow them to let in secrets, keystores, Firebase configs or the
  `.vms-proxy/` folder.
- A change to the script triggers a rebuild on the next session (its hash is part of the freshness fingerprint).
