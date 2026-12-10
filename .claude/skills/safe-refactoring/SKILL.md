---
name: safe-refactoring
description: Rules for behaviour-preserving refactors in VMS.Kiosk.Mobile (KMP shared/, Compose composeApp/, SwiftUI iosApp/) and the kiosk Mockoon files — tests first, small steps, no contract, UI, analytics or persisted-format change. Use when a task restructures, cleans up or simplifies existing code. Not for feature work.
---

# Safe Refactoring (kiosk)

A refactor changes structure, never behaviour. The repo's `AGENTS.md` and `.claude/architecture.md` win over
anything here; if a refactor deliberately changes an established convention, `architecture.md` is updated in the
same change.

## 1. Pin behaviour first

Observable behaviour: State emitted, Effects and NavCommands, BFF calls and payloads, telemetry, persisted data, what
each UI renders. If `shared/src/commonTest` doesn't pin it, add characterization tests (with the generated fakes) and
run them green on the untouched code. No safety net, no refactor.

## 2. Small steps, always green

One mechanical move per step (extract, rename, move, inline). After each: the lane's validation from
`/speckit.implement` Step 5. Never mix a refactor with a fix or feature; a bug found becomes its own item.

## 3. Hard no-change list

| Must not change | Because |
|---|---|
| BFF requests/responses, headers, status handling | Contract + Mockoon levers + installed versions |
| Visible UI, copy, accessibility ids/labels | A visual change is a feature (`docs/design-system.md`); XCUITest taps rely on ids |
| Analytics event names/params, telemetry classification, feature-flag keys | Reporting and Remote Config |
| `@Serializable` State/Action shapes listed in `AgentContracts.kt` | Agent bridge and logging contracts |
| Persisted formats (`DataCache` specs, secure-store keys) | Upgrades must read old data |
| Session policy handling and timers | Kiosk safety behaviour |
| Public `shared/` API consumed from Swift | SKIE-generated Swift call sites break silently until the iOS lane builds |

## 4. Platform notes

- **shared/**: keep `BaseViewModel` semantics (`updateState`, `postEffect`, `startTimer` for waits, never
  `scope.launch { delay() }`); one declaration per file; `expect`/`actual` naming. Don't edit generated services.
- **Compose**: keep state hoisting, keys and effect scopes; respect the `<group>/<screen>` folder scheme.
- **SwiftUI**: keep `ScreenModel` wiring, view identity and main-actor isolation; no `project.pbxproj` edits
  (synchronized groups pick up moved files).
- **Mockoon**: route paths, methods, status codes and bodies stay equivalent; levers in `docs/kiosk-levers.md` still
  answer the same.

## 5. Stay in scope

Touch only planned files and seams your task owns. Delete only code proven unused (callers, Koin bindings, NavTargets,
both route tables, `AgentContracts.kt`, flags; `graphify` when available). Uncertain removal → Open Question.

## 6. Verify and record

Real pre-flight output. Where tests can't prove equivalence (UI), before/after tablet screenshots in
`pr-evidence.md`. If any behaviour changed, stop: it's no longer a refactor and needs a spec.
