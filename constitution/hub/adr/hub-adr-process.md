# Architecture Decision Records (ADRs)

Durable records of decisions that outlive one work item, so later engineers and agents know *why* the kiosk works
the way it does. Implements [Principle 7](../hub-engineering-principles.md#principle-7-decisions-and-context-are-persisted).

## When to write one

A decision that affects **more than one PBI** or **more than one lane** (`shared`, `android`, `ios`, `mockoon`), or
that changes a rule the web kiosk already settled. Examples: where timers come from, a navigation or
presentation pattern, a BFF/mock contract convention, a lane boundary, how a shared device clears visitor data.

A decision scoped to one PBI stays in that PBI's `plan.md` Approval Notes. A code convention the repo owns goes in the
repo (`AGENTS.md` / `.claude/architecture.md`), with the ADR pointing to it if the hub needs the why.

Usually proposed by `/speckit-plan`; any stage may propose one. The hub writes ADRs as **Proposed**; a person
(the native team lead / PO for the topic) moves it to Accepted or Rejected.

## Naming and history

`constitution/hub/adr/hub-adr-<NNNN>-<slug>.md`, zero-padded, in creation order, never reused. Start from
[`hub-adr-template.md`](hub-adr-template.md). Never edit what was decided: a changed decision is a new ADR, and the old one
becomes `Superseded by ADR-NNNN`.

## Not here

PBI-scoped decisions, product code, copies of repo docs.

## Index

| ADR | Title | Status |
|---|---|---|
| [0001](hub-adr-0001-kiosk-timers-from-session-policy.md) | Kiosk timers come from the session policy | Proposed |
| [0002](hub-adr-0002-tablet-orientation.md) | Tablet orientation: landscape only vs landscape first | Accepted (A, landscape only) |
| [0003](hub-adr-0003-search-picker-centred-modal.md) | Search Picker: a centred modal on both tablets, not a bottom sheet | Accepted |
