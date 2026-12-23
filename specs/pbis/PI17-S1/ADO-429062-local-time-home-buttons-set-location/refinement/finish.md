# Finish: ADO-429062 Show the location's local time, fix the Home buttons layout and simplify Set Location

## Verdict — VMS.Kiosk.Mobile
**Verdict**: Ready for PR
**Date**: 2026-12-23 · **Branch**: `feature/ADO-429062-local-time-home-buttons-set-location` · **Head**: `70582916` · **Lanes**: shared, android, ios (+ repo docs, `.gitignore`)
**Scope**: full. Stage 2 and 3 agent passes cover the delta since the 2026-12-22 full review (`7f3aabe6..70582916`, 11 files); the rest of the range is byte-identical to what was reviewed then (`git diff 7f3aabe6 HEAD --stat`). Stage 1 re-run in full.
**Converge**: shared — 2026-12-22, converged at `393b0e49` (pre-rebase; T118/T119 after it) · android — 2026-12-22, converged at `4e285207` (pre-rebase; T125 after it) · ios — 2026-12-22, converged at `c0916dc0` (pre-rebase; T117, T124 after it) → `/speckit-converge` optional (🟡 C1)
**Previous verdicts**: 2026-12-22 — Not Ready for PR (iPad contractor lookup error had no evidence) · 2026-12-23 — Not Ready for PR (Android build broken by T119; stopped after Stage 1)
**PR**: —

## Verdict — Mockoon
**Verdict**: Ready for PR
**Date**: 2026-12-23 · **Branch**: `feature/ADO-429062-local-time-home-buttons-set-location` · **Head**: `f20b211` · **Lanes**: mockoon (`docs/kiosk-levers.md`, `mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml`, `mockoon-configs/kiosk/vms-kiosk.json`, `specs/VMS-Kiosk/VmsKiosk_v1.yaml`; all inside `kioskScope`)
**Scope**: full (Stage 3 N/A: no UI lane)
**Converge**: mockoon — 2026-12-22, converged at `f20b211` (= HEAD)
**Previous verdicts**: none
**PR**: —

## Stage 0 — Work item alignment
**Re-checked 2026-12-23 (VMS.Kiosk.Mobile runs)**: live rev 28, changed 2026-12-23T14:44Z by Azure Boards; Title, Description and Acceptance Criteria identical to rev 27; 3 comments, unchanged. Rev 28 is a GitHub link sync 🟢. Re-fetched for the second run: still rev 28. The coverage table stands. Stage 0: Passed.

**Re-checked 2026-12-23 (Mockoon run)**: live rev 27, changed 2026-12-17T17:46Z, 3 comments: the same revision and comments as the 2026-12-22 run below. No new drift; the coverage table stands.

**ADO Rev**: 28 · **pbi.md snapshot**: 2026-12-17T14:05:00Z (rev 24) · **Drift**: rev 25 (comment, 2026-12-17 16:52Z: "ISN Contractor is always displayed") 🟢 restates the rule already in the rev 24 Description and FR-013, no new requirement; rev 26 (story points / effort) 🟢; rev 27 (backlog priority) 🟢; rev 28 (Azure Boards, 2026-12-23, link sync) 🟢. Description, Acceptance Criteria and Title are identical to the snapshot.

| Work item requirement (source wording) | Source | spec.md | Status |
|---|---|---|---|
| After Set Location, the clock shows the current time in the selected location's time zone, with daylight saving, on every screen that shows the clock | Description, Clock | FR-001, US1-AS2 | covered |
| Before a location is set, Location selection shows the device time | Description, Clock; AC 1 | FR-002, US1-AS1 | covered |
| 12-hour time with AM/PM, date as weekday, month and day | Description, Clock; AC 1, 3 | FR-003, US1-AS1/AS3 | covered |
| Same format on both platforms, whatever the device's region or 24-hour setting | Description, Clock; AC 3 | FR-003, US1-AS3, SC-002 | covered |
| No time zone label next to the time | Description, Clock; AC 4 | FR-004, US1-AS4, SC-003 | covered |
| Time zone read from the API; nothing hard-coded or guessed | Description, Clock | FR-005, FR-005a | covered |
| One Set Location button, on both platforms; the iOS navigation bar one removed | Description, Set Location; AC 7 | FR-006, US4-AS3 | covered |
| … "under the location dropdown" | Description, Set Location; AC 7 | Clarification 2026-12-17 (bottom right, Figma `1:19111`) | excluded |
| Set Location disabled until a location is picked | Description; AC 5 | FR-007, US4-AS1 | covered |
| Set Location opens Home with the list's data, no extra `GET /locations/{id}` | Description; AC 6 | FR-008, FR-008a, US4-AS2, SC-004 | covered |
| "Welcome to" and the location name only; account name removed | Description, Welcome block; AC 8 | FR-009, US2-AS1 | covered |
| Four buttons, one centred column, same width, order New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out | Description, Action buttons; AC 9 | FR-010, US2-AS2 | covered |
| Blue / blue / dark grey / outline | Description; AC 9 | FR-011, US2-AS2 | covered |
| Text only, no icons; 500 × 64, 32 apart | Description; AC 9 | FR-010, FR-012 | covered |
| ISN Contractor at every location; the setting only affects QuickCheck | Description; AC 10; comment 2026-12-17 | FR-013, US3-AS1, SC-005 | covered |
| Each button opens the same flow as today | Description; AC 11 | FR-014, US2-AS3 | covered |
| The column stays centred in landscape and portrait | Description, Action buttons | FR-015 (landscape); portrait: Clarification 2026-12-21, Out of Scope | excluded |
| Not included: language control and top bar menu | Description, Scope | Out of Scope | excluded |

No `missing` requirement. Stage 0: Passed.

## VMS.Kiosk.Mobile — review

Diff: `origin/native...HEAD` (`origin/native` = `dd70de02`, fetched 2026-12-23; the branch contains it). 29 commits, working tree clean. Since the 2026-12-22 full review (`7f3aabe6`): `9a05aa1e` (shared, T118/T119), `24b90e87` (android, T125), `70582916` (ios, T124).

Gate items: open tasks T069 and T097 (previews compiled, not rendered: accepted by the user, 2026-12-22); T103 [HUB] deferred until after the merge by plan. `checklists/requirements.md`: no open item. smoke-tests.md: no open failure.

### Stage 1 — Mechanical

Run by the agent on 2026-12-23 at `70582916`, macOS (`Darwin`), from the repo root. Lint, builds and link on JDK 17 (Homebrew); tests and coverage with `JAVA_HOME` = Android Studio's JDK 25.

| Check | Command | Result |
|---|---|---|
| Lockfile drift | `git status --porcelain -- …lockfile` (0 dirty), `./gradlew :composeApp:dependencies :shared:dependencies :dependencies --write-locks --quiet`, `./gradlew -p buildSrc dependencies --write-locks --quiet`, `git diff --exit-code --quiet -- …lockfile` | Passed (exit 0; working tree clean afterwards) |
| ktlintCheck + detekt | `./gradlew ktlintCheck detekt --continue` | Passed |
| Android build | `./gradlew :composeApp:assembleInternalDebug` | Passed |
| iOS framework | `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64` | Passed |
| iOS app build | `( cd iosApp && xcodebuild -scheme iosApp -configuration Debug -sdk iphonesimulator ARCHS=arm64 ONLY_ACTIVE_ARCH=YES CODE_SIGNING_ALLOWED=NO )` | Passed |
| SwiftLint | `cd iosApp && swiftlint lint` | Passed |
| Shared unit tests | `./gradlew :shared:allTests` | Passed |
| Android unit tests | `./gradlew :composeApp:testInternalDebugUnitTest` | Passed |
| Coverage gate | `./gradlew :composeApp:koverVerifyMain :shared:koverVerifyMain --continue` | Passed |
| Generated services | `generate_services.py --spec <Mockoon>/specs/VMS-Kiosk/VmsKiosk_v1.yaml --check` (PyYAML in a scratch venv) | `f20b211` contract: up to date · `0232093` contract (branch head): **stale**, exit 1 → 🟡 G1 |
| Swift tests | not part of the pre-PR gate; recorded under T124 at `70582916`'s iOS tree: XCTest 257, 0 failures; Swift Testing 628, 1 known flaky (`SessionTeardownTests`, outside this work item) | Not run here |

#### Key output
```
lockfiles                   dirty before 0 · write-locks rc=0 (both) · git diff rc=0 · status after: 0
ktlintCheck detekt          BUILD SUCCESSFUL in 580ms — 30 actionable tasks: 30 up-to-date
assembleInternalDebug       BUILD SUCCESSFUL in 12s — 55 actionable tasks: 10 executed, 22 from cache, 23 up-to-date
linkDebugFramework…Arm64    BUILD SUCCESSFUL in 1s
xcodebuild (iosApp)         ** BUILD SUCCEEDED **
swiftlint lint              Done linting! Found 0 violations, 0 serious in 663 files.
:shared:allTests            BUILD SUCCESSFUL in 1m 52s — 22 actionable tasks: 14 executed, 2 from cache, 6 up-to-date
testInternalDebugUnitTest   BUILD SUCCESSFUL in 7s
koverVerifyMain (both)      BUILD SUCCESSFUL in 2s
generate_services --check   (0232093) exit 1, ~40 files listed · (f20b211) "Generated services are up to date."
```
Stage 1: Passed. The previous run's Android build failure is fixed.

### Stage 2 — Code review

The `code-reviewer` agent (repo `Code-Reviewer.md` + `Security-Review.md` lenses) read the delta `7f3aabe6..70582916` and re-checked the open findings at HEAD. The correctness pass on the same 11 files was done inline by this run (fixture names vs `FakeKioskSession`, serialized state shape, `rememberSaveable`, Swift use of the derived `id`/`name`, redaction test). The built-in `code-review` skill was not invoked: the working tree is clean and its default target is not `native`. The 2026-12-22 findings for the unchanged rest of the range stand.

🔴 **Must Fix**: none.

🟡 **Should Fix**
- **G1 — Generated services lag the final contract.** Mockoon `0232093` (T120) rewords `isContractorBadgingEnabled`. Regenerating into a scratch copy changes only the hash header (`99513121486a860f` → `47417dffb3e865f2`) in each generated file and the KDoc of `LocationSummary.isContractorBadgingEnabled` (`…and falls back to this field when contractorBadging is absent; both must agree.`). Behaviour is identical. CI doesn't run `--check`, but the next developer to run it against `master` will find the committed services stale.
- **S3** `.gitignore:83` `/.vms-proxy/` is unrelated to the work item: say so in the PR (already in section B) or split it out.
- **S4** `KioskButtonPlacementRuleTest.kt:22,33` duplicate the loops at `:13` and `:63`.
- **S7** `SessionLocationSnackbarHost.kt:17` and preview `:59-62` describe a "Try Again" action that `SessionLocationEffects.kt:23-27` never passes; `KioskButton.kt:41` gives `OutlinedWide` the example "Check Out" (Home now uses `OutlinedLarge`, `SessionHomeActions.kt:51`).
- **S6** `bordersButtonPrimary` not confirmed in Odyssey (design-system deviation, section B). **S8** generated hunks in `4fb547b1`: name them in the PR. **Q1** `valueAllowlistRegexFlags` not mapped (follow-up).
- **C1** Convergence shas are pre-rebase, and T117–T125 came after. Each one is small and was validated in its own addition. `/speckit-converge <lane>` is optional.
- Resolved since 2026-12-22: **S1** (T118, `LocationSummaryMapper.kt:16`), **S5** (T119, `SessionLocationOption.kt:14-16`). **S2** accepted on record.

🟢 **Looks Good**
- `SessionLocationOption` derives `id`/`name` with getters and no backing field. Serialized state now carries the id only inside `location`, with `selectedId` still top-level. No script, agent-bridge doc or test reads the old keys. Equality is unchanged in practice.
- Swift reads the derived properties (`SessionLocationPickerSheet.swift:16,18,19,61`, `SessionLocationForm.swift:40`). Android saves only `isPickerOpen` via `rememberSaveable`.
- Redaction: `KioskLocationModels.kt:15,17` keep `@Redacted` on the name and arrival instructions; `SessionLocationRedactionTest.kt:19-29` still asserts both are masked and the id readable.
- Fixture names equal `FakeKioskSession`'s ("North Gate", "Refinery Main Entrance"), so previews and tests are unchanged.
- T118 fallback `isEnabled = isContractorBadgingEnabled`, test red first. `data-model.md` § Location option and badging rows match.
- Hub boundary: no `kiosk-hub`, `.claude/`, `specs/`, task ids, `smoke-test`, `finish.md` or `SMOKE-TEST-SETUP` in any added line of `origin/native...HEAD`.

| Quality gate | Status | Evidence |
|---|---|---|
| 1 ktlint/detekt, SwiftLint | PASS | Stage 1 |
| 2 `:shared:allTests`, `:composeApp:testInternalDebugUnitTest` | PASS | Stage 1 |
| 3 Coverage gate | PASS | Stage 1 `koverVerifyMain` |
| 4 Android build, iOS link, iOS app build | PASS | Stage 1 |
| 5 Folder scheme, one declaration per file | PASS | `SessionClockText.kt`, `LocationSummaryMapper.kt` one declaration each |
| 6 MVI | PASS | `SessionHomeState.kt` `clock: SessionClockText?` `@Serializable`; no new ViewModel; no `delay` launch |
| 7 Telemetry seam | PASS | No Action added or changed; `SharedLogger.error` is a data-problem log (`SessionHomeViewModel.kt:114`) |
| 8 Analytics limits | PASS (n/a) | No new event |
| 9 `@Redacted`, never-log list | PASS | `KioskLocation.name`, `visitorArrivalInstructions`, `SessionClockText` fields `@Redacted`; `RedactionContractTest.kt:232-245` allowlists site-config fields only |
| 10 Generated services | PASS with a 🟡 (G1) | Not hand-edited; `--check` exit 0 against Mockoon `f20b211`, exit 1 against the branch head `0232093` (header hash + one KDoc line) |
| 11 Strings | PASS | Removals mirrored; no concatenation |
| 12 Tokens, `design-system.md` | PASS with a deviation | New tokens documented (registry row, §8); `bordersButtonPrimary` unconfirmed in Odyssey (S6) |
| 13 Feature flags | PASS (n/a) | None |
| 14 Dependencies / lockfiles | PASS | None in the diff; no drift |
| 15 Tablet rules | PASS with a recorded deviation | Targets 64; column `widthIn(max = 500)`; portrait removed by user decision (landscape only) |
| 16 Secrets, `project.pbxproj`, pipelines | PASS | None in the diff (see the security note under Risk acceptances for history outside the diff) |

**Repo skills**: kit variants added through the repo's design-system rules; strings removed with `kiosk-translation` parity; previews through `generate-previews` (compiled, not rendered, see T069/T097); services through the generator (`--check` clean).

### Stage 3 — Tablet & parity

The delta since 2026-12-22 changes no rendered UI: preview fixtures and tests build the same two options, the mapper fallback only applies when `contractorBadging` is absent (never on the mock), and the option change is internal. The `tablet-ux-reviewer` and `parity-reviewer` results from 2026-12-22 stand; they were not re-spawned.

**`tablet-ux-reviewer`**: no 🔴. 🟡:
- **T1** iPad Home is about 5 pt taller than the window and scrolls slightly (`iosApp/…/Session/Home/SessionHomeView.swift:16-33`). Trim the 5 pt or accept it.
- **T2** Android was not captured on the primary reference device (Pixel Tablet, 1280 × 800 dp, tablet-guidelines §2). The Home column needs about 787 dp with the top bar, so Check Out may sit below the fold. One landscape capture on a Medium Tablet AVD would settle it.
- **T3** iOS Location select no longer scrolls (`SessionLocationView.swift:30`, `scrollable: false`). Low risk on a full-screen kiosk; Split View / Stage Manager not verified. Android was already non-scrolling.
- **T4** Previews compile but were never rendered (T069/T097). The user accepted this.
- Repo drift: `docs/plans/kiosk-native-rewrite/native-ux.md` §5 also requires portrait. The landscape-only decision needs that repo doc changed too, not only hub §12 / ADR-0002.

**`parity-reviewer`**: no 🔴. Clock text, welcome block, button order, labels, looks, size and spacing, ISN Contractor always shown, one Set Location with no request and no loader, Actions, Effects and NavCommands all match. Conventions: bottom sheet vs form sheet, the minute timer, toast look and dwell (as on `native`). Out of scope and already on `native`: the iPad top bar has no language picker or ISN mark on Location select. 🟡: the stale Android comments (S7).

**Design conformance** (smoke-tests.md):
- iPad crops: `1:19158` 98.42 %, `1:19120` 99.97 %, `1:19145` 99.52 %, all ≥ 98 %. The full frames are advisory (sample copy).
- Android is advisory: `1:19158` 97.26 % (glyph anti-aliasing only; size, gaps and fills match), `1:19120` 99.23 %, `1:19145` 98.76 %. Layout judged correct.
- Real small deviations on both platforms: H1 / H2 lines 1–4 pt taller than Figma (column about 7 pt lower), iPad Select 624 vs 648 pt.
- New since then: SNAP-12 contractor lookup error on both platforms, same inline banner and copy (smoke-tests.md Android vs iPad table).

**Design conformance** (smoke-tests.md): iPad crops `1:19158` 98.42 %, `1:19120` 99.97 %, `1:19145` 99.52 %, all ≥ 98 %. Android advisory (97.26 / 99.23 / 98.76 %), layout correct.

Stage 3: no 🔴.

### Stage 4 — QA and spec

Traced inline by this run against the 2026-12-22 `qa-reviewer` table; the only changed rows are EM-10 (now covered on iPad) and EM-19 (T118 test). Device evidence was captured on builds from `c0916dc0` (Android) and `5337764a` (iPad). Later code changes no screen the smoke tests drove: T118 only applies to an STG-shaped list item, which unit tests cover, and T119/T124/T125 are fixtures and internals.

| Scenario / SC / Evidence row | Lane | Evidence | Status |
|---|---|---|---|
| Reused `location.feature` "Set Location is disabled until a location is chosen" | android, ios | AND-01/02, IOS-01/02, SNAP-01 | Covered |
| Reused `location.feature` "The header clock follows the location's time zone" | android, ios | AND-03, IOS-03, SNAP-03; `SessionLocationViewTests` | Covered |
| Reused `location.feature` "Choose a location and open the home screen" | android, ios | AND-05/06, IOS-05/06 | Covered |
| Reused `home-and-chrome.feature` "The home shows the four actions" | android, ios | AND-07, IOS-06, SNAP-06 | Covered |
| `@D34` scenario rewritten as "ISN Contractor is shown when contractor badging is off" | repo docs | `home-and-chrome.feature` diff | Covered |
| US1-AS1 / FR-002 / EM-7 device time before a pick | shared, android, ios | `SessionClockTextTest`; AND-01, IOS-01 | Covered |
| US1-AS2 / FR-001 / SC-001 / EM-1, EM-2 location's local time | shared, android, ios | `SessionClockTextTest`, `SessionHomeViewModelTest`; AND-14, IOS-09, SNAP-13 | Covered |
| EM-3 / SC-001 daylight saving | shared | `SessionClockTextTest` (March skip, November repeat) | Covered (logic); no on-device crossing — recorded in smoke-tests |
| US1-AS3 / FR-003 / SC-002 / EM-4 24-hour, day-first region | shared, android, ios | `SessionClockTextLocaleTest` (JVM only); AND-17, IOS-12, SNAP-15/16 | Covered (iOS proof is the device run) |
| US1-AS4 / FR-004 / SC-003 / EM-5 no zone label | shared, android, ios | `SessionClockTextTest`; AND-09, IOS-06/09 | Covered |
| US1-AS5 / FR-005a / EM-6 unresolved zone → device time + log | shared, android, ios | `SessionHomeViewModelTest`; AND-15, IOS-10, SNAP-14 | Covered |
| US2-AS1 / FR-009 / EM-8 no account name | shared, android, ios | field removed from `SessionHomeState`; AND-06, IOS-06 | Covered |
| US2-AS2 / FR-010–012, FR-015 one column of four | shared, android, ios | `SessionHomeTileTest`, Swift `eachTileHasItsVariant`; AND-07, IOS-06 (500 × 64, gaps 32); design-sensor | Covered |
| US2-AS3 / FR-014 / SC-005 / EM-9 each button opens its flow | shared, android, ios | `SessionHomeViewModelTest`; AND-10 (SNAP-07–10), IOS-07 | Covered |
| US3-AS1 / FR-013 / SC-005 / EM-10 ISN Contractor at a badging-off location (high-risk) | shared, android, ios | `SessionHomeViewModelTest`; AND-08/11, IOS-06/08; unhappy path AND-12 + IOS-13 (2026-12-23, SNAP-12 both platforms) | Covered |
| US4-AS1 / FR-007 / EM-11 disabled until a pick | shared, android, ios | `SessionLocationViewModelTest`; AND-02/03, IOS-02/03 | Covered |
| US4-AS2 / FR-008 / SC-004 / EM-12 no detail request | shared, android, ios | `getLocationCalls.isEmpty()`; AND-05 (app + Mockoon logs), IOS-05 (Mockoon log) | Covered (SNAP-05 replaced by request logs) |
| US4-AS3 / FR-006 / EM-13 one Set Location on iPad | ios | IOS-02/03 (axe: bar holds only Menu) | Covered by smoke only; no Swift test asserts it |
| EM-14 re-check after restart unchanged | shared, android, ios | `SessionShellKeeperTest`; AND-16, IOS-11 | Covered |
| EM-15 location removed after the list loaded | shared, android | VM test; AND-23 | Android covered; iPad accepted risk (user) |
| EM-16 list load failure / offline | android | AND-18, AND-19 (mock unreachable, not airplane mode) | Android covered; iPad accepted risk (user) |
| EM-17 401 on the list | android | AND-21 | Android covered; iPad accepted risk (user) |
| Empty list `+mock-nolocations` | android | AND-20, SNAP-18 | Android covered; iPad accepted risk (user) |
| EM-18 installed build vs new mock | mockoon | — | Belongs to the Mockoon `/speckit-finish` |
| EM-19 STG-shape list item (incl. T118 badging fallback) | shared | `LocationSummaryMapperTest`, new `a_list_item_without_setup_keeps_the_badging_flag_it_sent` (red first, per T118) | Covered |
| EM-20 mock mirrors the contract | mockoon | — | Belongs to the Mockoon `/speckit-finish` |
| EM-21 kit change keeps the other buttons | android, ios | AND-22 (render), Swift `KioskButton*Tests`, Android `KioskButtonPlacementRuleTest` | Partially covered; before/after dropped by the user; iPad accepted risk (user) |
| EM-22 STG end to end | android, ios | — | Accepted risk (spec Assumptions: needs the BFF) |
| EM-23 contractor and Check Out unchanged after the regeneration | shared, android, ios | generated tests; AND-11/13, IOS-08 | Covered (`ContractorGateFixtures.kt` type rename from the regeneration) |


**Security & privacy**: unchanged from 2026-12-22. The zone log carries the zone name and location id only. `@Redacted` moved from the option's duplicated name to the single `KioskLocation.name` and is tested. No visitor data, tokens, `X-ISN-Account` or deep links touched.

**Spec drift**: the FR-013 "only affects QuickCheck" vs `RegisterTypeViewModel.kt:54,137` question (PO, section A) stands; `docs/product/features/location-and-home.md` updates after merge (T103).

```
[x] scope  [x] ACs  [x] tasks  [x] evidence (landscape only by user decision, both platforms)  [x] observability  [x] repo docs  [x] risks
```
- **tasks**: all done except T069/T097 (accepted) and T103 (deferred by plan).
- **evidence**: landscape only (user, 2026-12-21); the EM-10 iPad gap is closed (IOS-13).
- **observability**: one zone-unresolved line per location, seen on both devices.
- **repo docs**: both `.feature` files, `requirements.md`, `screens.yaml`, `design-system.md`. `feature-flags.md` and `.claude/architecture.md` are not affected.
- **risks**: below.

### Risk acceptances and overrides
- **Landscape only** (user, 2026-12-21): no portrait layout, preview or evidence. Hub §12 / ADR-0002 and repo `native-ux.md` §5 still say otherwise.
- **T069 / T097 previews compiled, not rendered** — accepted by the user, 2026-12-22.
- **iPad unhappy paths EM-15, EM-16, EM-17, empty list, EM-21** — dropped by the user, 2026-12-22. Android covers them.
- **iPad taps via AXe HID**, not XCUITest or a person — user decision, 2026-12-22.
- **SNAP-05 (Chucker)** replaced by app and Mockoon request logs.
- **EM-22 STG end to end** — not possible until the BFF sends the setup and real zones (spec Assumptions).
- **S2 release dependency** — user, 2026-12-22: merge, flag the dependency. `native` must not ship until the BFF sends each location's setup.
- **Pre-existing flaky test**: `SessionTeardownTests.aSessionEndClearsHoldsThatNeverReportBack` (not in this diff).
- **Leaked STG cookie in pre-rebase commits** — resolved (user, 2026-12-23): handled; the cookie rotates every 24 hours.
- **Stage 2/3 scope** — agent passes on the delta since the 2026-12-22 full review; the built-in `code-review` skill not invoked (agent's decision, recorded here).

### A. Out-of-code changes
This list is pasted into the PR or work item by hand.
- [ ] **Cross-repo: Mockoon.** The app relies on the kiosk Mockoon location list carrying each location's setup and real zones (`feature/ADO-429062-…`, head `0232093`). Its verdict was given at `f20b211`; `0232093` (T120–T123) came after, so it needs `/speckit-finish mockoon` again. It must be merged and deployed from `master` for the app's mock to work. Its working tree is clean now.
- [ ] **External dependency: kiosk BFF / STG proxy.** `GET /locations` must return each location's full setup (visitor types with requirements, arrival instructions, contractor badging, automatic checkout) and a real IANA zone, resolved through VMS `GET /time-zones` (spec Contract Impact). This is a separate BFF work item, not yet created. Until it ships, `native` must not go to a real environment (S2).
- [ ] **Generated services catch-up.** The kiosk contract regeneration also brings new check-out, visit inactivity and contractor fields that aren't adopted yet. Behaviour is unchanged (EM-23). Follow-up: `valueAllowlistRegexFlags` (Q1).
- [ ] **Design.** Confirm `bordersButtonPrimary` (blue60) in the Odyssey library, and the ISN Contractor raw 1 px border, with design.
- [ ] **PO question.** What should contractor badging "off" still change (FR-013 vs `RegisterTypeViewModel` routing)?
- [ ] **Generated services vs the final contract (G1).** Regenerate from Mockoon `0232093` before the PR, or note in the PR that the services were generated from `f20b211` (behaviour identical).

### B. Pull request description

**Title**: `feat(shared): show the location's local time, a four-button Home and one-step Set Location` (91 characters)

```md
## Work Item

AB#429062

## Description

- The Home and Location select clock now shows the location's local time, with daylight saving, as one shared 12-hour text ("9:18 AM" / "Tuesday, April 19") on Android and iPad, whatever the device region, with no time zone label. An unresolvable zone falls back to the device time and logs one line (zone and location id only).
- Home is one centred 500-wide column of four text buttons: New Visitor, Prescheduled or Returning Visitor (blue), ISN Contractor (dark grey, now shown at every location) and Check Out (outline). The account name is gone from the welcome block.
- Set Location is a single button at the bottom right (the iPad navigation bar one is removed) and opens Home straight from the loaded list, with no `GET /locations/{id}`, no loader and no failure toast.
- The kit gains `LargeSecondary` / `.largeSecondary` and `OutlinedLarge` / `.outlinedLarge`; new tokens `bordersButtonPrimary`, `homeButtonColumnWidth`, `homeClockToWelcomeGap`.
- The kiosk services are regenerated from the current contract (catch-up, behaviour unchanged) and again for the location list's setup fields. `.gitignore` also ignores the local `.vms-proxy/` folder (unrelated tooling).
- **Depends on the BFF** sending each location's setup and a real zone in `GET /locations`; until then STG gets an empty setup and the device-time clock.

## Pre-flight Results
| Check | Result |
|-------|--------|
| Lockfile drift | PASS |
| ktlintCheck | PASS |
| detekt | PASS |
| Android build | PASS |
| iOS framework | PASS |
| iOS app build | PASS |
| SwiftLint | PASS |
| Unit tests | PASS |

`:composeApp:testInternalDebugUnitTest` and `koverVerifyMain` (both modules) also pass.

## Links

* Work item: https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429062
* Figma: https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19109&m=dev

## Testing Steps
Against the kiosk Mockoon (port 3002) from the matching Mockoon branch, tablet in landscape, device zone different from US Central / Pacific.
1. Location select, nothing picked: the clock shows device time as "h:mm AM/PM" over "Weekday, Month d"; a single "Set Location" bottom right, disabled.
2. Pick North Gate: the clock switches to Central time; "Set Location" enables. Tap it: Home opens at once, and the network inspector shows no `GET /locations/{id}`.
3. Home at North Gate (contractor badging off): "Welcome to" + "North Gate", no account name; four buttons in order, 500 × 64, 32 apart; ISN Contractor is present.
4. Tap each button: Register a New Visit, Check In, contractor scan (ISN ID `ISN-00000001`), Check Out.
5. Set Refinery Main Entrance: Home shows Pacific time. Set Harbor Office (zone "UTC"): Home shows device time and logs one `[Clock] Location zone unresolved` line.
6. Device locale pt-BR + 24-hour: the clock still reads "h:mm AM/PM" / "Weekday, Month d" in English on both screens.
7. Regression: `+mock-nolocations` → empty state; list 500 → "Refresh Page"; after a restart, a location whose detail is 404 → "Invalid location" toast.

## Screenshots and Recordings (when affecting UI)

| Screen | Android | iPad |
|---|---|---|
| Location select, nothing picked (landscape) | | |
| Location select, North Gate picked (landscape) | | |
| Home, North Gate (landscape) | | |
| Home, Refinery — Pacific time (landscape) | | |
| Home, pt-BR 24-hour (landscape) | | |
| Portrait | n/a — landscape only | n/a — landscape only |

## Design-system deviations (when implementing a Figma frame)
- `1:19155`, `1:19111` bind "Welcome to", the location name and "Please Select a Location" to raw `#000000` → code uses `textBasePrimary`, because raw values are not tokens
- `1:19158` binds the New Visitor / Prescheduled fill to raw `#2355e7` → code uses `surfaceButtonPrimaryBold`, the nearest token
- `1:19158` binds button labels to raw `#f8faff` / `#fdfeff` → code uses `textButtonContrast`
- `1:19158` binds the Prescheduled border `Borders/button-primary` in the fill colour → not drawn, because it is invisible
- `1:19158` binds a raw 1 px `#fbfcff` ISN Contractor border → not drawn, waiting for design confirmation
- `1:19158` binds the Check Out fill to `Surface/button` (`#ffffff`), not in `SemanticColors` → code uses `surfacePrimary`
- `1:19158` binds the Check Out border to `Borders/button-primary` → new `bordersButtonPrimary` = `CoreColors.blue60`, not yet confirmed in the Odyssey library
- `1:19158` draws no disabled state for the dark-grey fill or the 64-tall outline → code reuses `surfaceButtonPrimaryBoldDisabled`
- `1:19150` / `1:19158` 45 gap and 500 column width are measurements, not tokens → `KioskDimens.homeClockToWelcomeGap` / `homeButtonColumnWidth`

## Checklist

* [ ] Work item linked
* [ ] Unit tests have been added/modified
* [ ] Test coverage is above 85%
* [ ] Manual NowSecure sandbox scan successful
* [ ] New high-frequency Actions (e.g. per-keystroke text bindings) are classified `ActionTelemetry.None` in the ViewModel's `telemetry()` override — the default `Breadcrumb` floods the ~64-entry Crashlytics window
```

Checklist support (not part of the PR text): *Work item linked*: `AB#429062` is present. *Unit tests*: the evidence supports it (SessionClockText, SessionHomeViewModel, SessionLocationViewModel, LocationSummaryMapper, Swift Home/Location/KioskButton tests). *Coverage*: `koverVerifyMain` passes the repo's current per-module minimums; this run gives no figure for "above 85%". *NowSecure*: not run. *High-frequency Actions*: none added (n/a).

Screenshot cells → files in `smoke-tests-screenshots/`:

| Cell | Android | iPad |
|---|---|---|
| Location select, nothing picked | `snap01-android-location-nothing-picked-landscape.png` | `snap01-ipad-location-nothing-picked-landscape.png` |
| Location select, North Gate picked | `snap03-android-location-picked-landscape.png` | `snap03-ipad-location-picked-landscape.png` |
| Home, North Gate | `snap06-android-home-north-gate-landscape.png` | `snap06-ipad-home-north-gate-landscape.png` |
| Home, Refinery | `snap13-android-home-refinery-landscape.png` | `snap13-ipad-home-refinery-landscape.png` |
| Home, pt-BR 24-hour | `snap16-android-home-ptbr-24h-landscape.png` | `snap16-ipad-home-ptbr-24h-landscape.png` |

## Mockoon — review

Diff: `git -C ../empower-hub/repos/Mockoon diff origin/master...HEAD` (origin/master `222bf43`, fetched 2026-12-23; the branch contains it). Commits: `fc3feb4` feat, `374cc71` merge of `master`, `f20b211` docs. 4 files, +260 / −137. Hub boundary: no hub path, task, spec ID or `SMOKE-TEST-SETUP` in the diff (grep). Working tree: one uncommitted change, not on the branch: `vms-kiosk.json` loses its final newline (left by a CLI/smoke-test run; see 🟢 H1).

### Stage 1 — Mechanical

| Check | Command (from the Mockoon root) | Result |
|---|---|---|
| Changed env file is valid JSON (working tree and HEAD) | `python3 -m json.tool mockoon-configs/kiosk/vms-kiosk.json`; `git show HEAD:… \| python3 -m json.tool` | Passed |
| Merge | `node scripts/merge-configs.js --input ./mockoon-configs --output <scratchpad>/merged.json` | Passed: exit 0, "Merged 7 config(s), 458 routes", 0 duplicate warnings |
| UUIDs | routes + responses of `vms-kiosk.json` (python) | Passed: 35 routes, 280 responses, 0 duplicates; `8f3c4957…` once |
| Contract copy | `cmp specs/VMS-Kiosk/VmsKiosk_v1.yaml mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` | Passed: identical |
| Serve | `npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002` | Passed: "Server started on port 3002" |
| Levers (`X-ISN-Account: kAcme01Rfn=`) | `curl` per lever, below | Passed |
| Mock vs contract (EM-20) | branch contract parsed with js-yaml (scratchpad); list items vs `LocationSummary`; examples vs bodies | Passed |
| Installed build vs new mock (EM-18) | `origin/native` `dd70de02` `internalDebug` on the Android tablet emulator, against this branch's mock | Passed (Stage 4) |

#### Key output

```
GET /v1/locations                                   200  3 items: North Gate {id 12, Central Standard Time, CST, -360},
                                                         Refinery Main Entrance {id 7, Pacific Standard Time, PST, -480},
                                                         Harbor Office {id 0, UTC, UTC, 0}
GET /v1/locations  (+mock-nolocations)              200  {"message":{"locations":[]}}
GET /v1/locations  (+mock-server-error)             500  {"error":{"message":"server_error"}}
GET /v1/locations/11111111-0000-4000-8000-000000000001  200  North Gate, Central
GET /v1/locations/11111111-0000-4000-8000-000000000002  200  Refinery Main Entrance, Pacific
GET /v1/locations/11111111-0000-4000-8000-000000000003  200  Harbor Office, zone "UTC"
GET /v1/locations/11111111-0000-4000-8000-000000009999  404
list item == its detail (id, name, timeZone, visitorArrivalInstructions, visitorTypes, contractorBadging, automaticCheckout):
  North Gate equal · Refinery Main Entrance equal · Harbor Office equal; isContractorBadgingEnabled == contractorBadging.isEnabled on all three
LocationSummary required [id, name, timeZone, isContractorBadgingEnabled]; every list item: extra [] missing []
LocationsTwo example == mock list body: true · LocationHarborOffice example == mock detail body: true
```

Notes: Ruby 2.6's YAML parser (psych) rejects `VmsKiosk_v1.yaml:2456` (`(HH:mm)` in a flow mapping, `AutomaticCheckout`). The line is unchanged from `master` and js-yaml parses the file, so it is not a finding. A `jq` "Invalid escape" on the Refinery bodies came from zsh's `echo` in the check script, not from the mock: the served bytes hold `\\p{Extended_Pictographic}`, as on `master`.

### Stage 2 — Code review

Two passes: the `code-reviewer` agent (profile quality gates, contract safety) and the built-in `code-review` skill (`high`: the contract changed). Merged and deduplicated.

🔴 Must Fix — none.

🟡 Should Fix
- **M1 · `specs/VMS-Kiosk/VmsKiosk_v1.yaml:2315`** (and the copy): the `isContractorBadgingEnabled` description now says only "Kept for installed builds; the kiosk reads `contractorBadging.isEnabled`".
  - The contract does not say what a client does when the optional setup fields are missing. It also doesn't say the two badging values must agree.
  - The app falls back to `isContractorBadgingEnabled` (`LocationSummaryMapper.kt:15-16`). A missing `visitorTypes` maps to an empty list; that is the accepted STG shape (EM-19, `contracts/locations-list.md` → Consumers).
  - Both passes found this. The `code-review` skill rated it important, with "the Contractor button disappears". Checked in code: that doesn't happen. `isEnabled` falls back to the old field, and FR-013 shows ISN Contractor at every location. Graded 🟡: the gap is in the BFF team's reading of the contract, not in runtime behaviour.
  - Suggested text: "…the kiosk reads `contractorBadging.isEnabled` and falls back to this field when `contractorBadging` is absent; both must agree."
- **M2 · `mockoon-configs/kiosk/vms-kiosk.json:1024`**: the Harbor Office label "200 Harbor Office - zone the app can't resolve" breaks the convention "200 " + the contract example summary (`VmsKiosk_v1.yaml:3488`: "Harbor Office - zone \"UTC\" the app can't resolve, North Gate's setup"). Cosmetic; testers pick responses by label.
- **M3 · `docs/kiosk-levers.md:77-82`**: the examples hard-code standard time (CST −360, PST −480). The `TimeZone` schema says `utcOffsetMinutes` is the current offset with DST. That's right in December and wrong from 2027-03-14. The app ignores offset and abbreviation, so nothing visible breaks. `contracts/locations-list.md:22` records the choice, but the repo doesn't. Add one line to the levers doc so nobody "fixes" it in summer.

🟢 Looks Good
- **Additive.**
  - `LocationSummary.required` is unchanged.
  - The four new properties are optional and identical to `LocationConfiguration`'s (`:2316-2328` vs `:2349-2361`).
  - The detail schema is unchanged, and the `LocationsTwo` key is kept.
  - Installed builds ignore the new keys (`kioskJson`, `ignoreUnknownKeys = true`, `KioskApiSupport.kt:27` on `origin/native`), and EM-18 confirms it on a tablet.
- **YAML anchors.**
  - The old `&tzCst` had four users; all now point at `*tzCentral` or `*tzPacific`, and no stale alias is left.
  - The new setup anchors are character-for-character copies of the old inline detail bodies.
  - Only the zones changed in `LocationNorthGate` and `LocationRefinery`.
- **Zone data.** "Central Standard Time" and "Pacific Standard Time" are Windows ids the app maps (`SessionHomeZone.kt:27,30`). VMS ids 12 and 7 match research's STG capture; the old id 10 was Arizona. "UTC" isn't mapped, so Harbor Office does exercise the fallback.
- **Agreement.** Contract text (`:395-397`, `:432-434`), mock labels and `docs/kiosk-levers.md:77-82` agree.
- **Plan coverage.** Everything the plan promised for the lane is in the diff (T001–T009, T105–T106).
- **Out of scope, untouched.** `mockoon-configs/kiosk-qa/` still serves the light list, as recorded.
- **H1 (housekeeping).** The uncommitted final-newline removal in `vms-kiosk.json` isn't part of the branch. Restore it before the next commit: `git -C ../empower-hub/repos/Mockoon restore mockoon-configs/kiosk/vms-kiosk.json`.

Open questions (not blocking):
- "UTC" is itself a valid Windows zone id. If `SessionHomeZone` ever maps it, Harbor Office silently stops proving the fallback. A VMS display label such as "(UTC-06:00) Central Time (US & Canada)" would never resolve. R9 chose "UTC" on purpose.
- The `TimeZone` schema example (`:2287-2290`: id 10, CST, −300) predates this diff. It already has a Known drift row in `docs/engineering/sources-of-truth.md`.

| Quality gate (mockoon profile) | Status | Evidence |
|---|---|---|
| 1 Changed env file is valid JSON | PASS | Stage 1 |
| 2 `merge-configs.js` exits 0, no new duplicate | PASS | Stage 1; new UUID unique |
| 3 Kiosk env starts on 3002 | PASS | Stage 1 |
| 4 Declared shape for every lever; nothing undeclared | PASS | Stage 1 curls; list items ⊆ `LocationSummary`; `…0003` detail = `LocationHarborOffice` example |
| 5 Additive/breaking stated; copy matches | PASS | "Additive" in `contracts/locations-list.md:3` and plan; `cmp` identical. The repo text doesn't use the word: say it in the PR (section B) |
| 6 New lever documented | PASS | `docs/kiosk-levers.md:77,81-82` |
| 7 Only kiosk scope; no pipeline/Dockerfile | PASS | `git diff --name-only` = the 4 kiosk files |

Repo skills: none for Mockoon (profile). Design system: N/A.

### Stage 3 — Tablet & parity
N/A: no `android` or `ios` change in this repo.

### Stage 4 — QA and spec

Traced inline by this run (the lane's rows are mechanical; the `qa-reviewer` agent was not spawned).

| Scenario / SC / Evidence row | Lane | Evidence | Status |
|---|---|---|---|
| EM-20 mock mirrors the contract | mockoon | Stage 1 (T009 re-run 2026-12-23 at `f20b211`) | Covered |
| EM-18 installed build vs new mock | mockoon | `origin/native` `dd70de02` `internalDebug`, emulator `Kiosk_Tablet_Figma_API37` (2388×1668, landscape, API 37, zone America/Sao_Paulo), branch mock on 3002 via `adb reverse`, mock sign-in, account Acme Refining, Menu → Sign Out → sign in. `GET /v1/locations` → 200; the sheet lists North Gate, Refinery Main Entrance, Harbor Office. Picked Refinery, tapped Set Location (`adb shell input tap`). Mock log after the tap: `GET /v1/locations/11111111-0000-4000-8000-000000000002 200` (14:37:00Z), then Home for Refinery Main Entrance (old layout: "6:37 AM · PST", ISN Contractor shown) | Covered (Android; landscape). Screens kept in the run's scratchpad only |
| FR-005 (zone from the API) / FR-005a lever (Harbor Office) | mockoon | Stage 1 curls; Harbor Office used by the app smoke tests (AND-16, IOS-11) | Covered |
| FR-008a (list carries the setup) | mockoon | list item == detail for all three (Stage 1) | Covered |
| EM-15, 16, 17, empty list | mockoon-backed, app lanes | recorded in the VMS.Kiosk.Mobile review above (AND-23, AND-18/19, AND-21, AND-20) | Covered there |
| EM-22 STG end to end | — | needs the BFF | Accepted risk (spec Assumptions) |

Security & privacy: the mock holds synthetic data only (fixed ids, "Acme Refining", sample names); no secrets, tokens or real visitor data in the diff.

```
[X] scope  [X] ACs  [X] tasks  [X] evidence (N/A orientations: no UI; EM-18 on the Android tablet, landscape)  [X] observability (N/A)  [X] repo docs (docs/kiosk-levers.md)  [X] risks
```
- tasks: T001–T009, T105, T106 all `[X]`; no open mockoon task.
- repo docs: `docs/kiosk-levers.md` updated for the list and `…0003`.

### Risk acceptances and overrides
- `code-review` finding on `VmsKiosk_v1.yaml:2315` downgraded from important to 🟡 M1 after checking the app's fallback (`LocationSummaryMapper.kt:15-16`) and the accepted STG shape (EM-19). Agent's decision, on record here.
- EM-18 run on Android only; the user chose the device run (2026-12-23). iPad not run: the decode and the detail call are in `shared`, common to both platforms.

### A. Out-of-code changes
- [ ] After merge to `master`, the dev App Service redeploys. Tell the app team what changed: `GET /v1/locations` now has three items with their setup and real zones (Central id 12, Pacific id 7), and there is a new detail `…0003` Harbor Office (zone "UTC").
- [ ] Cross-repo: the VMS.Kiosk.Mobile PR (Set Location reads the setup from the list; services generated from this branch's contract) needs this change on the deployed dev mock. Until it merges, the app against the dev mock shows Home with no setup (empty visitor types). Merge this one first or together.
- [ ] `specs/VMS-Kiosk/VmsKiosk_v1.yaml` changed (additive): the real Kiosk BFF must return the setup on `GET /locations`, with `timeZone.name` as a Windows zone id (plan → External Dependencies, work item "to create").
- [ ] Hub drift that affects the PR step: `workspace.config.json` (`repos.Mockoon.git: "azure-devops"`) and the profile's Identity (`az repos pr create … --work-items`) say Azure Repos, but `origin` is `https://github.com/ISN-Software-Corp/Mockoon.git`. A Known drift row exists (T104). `/speckit-pull-request mockoon` must open the PR on GitHub, linked with `AB#429062`.

This list is pasted into the PR or the work item by hand.

### B. Pull request description

No PR template; the commit/PR convention isn't documented in the repo (profile → Open questions), so this follows `<type>: <description>` like the branch's commits.

```
Title: feat: kiosk locations list carries each location's setup, with real zones and a third location

AB#429062

## Description
- `GET /v1/locations` returns each location's kiosk setup (visitor types, contractor badging, automatic checkout,
  arrival instructions), the same as its `GET /v1/locations/{id}`, so the kiosk can set a location from the list.
- Contract change is **additive**: `LocationSummary` gains four optional properties with the `LocationConfiguration`
  schemas; required fields and the detail route are unchanged. Installed builds ignore the new keys and keep using
  the detail.
- Mock zones are real Windows ids: North Gate → Central Standard Time (VMS id 12), Refinery Main Entrance → Pacific
  Standard Time (id 7). Examples use standard time (static mock).
- New location Harbor Office `11111111-0000-4000-8000-000000000003`, zone "UTC", which the app can't resolve:
  the Home clock falls back to the device time.
- `docs/kiosk-levers.md` lists the new list content and the `…0003` lever; the contract copy in
  `mockoon-configs/kiosk/assets/` is byte-identical.

## Testing Steps
Start: `npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002`
Every call sends `-H 'X-ISN-Account: kAcme01Rfn='` (shown as `$H`).
- `curl $H localhost:3002/v1/locations` → 200, three locations, each with its setup
- `curl $H -H 'X-ISN-App-Version: 1.0.0+mock-nolocations' localhost:3002/v1/locations` → 200 empty list
- `curl $H -H 'X-ISN-App-Version: 1.0.0+mock-server-error' localhost:3002/v1/locations` → 500
- `curl $H localhost:3002/v1/locations/11111111-0000-4000-8000-00000000000{1,2,3}` → 200 North Gate (Central),
  Refinery (Pacific), Harbor Office ("UTC")
- `curl $H localhost:3002/v1/locations/11111111-0000-4000-8000-000000009999` → 404
- `node scripts/merge-configs.js --input ./mockoon-configs --output /tmp/merged.json` → exit 0
- `cmp specs/VMS-Kiosk/VmsKiosk_v1.yaml mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` → no output
- An installed (current) kiosk build against this mock still lists the locations and opens Home after Set Location.
```
