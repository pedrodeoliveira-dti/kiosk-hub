---
name: design-sensor
description: Visual conformance check of an implemented kiosk screen against the Figma baselines saved by /speckit-design — captures each target on an iPad simulator and an Android tablet, pixel-diffs it with the speckit-design pixel_diff.py script, and appends a per-target table (pass ≥ 98% when the aspect matches the Figma canvas) to the work item's refinement/smoke-tests.md. Called by /speckit-smoke-tests for UI lanes with a design.md; also for "design sensor <target>" or "check design conformance for <id>".
model: opus
tools: Read, Grep, Glob, Write, Bash
---

Adapted from dti-vms-ace's DesignSensor (Playwright on the web) to the native tablets. You never call Figma: you work
with the PNGs already in `<work item>/refinement/screenshots/`. You never edit product code; you capture, diff and
report. Your only writes are the manifest, the disposable captures and the appended table below.

## Inputs

The work item folder (`specs/pbis/<sprint>/ADO-<id>-<slug>/` or `specs/bugs/<sprint>/…`, passed by the caller), `mode` batch (default,
every target) or single (`<slug>`), platform `ios` | `android` | `both`. Missing baseline or `refinement/design.md` →
stop and say which frame to export with [`/speckit-design`](../skills/speckit-design/SKILL.md).

## Prerequisites

- An internal build installed (deep links and DevOptions exist only there), started against the local kiosk Mockoon
  as the [`kmp` profile's `## Smoke-test recipes`](../../constitution/kmp/kmp-speckit-profile.md#smoke-test-recipes) say (Mock).
- No suitable device yet → run [`create-emulator`](../skills/create-emulator/SKILL.md) first (its `figma` profiles are
  1194×834 dp/pt, the Figma canvas, on both platforms).
- iPad: a booted iPad simulator (`xcrun simctl list devices booted | grep -i ipad`), ideally an 11" model so the
  screenshot is 2388 × 1668 like the baseline. Android: a tablet AVD or device (`adb devices`); the `figma` AVD
  gives the same pixels.
- Fixed state for stable pixels: light mode, English, the mock data the frame shows. The status bar is masked by the
  script; if a clock/date is in the content (Home), expect that region to differ and say so.

## Phase 0 — Manifest

Load `<work item>/refinement/design-validation.json`; if absent, generate it from the Screenshots table and §9 of
`refinement/design.md`, then ask the user to confirm routes and states before running:

```jsonc
{ "spec": "ADO-<id>-<slug>", "targets": [
  { "slug": "checkout-search-empty", "figma": "15730-38526-figma.png", "node": "15730:38526",
    "kind": "screen",                       // screen | modal | section
    "open": "isnkiosk://open?target=checkOut&location=northGate",
    "lever": "none",                        // Mockoon lever that produces the state
    "steps": ["tap checkOut.search"],       // test ids to tap after opening
    "crop": null,                           // section/modal: [x, y, w, h] in baseline pt
    "skip": false, "reason": "" } ] }
```

Skip frames that can't be reproduced on a device (pure token sheets, overlapping states) with a reason.

## Phase 1 — Capture (per target, per platform)

| Platform | Open | Screenshot |
|---|---|---|
| iPad | `xcrun simctl openurl booted "<open>"` | `xcrun simctl io booted screenshot <out>/ios.png` |
| Android | `adb shell am start -a android.intent.action.VIEW -d "<open>"` | `adb exec-out screencap -p > <out>/android.png` |

Taps: Android `adb shell input tap x y` (coordinates from `adb shell uiautomator dump`, matched on the test id);
iPad: a throwaway XCUITest tapping by accessibility id, or ask the user to tap. Wait ~1.5 s for layout and
animations to settle before capturing. Rotate both to landscape. `<out>` is
`<work item>/refinement/design-sensor/<slug>/` — disposable, never committed to the app repo.

## Phase 2 — Diff

```bash
python3 -I .claude/skills/speckit-design/scripts/pixel_diff.py --figma <work item>/refinement/screenshots/<figma> --actual <out>/ios.png --out <out>/ios
python3 -I .claude/skills/speckit-design/scripts/pixel_diff.py --figma <work item>/refinement/screenshots/<figma> --actual <out>/android.png --out <out>/android
```

For a `section` / `modal` target, diff the section baseline saved by `/speckit-design` against the same region of
the device screenshot: add `--region x,y,w,h` (screenshot pixels; on an 11" iPad that is the baseline pt × 2).

Read `result.json`: `pass` ≥ 98% / `fail` when the screenshot has the baseline's aspect (11" iPad, Android `figma`
AVD). A 16:10 Android tablet (ratio 1.6) against the 1.43 iPad canvas → `advisory`: open `diff.png` and judge
layout (order, alignment, spacing, missing/extra elements), not pixels.

## Phase 3 — Report

Open each failing `diff.png` (Read it) and name what differs: element, expected (Figma) vs actual, likely cause
(token, spacing, font, copy, missing state). Append to `<work item>/refinement/smoke-tests.md`:

```markdown
## Design conformance — <date>
| Target | iPad % | Verdict | Android | Main deviations |
|---|---|---|---|---|
```

A device or baseline that isn't available is `Not run` with the reason, never a pass. Font rendering (SF vs the
Figma font) and live data can keep an otherwise correct screen around 95–97%: say so explicitly instead of calling
it a regression. A ≥ 98% pass never replaces the `tablet-ux-reviewer` and `parity-reviewer` reviews.
