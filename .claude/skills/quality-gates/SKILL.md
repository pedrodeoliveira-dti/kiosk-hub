---
name: quality-gates
description: Evidence guide for each stage of the kiosk workflow (spec, plan, tasks, implement, validate, review), the kiosk's high-risk flows, and an evidence checklist. Adds NO new formal gate. Use when judging readiness at any stage or deciding how much validation a change needs.
---

# Quality Gates (evidence guide)

**Adds no gate.** The hub has exactly three human gates (constitution §6). This is advisory: what good evidence looks
like so those gates are decided on facts. A "not ready" finding is reported and recorded in the artifact, never a
new blocker.

## Evidence by stage

| Stage | Ready when |
|---|---|
| Spec | Lanes, observable scenarios (`bdd-specification`, repo `.feature` reused), Tablet & Kiosk Behaviour, contract impact, parity notes, web-kiosk precedent cited, Open Questions visible |
| Plan | Per-lane approach, additive vs breaking contract call with levers, timers from `policy`, observability, tests mapped to scenarios, risks |
| Tasks | Each traces to a plan item and one lane, includes its test, ends with tablet previews/screenshots for UI lanes |
| Implement | Matches tasks; lane validation commands run with real output; no work outside the list |
| Validate | Each scenario has a test or recorded tablet step; high-risk flows have unhappy-path evidence |
| Review | Scenarios traced (`qa-review`), pre-flight passed, tablet & parity reviewed, drift and risks in `pr-evidence.md` |

## High-risk flows

Plan the proof explicitly (in `plan.md` Validation) and record it with `/speckit.validate`.

| Trigger | Why |
|---|---|
| Session, account pick, heartbeat, sign-out | A wrong state locks the guard out or keeps a dead session on a shared device |
| Contractor identity and QuickCheck (scan, lookup, "Is This You?", suspension, override, self-assignment) | Lets a non-compliant or suspended contractor on site |
| Scanner and camera | Permission states, front camera, portrait, Android has no web precedent |
| Inactivity, completion and cancel (visitor data lifetime) | Next visitor sees the previous one's data; partial visits committed |
| Requirements (WACK, OT course, photo, custom inputs), WRK 2.0 screen | Check-in allowed with unmet requirements |
| Host notifications triggered by kiosk actions (red scan, cancel check-in) | Silent safety gap |
| BFF contract or Mockoon lever change | Older installed app versions; mock drift |
| Shared infrastructure (navigation, `KioskSession`, telemetry, feature flags, design kit) | Wide blast radius across both UIs |

## Evidence checklist

- [ ] Each scenario maps to a test or a recorded step with a result
- [ ] Commands actually ran; output kept (constitution §5)
- [ ] Unhappy paths for high-risk flows: offline, call failure, 401/403, permission denied, timeout
- [ ] Per-platform UI proof on tablets, landscape and portrait; Android never covers iPad
- [ ] Timers checked with `+mock-fast-timers`
- [ ] Mockoon levers validated when touched
- [ ] Security items marked verified / not verified / unable to verify (`security-review`)
- [ ] Steps that couldn't run are manual follow-ups
- [ ] Decisions and risk acceptances written into the owning artifact

Keep evidence in `pr-evidence.md`; no extra files.
