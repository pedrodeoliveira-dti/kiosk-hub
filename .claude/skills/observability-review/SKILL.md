---
name: observability-review
description: Read-only review of logging, crash reporting and analytics in a change or area of VMS.Kiosk.Mobile (shared, android, ios) against the app's AGENTS.md and .claude/architecture.md — MviLogger and @Redacted, telemetry classification, Firebase name limits and analyticsCatalogSamples, Android vs iPad analytics parity, the never-log list and visitor PII on a shared tablet.
argument-hint: "<lane|app> [area, file path, or branch/diff to review]"
allowed-tools: Read, Glob, Grep, Bash(ls:*), Bash(git -C * diff:*), Bash(git -C * log:*), Bash(git -C * branch:*), Bash(git -C * show:*), Bash(graphify:*)
---

# observability-review

Reports on whether the logging, crash reporting and analytics in a given scope are safe and consistent on both tablets. **Read-only: findings only.** It changes no file in the hub or in the product repos, and it is not a gate.

## Step 1 — Scope and baseline

- **Scope:** `shared`, `android`, `ios`, or `app` (all three). `mockoon` has no app logging, and `wrapper` (the legacy WebView app) is not covered by the conventions below: say so and stop. Ask what to review if unclear: a diff (`git -C <path> diff origin/native...HEAD`, limited to the lane's folder), a feature area, or specific files. Resolve the repo path from `workspace.config.json` and `ls` it; if it isn't there, list it under **Not Checked**.
- **Baseline: the app repo owns the conventions** ([hub constitution §7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security)); there is no hub observability doc. Read them on `origin/native` (`git -C <path> show origin/native:<file>` when the checkout is elsewhere), and do not restate them in the report:
  - `AGENTS.md` → Architecture: the **MVI**, **Logging** and **Analytics & Crash** bullets (`MviLogger`, `@Redacted`, the telemetry dispatch seam, Firebase limits, `analyticsCatalogSamples`, one `…_choice` event per yes/no decision, Pendo).
  - `.claude/architecture.md` §2 (MVI: redaction, telemetry classification, outcome events), §5 (network inspector redaction), §7 (screen tracking), §9 (logging policy per build), §11 (how redaction is tested).
  - The kmp profile's [`## Quality gates`](../../../constitution/kmp/kmp-speckit-profile.md#quality-gates) 6–9.
- **Hub rules on top:** the never-log list in [hub constitution §7](../../../constitution/hub/hub-constitution.md#7-third-party-contracts-observability-and-security) and [§10](../../../constitution/hub/hub-constitution.md#10-security-and-privacy-rules), and the shared-device rule in [§12](../../../constitution/hub/hub-constitution.md#12-tablet-only-product-rules): visitor data never outlives the visitor's flow, so no visitor PII in logs, caches or analytics.
- If `<repo>/graphify-out/graph.json` exists, use `graphify query` first (see hub `CLAUDE.md`), then Read the exact lines.

## Step 2 — Checks

| Check | Look for |
|---|---|
| Secrets and tokens | Auth0 tokens, `Authorization` headers, `X-ISN-Account` blobs, OTP codes, passwords, keys reaching `SharedLogger`, Kermit, `println`, `Log.*`, `print`, `NSLog`, `os_log`, crash keys or analytics params |
| Visitor PII | Names, emails, phones, companies, hosts, ISN IDs or typed text in a log message, analytics param, breadcrumb or crash key; a State/Action field holding personal data or typed text without `@Redacted`; a `toString()` override on a State or Action; a model interpolated into `SharedLogger` (it masks nothing) |
| Telemetry classification | A `telemetry(action)` override with `else ->`; a per-keystroke or high-frequency action not `ActionTelemetry.None`; imperative `logEvent` or an injected `AnalyticsProvider` in a view or ViewModel; an outcome event not sent through `recordEvent`; a tap handled platform-side without dispatching an Action |
| Screen views | A ViewModel logging screen views; a new screen without `TrackScreen(AnalyticsScreen.X)` as the first body statement (Android) or `.trackScreen(.x)` (iPad) |
| Analytics catalog | A new event missing from `AnalyticsCatalog` or `analyticsCatalogSamples`; an event name or param key over 40 characters or with a `firebase_` / `google_` / `ga_` prefix; a yes/no decision sent as two events instead of one `…_choice` event |
| Analytics parity | The same screen and the same tap tracked on Android and iPad, with the same `AnalyticsScreen` entry and the same catalog event; events emitted from shared ViewModels rather than per platform |
| Build-variant exposure | Debug logging that reaches logcat or os_log on internal builds (QA's included); the network inspector (Chucker / Wormholy: Wormholy has no header redaction), DevOptions and the agent bridge kept out of release builds |
| Crash and error reporting | Errors reported directly to `CrashReporter` instead of `SharedLogger.error`; non-fatals carrying request or response bodies; swallowed errors in `catch` blocks with no signal at all |
| Log level and noise | Verbose logging in hot paths; errors logged at debug; noisy actions crowding the breadcrumb window |

## Output

```markdown
# Observability Review: <scope>

## Summary
<n> findings (<n> high, <n> medium, <n> low). Lanes reviewed: ... · origin/native @ <sha>

## Findings
| # | Severity | Lane | File:line | Issue | Suggested fix |
|---|---|---|---|---|---|

## Analytics Parity
| Screen / event / parameter | Android (`TrackScreen`, catalog) | iPad (`.trackScreen`, catalog) | Status (match / differs / missing) |
|---|---|---|---|

## Repo Conventions Touched
- The `AGENTS.md` / `.claude/architecture.md` rules this scope relates to (cite the section, do not repeat it)

## Not Checked
- ...
```

Severity: **High** = a secret, token, `X-ISN-Account` blob or visitor PII reaching a log, crash report or analytics event, including a personal field without `@Redacted` (`MviLogger` logs it on internal builds). **Medium** = a catalog limit breach, a parity gap, the telemetry seam bypassed. **Low** = level or noise.

## Rules

- Never edit files, run builds, or write a report file: output stays in chat.
- Cite real `file:line` evidence only. If nothing is found, say so; do not pad.
- Never print an actual secret or personal value found in code: name the location and type only.
- If a finding implies a fix, point to it; do not apply it. A narrow fix that touches no visitor data or secret → `/quick-fix "<problem>" <lane>`. Anything touching visitor data, secrets or the analytics catalog's meaning → `/speckit-specify #<id>`, or `/speckit-addition <lane>` inside a work item already in progress.
