# ADR-0001 — Kiosk timers come from the session policy

**Status:** Proposed
**Date:** 2026-11-26
**Owners:** native kiosk team lead (to accept)
**Lanes affected:** shared, android, ios, mockoon
**Also affects:** web kiosk (values reused)
**Related work items:** web 379123, 379119, 393701 (ace specs); BFF contract `GET /sessions/current` (`policy`)

## Context

Three sources disagree on the idle timers: Figma Kiosk 2.0 notes "inactivity modal after 2 minutes, 30 s countdown"
and "[#] seconds" on success screens; the web kiosk settled 90 s idle + 30 s countdown, 30 s success auto-return,
and suspension while a course is open (ace PBIs above); the draft BFF contract returns a `policy` block (heartbeat
3600 s, warning 90 s, countdown 30 s) that the native app already reads, with a `+mock-fast-timers` lever for QA.

## Options considered

| Option | Benefits | Drawbacks / risks |
|---|---|---|
| A — Hardcode values in the app | simple | changing a timer needs a release on both stores; Android/iPad can drift |
| B — Read every timer from the session `policy` (BFF) | one source, per-environment tuning, QA lever, parity by construction | needs the BFF to carry every timer the UI uses |
| C — Remote Config flags | tunable without BFF | second source next to `policy`; per-account tuning impossible |

## Evidence from the code (2026-11-26)

The idle warning, countdown and course suspension already come from the policy (`docs/product/features/inactivity-timeout.md`). Not yet: the success-screen auto-return is `HOME_DELAY = 30.seconds` hardcoded in `CheckinSuccessViewModel` and `CheckinCheckoutSuccessViewModel`; the scanner idle (120 s) and the 3 s / 5 s pauses are fixed in code (`docs/product/features/contractor-check-in.md`). Accepting this ADR means moving those into the policy (additive contract fields).

## Decision

B. Every kiosk timer the visitor sees (idle warning, countdown, success auto-return / confirmation) comes from the
session `policy`, read when the session opens and on each heartbeat; the shared `KioskSession` exposes it and the
ViewModels use `startTimer`. Default values follow the web kiosk: 90 s, 30 s, 30 s. Inactivity is suspended while a
course is open and restarts fresh when it closes. Figma's "2 minutes" note is treated as outdated.

## Consequences

- Easier: one place to tune; QA uses `+mock-fast-timers`; Android and iPad cannot disagree.
- Harder: a new timer needs a contract field (additive) and a Mockoon update.
- Contract: additive fields only; an app that doesn't know a new field keeps its last value.
- Kiosk behaviour: cancelling on timeout discards partial input; a late network response must not re-render the flow.

## Rollout and rollback

Already the native design; this ADR records the why. Rollback = BFF returns the previous values.

## Open questions

- Does the success auto-return have its own `policy` field (the mock's "confirmation" timer) or reuse the countdown?
- Should the 10 s post-WACK delay also move into `policy`?
