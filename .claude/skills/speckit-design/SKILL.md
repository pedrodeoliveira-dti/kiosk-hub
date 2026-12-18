---
name: speckit-design
description: Extract the Figma design for one VMS Kiosk work item into refinement/design.md plus baseline PNGs (per screen and per section) that the android and ios lanes implement from and the design-sensor agent diffs against. Run by /speckit-plan when an android or ios lane is in scope and design.md is missing, or directly with Figma URLs or node ids. User-invoked; read-only against Figma.
argument-hint: "[Figma URL or node ids]"
disable-model-invocation: true
---

# speckit-design

Adapted from dti-vms-ace's `speckit.design`; it was the kiosk hub's `/speckit.design` command and has no empower equivalent. Output: `<refinementDir>/design.md` and `<refinementDir>/screenshots/<nodeId>-figma.png` ([lean exceptions](../../../constitution/hub/hub-current-decisions.md#lean-artifacts)). You extract; you don't write code, tasks or criteria. Figma values are design intent: record them raw, then map them to the repo's Odyssey tokens.

## Step 0 — Locate the work item

1. Locate the work item folder and its lanes as in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills). Require `<descriptionDir>/spec.md`; if it is missing, refuse and point to `/speckit-specify`.
2. Neither `android` nor `ios` in scope: say a design extraction has nothing to feed, and ask before continuing.
3. `design.md` already exists: ask whether to re-capture everything or only the nodes the spec's Design Scope changed. Baselines are replaced only for the nodes re-captured; update `design.md` in place.

## Step 1 — Inputs

From the arguments or the spec's **Figma User Flow** section: Figma URLs or node ids (`node-id=123-456` → `123:456`). Kiosk file key `liRwdTApoJtMs0x2gyh7cx` (screens; sections and nodes in [`docs/product/design-reference.md`](../../../docs/product/design-reference.md)) unless the spec names another (WRK 2.0 uses `Rdm0YOlBNmt2E6wxkTQ3pH`). Nothing found → stop and ask; never guess a node.

## Step 2 — Scope (before any Figma call)

Read the spec's **Design Scope** block:

```
> **Design Scope** — <screen>
> - <Element> (reason: new | modified — <what changed>)
```

`new` → extract fully · `modified` → only the changed properties plus enough context to place them · unlisted existing elements → skip. No block → infer conservatively from the spec's scope and mark the artifact `⚠️ Inferred scope`. Read the **Screen Flow** narrative too: it names the sections worth capturing.

Propose a test id for every new element now, in the repo's convention: a shared `<Screen>TestTags` object in `shared/.../<group>/<screen>/` (see `CheckinCheckoutTestTags`), ids `<screenCamel>.<element>` (e.g. `checkOut.back`), read by Compose `testTag`, SwiftUI `accessibilityIdentifier` and the Appium suite. Check uniqueness with `git -C <app path> grep "<id>" origin/native`.

## Step 3 — Figma (read-only)

Follow the Figma MCP server's own instructions (one session per task, the skills it names before `get_design_context`). Create one session for the task and reuse its id. For each node: `get_metadata` (exists?), `get_design_context` (layout, styles), `get_variable_defs` (tokens). Large nodes: don't retry the same call; go one level down (or screenshot it — screenshots have no size ceiling). On truncation, re-call on the missing children; more than 3 missing → ask before fanning out. Never write to Figma.

Section targets (one crop each, driven by Design Scope + Screen Flow, never one crop per text line):
**Action target** (a control) · **Informational group** (header + subtitle + helper as one crop) · **Data surface** (list or table with a couple of rows) · **Delta-in-context** (new element with its unchanged neighbours). Plus one **Full Frame** per screen.

Screenshots: `get_screenshot` with `maxDimension` = 2 × the node's longer edge (the canvas is 1194 × 834 pt, so a full frame is 2388 px wide — the same pixels as an 11" iPad simulator screenshot). Download each with `curl -sf -L -o <refinementDir>/screenshots/<nodeId with ->-figma.png "<url>"`, and check the file exists and is > 5 KB. URLs are short-lived: on a failed download retry once, then tell the user which node failed and ask.

## Step 4 — Write `design.md`

```markdown
# Design — ADO-<id> <title>
**Figma**: <links> · **Captured**: <date> · **Status**: Complete | ⚠️ Partial | ❌ Figma unavailable

## Extraction Scope
Extracted fully: … · Modified (delta): … · Excluded: … · Source: Design Scope block | ⚠️ Inferred

## Screenshots
| Node | Frame | Section | Baseline | Figma |
|---|---|---|---|---|
| 15864:16558 | Visitor Home | Full Frame | ![](screenshots/15864-16558-figma.png) | [open](<url>) |

## 1. Layout & spacing          per container: size, padding, gap, alignment, max content width; how it behaves in portrait (derived — Figma has no portrait frames; hub docs/engineering/tablet-guidelines.md)
## 2. Colours & tokens          raw value → Odyssey token per platform (classify every bound value per the repo's docs/design-system.md; flag values with no token)
## 3. Typography                role → text style (Odyssey name), size, weight, colour token
## 4. Component states          default / pressed / disabled / error / loading / empty, per component
## 5. Icons & assets            name, size, tint, existing asset or new
## 6. Fields                    label, placeholder, keyboard type (email / number / phone), validation message, Return behaviour (native-ux §4)
## 7. Strings                   every visible string → key `<group>_<screen>_<name>` (Android) / `<Group><Screen>.<name>` (iOS); mark new vs existing; placeholders, never concatenation
## 8. Test ids                  element → `<screenCamel>.<element>` (from Step 2)
## 9. Navigation & capture      per frame: how to reach it on a device for design-sensor — `isnkiosk://open?target=<name>&location=northGate|refinery` (internal builds), the Mockoon lever for the state, taps needed
## 10. Implementation notes     prefer design-system tokens over raw values; keep Figma's inter-section spacing and left edges; anything unresolved (🟡 pending / 🔵 inferred)
```

How the baselines are used later: the `design-sensor` agent (run from `/speckit-smoke-tests`) builds `<refinementDir>/design-validation.json` from the Screenshots table and §9, captures each target on the iPad simulator and the Android tablet into `<refinementDir>/design-sensor/<slug>/` (disposable), and diffs it with [`scripts/pixel_diff.py`](scripts/pixel_diff.py) (standard library only; iPad pass ≥ 98 %, Android advisory when the aspect ratio differs). Its results go to `smoke-tests.md`.

## Step 5 — Report

Path, number of frames and section crops saved, scope source (Design Scope block or inferred), test ids proposed, unresolved items. Don't edit the spec or the plan; `/speckit-plan` links `design.md`.

## Step 6 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Writes only `<refinementDir>/design.md` and `<refinementDir>/screenshots/`. Never edits product code, the spec or the plan; never commits or pushes; never writes to Figma.
- Never guesses a node, a value or a token mapping: an unresolved item is marked 🟡 pending or 🔵 inferred.
- Artifacts in English. One work item per run.

## Changes from the former kiosk command

| Former `/speckit.design` | Here | Why |
|---|---|---|
| `specs/<type>/<id>-<slug>/design.md`, `…/screenshots/` | `<refinementDir>/design.md`, `<refinementDir>/screenshots/` | Folder contract |
| Spec path as input | Work item located like every Spec Kit skill; Figma URLs or node ids still accepted | Same locator everywhere |
| `scripts/pixel_diff.py` at the hub root | [`scripts/pixel_diff.py`](scripts/pixel_diff.py) inside this skill | The script travels with the skill that produces its baselines |
| Evidence appended to `pr-evidence.md` | design-sensor appends to `smoke-tests.md` | `pr-evidence.md` no longer exists |
