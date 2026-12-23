# Tablet guidelines

The kiosk runs only on tablets mounted at an entrance and used by visitors who are not the device owner. This page
is the hub's checklist; the repo's `docs/plans/kiosk-native-rewrite/native-ux.md` owns the UX rules and
`docs/design-system.md` owns tokens and components. When they disagree with this page, they win.

## 1. Targets (as configured in the repo)

| | Android | iPad |
|---|---|---|
| Device class | `supports-screens` small/normal off, `requiresSmallestWidthDp=600` (wrapper; check the native manifest before relying on it) | `TARGETED_DEVICE_FAMILY = 2` (iPad only) |
| Orientation declared | `sensorLandscape` | all four on iPad |
| Orientation real | Android 16 ignores the lock on large screens | iPadOS 26 ignores the lock |
| Rule | **Landscape only** ([ADR-0002](../../constitution/hub/adr/hub-adr-0002-tablet-orientation.md)); the stand or device management keeps the tablet in landscape | same |

Design canvas: every Figma screen is **1194 × 834 pt (11" iPad, landscape)**; there are no portrait frames
(`docs/product/design-reference.md`). Compare screenshots against Figma at that size first.

## 2. Reference devices for validation

Never validate on a phone emulator or an iPhone simulator. Defaults (override per spec if hardware differs):

| Size | Android emulator | iPad simulator |
|---|---|---|
| Standard (primary) | Pixel Tablet / "Medium Tablet" AVD (2560×1600) | iPad (A16) or iPad Air 11" |
| Large | — | iPad Pro 13" |

Missing a device? The `create-emulator` skill creates them with these specs (and your own rules, e.g. a RAM cap; note the Android emulator raises RAM to 4 GB on API 37 images regardless).

Pick an available iPad name with `xcrun simctl list devices available | grep iPad`; list Android devices with
`adb devices`. Physical device used in the field: **Open Question** until the team confirms the deployed models.

## 3. Checklist for any UI-visible change

Layout
- [ ] Uses the window size (Compose `BoxWithConstraints`/window size class; SwiftUI `GeometryReader`/size classes), no
      fixed frame: the 16:10 Android tablet and the 4:3 iPad both fill. Portrait is not checked (ADR-0002).
- [ ] Wide landscape content is constrained (max content width or two-pane) instead of stretching edge to edge.
- [ ] No phone pattern copied in (bottom tab bar, compact single column as the only layout).

Input
- [ ] Touch targets ≥ 48dp (Android) / 44pt (iPad); primary kiosk actions bigger, per design system.
- [ ] Keyboard rules from native-ux §4: focused field and primary button scroll into view, Return advances, content
      settles back when the keyboard hides. Check in landscape: the keyboard covers about half the screen.
- [ ] Hardware keyboard on iPad does not break focus order.

Presentation
- [ ] Push / Step / Sheet / Alert / Replace chosen by native-ux §1. Sheets on iPad use detents, not full-screen covers.
- [ ] Back never re-enters a finished flow.

Kiosk behaviour
- [ ] Idle handling uses the session `policy` timers (warning, countdown, confirmation) from the BFF; no hardcoded
      seconds. QA lever: `X-ISN-App-Version` suffix `+mock-fast-timers` (Mockoon `docs/kiosk-levers.md`).
- [ ] Returning home clears visitor input and visitor data from memory; nothing visitor-specific is cached on disk.
- [ ] No visitor PII in logs or analytics (`@Redacted` on State/Action fields, per `AGENTS.md`).
- [ ] Camera/scanner preview is correct in landscape and with the front camera of a mounted tablet.
- [ ] Split View / Stage Manager / Android multi-window: the screen still lays out (the OS may force it).
- [ ] App-pinning (Android lock task, iPad Guided Access / MDM single-app mode) is device setup, not app code, unless the
      work item says otherwise.

Previews
- [ ] Generated with the repo's `generate-previews` skill, rendered at tablet size in landscape
      (Android `@Preview(device = "spec:width=1280dp,height=800dp,dpi=240")`; iOS `#Preview(traits: .landscapeLeft)`).
      If the skill's conventions say otherwise, follow the skill.

Evidence (native-ux §6)
- [ ] Screenshots side by side, Android tablet + iPad, same step, same mock data, in landscape, for every
      touched screen.
- [ ] Real taps: `adb shell input tap` on Android; XCUITest or a person on the iPad simulator. Agent-bridge actions may
      set up state but do not count as the check.

## 4. Parity

Android and iPad must match unless the difference is a platform convention (navigation transition, sheet style,
alert style, system fonts). Any other difference in copy, order of fields, validation, timers, analytics events or
error handling is a finding for the `parity-reviewer` agent.
