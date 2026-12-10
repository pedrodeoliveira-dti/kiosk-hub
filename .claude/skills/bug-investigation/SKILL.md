---
name: bug-investigation
description: Triage a kiosk defect — correlate it with its originating PBI/Feature, the business rules in docs/product-overview.md and the web kiosk precedent, reproduce it against Mockoon levers on a tablet, classify severity/type/cause, check duplicates and draft specs/bugs/<slug>.md. Creates the ADO work item only after an explicit YES. Triggers - "investigate this bug", "triage defect", "found a bug on the kiosk", "open a defect", "staging bug".
---

# bug-investigation

Adapted from dti-vms-ace's `qaqc-web.bug-investigator` for the native kiosk. Separate in every output: **ADO
facts**, **user facts**, **inferences/recommendations**, **not confirmed**. Never invent ADO data.

## Inputs

1. Bug description (screens, steps, what was seen).
2. Originating PBI / Feature / Bug id or link, if any.
3. Device and build: Android tablet or iPad model + OS, build variant (`internalDebug`, `Debug`, `AdHoc`…),
   environment (MOCK / STAGING / PROD), orientation, language.

**Type is derived, not asked:** an originating item supplied → `Defect` (parented to it); none → `Staging Bug`.

## Step 1 — Context

- Originating item (Defect): `az boards work-item show --id <id> --org https://dev.azure.com/isnsoftware --expand
  relations`; read title, description, AC, children; find the development task and its assignee.
- The hub spec for it (`specs/**/<id>-*`), its `pr-evidence.md`, and `docs/product-overview.md` for the rule.
- Web kiosk precedent: `docs/web-kiosk-reference.md`, `grep -ril "<keyword>" dti-vms-ace/specs`. If the web kiosk
  behaves the same, say whether it's a parity issue or a product decision.
- Platform scope: does it happen on Android, iPad or both? Both → likely `shared`; one → that UI lane.

## Step 2 — Reproduce (when possible)

Use the kiosk Mockoon (`docs/kiosk-levers.md`) to reach the state: `X-ISN-App-Version` suffix via DevOptions →
Custom Headers, account blob, location id, body values (e.g. `notfound@example.com`, `+mock-fast-timers`). Capture
a tablet screenshot (`adb exec-out screencap -p`, `xcrun simctl io booted screenshot`) and the network call from
Chucker / Wormholy. If you couldn't reproduce, say "Not reproduced" and why. Never present an unreproduced step as
observed.

## Step 3 — Classify

- **Severity**: Critical (kiosk unusable, data loss, security/PII exposure on the shared device) · High (a core flow —
  sign-in, location, check-in, check-out, registration, contractor badging — broken with no workaround) · Medium
  (workaround exists) · Low (cosmetic).
- **Bug Type**: Functional · Logical Error · Usability · Performance · Compatibility (OS/device/orientation) · Parity
  (Android ≠ iPad without a platform convention).
- **Cause** (best supported; mark inferred): Requirement Issues · Design Problems · Coding Errors · Testing Gaps ·
  Environment/Configuration · External Source (BFF, Auth0, ISNetworld, Firebase). Never write "Indeterminate".
- **Recommended Priority 1–4** with a one-line rationale (core flow, environment, blast radius, regression,
  workaround). A recommendation until the PO confirms.

## Step 4 — Duplicates

WIQL over area `ISN\VMS`: open `Defect` / `Bug` / `Staging Bug` with the symptom keywords, plus the originating
item's children. A likely duplicate → show it and stop.

## Step 5 — Draft

Write `specs/bugs/<slug>.md` (status Draft, no invented id):

```markdown
# [Defect|Staging Bug] <symptom and functional context>
**Type derivation**: <originating item supplied or not> · **Parent**: <id title | n/a>
**Device / build / env / orientation / language**: …
**Lane**: shared | android | ios | mockoon · **Platforms affected**: Android / iPad / both

## Repro Steps
1. …
**Observed Result**: …
**Expected Result**: … (cite the spec AC, product-overview rule or web kiosk PBI)

## Acceptance Criteria (Staging Bug: Given/When/Then)
## Evidence (screenshots, network call, logs — no tokens, no visitor PII)
## Classification (Severity · Bug Type · Cause [inferred?] · Recommended Priority + rationale)
## Not confirmed
```

## Step 6 — Preview and create (explicit YES only)

Show the ADO preview: type, title (no `VMS -` prefix for Defects), parent, area `ISN\VMS`, assignee (Defect: the
originating development task's assignee if verifiable, else blank; Staging Bug: the PO — confirm who, don't assume),
fields per type (Defect: issue blocks in Description; Staging Bug: AC as BDD + ReproSteps field), as simple HTML.
End with: *Reply YES to create it in Azure DevOps or NO to cancel.* Only after YES: recheck duplicates, create with
`az boards work-item create` (or `az rest` JSON Patch when fields don't persist), add the parent relation for a
Defect, read it back, and report id + URL + fields set / left blank.

## Rules

- Never create or update a work item, or comment on one, without explicit YES.
- Never log or paste tokens, `X-ISN-Account` blobs, or visitor PII into the draft or ADO.
- Bug fixes then go through `/quick-fix` (narrow, one lane) or the spec flow.
