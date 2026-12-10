# Agent Catalog

Sub-agents available in this hub. Each is backed by a skill; none needs to be called directly unless noted.

| Agent | Backs | Use | Edits files? |
|---|---|---|---|
| [`kiosk-impact-analyzer`](kiosk-impact-analyzer.agent.md) | `/orchestrate-feature`, lane classification in `/speckit-specify` | Lane impact (mockoon / shared / android / ios / wrapper) of a change before any spec or code: contract and levers, tablet impact, other ISN apps, existing Gherkin | No (read-only) |
| [`code-reviewer`](code-reviewer.agent.md) | `/speckit-finish` Stage 2 | Diff-level code review of one repo (app or Mockoon) against the artifacts, `AGENTS.md`, design-system tokens, telemetry, contract and hub boundary | No (read-only) |
| [`tablet-ux-reviewer`](tablet-ux-reviewer.agent.md) | `/speckit-finish` Stage 3 | UI diff and tablet screenshots against native-ux, the design system and `docs/engineering/tablet-guidelines.md` | No (read-only) |
| [`parity-reviewer`](parity-reviewer.agent.md) | `/speckit-finish` Stage 3 (both UI lanes changed, or one changed and the other already has the screen) | Android (Compose) vs iPad (SwiftUI) drift in behaviour, copy, strings, analytics, error states | No (read-only) |
| [`qa-reviewer`](qa-reviewer.agent.md) | `/speckit-finish` Stage 4 | Scenarios (reused Gherkin + new) traced to tests or tablet evidence in both orientations; high-risk unhappy paths; security considerations; spec drift | No (read-only) |
| [`design-sensor`](design-sensor.agent.md) | `/speckit-smoke-tests` (UI lanes with a `design.md`) | Captures each Figma target on an iPad simulator and an Android tablet and pixel-diffs it against the `/speckit-design` baselines | Yes — only `refinement/design-validation.json`, `refinement/design-sensor/` captures and the appended table in `refinement/smoke-tests.md` |
| [`current-state-analyzer`](current-state-analyzer.agent.md) | `/speckit-plan` research, `docs/product/features/<slug>.md` | How a feature works today on `origin/native` and in the kiosk Mockoon, per lane | No (read-only) |
| [`documentation-maintainer`](documentation-maintainer.agent.md) | `/sync-context` | Deeper doc drift analysis; proposes fixes and drift rows, not a second governance authority | No (proposes only) |
| [`code-refactor-planner`](code-refactor-planner.agent.md) | `safe-refactoring` skill | Plans a behaviour-preserving refactor for one lane (or `shared` + its consumers) | No (plan only) |

None of the review agents sets the verdict — only `/speckit-finish` does, after synthesizing them.

When adding an agent: add a row here, an entry in [`CHANGELOG.md`](../../CHANGELOG.md) and an entry in
`.ai/symbols.yaml`. Size guidance:
[`constitution/hub/hub-lean-artifact-policy.md`](../../constitution/hub/hub-lean-artifact-policy.md).
