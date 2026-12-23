---
name: bdd-specification
description: Write or review Given/When/Then acceptance scenarios for VMS Kiosk specs in the same Gherkin style as the repo's docs/plans/kiosk-native-rewrite/acceptance/*.feature files (verification tags, lane/screen/req tags, quoted on-screen copy, env-specific Examples). Use in /speckit.specify or /speckit.clarify, when turning a PBI or PO notes into testable scenarios, or when checking scenarios are observable and free of implementation details.
---

# BDD Specification (kiosk)

Scenarios turn product intent into observable examples that PO, devs and QA read the same way. The repo already has
~15 `.feature` files from the STG walkthrough of the web kiosk; **reuse them first** and write new scenarios only for
behaviour they don't cover. Read the repo's `acceptance/README.md` (on `origin/native`) for the full tag list.

## 1. Find the behaviour first

Actor (visitor, ISN contractor, HC user/guard), the rule, what proves it, what happens when it fails, what is visible
on screen. Check `docs/product-overview.md` and `docs/web-kiosk-reference.md`: many rules are already decided.

## 2. Match the repo style

```gherkin
@lane-2 @req-7 @screen-check-out
Feature: Check out

  Background:
    Given the kiosk is set to a location
    And the visitor taps "Check Out"

  @verified-web
  Scenario: Search starts at 3 characters
    When the visitor types fewer than 3 characters
    Then no list is shown

  @not-verified @native-change
  Scenario: Confirm before checking out
    # The web checks out with one tap and no confirmation.
    Given at least one result is selected
    When the visitor taps "Check Out"
    Then a confirmation is shown before anything is checked out
```

- Exactly one verification tag per scenario: `@verified-web` (seen on the live web kiosk) or `@not-verified`.
- Add `@native-change` when native deliberately differs from the web (say why in a `#` comment),
  `@ruling-needed` when it depends on an open question, `@screen-<id>` from `screen-map/screens.yaml`, `@android` /
  `@ios` only for a genuine platform difference.
- Quote on-screen copy exactly (`"Check out complete" says "Thank you for visiting. Have a nice day!"`). Undecided
  copy → Open Question, never invented.
- Data-dependent scenarios use `Scenario Outline` with `@env-mock` Examples (values from Mockoon `docs/kiosk-levers.md`)
  and, when known, `@env-stg` Examples.
- In a hub spec, cite reused scenarios as `acceptance/<file>.feature — "<scenario>"`; write new ones in this style so
  they can be moved into the repo.

## 3. One scenario, one behaviour

One `When`. Split happy path, each validation rule, each error, empty and loading state.

| Keyword | Rule |
|---|---|
| Given | State before the action, business level |
| When | One visitor or system action (tap, scan, type, timer elapses) |
| Then | What the visitor sees, or what the system observably does (visit checked in, host notified) |
| And / But | Continue the previous keyword, never a new action |

## 4. No implementation details

No ViewModel/Action names, endpoints, packages, Compose/SwiftUI terms. Contract details go in the spec's
*Contract Impact* section.

## 5. Kiosk cases that usually get missed

- Inactivity: warning and countdown from the session `policy`, return home, partial input cleared, suspended while a
  course is open.
- Success screen auto-return; Back never re-enters a finished flow.
- Offline / server error per call (search calls fail independently); 401 ends the session; 403 kiosk access denied.
- Camera permission denied; scanner timeout; manual ISN ID entry keeps digits only.
- QuickCheck states: green, green_waived, red, red_suspended (also at locations with no QC requirements), override.
- Location with contractor badging off vs on; "allow trainings on tablet" off vs on.
- Landscape only; no portrait scenarios (ADR-0002, `docs/engineering/tablet-guidelines.md`).
- Translated copy (language picker on every screen).
- What an unattended tablet may show (`privacy.feature`).

## 6. Map to validation

Each scenario becomes a shared unit test, a recorded tablet smoke step in `pr-evidence.md`, or a Mockoon-lever check.
If none fits, the scenario is too vague. Give every scenario a unique title; plan and tasks trace back to it.

## 7. Checklist

- [ ] Reused existing `.feature` scenarios instead of rewriting them
- [ ] One verification tag; `@native-change` explained
- [ ] Title names the behaviour; single `When`; observable `Then` with exact copy or an Open Question
- [ ] No implementation terms
- [ ] Failure, empty, timeout and permission states covered
