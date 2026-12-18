---
name: speckit-clarify
description: Find the ambiguities in one VMS Kiosk work item's spec that are worth asking about (copy, idle/timeout, portrait, visitor data, Android/iPad parity, contract, flags), settle what the repo's Gherkin, native-ux, the Mockoon contract or the web kiosk already answer, ask up to 5 targeted questions one at a time, and fold every answer back into description/spec.md. Offers a deeper /grill-me session at the end. User-invoked; run after /speckit-specify and before /speckit-plan.
argument-hint: "[optional focus, e.g. idle timeout]"
disable-model-invocation: true
---

# speckit-clarify

Ported from empower-hub's `speckit-clarify` (itself from `MyIsn.iOS`, spec-kit 0.5.0). It replaces the kiosk hub's former `/speckit.clarify` command and the `pbi-clarification` method skill, so the steps and the method live in one place, and it owns the Open Question and Azure DevOps drift rules of the former `.claude/rules/specs.md`. Changes are listed at the end.

Clarification adds no approval step. The formal gates stay those in [hub constitution §6](../../../constitution/hub/hub-constitution.md#6-formal-human-gates). Unknowns are recorded, never guessed ([hub constitution §5](../../../constitution/hub/hub-constitution.md#5-operational-invariants)).

## Step 1 — Locate the work item

1. Locate the work item folder and its lanes exactly as described in the [`speckit-specify` folder contract](../speckit-specify/SKILL.md#folder-contract-shared-with-the-later-spec-kit-skills): `#<id>` or the app repo's branch, one match across `<pbiRoot>` and `<bugRoot>`, lanes from the spec's Scope table. Read the profile of each lane's repo ([repo profile](../speckit-specify/SKILL.md#repo-profile-shared-with-the-later-spec-kit-skills)) for the facts it holds (feature flags, localization).
2. Resolve `descriptionDir` and `refinementDir` from `workspace.config.json`.
3. Require `<descriptionDir>/spec.md`. If it is missing, refuse and point to `/speckit-specify`. Also read `<descriptionDir>/pbi.md` and `<refinementDir>/checklists/requirements.md` when present.

The optional argument is a focus, e.g. "idle timeout". It shifts priority toward that area; it does not limit the scan.

If the user says they are skipping clarification (e.g. a spike), allow it, but warn that the risk of rework later goes up.

## Step 2 — Coverage scan

Mark each category **Clear**, **Partial** or **Missing**. Keep the map internal; the report shows it. Remaining `[NEEDS CLARIFICATION]` markers and existing Open Questions are candidates first.

| Category | Look for |
|---|---|
| Scope & lanes | Shared only, Android + iPad UI, or a Mockoon lever too? Explicit out-of-scope; actors (visitor, ISN contractor, HC user/guard) |
| Copy & error messages | Exact visitor-facing text and error messages; where each comes from (repo Gherkin, Figma, web kiosk); new strings need translation (`kiosk-translation`) |
| Idle & timeout | Which session `policy` timer applies, or a new timer the BFF must add — never a hardcoded number ([ADR-0001](../../../constitution/hub/adr/hub-adr-0001-kiosk-timers-from-session-policy.md)); what counts as activity; modals and courses in flight |
| Visitor data | What is cleared when the flow ends, is cancelled or times out; what an unattended tablet may show |
| Portrait & tablet layout | Portrait behaviour (Figma has no portrait frames); keyboard in both orientations; a value missing from the repo's `docs/design-system.md` |
| UX flow & states | Critical journeys; loading, empty, offline, call failure, 401/403, camera permission denied |
| Android / iPad parity | Same on both, or an accepted platform-convention difference (repo `native-ux.md` §1, §3) |
| Web vs native | Keep the web kiosk's behaviour (cite its PBI), or a deliberate `@native-change`? |
| Domain & data | QuickCheck outcome (green / waived / red / suspended / override; location with no QC requirements); location settings (contractor badging, trainings on tablet, default host); state transitions |
| Contract | Fields; additive or breaking in `VmsKiosk_v1.yaml`; installed builds on the old shape; which lever proves each state ([hub constitution §9](../../../constitution/hub/hub-constitution.md#9-api-compatibility-and-client-impact)) |
| Other ISN apps | Does the change also affect another ISN app (QuickCheck statuses, requirement types, ISN ID barcode)? |
| Flags & rollout | New flag? Its default (kmp profile `## Feature flags`) and behaviour per environment |
| Sensitive flows & security | Session and heartbeat, `X-ISN-Account`, visitor PII, camera/scanner, deep links, DevOptions: what must never be shown, stored or logged (`security-review`) |
| Observability | New analytics events, fields to redact (the app's `AGENTS.md`) |
| Accessibility & localization | Screen reader labels, large text; locales (kmp profile `## Localization`: English today, ES/FR planned) |
| Edge cases & failures | Negative paths, retries, a response arriving after the flow was cancelled |
| Terminology | Canonical terms; synonyms used for the same thing |
| Completion signals | Testable acceptance scenarios (`bdd-specification`); vague adjectives ("fast", "clear") with no measure |

A category earns a question only if a different answer would change the lanes, an acceptance scenario, the contract impact, the test design or the implementation order. If you can't say "if A we do X, if B we do Y", drop the question. Defer plan-level execution details unless they block correctness.

## Step 3 — Look before asking

For every candidate, try to settle it without the user first, in this order:

1. `spec.md` and `pbi.md`: description, acceptance criteria, **comments and history**.
2. Hub product docs: [`docs/product/product-overview.md`](../../../docs/product/product-overview.md), `docs/product/features/<slug>.md`, [`docs/product/design-reference.md`](../../../docs/product/design-reference.md) (Figma annotations).
3. Web kiosk precedent: [`docs/product/web-kiosk-reference.md`](../../../docs/product/web-kiosk-reference.md) and `dti-vms-ace/specs/**/*kiosk*` (read-only; located as in [`speckit-specify` Step 7](../speckit-specify/SKILL.md#step-7--gather-context-read-only-before-writing-the-spec)). The web kiosk often already decided it.
4. The app repo on `origin/native` (`git -C <app path> show origin/native:<path>`): `docs/plans/kiosk-native-rewrite/acceptance/*.feature`, `requirements.md` §14 (open questions) and `native-ux.md`.
5. Mockoon: `specs/VMS-Kiosk/VmsKiosk_v1.yaml` and `docs/kiosk-levers.md`.
6. The code. If `<app path>/graphify-out/graph.json` exists, run `graphify query` from inside the repo before grepping. Read-only.

What you find becomes one of two things:
- An **Assumption** with its source, e.g. `[Source: ADO-<id> — comment by <name>, <date>]`, `[Source: web kiosk ADO-379123]`, `[Source: acceptance/check-out.feature — "<scenario>"]` or `[Source: <repo path>:<line>]`.
- A **confirmation question**: "Web kiosk PBI 379119 says 30 s, keep it?" or "The code shows X; is that the intended behaviour?"

Never ask the user a fact the repo, the contract, the web precedent or the work item already answers.

## Step 4 — Build the queue

- Hold at most **5** questions per run. The skill can be run again for more.
- Rank by impact × uncertainty, with the focus argument raising matching categories. Prefer one question on an unresolved high-impact area (visitor data, security) over two low-impact ones.
- Each question must be answerable with either 2–5 mutually exclusive options, or a short answer of at most 5 words.
- Never show the queue in advance.
- **Empty queue:** nothing is worth asking. Skip Steps 5–7 and 9, write nothing, and report in a few lines: "No critical ambiguities worth asking: ready for `/speckit-plan`", the coverage counts (Clear / Partial / Missing), and any low-impact Partial or Missing category by name.

## Step 5 — Ask, one question at a time

- **Write a real question.** It's a full sentence ending in `?` that makes sense on its own, in plain words; an FR id may follow in parentheses. Never use a topic label, a section heading or a requirement id as the question: "Idle timeout (FR-007)" is invalid. Follow it with one plain sentence on **why it matters** for acceptance or shipping.
- Use `AskUserQuestion`. Put your recommended option first with "(Recommended)", plus a one-line reason grounded in its source (the repo Gherkin, the web kiosk PBI, the contract, the code or the work item). For a short-answer question, give a suggested answer the user can accept.
- "Yes" or "recommended" accepts the recommendation. That counts as the user's decision; never accept one on their behalf.
- If an answer is ambiguous, ask a follow-up. The follow-up doesn't count as a new question.
- Stop when everything critical is resolved, when the user says "stop", "done" or "proceed", or after 5 questions.

## Step 6 — Fold each answer into the spec right away

After **each** accepted answer, edit `spec.md` and save it, so nothing is lost if the session drops.

1. **Log it.**
   - Ensure a `## Clarifications` section exists right after the header block, and a `### Session <YYYY-MM-DD>` heading for today.
   - Append `- Q: <question> → A: <answer>`, in English even if the conversation isn't.
2. **Apply it** where it belongs:

| Answer is about | Update |
|---|---|
| Lanes | Scope table (in scope, impact, source `user, <date>`) |
| Functional behaviour | Functional Requirements (`FR-###`) |
| Actor or interaction | The user story; rewrite affected scenarios as Given/When/Then (`bdd-specification`); keep reused repo scenarios cited, not copied |
| Copy | The scenario or FR that shows it, quoted exactly |
| Data shape | Key Entities |
| Non-functional target | Success Criteria: replace a vague adjective with a measurable outcome |
| Edge case / failure | Edge Cases |
| Orientation, keyboard, idle, visitor data | Tablet & Kiosk Behaviour |
| Android vs iPad | Android / iPad Parity Notes |
| A screen or element in or out of design scope | Figma User Flow → Design Scope block |
| Contract, route or lever | Contract Impact (consumers, additive vs breaking, installed builds, levers) |
| Security or privacy | Security & Privacy Considerations, in behaviour terms (create the section if the spec lacks it) |
| Something excluded | Out of Scope |
| A fact the user confirmed | Assumptions, sourced as `[Source: Clarification <date>]` |
| Terminology | Normalize the term across the spec. Note `(formerly "X")` once |

3. **Clean up.**
   - **Resolving an Open Question:** write only the decided fact where it belongs (no discussion, no rejected options), keep its owner in the source (`[Source: Clarification <date>, <owner>]`), and remove the entry from Open Questions. Replace any `[NEEDS CLARIFICATION]` marker it answers.
   - Replace any statement the answer invalidates, so no contradiction remains.
   - Don't reorder unrelated sections. The only new headings allowed are `## Clarifications`, `### Session …`, and a template section the answer needs (e.g. Security & Privacy Considerations, Contract Impact), placed in template order.

**The spec is the hub's source of truth for the work item.** Never edit `pbi.md` and never write to Azure DevOps. If an answer contradicts the work item, note it for the PO in the report.

## Step 7 — Validate after each write, and at the end

- Exactly one log line per accepted answer, and no more than 5 in this session.
- No leftover placeholder or contradiction that an answer was meant to resolve; no invented copy, timer or numeric limit slipped in.
- The same canonical term is used throughout.
- Re-check `<refinementDir>/checklists/requirements.md` against the spec as it now stands:
  - Snapshot every box first.
  - Flip only the boxes whose state changed: `[ ]` → `[x]` when an item now passes, `[x]` → `[ ]` when it now fails.
  - Leave everything else in the file byte for byte, including the case of unchanged markers.

## Step 8 — Report

- Number of questions asked and answered, the spec path, and the sections touched.
- **Requirements checklist:** before/after counts (e.g. "14/20 → 18/20 passing"), the items newly passing, any **regressions** (checked → unchecked), and the items still unchecked.
- **Coverage table**, one row per category:
  - **Resolved**: was Partial or Missing, now answered.
  - **Clear**: was already sufficient (say from which source when it was the repo, the contract or the web kiosk).
  - **Deferred**: over the quota, or better left to the plan.
  - **Outstanding**: still Partial or Missing, but low impact.

  Every Deferred or Outstanding item that matters is also an Open Question in the spec, with its owner. Open Questions carry into the plan's Risks.
- **Out of sync with Azure DevOps**: list every answer that contradicts `pbi.md`, for the PO. Suggest updating the work item through `po-pbi-sync`, but don't run it.
- **Scope widened**:
  - A new lane: the Scope table now has it; suggest `/orchestrate-feature` again for its impact. A newly confirmed `mockoon` lane gets its branch when `/speckit-plan` proposes it.
  - Another ISN app or the real BFF: recommend a separate work item for that team; don't add its work to this spec.
- **Next step**:
  - `/speckit-plan` when nothing high-impact remains.
  - Otherwise, run this skill again.

## Step 9 — Offer a deeper session

- **Something high-impact is Deferred or Outstanding:** end with `AskUserQuestion`: "Go deeper with a /grill-me session on this spec?", with **Yes (Recommended)** and the reason, or **No**.
- **Otherwise:** don't ask. End the report with one line: "For a deeper review, run `/grill-me` on the spec."

On **Yes**:
- Invoke the `grill-me` skill and hand it the spec path, plus the Deferred and Outstanding categories and the Open Questions as starting points.
- If the skill doesn't load, read [`../grill-me/SKILL.md`](../grill-me/SKILL.md) and follow it.
- `grill-me` runs its own rounds, with no 5-question cap, and writes back to the same spec under `### Session <date> (grill-me)`.

## Step 10 — Hub commit message

The last thing this skill does: the [hub commit message hand-off](../speckit-specify/SKILL.md#hub-commit-message-shared-with-the-spec-kit-skills). It asks whether you want a commit message for this run's hub changes and, on yes, invokes `commit-message hub` (title and description). Hub files only; never stages or commits.

## Rules

- Writes only `description/spec.md` and the requirements checklist. It never creates files, touches product code, commits or pushes.
- Never invent an answer. An unanswered question stays in Open Questions with its owner.
- One work item per run.

## Changes from the former kiosk command and skill

| Former `/speckit.clarify` + `pbi-clarification` | Here | Why |
|---|---|---|
| Two files: the command owned the steps, the skill owned which questions to ask | One skill | Same as empower; one place to maintain |
| Up to 5 questions in one batch | One at a time with `AskUserQuestion`, recommended option first, each answer saved before the next | Nothing lost if the session drops |
| Sources: spec, product overview, web kiosk, repo Gherkin, `requirements.md` §14, `native-ux.md`, Figma notes, Mockoon, code | Same order, plus `pbi.md` comments and history and the feature docs | Never ask what the environment answers |
| Resolved Open Questions moved out with a one-line resolution | Decided fact only, owner kept in the source (former `.claude/rules/specs.md`) | Traceable without the discussion |
| Contradictions with Azure DevOps not tracked | Reported for the PO; the work item is never edited (former `.claude/rules/specs.md`) | `pbi.md` must not drift silently |
| A new lane → suggest `/orchestrate-feature` | Kept, plus the Scope table update | Same rule |
| Ended at the report | Requirements checklist re-ticked; `/grill-me` offered | Same as empower |
