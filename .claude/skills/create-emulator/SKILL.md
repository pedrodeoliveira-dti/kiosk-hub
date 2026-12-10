---
name: create-emulator
description: Create (if missing) and verify the tablet emulators the VMS Kiosk needs — an Android tablet AVD and an iPad simulator — with the project's required specs, honouring each developer's own rules such as a RAM cap. Use when someone has no tablet emulator, needs the Figma-sized one for design-sensor (/speckit-smoke-tests), says "create the emulator", "I don't have an iPad simulator", "set up devices for the kiosk", "limit emulator RAM to 2 GB", or when /validate-workspace reports no iPad simulator / no tablet AVD.
---

# create-emulator

Creates the two devices the kiosk is validated on
([`docs/engineering/tablet-guidelines.md`](../../../docs/engineering/tablet-guidelines.md) §2 "Reference devices for
validation"; tablets only, [hub constitution §12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules))
without touching anyone's existing ones. All work is done by [`scripts/emulators.py`](scripts/emulators.py) (standard
library only), run from the hub root as `python3 -I .claude/skills/create-emulator/scripts/emulators.py <command>`; this skill
decides *what to ask* and *how to explain the result*. Never delete or edit an existing AVD or simulator.

## The rules, in precedence order

1. **Project constraints** ([`emulators.json`](emulators.json) beside this file → `constraints`): tablet only
   (smallest width ≥ 600 dp), minSdk 31, arm64-v8a, landscape, iPad only, iOS ≥ 18.0. **No personal rule can override them**; the script refuses.
2. **The developer's own rules**: `.claude/emulator-rules.local.json` (gitignored), or the file named by
   `$KIOSK_EMULATOR_RULES`. Any `config.ini` key (`hw.ramSize`, `hw.cpu.ncore`, `vm.heapSize`, `disk.dataPartition.size`,
   `hw.gpu.mode`…), a system image, a name prefix, which profiles to create, and free-text `notes`.
3. **Team defaults**: [`emulators.json`](emulators.json) (2 GB RAM, 2 cores, 8 GB data, host GPU).

Format of the personal file (every key optional):

```json
{
  "android": { "config": { "hw.ramSize": "2048", "hw.cpu.ncore": "1" }, "profiles": ["figma"], "namePrefix": "" },
  "ios": { "profiles": ["figma"], "runtime": "latest" },
  "notes": "never run more than one emulator at a time"
}
```

If the person states a rule in chat ("limit RAM to 3 GB"), write it to the personal file (create it) and tell them
where it is, so the next run applies it without being asked. If they have AVDs already and no personal file, offer
`python3 -I .claude/skills/create-emulator/scripts/emulators.py infer-rules`: it proposes a rules file from what their existing
AVDs share (typically their RAM cap); save it only if they agree. `notes` are rules the script cannot apply: follow them by hand
(for example, don't boot two devices) and repeat them when you report.

## Profiles

| Profile (default ✓) | Android | iPad |
|---|---|---|
| `figma` ✓ | `Kiosk_Tablet_Figma_API37`: 2388×1668 px @ 320 dpi = **1194×834 dp**, the Figma canvas, so `design-sensor` can diff it like the iPad | `Kiosk iPad 11 (Figma)`: iPad Pro 11-inch (4th generation), 1194×834 pt |
| `pixel-tablet` (Android) / `ipad-a16` (iPad) | `Kiosk_Pixel_Tablet_API37`: 2560×1600 @ 320 dpi (16:10), catches layouts that only work at the Figma ratio | `Kiosk iPad A16` (1180×820 pt), the entry iPad |

Create the default profile unless the user, their rules or the task ask for another. A PR that touches layout
should be checked on both profiles.

## Procedure

1. **Status.** `python3 -I .claude/skills/create-emulator/scripts/emulators.py status` (add `--android` / `--ios` if only one
   platform is needed). It prints what the rules want, what exists, whether the system image is installed, and the AVDs already there.
   Already exists → say so and stop; offer `verify`.
2. **Plan.** `python3 -I .claude/skills/create-emulator/scripts/emulators.py plan`. Show the person the effective values and
   where each came from (`sources`: team / personal), any `issues`, and any `notes`. Warn when RAM is more than half of the host.
   For a first-time creation, **confirm before creating** (it writes into `~/.android/avd` and CoreSimulator);
   when the person already asked you to create it, just proceed.
3. **Prerequisites the script can't fix.** If `imageInstalled` is false: tell them to install the system image in
   Android Studio → SDK Manager → SDK Platforms → Show Package Details (the exact package is in the plan:
   `system-images;android-37.0;google_apis_playstore;arm64-v8a`), or `sdkmanager "<package>"` if they have the
   command-line tools. If no iOS runtime is available: Xcode → Settings → Components. Don't download either yourself.
4. **Create.** `python3 -I .claude/skills/create-emulator/scripts/emulators.py create [--profile P] [--android|--ios]`.
   Idempotent: an existing device is left untouched.
5. **Verify.** `python3 -I .claude/skills/create-emulator/scripts/emulators.py verify [...]` boots the device headless
   (Android ~30 s, iPad ~30–60 s), reads what it really got and shuts it down. Report:
   - Android: `wmSize` (must be `2388x1668` for `figma`), `density` 320, `apiLevel`, `guestMemTotalMb`.
   - iPad: `screenshotPx` `[1668, 2388]` (native portrait = the Figma size in landscape).
   - **RAM floor:** the Android emulator raises RAM for large system images. On the API 37 image a 2 GB request
     becomes **4096 MB** (`warning` in the output; "Increasing RAM size to 4096MB" in the emulator log) and a
     `hw.ramSize` below that has no effect. If the person has a RAM rule, say plainly that it can't be honoured on
     this image, show the effective value, and offer: accept the floor, or use an older system image that is still
     ≥ minSdk 31 (`systemImage` in their personal file, install it first, then `verify` again to see the new floor).
     Never claim a cap was applied without the `verify` numbers.
6. **Next step.** Start it for the kiosk: Android `emulator -avd <name>`; iPad `xcrun simctl boot "<name>"` and
   `open -a Simulator`. For design conformance, `/speckit-smoke-tests` runs the `design-sensor` agent on these
   devices. For the local mock backend (Android emulator `10.0.2.2:3002`, iPad simulator `localhost:3002`), see the kmp
   profile's [`## Smoke-test recipes`](../../../constitution/kmp/kmp-speckit-profile.md#smoke-test-recipes).

## What the script writes

- Android: `~/.android/avd/<name>.ini` and `<name>.avd/config.ini` (tablet size by profile, no device frame, landscape,
  front camera emulated, back camera virtual scene so the scanner can be exercised, Play Store image). Honours
  `$ANDROID_AVD_HOME` and `$ANDROID_HOME`. The emulator creates the data partition on first boot.
- iPad: `xcrun simctl create <name> <device type> <runtime>` using the newest available iOS runtime that supports the
  device type (device-specific runtimes such as `…-iPhone19-4` are skipped).

## Limits to say out loud

- Emulator speed and RAM are for development; they don't prove behaviour on the deployed tablets (model still an
  Open Question in [`docs/product/product-overview.md`](../../../docs/product/product-overview.md)).
- Rotation: the Android AVD starts landscape; the iPad simulator opens in its native orientation and the app rotates
  to its supported landscape orientations. Portrait evidence needs a manual rotate (⌘←/→ in Simulator, rotate in
  the emulator toolbar).
- The script targets an Apple-silicon Mac (`sysctl`, `xcrun`, arm64 images). On another host only the Android part can
  work, and the ABI constraint would have to change in `emulators.json` by the team.
