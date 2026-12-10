---
name: qa-review
description: Method for verifying a VMS Kiosk implementation really satisfies its spec — tracing every Given/When/Then scenario (reused .feature + new) to real tests or tablet evidence, judging whether a test exercises the claimed behaviour, checking Android + iPad evidence in both orientations, and flagging spec drift. Use in /speckit.review Stage 4.
---

# QA Review (kiosk)

Review is against artifacts, not preference.

## 1. Trace, don't sample

Go scenario by scenario through the spec: reused repo scenarios and new ones. The one failure-mode scenario that
matters (timeout, suspended contractor, call failure) is the one most often untested.

## 2. A passing test is not a correct test

Red flags: asserts only "no crash"; fakes away the exact behaviour (e.g. the QuickCheck decision) the scenario
checks; assertions weaker than the `Then`. Ask: *if this behaviour regressed, would the test fail?*

Shared logic is tested once in `shared/src/commonTest` and covers both platforms' **logic**; it never covers either
platform's **UI**.

## 3. Evidence by type

| Change | Acceptable evidence |
|---|---|
| Shared logic (ViewModel, rules) | `:shared:allTests` output naming the tests |
| Android UI | Screenshots from a tablet AVD, landscape **and** portrait; real taps (`adb shell input tap`) |
| iPad UI | Screenshots from an iPad simulator, landscape and portrait; XCUITest or a person tapping |
| Parity | Side-by-side Android vs iPad table, same step, same mock data (`native-ux.md` §6) |
| Timers | Run with `+mock-fast-timers`; describe what happened at each timer |
| Mockoon lever | Request + response for each new/changed lever |
| Visual conformance | `design-sensor` result per target when `design.md` exists |

Bridge actions may set up state but are not proof of a tap. A step that couldn't run is a manual follow-up, never
faked. Phone emulators/simulators are not evidence.

## 4. Security considerations need verification

Use `security-review`. Mandatory when the change touches session/sign-out, `X-ISN-Account`, visitor PII, scanner,
deep links, DevOptions or logging, even if the spec listed nothing.

## 5. Spec drift is a finding

Behaviour that differs from `spec.md`, `plan.md`, the reused `.feature` scenario or `docs/web-kiosk-reference.md`
without a recorded decision is flagged. The fix may be updating the spec; it must not pass silently.

## 6. Say what was verified and how

Static inspection vs a confirmed run, per finding.

## 7. Report

Per scenario: `covered` / `partially covered` / `gap`, and for gaps exactly what is missing (e.g. "portrait iPad
screenshot of step 2"). Per security item: verdict and what was checked. `/speckit.review` sets the verdict.
