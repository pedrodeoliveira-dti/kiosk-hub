<!--
  SYNC IMPACT REPORT
  ==================
  Version: unversioned → 1.0.0 (first version line)
  Requested by: Pedro de Oliveira, in chat, 2026-12-04
  Modified: moved from constitution/ENGINEERING-PRINCIPLES.md; skill names
    (speckit.* commands → speckit-* skills, /speckit.review →
    /speckit-finish, /speckit.validate → /speckit-smoke-tests), artifact
    names (pr-evidence.md → smoke-tests.md + finish.md) and paths
    (decisions/adr/ → constitution/hub/adr/, docs/ → docs/product|
    engineering/). Principle 2 names the narrow exceptions of constitution
    §4. No principle added, removed or redefined.
  Deferred TODOs: RATIFICATION_DATE
-->

# Engineering Principles

## Purpose

These principles translate [`hub-constitution.md`](hub-constitution.md) into
what a `speckit-*` skill does at each stage. They are the *why*; the
constitution holds the rules and wins on conflict. Code conventions (MVI,
packages, naming, testing) are **not** repeated here: the app's `AGENTS.md`
and `.claude/architecture.md` own them.

## Principle 1: Unknowns are recorded, not guessed

A missing fact (copy, timer, endpoint, rule, Figma state) becomes an Open
Question, never a plausible default.

**Command application:** every `speckit-*` skill.

**Artifact application:** `spec.md` Open Questions, `plan.md` Risks,
`design.md` Implementation Notes (🟡 pending).

**How to apply:** before asking, look in the documented order — product
overview, web kiosk precedent (`dti-vms-ace`), the repo's Gherkin and
`native-ux.md`, Figma, the Mockoon contract, the code. Ask only what none of
them answer. Never put an invented numeric limit (timeout, retry, page size)
in a spec or plan: timers come from the session `policy`.

## Principle 2: Specification before implementation

No product code is written until `spec.md` exists with testable criteria and
non-goals.

**Command application:** `/speckit-specify` (writes it);
`/speckit-implement` and `/speckit-addition` (the only skills that write
product code inside the flow; `/speckit-smoke-tests` edits are temporary and
reverted).

**How to apply:** `/speckit-implement` needs an approved `tasks.md`, which
needs an approved `plan.md`, which needs the spec. The only paths around it
are the two narrow exceptions in
[constitution §4](hub-constitution.md#4-repository-boundary): `/quick-fix`
(refuses anything that needs acceptance criteria) and `add-feature-flag`.
Both need the user's approval of the change; neither satisfies a gate.

## Principle 3: Plans must be approved before tasks

**Command application:** `/speckit-plan` (always writes `Approval Status:
Pending`); `/speckit-tasks` (checks gate 1).

**How to apply:** a material change to an approved plan resets it to
Pending. An override is recorded in `tasks.md`'s Approval Notes.

## Principle 4: Tasks must be approved before implementation

**Command application:** `/speckit-tasks` (writes Pending);
`/speckit-implement` (checks gate 2).

**How to apply:** approving the plan never approves the tasks. Each lane is
implemented in its own run.

## Principle 5: Review is against artifacts, not preference

**Command application:** `/speckit-finish`, with the `code-reviewer`,
`qa-reviewer`, `tablet-ux-reviewer`, `parity-reviewer` and `design-sensor`
agents.

**Artifact application:** `spec.md`, `design.md`, `plan.md`, `tasks.md`,
`smoke-tests.md`, `finish.md`.

**How to apply:** every criterion traces to evidence; every task is ticked;
a design deviation is judged against the `design.md` baseline, not taste;
any 🔴 Must Fix blocks `Ready for PR`.

## Principle 6: The repository wins over the hub

What the hub says about the app is a snapshot. The repo's `AGENTS.md`,
`.claude/architecture.md`, `docs/design-system.md` and `native-ux.md` are
read in the session before a recommendation or change, and win on conflict.
A conflict found is written to the drift table in
[`docs/engineering/sources-of-truth.md`](../../docs/engineering/sources-of-truth.md),
not silently resolved. The Spec Kit profiles in `constitution/<stack>/` are
hub snapshots too: a stale profile is reported, not trusted over the repo.

**Command application:** `/speckit-plan`, `/speckit-tasks`,
`/speckit-implement`, `/speckit-finish`, `android-expert`, `ios-expert`,
`kiosk-impact-analyzer`.

## Principle 7: Decisions and context are persisted

A decision that only lives in chat is lost.

**Artifact application:** the spec (scope, Clarifications, Open Questions),
`plan.md` / `tasks.md` Approval Notes, `finish.md` (findings, accepted
risks), `pbi.md` archives, and an **ADR** in `constitution/hub/adr/` when
the decision outlives one work item.

**How to apply:** if a plan decides something the next work item will also
depend on (a timer source, a navigation pattern, a contract convention, a
lane boundary), `/speckit-plan` proposes an ADR.

## Principle 8: Prefer reviewable artifacts over exhaustive ones

One folder per work item; link to repo docs, `dti-vms-ace` and the wiki
instead of copying them.

**How to apply:** see
[`hub-lean-artifact-policy.md`](hub-lean-artifact-policy.md) for file-count
limits and duplication rules.

## Principle 9: Tablet first, both platforms, proved side by side

The product exists only on mounted tablets used by strangers. A screen is
done when it works in landscape and portrait on an Android tablet and an
iPad, matches the design baseline, keeps visitor data inside the flow, and
the evidence shows both platforms at the same step with the same mock data.

**Command application:** `/speckit-specify` (Tablet & Kiosk Behaviour),
`/speckit-smoke-tests`, `/speckit-finish` (tablet & parity stage),
[`docs/engineering/tablet-guidelines.md`](../../docs/engineering/tablet-guidelines.md).

## Principle 10: Reuse settled behaviour before re-deciding it

The native app replaces a web kiosk with years of decided rules (`dti-vms-ace`
specs, wiki 6433) and shares compliance data with other ISN apps. A rule
already decided there is reused and cited by PBI id; changing it is an
explicit, recorded decision (spec + ADR if it outlives the work item), never
a side effect of rewriting.

**Command application:** `/speckit-specify`, `/speckit-clarify`,
`bdd-specification`,
[`docs/product/web-kiosk-reference.md`](../../docs/product/web-kiosk-reference.md).

## Command Enforcement References

| Principle | Enforced By | Main Artifacts |
|---|---|---|
| 1. Unknowns recorded | every `speckit-*` skill | Open Questions, Risks |
| 2. Spec before code | `/speckit-specify`, `/speckit-implement` (exceptions: `/quick-fix`, `add-feature-flag`) | `spec.md`, `tasks.md` |
| 3. Plan approved | `/speckit-plan`, `/speckit-tasks` | `plan.md` |
| 4. Tasks approved | `/speckit-tasks`, `/speckit-implement` | `tasks.md` |
| 5. Review vs artifacts | `/speckit-finish`, review agents | `finish.md`, `smoke-tests.md`, `design.md` |
| 6. Repo wins | plan / tasks / implement / finish, lane experts | `docs/engineering/sources-of-truth.md` |
| 7. Decisions persisted | every `speckit-*` skill | Approval Notes, `finish.md`, `constitution/hub/adr/` |
| 8. Reviewable artifacts | every `speckit-*` skill | `hub-lean-artifact-policy.md` |
| 9. Tablet first | specify / smoke-tests / finish | `tablet-guidelines.md`, `smoke-tests.md` |
| 10. Reuse settled behaviour | specify / clarify | `web-kiosk-reference.md` |

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE) | **Last amended**: 2026-12-04
