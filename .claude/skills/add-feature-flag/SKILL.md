---
name: add-feature-flag
description: Add (or remove) a Firebase Remote Config feature flag in VMS.Kiosk.Mobile. The kiosk has ONE shared FeatureFlagProvider in shared/, so a flag is defined once and both Android and iPad read the same key. Covers LocalFeatureFlags, default value, DevOptions override, Remote Config, consumers in ViewModels, tests and docs/feature-flags.md. Triggers - "add a feature flag", "kill switch for", "gate this behind a flag", "remove flag".
---

# add-feature-flag

Unlike a two-repo setup (two flag models), the kiosk defines a flag **once** in `shared/` and both UIs consume the
same ViewModel state, so key drift between platforms cannot happen. This skill writes product code, so the
`/speckit.implement` rules apply: approved tasks (or an explicit user request), a non-protected branch based on
`origin/native`, no commit.

## How flags work (origin/native, `shared/src/commonMain/kotlin/com/isn/vms/kiosk/featureflags/`)

- `FeatureFlag.kt` — `sealed class FeatureFlag<T>(key, displayName, default, type)` with `Bool`, `Str`, `LongVal`,
  `DoubleVal`. `key` is the Remote Config parameter key.
- `LocalFeatureFlags.kt` — the registry: one `val` per flag plus `all: List<FeatureFlag<*>>` and `byKey()`.
  Today it holds `pendo_enabled` (Bool, **off**), `min_required_version`, `min_recommended_version`,
  `empower_app_link` (Str).
- `DefaultFeatureFlagProvider.kt` — resolution per key: (1) DevOptions override from `FeatureFlagOverrideStore`,
  **only when `AppConfig.isInternalBuild`**; (2) remote value from `RemoteConfigClient`; (3) the local default.
  `isEnabled()` on a key missing from `LocalFeatureFlags` returns **false** — an unregistered flag is silently off.
- `FeatureFlagProvider` is injected into ViewModels through Koin, never read statically. DevOptions lists every entry
  of `LocalFeatureFlags.all` automatically (`FeatureFlagDebugController.snapshots()`).
- Remote Config clients: Android `shared/src/androidMain/.../FirebaseRemoteConfigClient.kt`, iOS
  `iosApp/iosApp/Services/FirebaseRemoteConfigClient.swift`. Fetch interval (`RemoteConfigPolicy`): 60 s internal,
  3600 s production. Firebase project follows the build configuration, not the DevOptions environment.

## Step 1 — Define the flag

Ask for what's missing:
- **Purpose**: one sentence, what ON shows and what OFF hides.
- **Key**: `snake_case`, ending in `_enabled` for a Bool (match the existing keys). Check it doesn't already exist.
- **Display name** shown in DevOptions.
- **Default**: the repo rule (`AGENTS.md`) is **ON**, so Remote Config is the kill switch, not the launch switch.
  Default OFF only with a reason (e.g. backend not deployed, like `pendo_enabled` keeping QA traffic out), recorded
  in a comment on the `val` and in the plan.
- **Read timing**: live per use, or at launch/screen open (goes into the docs row).

## Step 2 — Implement (shared lane, plus consumers)

1. Add the `val` to `LocalFeatureFlags` and append it to `all`.
2. Read it in the ViewModel(s) through the injected `FeatureFlagProvider` (`isEnabled(key)`), expose the result in
   `State`; UIs render from state only. No platform code reads the flag directly.
3. Tests in `shared/src/commonTest/...`: both values via `FakeFeatureFlagProvider`.
4. If a Swift or Compose call site changes, that is the `ios` / `android` lane's task — never both UI lanes in one
   session.

## Step 3 — Document (same PR)

Add a row to the repo's `docs/feature-flags.md` (key, display name, type/default, what it controls ON/OFF, required
permissions, owner, `Active since YYYY-MM`), sorted by key under the permanent example row.

Note: that page was copied from ISN.Mobile and still lists flags that don't exist in the kiosk's
`LocalFeatureFlags` (`contractor_search_enabled`, `hazard_assistant_enabled`, `oq_reports_enabled`, …). Don't clean
it up as a side effect; mention it in the report as drift (`docs/sources-of-truth.md`).

## Step 4 — Report

```
## Feature flag: <key>
Default: <on|off> (<reason if off>) · Type: Bool · Read: <live|launch>
Files: LocalFeatureFlags.kt, <ViewModel>.kt, <Test>.kt, docs/feature-flags.md
Remote Config: create the parameter in isn-citrus (DEV) and isn-citrus---prod (PROD) — manual, by the owner
```

Removing a flag: delete the `val`, its reads and tests, and the docs row, in one PR.

## Rules

- Never invent a key or default without asking; never create Firebase parameters yourself.
- Never use a flag to hide unfinished code from production without saying so in the plan.
- No dependency or lockfile changes; no commit.
