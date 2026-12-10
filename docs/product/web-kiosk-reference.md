# Web kiosk reference (from dti-vms-ace)

`dti-vms-ace` is the VMS team's AI hub for the **web** product (VMS.Ui React SPA + BFF, VMS.Api .NET, VMS.MSQA.Db,
Stoplight). The shipping kiosk is the VMS.Ui `kiosk/` module inside the WebView wrapper, so ace holds the most detailed
record of the behaviour the native rewrite must match. It is a **read-only reference** for this hub: never edit it
from here; its wiki is maintained only through its own `vms-expert` skill. Analysed 2026-11-26 (ace `main` @ 68f91aa).

## Where to look in ace

| Need | Path in `dti-vms-ace/` |
|---|---|
| Kiosk entity: flows, Redux state, VMS.Api endpoints, rules | `obsidian-wiki/entities/vms-kiosk.md` |
| Kiosk business rules, decision flow, use cases, scenario matrix (401 lines) | `.claude/skills/vms-expert/references/architecture/VMS.Ui/en-US/BusinessRulesDocs/Kiosk-Visitor-Management-Rules.md` |
| Kiosk dev docs (routes, hooks, services) | `.claude/skills/vms-expert/references/architecture/VMS.Ui/en-US/DevDocs/Kiosk-DevDocs.md` |
| Web kiosk technical debts | `.claude/skills/vms-expert/references/architecture/VMS.Ui/en-US/TechnicalDebtsDocs/Kiosk-Debts.md` |
| QuickCheck concepts, WRK 2.0 status contract | `obsidian-wiki/concepts/contractor-quickcheck.md`, `obsidian-wiki/references/vms-quickcheck-status-wrk-2-0-contract.md` |
| Glossary, notification templates, data flows, DB schema | `obsidian-wiki/references/` |
| Subscription model inside Checkpoint (in discussion) | `obsidian-wiki/references/subscription-management-checkpoint.md` |
| Kiosk PBI specs by PI (24 folders) | `specs/PI1*/**/*kiosk*` (`find dti-vms-ace/specs -iname "*kiosk*"`) |

Before specifying a native flow, search ace's specs for the same ADO feature or behaviour and cite the decided rules.

## Rules settled in the web kiosk that the native app must keep

Timers (resolves the Figma "2 minutes" note: Figma is outdated)
- In-flow inactivity: **90 s** idle → "Are you still there?" with **30 s** countdown → flow cancelled, partial input
  discarded, home (379123, 393701). Matches the Mockoon session `policy`.
- Taps, typing and step changes reset the timer. An open modal or keyboard is not activity. A response arriving after
  cancellation must not re-render the flow or commit a partial visit.
- **Inactivity is suspended while a training/course is open** (loading, its exit dialog, its post-completion delay);
  a fresh 90 s starts when it closes (393701).
- Success screens (check-in / check-out) auto-return home after **30 s**; "Done" returns at once and cancels the
  timer (379119).
- 10 s delay after WACK completion before the flow continues.

Contractor pipeline (Kiosk-Visitor-Management-Rules §3.4)
1. Identify by barcode or manual ISN ID / lookup (last name + email **or** phone). One result is preselected.
2. Assignment: `assignmentInfo.isProjectAssignmentRequired == false` → go on; else `isSelfAssignmentAvailable` →
   self-assign modal (`POST /quick-checks/requirements/assignments`, then re-evaluate) or "Contact your ISN Admin".
3. `isOverridden == true` → check in regardless of QuickCheck (override beats suspension: `green_waived` before
   `red_suspended`, 409693).
4. Any module `red_suspended` → Suspended modal with until-date, back home. Evaluated **even at locations without
   QuickCheck requirements**; enforced by VMS.Api on `POST /visits/check-ins` (409693).
5. QuickCheck outcome: all green/waived → check in; WACK or OT pending → Outstanding Requirements (complete on kiosk);
   anything else pending → full Requirements screen.
6. Check In enables only when every requirement is green or green_waived. When the last one completes, the kiosk
   checks in automatically instead of waiting for Finish (379126, draft — confirm before building).
7. Missing phone/email → capture, saved in VMS only.

Registration and check-in
- Terms and Conditions ("I Agree") is the first step unless coming from directory search or a preselected
  contractor. Contractor visitor type adds *Purpose of Visit*.
- Required: visitor type, host, description of visit, first + last name + email (or existing `visitorId`), company
  (id or free-text name). Phone optional; **digits only**; country selector offers only **+1, +44, +52**, each with a
  10-digit national number; strip a duplicated country-code digit or trunk prefix (bug 401879).
- Custom requirements are submitted (`PUT /v2/visits/{id}/custom-requirements/values`) **before** check-in, in both
  check-in and registration flows (357763, 374404); pre-existing values are prefilled (377136).
- Flagged visitor → host notified (`bypassHostNotifications = !flagged`).
- Search: "Today's Visits" first, then "All Visitors" from the directory, no duplicates; the two calls fail
  independently. Directory visitor without a visit → registration prefilled, T&C skipped.
- Every check-in/out sends `PlatformOrigin = Kiosk`. Check-out lists today's checked-in visits of the location in
  the location's timezone; the web allows multi-select (Figma/wiki say one at a time — confirm for native).

Host notifications triggered by kiosk behaviour (backend, but the app must call the right endpoints)
- Contractor scans **red** and does not check in (abandons, times out, or confirms *Cancel Check In* on the
  Outstanding Requirements or T&C screen) → the **visit's host** is notified; the location's default contractor host
  only if the visit host has no email and no phone (379651, 410343). *Go Back* in the cancel modal sends nothing.

## Coming next: WRK 2.0 requirements screen (PI 17, PBI 428568, behind flag `EnableWrk2`)

The requirements screen is being redesigned around **where a requirement can be completed**, not which module it
comes from: Company Grade tile → "Complete on this Kiosk" (WACK "View Document", OT "Watch Here", OT groups with
"One/All Item Required to Pass") → "See Empower for More Details" (Empower link + table of OQ, TQ, Worker Forms). When
the location disallows trainings on tablet, OT moves to the Empower table. New status fields per module (`code`,
`requirementTypeCode`, contexts `companyGrade`, `operatorQualification`, `trainingQualification`), mixed migration
states (legacy OQ/TQ + WRK in one response). Self-assignment moves to ILR v2 under the flag. Figma: file
`Rdm0YOlBNmt2E6wxkTQ3pH` nodes 10415:69822 (able) and 10469:9891 (unable). **The native requirements screen and the
kiosk BFF contract should be designed for this shape now** — raise it with the native team before building the
current one.

## Web kiosk debts the native app must not copy

- **Check-in failure shown as success** in the registration flow (visit created, not checked in). Native: a failed
  check-in never reaches the success screen.
- Server data kept in UI state; native keeps it in repositories, State holds only screen state.
- 500-line flow hooks; native splits identification / QuickCheck decision / navigation per the MVI rules.
- `console.error` without telemetry; native uses `SharedLogger` / `CrashReporter`.
- Concatenated translated strings (word order breaks); native uses placeholders.
- Reload mid-flow loses everything but the location; course-exit route spins forever when opened out of flow.
- Barcode scanner works only through the iOS bridge (Android shows "Handler not available"); the native app has a real
  scanner on both platforms (`docs/product/features/contractor-check-in.md`).

## Process ideas from ace worth adopting later

| Idea in ace | Use here |
|---|---|
| `.claude/rules/*.md` loaded by path | adopted, then folded into `/speckit-specify` and `/speckit-clarify` (2026-12-04) |
| `speckit.design` subagent: Figma → `design.md` + PNGs per spec | adopted: `/speckit-design` |
| `DesignSensor`: pixel-diff implemented UI vs Figma PNG (pass ≥ 98%) | adopted: `design-sensor` agent + `.claude/skills/speckit-design/scripts/pixel_diff.py` (iPad simulator / Android tablet) |
| `pr-comments`, `bug-investigator`, `vms-metrics` | adopted (adapted): `pr-comments`, `bug-investigation`, `kiosk-metrics` skills |
| `vms-autopilot`: plan → implement → review autonomously, local commits only | after the manual flow is proven |
| Specs grouped by PI / sprint (`specs/<PI>/<SP>/pbis/…`) | adopted (2026-12-10) as `specs/pbis/<sprint>/ADO-<id>-<slug>/` (`PI17-S1`) |
| `ai-native.json`: ADO identity, current PI, PO in one file | fold into `workspace.config.json` when PI tracking is needed |
