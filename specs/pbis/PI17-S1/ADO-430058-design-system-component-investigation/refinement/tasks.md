# Tasks: ADO-430058 CheckPoint App - Design System Component Investigation

**Approval Status**: Approved
**Approved By**: the user, in chat
**Approved At**: 2026-12-08
**Approval Notes**: 2026-12-08 — approved in chat: "aprovo as tasks, pode executar", which also confirms the hand-off
to execution (orchestrate-pbi Step 7). Analyze findings I1 and J1 (HIGH) and D1 and E1 (LOW) accepted as justified,
with no change. T024 still needs a separate OK.

**Plan**: [plan.md](plan.md) (Approved 2026-12-08) · **Design**: none (research R5) · **Lanes**: shared, android, ios (read-only) · **Branch**: `feature/ADO-430058-design-system-component-investigation`

## Skills & Gates

| Skill | Lane | Use for | Tasks |
|---|---|---|---|
| — | — | No repo skill applies: no code, string, preview or flag is generated | — |

- **Test policy**: not applicable. No code changes, so there is nothing to test (kmp profile `## Test policy`).
- **Builds and tests are run by**: nobody. The kmp `## Build, lint and test` commands do not apply. The lane
  validations are recounts at `origin/native` `b3b9fcaa` (research R7).

## Format

`- [ ] T### [lane] [P?] [US#?] Description — exact path`

- `[lane]`: the lane whose code the task **reads**. `[HUB]`: the task **writes** the deliverable
  `refinement/spike.md` (research R1). No task writes to `VMS.Kiosk.Mobile`.
- `[P]`: can run in parallel (different files, no dependency on an open task).
- `[US#]`: user story from the spec.
- **Read-only spike adaptations**:
  - No impact snippets: no task edits code.
  - No UI-lane closing tasks (design-sensor, tablet screenshots, keyboard and idle checks), because no screen
    changes (spec, Tablet & Kiosk Behaviour).
  - No `/speckit-smoke-tests` run.
- Paths: `SH/` = `shared/src/commonMain/kotlin/com/isn/vms/kiosk/`,
  `UI/` = `composeApp/src/main/kotlin/com/isn/vms/kiosk/ui/`, `IOS/` = `iosApp/iosApp/`. All are read with
  `git -C VMS.Kiosk.Mobile show|ls-tree|grep … origin/native`.

## Lane: shared

### Foundations

- [X] T001 [shared] Freeze the baseline. Record the `origin/native` commit and date. List the token files of the
  Odyssey, Citrus and kit layers. — `SH/designsystem/tokens/`, `SH/citrus/`, `SH/ui/design/`
- [X] T002 [shared] Token-layer comparison (FR-007). For every name defined in more than one layer, give its
  value in each: colours, text sizes and line heights, dimens, radii. Also list the literals in the kit files, and
  which layers have a guard test (`SemanticColorsTest`) and which do not. — `SH/ui/design/*.kt` against
  `SH/designsystem/tokens/*.kt` and `SH/citrus/*.kt`

### Closing

- [X] T003 [shared] Lane validation. Recount the files per layer and re-read every "same name, different value" pair
  quoted in `research.md`. Correct any difference in T002's output. — `SH/`

**Checkpoint**: the token layers are described with exact values; `android` and `ios` can start (in parallel).

## Lane: android

### Foundations

- [X] T004 [P] [android] Freeze the file list (FR-011, SC-001). Include every file under the three folders, and mark
  `*Demo*` / preview-only files apart. — `UI/kit/`, `UI/designsystem/`, `UI/components/`
- [X] T005 [P] [android] Find feature-level components (research R2): composables used by two or more feature
  folders, or that re-implement a kit or carry-over pattern. Known candidates: `RegisterTypeOptionCard`,
  `PurposeOptionCard`, `CustomRequirementInputList`, `CheckinReviewSuspendedModal`, `SessionSignoutMenuButton`,
  `SessionHomeTopBar`, `SessionLocationTopBar`, `SsoTopBar`, `EmailInputField`, `ScanCameraPreview`,
  `ScanFrameOverlay`, `IsnAlertDialog`, `SessionLocationSnackbarHost`. — `UI/**/components/`, `UI/alerts/`

### User Story 1 — One catalog of the app's components (P1) 🎯 MVP

**Goal**: one row per Android component. **Independent test**: any file from T004/T005 has a row.

- [X] T006 [android] [US1] Kit rows (FR-001, FR-002, FR-005, FR-013). Each row gives:
  - purpose and public parameters;
  - variants and states;
  - the number of feature files that call it;
  - origin and status (research R3);
  - the Empower counterpart;
  - the Figma node from its KDoc or the registry.

  — `UI/kit/**`
- [X] T007 [android] [US1] The same rows for the Odyssey and carry-over components (`UI/designsystem/`,
  `UI/components/`) and the T005 feature-level components. Mark *Unused* when no caller exists outside the
  component's own folder. — `UI/designsystem/`, `UI/components/`, T005 paths

### User Story 2 — Duplicates and inconsistencies (P2)

**Goal**: departures recorded per component. **Independent test**: every row has a departures cell, even if it says
"none".

- [X] T008 [android] [US2] Departures per row (FR-007, research R4):
  - literals outside the tokens (colours, `dp`, `sp`, alpha, durations), with file:line;
  - interactive parts under 48dp;
  - role, spoken label from string resources, state description, live region;
  - test-tag scheme (`testTag: String` with dot suffixes, `TestTagState`, or none);
  - previews: variants covered, a provider used when there are more than 2 scenarios, tablet landscape and portrait;
  - tests that reference the component.

  — rows from T006, T007

### Closing

- [X] T009 [android] Lane validation (FR-009, SC-001):
  - coverage N/N against T004 and T005;
  - recount of `KioskTheme.`, `SemanticColors.`, `OdysseyFont.`, `CitrusColors.`, `CitrusFont.`, bare `Dimens.`,
    `MaterialTheme.` and `Color.Black|White|Gray` in `composeApp/src/main`;
  - recount of every feature-caller number from T006 and T007.

  Correct the differences against `research.md`, and keep the commands for the appendix. — `composeApp/src/main`

**Checkpoint**: every Android component has a complete row.

## Lane: ios

### Foundations

- [X] T010 [P] [ios] Freeze the file list (FR-011, SC-001). Include every file under the three folders, with demos
  and `#Preview`-only files marked apart. — `IOS/DesignSystem/`, `IOS/Shared/Views/`, `IOS/Citrus/`
- [X] T011 [P] [ios] Find feature-level views (research R2). Known candidates: `RegisterTypeOptionCard`,
  `PurposeOptionCard`, `RegisterStepPage`, `RegisterStepPrimary`, `RegisterStepTitle`,
  `CustomRequirementInputList`, `CheckinReviewSuspendedModal`, `ContractorGateIdentitySheet`, `SessionSignoutMenu`,
  `ScanCameraPreview`, `ScanFrameOverlay`, `SwipeBackEnabler`. — `IOS/Screens/**/Views/`, `IOS/Shared/Modifiers/`

### User Story 1 — One catalog of the app's components (P1) 🎯 MVP

**Goal**: one row per iPad component. **Independent test**: any file from T010/T011 has a row.

- [X] T012 [ios] [US1] Kit rows (FR-001, FR-002, FR-005, FR-013): the same fields as T006, plus iPad-only pieces
  (`KioskToolbarButton`, `kioskCardSurface`, `KioskModalSheet`, `KioskDialogQueue`). — `IOS/DesignSystem/**`
- [X] T013 [ios] [US1] Rows for the Odyssey and carry-over views (`Shared/Views/`, `DesignSystem/Loading/`) and the
  T011 feature-level views, with *Unused* marked. — `IOS/Shared/Views/`, `IOS/DesignSystem/Loading/`, T011 paths

### User Story 2 — Duplicates and inconsistencies (P2)

- [X] T014 [ios] [US2] Departures per row (FR-007, research R4):
  - literals outside the tokens, with file:line;
  - interactive parts under 44pt;
  - traits, labels from String Catalogs, value, announcements;
  - Dynamic Type risks: fixed sizes, `lineLimit(1)`;
  - identifier scheme (`testTag` with dot suffixes, shared `<Screen>TestTags`, `{prefix}PascalCase`, none);
  - previews: variants covered, landscape and portrait traits;
  - tests.

  — rows from T012, T013

### Closing

- [X] T015 [ios] Lane validation (FR-009, SC-001):
  - coverage N/N against T010 and T011;
  - recount of `KioskTheme.`, `.kioskFont(`, `SemanticColors.`, `OdysseyFont`, `CitrusColors.`, Citrus
    `Dimens.`, `Color.black|white|gray`, `.font(.system(` and `.shadow(` in `iosApp/iosApp`;
  - recount of every caller number from T012 and T013.

  Correct the differences against `research.md`. — `iosApp/iosApp`

**Checkpoint**: every iPad component has a complete row.

## Report: `refinement/spike.md`

### User Story 1 — One catalog of the app's components (P1) 🎯 MVP

- [X] T016 [HUB] [US1] Inventory section (FR-003, SC-002):
  - pair the T006/T007 and T012/T013 rows by role, one table per family as in research.md;
  - give each pair a counterpart status: paired, Android only, or iPad only;
  - list the differences, each marked *convention* or *drift* (research R4).

  — `specs/pbis/PI17-S1/ADO-430058-design-system-component-investigation/refinement/spike.md`
- [X] T017 [HUB] [US1] Token-layers section from T002 and T003, with the usage counts from T009 and T015 (FR-007).
  — `…/refinement/spike.md`

### User Story 2 — Duplicates and inconsistencies (P2)

- [X] T018 [HUB] [US2] Duplicate groups (FR-004, SC-003). Each group lists its members on both platforms, their
  callers, what differs, and a recommendation: keep, merge or retire. Known groups: option cards, buttons, text
  fields, search fields, checkboxes, selection indicators, banners, loaders, dialogs, toasts, top bars, step
  trackers, logos, clear buttons. — `…/refinement/spike.md`
- [X] T019 [HUB] [US2] Departures section. Group the T008 and T014 findings by rule (design values, touch
  targets, accessibility, ids, previews, tests), listing the components each rule names. Add the repo-doc drift
  (`docs/design-system.md` §2, §3, §7) as findings for the native team, not fixes (FR-012). — `…/refinement/spike.md`

### User Story 3 — Gaps and a standardization order (P3)

- [X] T020 [HUB] [US3] Gaps section (FR-006, SC-003). Cover patterns built inline in two or more screens without a
  shared component, and kiosk design components from `design-notes.md` §2–§3 and `docs/product/design-reference.md`
  that have no component or are only partly built (e.g. the action bar, the modal measurements). Each gap names its
  screens. — `…/refinement/spike.md`
- [X] T021 [HUB] [US3] Standardization order (FR-008, SC-004), in the research R6 order: token layers, then base,
  composite and retirement. Each entry gives the component or group, what changes, an effort level by the R6
  thresholds, its dependencies, and the follow-up work item it becomes, with its scope. — `…/refinement/spike.md`

### Closing

- [X] T022 [HUB] Frame the report (research R1, R7, FR-009):
  - question and answer up top;
  - code version and coverage N/N per folder;
  - open questions for design, the native team and the PO;
  - appendix with every recount command from T003, T009 and T015.

  — `…/refinement/spike.md`
- [X] T023 [HUB] Final check against SC-001 to SC-004 (every component file in a row; every row with a counterpart
  status; every group with a recommendation; every gap with a screen; every flagged row in the order). The app
  branch must also stay clean (FR-010, FR-012):
  - `git -C VMS.Kiosk.Mobile diff --stat origin/native...feature/ADO-430058-design-system-component-investigation`
    is empty;
  - `git -C VMS.Kiosk.Mobile status --porcelain --untracked-files=no` is empty.

  — `…/refinement/spike.md`
- [ ] T024 [HUB] *(Only with the user's OK, speckit-plan Step 6)* Add Known drift rows for the repo's
  `docs/design-system.md` (kit layer undocumented in §2; stale ISN.Mobile entries in §3; iPad `OptionCard` still
  "pending" in §7). — `docs/engineering/sources-of-truth.md`

## Dependencies and execution order

1. `shared`: T001 → T002 → T003.
2. `android` (T004–T009) and `ios` (T010–T015) after T001. They can run in the same session: nothing is written
   under `composeApp/` or `iosApp/`, so the one-UI-lane hook is not involved.
3. Report: T016 needs T009 and T015; T017 needs T003, T009 and T015; T018–T019 need T016; T020 needs T016;
   T021 needs T017–T020; T022 → T023 last. T024 can follow T019, but only after the user agrees.

**External dependencies** (plan, not tasks):
- design confirms the origin column and `design-notes.md` §4 Q1;
- native team and design decide the token layer going forward;
- the PO records the Outcome in ADO-430058.

## Parallel opportunities

- T004 ∥ T005 ∥ T010 ∥ T011 (file lists, different trees).
- The whole `android` lane ∥ the whole `ios` lane.
- T018 ∥ T020 once T016 is done.

## MVP and incremental strategy

- **MVP (US1)**: T001–T007, T009–T013, T015–T017, T022, T023. This gives a paired catalog with token layers,
  which is enough for design to start classifying.
- **Then US2**: T008, T014, T018, T019.
- **Then US3**: T020, T021. The order needs every flagged row.
