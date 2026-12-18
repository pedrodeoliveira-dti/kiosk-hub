---
name: speckit-smoke-tests
description: Plan, drive and record the smoke tests and tablet evidence for one lane of a VMS Kiosk work item — derive the tests from the spec and quickstart, batch them from least to most invasive (Mockoon levers, DevOptions Custom Headers, deep links and rotation first; then temporary code marked SMOKE-TEST-SETUP, reverted before the next batch), capture Android tablet / iPad screenshots in landscape and portrait, run design-sensor where a design.md exists, and write refinement/smoke-tests.md. Never fabricates a result. User-invoked; run on the work item's branch after /speckit-implement <lane>.
argument-hint: "<mockoon | shared | android | ios | shared+android | shared+ios | wrapper> [plan-only | drive]"
disable-model-invocation: true
---

# speckit-smoke-tests

Ported from empower-hub's `speckit-smoke-tests` (itself from `MyIsn.iOS`, manual mode). It absorbs the kiosk hub's former `/speckit.validate` command: real evidence now lives in `<refinementDir>/smoke-tests.md` and `<refinementDir>/smoke-tests-screenshots/`, which `/speckit-finish` consumes (`pr-evidence.md` no longer exists). Every repo-specific value comes from the lane's profile, mainly `## Smoke-test recipes` and `## Build, lint and test`. Differences are listed at the end.

## Arguments

| Argument | Runs |
|---|---|
| `<lane>` | Required. One lane run, as in the [lane argument](../speckit-specify/SKILL.md#lane-argument-shared-with-the-later-spec-kit-skills) |
| `plan-only` | Phases 1–3 (including the screenshot list); writes the lane's section and stops |
| `drive` | Phases 4–5 on the lane's existing section (Phase 1 only to locate it) |
| none | Phases 1–3, then offers Phases 4–5 |

## Evidence per lane

What a lane run must leave in `smoke-tests.md`. Anything not observed is `Not run` with a manual follow-up.

| Lane | Evidence |
|---|---|
| `shared` | The lane's test output from the profile (counts, failures); Kover numbers when the coverage gate is relevant (profile `## Build, lint and test` → Coverage gate; repo `docs/ci.md`) |
| `android` (with or without `shared`) | Unit-test output; screenshots from a **tablet** AVD in landscape and portrait; real taps (`adb shell input tap`) |
| `ios` (with or without `shared`) | Build and test output; screenshots from an **iPad** simulator in landscape and portrait; taps by XCUITest or by a person |
| `mockoon` | The `curl` request and response for each new or changed lever |
| `wrapper` | What the plan's Validation section names for it; ask when it names nothing |

For every UI lane also record:
- the device or simulator name and OS (a tablet: [tablet guidelines §2](../../../docs/engineering/tablet-guidelines.md#2-reference-devices-for-validation));
- the mock lever used (`X-ISN-App-Version` suffix, account blob, body value);
- a keyboard check and an idle-timer check (`+mock-fast-timers`) when the screen has inputs or sits in a flow;
- when both UI lanes are done: one side-by-side Android vs iPad table, same step, same data (repo `native-ux.md` §6, [hub constitution §12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules)).

## Rules for every phase

- **Who runs what** (the agent runs every lane's builds and tests, per the profile):
  - The agent builds and installs the lane's MOCK variant, starts the kiosk Mockoon, runs the lane's tests and the `curl` checks, opens deep links and captures screenshots (profile `## Smoke-test recipes` → Mock, Devices, Variants).
  - **Taps:** on the Android tablet the agent may tap with `adb shell input tap`; on the iPad simulator a tap is proved by an XCUITest or by the user. A step the agent can't drive goes to the user, and their result is recorded as reported by them.
  - **Agent-bridge actions** may set up state; they never count as proof of a tap (profile `## Agent protocol`).
- **Explain before editing source.** Describe each batch's change (file, function, what it forces) and wait for explicit approval. Writing `smoke-tests.md` and copying screenshots need no approval.
- **Temporary edits only:**
  - **App code:** every simulation line ends with the profile's marker (`// SMOKE-TEST-SETUP`).
  - **Mockoon JSON**, which can't hold the marker: record each edit in `smoke-tests.md` and keep a copy of the original in the scratchpad.
  - **Reverting:** revert before the next batch, and never commit.
  - **Why approval is required:** [hub constitution §4](../../../constitution/hub/hub-constitution.md#4-repository-boundary) allows these temporary edits only with the user's approval per batch; each approval is recorded in `smoke-tests.md`.
- **Where edits may go:** only the lane's folders, plus temporary edits of the kiosk Mockoon files (`kioskScope`) when a state has no lever. Never the other UI lane ([§11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy)); never DI, navigation tables or generated services for a smoke setup (profile code recipes).
- **Tablets only.** A tablet AVD and an iPad simulator; never a phone emulator or an iPhone simulator. None available → run the `create-emulator` skill first.
- **MOCK only.** Run against the local kiosk Mockoon, never against STG. API faults without touching STG: the profile's fault injection (`figma-flow-parity`'s `fault_proxy.py`).
- **Never fabricate.** Every test traces to the spec (reused and new scenarios), the quickstart or the diff. Every simulation point is a real file and function read at that range.
- **Failures are findings, not fixes.** Record them; the fix is `/speckit-addition <lane>`.
- **Screenshots stay in the hub** (`<refinementDir>/smoke-tests-screenshots/`), never in a product repo (§4). Only mock data in them; nothing from the never-log list ([§7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security)).
- **Resume safety.** On every start, before anything else:
  1. In the app repo, run `git -C <app path> status --porcelain` and the profile's leftover check (`rg -n "SMOKE-TEST-SETUP" shared composeApp iosApp`).
  2. In Mockoon, run `git -C <Mockoon path> status --porcelain`.
  3. Tell the user about any leftover and revert it with approval. An uncommitted change that predates this session and carries no marker is not yours (it may be a parallel session's lane work): ask before touching it.

## Phase 1 — Source and output

1. Parse the lane and locate the work item as in the [folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills). The output is one `## Lane <lane>` section in `<refinementDir>/smoke-tests.md`, plus `<refinementDir>/smoke-tests-screenshots/`.
2. Read the spec (acceptance scenarios, reused and new; SC, FR, edge cases; Tablet & Kiosk Behaviour; Android / iPad Parity Notes; Security & Privacy Considerations), `quickstart.md` (manual Evidence Matrix rows), the plan's Validation section for the lane, the lane's evidence tasks in `tasks.md`, and `design.md` for UI lanes.
3. Read the real changes:
   - `git -C <path> diff origin/<integrationBranch>...HEAD --stat -- <lane folders>` and `git -C <path> log origin/<integrationBranch>..HEAD --oneline`;
   - the changed files where states are decided (ViewModel, service call, State type; Mockoon: the route's responses and rules), so simulations point at real code.
4. If the lane's section already exists, ask whether to update it (keeping recorded results) or regenerate it.

## Phase 2 — Derive the tests

- **One test** per acceptance scenario the lane can show, per buildable SC, and per manual Evidence Matrix row. Keep the spec's IDs (`US1-AS2`, `SC-003`, `EM-4`).
- **Each test** is a concrete step with its expected result, quoting on-screen copy from the spec, e.g. "Search with no match → 'No results' message, Check out disabled".
- **Prerequisites** per test: Mockoon environment and lever, DevOptions setting, flag override, location, account, orientation, fresh install or cold start.
- **Kiosk checks** per touched screen in a UI lane: landscape and portrait; keyboard (repo `native-ux.md` §4, [tablet guidelines §3](../../../docs/engineering/tablet-guidelines.md#3-checklist-for-any-ui-visible-change)) when it has inputs; idle timers with `+mock-fast-timers` when it sits in a flow (describe what happened at each timer); visitor input cleared on return home.
- **Mockoon lane:** one test per new or changed lever: the `curl` and the status and body the contract declares.
- **Non-functional checks** the spec calls out. Known gaps already recorded in the spec are notes, not tests.

## Phase 3 — Batches

A batch is one reversible setup that makes several tests reachable in a single run. Order the batches from least to most invasive:

1. **Batch A, no code** (profile `## Smoke-test recipes` → No-code levers):
   - Mockoon levers: the `X-ISN-App-Version` suffix `+mock-<scenario>` set from DevOptions → Custom Headers; account blob, location and body values from the Mockoon repo's `docs/kiosk-levers.md`;
   - DevOptions environment and flag overrides;
   - deep links `isnkiosk://open?target=<name>&location=<location>` (internal builds);
   - rotation, airplane mode; the fault proxy for API errors.
2. **Batches B, C1, C2…, one code change each,** from the profile's code recipes (a fixed `ApiResult` from the one service method involved, or a State built in a preview). Split a batch when two tests need contradictory states (e.g. "list empty" vs "list fails").
3. **Mockoon state without a lever:** a temporary edit of the response's `default` or body, recorded and restored with `git -C <Mockoon path> restore <file>`.

Each batch in the file has:
- **Forces:** one line.
- **Change:** each file and function, with a before/after snippet carrying the marker.
- **Manual steps:** build and install, Mockoon environment, DevOptions header, flag, location, account, orientation.
- **Tests:** `- [ ] <ID> · <steps> → <expected>`, plus 📸 checkpoints.
- **Revert:** restore the files, then a clean `git status` and an empty marker check.
- **Approval:** recorded when given.
- **Result:** filled in during Phase 4.

**Not covered:** tests no reasonable setup can reach (real backend data, a physical scanner, a second device) go in a Not covered table with the reason. They also appear in the summary, so they aren't dropped.

**Troubleshooting** (include in the file):

| Symptom | Cause | Fix |
|---|---|---|
| A lever has no effect | The header isn't on the running build, or the app isn't on the local mock | Check DevOptions → Custom Headers and the mock URL (profile → Mock: emulator `10.0.2.2:3002`, simulator `localhost:3002`) |
| The idle dialog never shows with `+mock-fast-timers` | The policy is read when the session opens | Set the suffix before sign-in, then sign in again (`docs/kiosk-levers.md`) |
| The target screen is unreachable | The forced state also blocks the screen that leads there | Arm the stub on the target screen, not at launch; or open it with a deep link |
| The wrong state shows | Another branch of the reducer or view's state logic wins | Re-read the state switch; force the exact case |
| Retry never succeeds | The stub always fails | Fail only on the first call |
| Another batch's state shows | Batches overlapped | Revert everything; re-apply only the current batch |

### Phase 3b — Screenshots (also in `plan-only`)

- **UI lanes: required, not optional** ([§12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules)): every touched screen and every state the tests show, in landscape **and** portrait, on the lane's tablet.
- **Ask with `AskUserQuestion`** only about extras: audit states (error, empty, offline, timeout) and "before" images, captured from a build of `origin/native` (profile `## Build, lint and test` → Disposable build).
- **Capture standard:** the profile's devices, English, light mode, MOCK data, one state per image, nothing cropped. Android `adb exec-out screencap -p > <file>`; iPad `xcrun simctl io booted screenshot <file>`.
- **Names:** `snapNN-<android|ipad>-<screen>-<state>-<landscape|portrait>.png` (lowercase, hyphens).
- Propose the `SNAP-nn` list (ID · batch/test · screen and state · orientation · required or extra) and place each checkpoint in the batch that produces its state. The user may drop extras; dropping a required one is recorded as a gap.

**Gate:** summarize the path, test count, batch count (how many need no code), not-covered count and screenshot count. With `plan-only`, stop. Otherwise ask whether to start driving.

## Phase 4 — Drive the batches (one at a time, in file order)

1. **Explain** the batch's change and wait for approval. Batch A has no change; go to step 3.
2. **Apply** exactly the planned change, with the marker; run the profile's lint fix on the touched files.
3. **Build and run:** build and install the lane's MOCK variant when the batch changed code or the installed build is older than HEAD; start the kiosk Mockoon on port 3002 if it isn't running (profile → Mock). The `mockoon` lane runs the CLI from the work branch: the deployed mock follows `master`.
4. **Run the tests:**
   - the agent drives what it can: deep links, DevOptions header, Android taps, rotation, and captures each 📸 checkpoint in both orientations;
   - Mockoon: run each `curl` and quote the real request and response;
   - hand the user the rest (iPad taps unless an XCUITest covers them), with steps and 📸 checkpoints, and wait.
5. **Take in the screenshots before reverting,** so a bad capture can be retaken:
   - read each image and identify the state from what it shows, never from the filename;
   - save it under its `snapNN-…` name in the screenshots folder (copy user-dropped images; leave their originals in place);
   - tick the checkpoint and flag duplicates or gaps.
6. **Record the results.** Tick passes; write failures inline as `❌ <what happened>`, keeping the expected result for comparison. Note who observed each result (agent, XCUITest, user).
7. **Revert.** Restore the batch's files (`git -C <path> restore <files>`, and Mockoon the same way). Confirm a clean `git status` and an empty marker check.
8. Move to the next batch.

If a batch doesn't produce its state, use the troubleshooting table. Explain the adjusted change and get approval again before applying it.

## Phase 5 — Evidence, design conformance and summary

1. **Lane evidence.** Run the lane's tests from the profile now, at the current HEAD; never quote an earlier run as current. Write the lane's evidence table:

   ```markdown
   ### Evidence — <lane> — <date>
   **Device**: <name>, <OS> · **Build**: <variant> @ <short sha> · **Mock**: Mockoon <branch> @ <short sha>, port 3002 · **Levers**: <list>
   | Check | Result | Evidence |
   |---|---|---|
   | Unit tests | Pass (n) / Fail / Not run | command + output excerpt |
   | Screenshots landscape | Captured / Not run | files |
   | Screenshots portrait | | |
   | Keyboard | | |
   | Idle timers | | |
   | Acceptance scenarios | US1-AS1 ✅ … | how observed |
   #### Manual follow-ups
   ```

2. **Design conformance** (UI lanes whose work item has `<refinementDir>/design.md`): run the [`design-sensor`](../../agents/design-sensor.agent.md) agent for the lane's platform with the work item folder. It builds or loads `design-validation.json`, captures each target under `<refinementDir>/design-sensor/<slug>/`, diffs it with [`pixel_diff.py`](../speckit-design/scripts/pixel_diff.py) and appends its `## Design conformance — <date>` table to `smoke-tests.md`. A missing baseline or an unavailable device is `Not run` with the reason. Don't edit its table.
3. **Android vs iPad** (when both UI lanes have evidence, written by the second run):

   ```markdown
   ## Android vs iPad — <date>
   | Step | Lever / mock data | Android landscape | iPad landscape | Android portrait | iPad portrait | Same? |
   ```

   Same step, same mock data. A difference that isn't a platform convention ([tablet guidelines §4](../../../docs/engineering/tablet-guidelines.md#4-parity)) is a finding for `/speckit-finish`. If the two lanes used different data, re-capture or mark the row as a gap.
4. **Tasks:** tick `[X]` in `tasks.md` the lane's evidence tasks (screenshots, `design-sensor`, keyboard and idle-timer checks) whose evidence is now recorded and passed. Nothing else.
5. **Summary:**

   ```
   Smoke tests <lane>: <path> — <n> tests in <n> batches (<n> need no code)
   Passed: <n> · Failed: <n> (<IDs>) · Not run: <n> · Not covered: <n> (<reasons>)
   Screenshots: <n>/<n> required (landscape + portrait) in <folder> — missing <IDs and why>
   Design conformance: <targets ≥ 98% on iPad / total> | Not run (<reason>) | no design.md
   Tree: clean in <repo> (and Mockoon); no SMOKE-TEST-SETUP markers remain
   ```

Next step:
- **Failures:** `/speckit-addition <lane> "<fix>"`, then re-run the failed batch with `/speckit-smoke-tests <lane> drive`.
- **The other UI lane is in scope and not done:** `/speckit-smoke-tests <other lane>` in its own session; it writes the Android vs iPad table.
- **All passed:** `/speckit-finish app` (or `mockoon`).

## Phase 6 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## File layout

```markdown
# Smoke tests: ADO-<id> <title>

## Lane <lane> — <date>
### Tests
### Batch A — no code · Batch B — <forces> · …
### Evidence — <lane> — <date>
### Not covered
## Android vs iPad — <date>
## Design conformance — <date>        (appended by design-sensor)
## Troubleshooting
```

## Differences from empower-hub's skill

| empower-hub | Here | Why |
|---|---|---|
| Manual mode: the user builds, runs and taps | The agent builds, installs, drives the Android tablet and captures on both; iPad taps by XCUITest or the user; bridge actions are setup only | The agent runs every lane (kmp profile); former `/speckit.validate` |
| One work item, one stack | One lane run, one section per lane in the same file | Lanes ([§11](../../../constitution/hub/hub-constitution.md#11-lane-autonomy)) |
| Snapshots optional, asked | Required for UI lanes in both orientations, plus a side-by-side Android vs iPad table; only extras are asked | Tablet-only proof ([§12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules)) |
| — | `design-sensor` appends Design conformance for screens with a `design.md` | `/speckit-design` flow |
| Evidence for `/speckit-finish` | Same, plus the evidence-per-lane table and `Not run` with a manual follow-up | Absorbs `/speckit.validate` (`pr-evidence.md` is gone) |
