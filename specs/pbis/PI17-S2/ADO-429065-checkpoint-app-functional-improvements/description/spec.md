# Specification: ADO-429065 CheckPoint App - Functional Improvements: Check Out

**Work Item**: [ADO-429065](https://dev.azure.com/isnsoftware/ISN/_workitems/edit/429065) · Mobile Engineering PBI · PI17 S2 (Jan 5 - Jan 18) · 8 pts
**Lanes**: shared, android, ios (mockoon to confirm) · **Branch**: `feature/ADO-429065-checkpoint-app-functional-improvements` (VMS.Kiosk.Mobile) — **not created yet**, see Open Questions
**Source**: [pbi.md](pbi.md) (fetched 2026-12-22, rev 18). Azure DevOps rev 19 (2026-12-22) carries this spec's
clarified Description and Acceptance Criteria (`po-pbi-sync`).
**Created**: 2026-12-22 · **Status**: Draft (clarified 2026-12-22)

## Clarifications

### Session 2026-12-22

- Q: Search runs as you type or only from Search? → A: Search button / keyboard key only (FR-004)
- Q: Search tapped while a search loads? → A: Does nothing; results are from the search in flight (FR-008)
- Q: Check Out Complete layout? → A: Match Figma (FR-016)
- Q: Text deleted to 1–2 characters after a search? → A: Reset like an empty field (FR-005)
- Q: More results than one page? → A: Load on scroll; "Load more" removed (FR-017)
- Q: Primary button in the Android Cancel Check Out modal? → A: "Cancel Check Out" (FR-014)
- Q: Two visits of the same person look identical? → A: Accepted, as on the web
- Q: Crew check-out receipt? → A: Follow Figma: Check Out Complete shows no visitor section (FR-016); reference
  image saved as `refinement/screenshots/reference-check-out-complete.png`
- Q: When are the check-out translations updated? → A: Later, outside this work item (Out of Scope)
- Q: Should the keyboard close after Search runs? → A: Yes, the results take the screen (FR-004)

## Summary

Check Out already works on both tablets, but it differs from the web kiosk in ways that slow visitors down or show
more than they need: an extra "Check Out?" step, result tiles that show masked contact data and check-in time, a
search field that keeps stale results when cleared, and a short fixed-height list that cuts cards off. This work item
applies the changes the team agreed after comparing the app with the web app and the web wrapper, with no new flow and
no backend change. [Source: ADO-429065 — Description] The comparison itself is ADO-429098
(`specs/pbis/PI17-S1/ADO-429098-checkout-wrapper-vs-app/`, Figma and Android captures).

## Scope *(mandatory)*

| Lane | In scope | Impact (behaviour terms) | Source |
|---|---|---|---|
| mockoon | to confirm | No contract or route change ("no backend changes"). The mock may need a check-out candidate with a profile photo so Scenarios 12–13 can be shown; `/speckit-plan` decides | description; user |
| shared | yes | Check Out no longer has a confirm step; the search runs from an explicit Search action; clearing the field resets the screen and drops late results; result data for the cards no longer needs contact or check-in time; photo loading for candidates and the receipt | description; user |
| android | yes | Search field, Search button, result cards, selection look, list scrolling, Cancel Check Out modal buttons, Check Out Complete | description; user |
| ios | yes | Same as Android, except the Cancel Check Out confirm stays the native system alert | description; user |

The wrapper is out of scope: the work item names it only as the comparison point. [Source: ADO-429065 — Description]

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Check out in one tap (Priority: P1)

A visitor on site finds their visit (or a whole crew's), ticks it, taps Check Out and goes straight to Check Out
Complete.

**Why this priority**: The confirm step is the biggest difference from the web kiosk, which checks out with one tap.
[Source: ADO-429065 — change 1; repo `check-out.feature` "Confirm before checking out" is `@not-verified @native-change`]

**Independent Test**: On each tablet, against the mock, search "Tom", tick one card, tap Check Out: Check Out Complete
appears and no "Check Out?" dialog was shown.

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/check-out.feature` — "Check out several visits at once" (its comment about the native confirmation no
  longer applies)
- `acceptance/check-out.feature` — "The visit is no longer checked in" (failure handling is unchanged)
- `acceptance/shared-flow.feature` — "Completion screens return home by themselves", "Done returns home at once"

*Superseded in the repo* (to be removed or rewritten with this work)
- `acceptance/check-out.feature` — "Confirm before checking out" (`@native-change`)

*New*
1. **Given** a visitor selected one or more cards on Check Out, **When** they tap "Check Out", **Then** the selected
   visitors are checked out right away, with no "Check Out?" confirm, **And** "Check Out Complete" appears.
   [Source: ADO-429065 — Scenario 1]

---

### User Story 2 - Search with the Search button, and start over cleanly (Priority: P1)

The visitor types a name or company, runs the search, and can wipe it with ✕ (or by deleting the text) to start
again, without stale results or stale selections.

**Why this priority**: Stale results after clearing were found in the review, and the search trigger decides how
the whole screen behaves. [Source: ADO-429065 — changes 2 and 4]

**Independent Test**: Type "Tom", tap Search: results show and the keyboard closes; tap ✕: the field is empty with
its placeholder, no results remain, the keyboard is open. Type "Tom" again, search, then delete back to "To": the
results are gone and the 3-character prompt shows.

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/check-out.feature` — "Search starts at 3 characters"
- `acceptance/check-out.feature` — "Find visitors on site" (except its "each with a check box" now means a box
  inside the card, Story 3)
- `acceptance/check-out.feature` — "Nobody matches"
- `acceptance/check-out.feature` — "A new search clears the selection"

*New*
1. **Given** a visitor opens Check Out, **When** the screen shows, **Then** the subtitle reads "Search by Visitor(s)
   name or company", **And** the field has no "Search" label above it, **And** the placeholder reads "Search by
   Visitor Name or Company". [Source: ADO-429065 — Scenario 7]
2. **Given** a visitor opens Check Out, **When** the screen shows, **Then** a dark "Search" button is attached to the
   right of the search field, as in Figma, **And** it stays disabled until at least 3 characters are typed.
   [Source: ADO-429065 — Scenario 16]
3. **Given** a visitor typed at least 3 characters, **When** they tap "Search" or the keyboard's search key, **Then**
   the results for that text show, **And** the keyboard closes, **And** typing alone does not run a search. [Source: ADO-429065 — Scenario 5;
   user, 2026-12-22]
4. **Given** a visitor typed a search and results are showing, **When** they tap ✕ in the search field, **Then** the
   field is empty and shows "Search by Visitor Name or Company", **And** no results from the earlier search remain,
   **And** the field stays enabled and in focus with the keyboard open. [Source: ADO-429065 — Scenario 2]
5. **Given** a visitor typed a search and results are showing, **When** they delete the text until the field is
   empty, or until fewer than 3 characters remain, **Then** the results and the selection are cleared as in
   scenario 4, **And** the "Search term must be at least 3 characters" prompt shows. [Source: ADO-429065 —
   Scenario 3; below 3 characters: Clarification 2026-12-22]
6. **Given** a search is still loading, **When** the visitor clears the field before it finishes, **Then** results
   from that search never appear after the field is empty. [Source: ADO-429065 — Scenario 4]
7. **Given** a search is still loading, **When** the visitor taps "Search", or the keyboard's search key, again,
   **Then** nothing happens and no second search starts, **And** the results that show are from the search already
   loading. [Source: ADO-429065 — Scenario 17; user,
   2026-12-22]

---

### User Story 3 - Result cards show only who the visitor is (Priority: P1)

Each result is a card: checkbox, avatar (photo or initials), then the name, large, with the company below. Ticking
a card highlights it.

**Why this priority**: The cards are what every visitor reads and taps, and they currently show masked contact data
and check-in time the web does not show. [Source: ADO-429065 — change 3]

**Independent Test**: Search "Tom" on each tablet: every card shows only name and company, its checkbox is inside
the card on the left, and a ticked card is blue-bordered with a light-blue fill.

**Acceptance Scenarios**:

*Superseded in the repo*
- `acceptance/check-out.feature` — "Two visits of the same person can be told apart" (`@native-change`: the
  check-in time is no longer shown, so two visits of the same person look identical, as on the web; accepted)
  [Source: user, 2026-12-22]

*New*
1. **Given** a search returns visitors, **When** the results show, **Then** each card shows the visitor's name and
   company, **And** no card shows an email, phone number or check-in time. [Source: ADO-429065 — Scenario 6]
2. **Given** a search returns visitors, **When** the results show, **Then** each card has its checkbox inside the
   card, on the left, before the avatar, **And** no checkbox sits outside the cards. [Source: ADO-429065 — Scenario 14]
3. **Given** the results are showing, **When** the visitor ticks a card's checkbox, **Then** that card gets a blue
   border and a light-blue fill, **And** when they untick it, the card goes back to the white background and grey
   border. [Source: ADO-429065 — Scenario 15]
4. **Given** a visitor has a profile photo, **When** their card shows in the results, **Then** the avatar shows
   their photo, not their initials. [Source: ADO-429065 — Scenario 12; Check Out Complete no longer shows a visitor,
   user, 2026-12-22]
5. **Given** a visitor has no profile photo, **When** their card shows in the results, **Then** the avatar shows their initials, as today, **And** the card keeps the same size and layout as a card
   with a photo. [Source: ADO-429065 — Scenario 13]

---

### User Story 4 - Every result can be reached (Priority: P2)

With many visitors on site, the visitor scrolls the page and reaches every card.

**Why this priority**: A cut-off last card cannot be ticked, but it only bites on long lists. [Source: ADO-429065 —
change 7]

**Independent Test**: Search a term that returns more cards than fit, in landscape and portrait: the last card
scrolls fully into view above the footer.

**Acceptance Scenarios**:

*New*
1. **Given** a search returns more visitors than fit on the screen, **When** the visitor scrolls, **Then** the results
   list grows with the page instead of sitting in a short fixed-height area, **And** every card, including the last
   one, can be scrolled fully into view above the footer. [Source: ADO-429065 — Scenario 11]
2. **Given** a search has more results than its first page, **When** the visitor scrolls to the end of the list,
   **Then** the next results load and appear below, with no "Load more" button. [Source: user, 2026-12-22]

---

### User Story 5 - Cancel Check Out (Priority: P2)

The visitor taps Cancel and confirms whether to leave or keep going; on Android "Cancel Check Out" is the primary
button and "Keep Checking Out" the secondary one.

**Why this priority**: Wording is already settled; only the Android button style changes. [Source: ADO-429065 —
change 5; repo `@ruling-needed D27` resolved in code as "Keep Checking Out" / "Cancel Check Out"
(docs/product/features/check-out.md, Gaps)]

**Independent Test**: Tap Cancel on each tablet: the confirm shows the copy below; on Android "Cancel Check Out" is
the primary button and "Keep Checking Out" the secondary one; "Keep Checking Out" keeps search and selection.

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/check-out.feature` — "Cancel check-out"
- `acceptance/check-out.feature` — "The cancel check-out buttons are clear" (answered by scenario 1 below)

*New*
1. **Given** a visitor is on Check Out, **When** they tap "Cancel", **Then** a confirm appears titled "Cancel Check
   Out?" with "Are you sure you wish to cancel checking out?", **And** its buttons read "Keep Checking Out" and
   "Cancel Check Out" on Android and iPad alike, **And** on Android "Cancel Check Out" is the primary button and
   "Keep Checking Out" the secondary button, not two text links, **And** on iPad it stays the native system alert.
   [Source: ADO-429065 — Scenario 8; primary button: Clarification 2026-12-22]
2. **Given** the Cancel Check Out confirm is open, **When** the visitor taps "Cancel Check Out", **Then** the kiosk
   returns Home; **When** they tap "Keep Checking Out" instead, **Then** the confirm closes and their search and
   selection stay as they were. [Source: ADO-429065 — Scenario 9]

---

### User Story 6 - Check Out Complete (Priority: P3)

After a successful check-out the visitor sees a simpler completion screen: icon, title, message and Done, with no
visitor information.

**Why this priority**: The screen already works; the change removes the visitor section and rearranges what is left. [Source:
ADO-429065 — change 6, Scenario 10]

**Independent Test**: Check out Tom, then Tom and Omar, on the mock: each time the screen shows only the top bar
(language selector and ISN logo), the green check icon, "Check Out Complete", "Thank you for visiting. Have a nice
day!" and a primary "Done" button at the bottom right; no visitor name, photo or times.

**Acceptance Scenarios**:

*Reused from the repo*
- `acceptance/shared-flow.feature` — "Completion screens return home by themselves", "Done returns home at once"

*New*
1. **Given** check-out succeeded, for one visitor or several, **When** "Check Out Complete" shows, **Then** the top
   bar shows only the language selector and the ISN logo, on the right, **And** the centre of the screen shows a
   green check icon, the title "Check Out Complete" and the message "Thank you for visiting. Have a nice day!",
   **And** a primary (blue) "Done" button sits at the bottom right, **And** no visitor information is shown: no
   name, photo, or check-in / check-out times. [Source: ADO-429065 — change 6, Scenario 10; user reference image,
   2026-12-22 — `refinement/screenshots/reference-check-out-complete.png`]

### Edge Cases

- **Failure after one tap.** With no confirm step, a failed check-out still keeps the screen, shows the existing
  notice and re-reads the search with nothing selected; visits that already succeeded stay checked out. [Source:
  docs/product/features/check-out.md — User journey 7] Unchanged by this work.
- **Text between 1 and 2 characters.** Same as an empty field (FR-005): results and selection are cleared, the
  "Search term must be at least 3 characters" prompt shows and Search is disabled. [Source: user, 2026-12-22]
- **Clearing with a selection.** Clearing empties the results, so the selection goes too and Check Out is disabled,
  consistent with "A new search clears the selection". [Source: acceptance/check-out.feature]
- **Photo fails to load.** Treated as "no photo": initials, same card size. [Source: ADO-429065 — Scenario 13; same
  rule the contractor screens follow, docs/product/features/check-out.md does not cover it] — to confirm in plan.
- **Idle mid-search.** The in-flow "Are you still there?" watcher keeps covering Check Out; unchanged. [Source:
  docs/product/features/check-out.md — Tablet and kiosk behaviour]
- **Long result lists.** The next page loads by itself when the visitor scrolls to the end (FR-017). [Source: user, 2026-12-22]

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Tapping "Check Out" with at least one card ticked MUST check out the selected visits at once, with no
  confirmation dialog, and show "Check Out Complete" when all succeed.
- **FR-002**: The "Check Out?" confirmation MUST no longer exist on either tablet.
- **FR-003**: The kiosk MUST show a dark "Search" button attached to the right of the search field, disabled until the
  trimmed text has at least 3 characters.
- **FR-004**: Only tapping "Search" or the keyboard's search key, with at least 3 characters, MUST run the search;
  typing alone MUST NOT run one (today's search-on-pause is removed). Running a search MUST close the keyboard so the
  results take the screen; tapping the field opens it again. [Keyboard: Clarification 2026-12-22] [Source: user, 2026-12-22 — Scenario 5 wins over
  change 4's "as-you-type"; work item aligned in rev 19]
- **FR-005**: Emptying the field (✕ or deleting the text), or deleting text below 3 characters after a search, MUST remove every result, the selection and any loading or
  error state, and return the screen to its starting state (the 3-character prompt), with the field enabled, focused
  and the keyboard open. [Source: ADO-429065 — Scenarios 2–3; below 3 characters: user, 2026-12-22]
- **FR-006**: Results of a search that was still loading when the field was emptied MUST never be shown.
- **FR-007**: The search field MUST have no "Search" label, the placeholder "Search by Visitor Name or Company", and
  the screen subtitle "Search by Visitor(s) name or company".
- **FR-008**: While a search is loading, the Search action (button and keyboard key) MUST do nothing, so no second
  search starts; the results shown are those of the search in flight. To search edited text, the visitor taps Search
  again once it ends. [Source: user, 2026-12-22 — Scenario 17]
- **FR-009**: Each result card MUST show, left to right, a checkbox inside the card's border, the avatar, and the name
  (large) with the company below it, and nothing else (no email, phone or check-in time).
- **FR-010**: A ticked card MUST have a ticked checkbox, a blue border and a light-blue fill; an unticked card a white
  background and grey border (exact colours from Figma, via `/speckit-design`).
- **FR-011**: The avatar MUST show the visitor's profile photo when they have one and their initials otherwise, at the
  same card size and layout, in the search results.
- **FR-012**: The results MUST scroll with the page, so every card including the last one can be brought fully into
  view above the footer, in landscape and portrait.
- **FR-013**: Tapping "Cancel" MUST show "Cancel Check Out?" / "Are you sure you wish to cancel checking out?" with
  "Keep Checking Out" and "Cancel Check Out" on both tablets; "Cancel Check Out" returns Home; "Keep Checking Out"
  closes the confirm and keeps the search text, results and selection.
- **FR-014**: On Android the Cancel Check Out confirm MUST present "Cancel Check Out" as the primary button and
  "Keep Checking Out" as the secondary button; on iPad it MUST stay the native system alert. [Source: user, 2026-12-22]
- **FR-015**: Check Out Complete MUST show the top bar with only the language selector and the ISN logo, on the
  right; in the centre, a green check icon, the title "Check Out Complete" and the message "Thank you for visiting.
  Have a nice day!"; and a primary (blue) "Done" button at the bottom right.
- **FR-016**: Check Out Complete MUST NOT show any visitor information (no name, avatar or check-in / check-out
  times), whether one visit or several were checked out. This replaces today's layout. [Source: user, 2026-12-22 —
  change 6 wins over Scenario 10's "keeps the layout the app has today"; user reference image, 2026-12-22 —
  `refinement/screenshots/reference-check-out-complete.png`]
- **FR-017**: When the results span more than one page, the next page MUST load by itself as the visitor scrolls to
  the end of the list; the "Load more" button is removed. A failure to load the next page keeps the existing "More
  visitors could not be loaded." message with Retry. [Source: user, 2026-12-22]

### Key Entities

- **Check-out candidate**: a visit checked in at this location, shown as a card with the visitor's name, company and,
  when they have one, their photo.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Checking out one visit takes one tap after selecting (Check Out), with zero dialogs in between, on both
  tablets.
- **SC-002**: After ✕ or emptying the field, 0 result cards remain on screen, including after a search that was still
  loading finishes.
- **SC-003**: 0 result cards show an email, phone number or check-in time.
- **SC-004**: With a result list longer than the screen, 100% of cards (including the last) can be fully seen above
  the footer, in landscape and portrait, on both tablets.
- **SC-005**: Copy on Check Out, the Cancel Check Out confirm and Check Out Complete is identical on Android and iPad.

## Figma User Flow

**Figma**: CheckPoint App, node 1:19177 —
https://www.figma.com/design/8cgZA3fPtQo9b2EsF10fMx/CheckPoint-App?node-id=1-19177 [Source: ADO-429065]. Kiosk 2.0
Check-Out section and flow strip: `docs/product/design-reference.md`. Frames already captured for the review:
`specs/pbis/PI17-S1/ADO-429098-checkout-wrapper-vs-app/refinement/screenshots/figma/` (search empty, results, toast,
complete, no results, failed to load, cancel modal, results scroll).

**Screen Flow**: Home → Check Out: top bar (Cancel), title "Check Out", subtitle, the search field with ✕ and the
attached Search button, the prompt / empty / error states, the scrolling list of result cards, and the footer action
"Check Out". Check Out → (Cancel) Cancel Check Out confirm → Home or back to Check Out. Check Out → (Check Out)
Check Out Complete → (Done or timer) Home.

> **Design Scope** — Check Out
> - Search field label (reason: modified — removed)
> - Search field placeholder (reason: modified — "Search by name or company" → "Search by Visitor Name or Company")
> - Search button attached to the field (reason: new)
> - Clear (✕) behaviour (reason: modified — resets the screen)
> - Result card (reason: modified — checkbox moves inside the card; avatar with photo; name large + company only;
>   email, phone and check-in time removed)
> - Result card selected state (reason: modified — blue border, light-blue fill)
> - Results list (reason: modified — grows with the page instead of a fixed-height area; loads more on scroll)
> - "Load more" button (reason: modified — removed)
> - Subtitle "Search by Visitor(s) name or company" (reason: unchanged copy; checked against Figma)
> - "Check Out?" confirm dialog (reason: modified — removed)
>
> **Design Scope** — Cancel Check Out confirm
> - Android buttons (reason: modified — "Cancel Check Out" primary, "Keep Checking Out" secondary, instead of text
>   buttons)
> - iPad alert (reason: unchanged — native system alert)
>
> **Design Scope** — Check Out Complete
> - Visitor section: name, avatar, check-in / check-out times (reason: modified — removed)
> - Layout (reason: modified — centred icon, title and message; "Done" primary at the bottom right; top bar with
>   language selector and ISN logo only; per the Figma frame and `refinement/screenshots/reference-check-out-complete.png`)

## Tablet & Kiosk Behaviour *(mandatory)*

- **Orientation**: landscape first; in portrait the list fills the height and still scrolls with the page so the last
  card clears the footer (FR-012). Figma has no portrait frames.
- **Keyboard**: the field's search key runs the search and closes the keyboard, so the results take the screen
  (FR-004); after ✕ or emptying the field the keyboard stays open. While typing, the field and the Search button stay
  visible above the keyboard in both orientations; the footer must not hide the last card.
- **Idle / timeout**: unchanged: the in-flow inactivity watcher covers Check Out; Check Out Complete keeps its existing
  return-home timer and Done. No new timer.
- **Visitor data**: clearing the field removes every visitor name and photo from the screen; Check Out Complete shows
  no visitor; Cancel Check Out and the end of the flow leave nothing on screen; photos are only held for display, never stored on the device.

## Android / iPad Parity Notes

- **Must be identical**: all copy (subtitle, placeholder, Search button, cancel confirm, Check Out Complete), card
  content and order, selected-state look, Search button rules, clear behaviour, no confirm step, failure handling.
- **Accepted platform-convention differences**: the Cancel Check Out confirm is a kit modal with primary/secondary
  buttons on Android and the native system alert on iPad (ADO-429065 Scenario 8). Removing "Check Out?" also removes
  today's only parity difference in this flow (the iPad alert listed less about each visitor than Android).

## Security & Privacy Considerations

- Result cards no longer show any contact data (masked email and phone) or check-in time, so an unattended tablet
  shows less about other visitors. [Source: ADO-429065 — change 3]
- Visitor photos (new on Check Out) are shown only for the visitors in the current results, are
  dropped when the search is cleared, the flow is cancelled, times out or ends, and are never written to logs,
  analytics or device storage.
- Check Out Complete no longer shows who checked out, so the screen left on an unattended tablet names nobody.

## Assumptions

- No backend change: the existing search and check-out calls are kept, and photos come from the visitor photo the
  app already loads on other screens. [Source: ADO-429065 — Description "no backend changes"]
- Failure handling after Check Out (notice, re-read, no rollback) is unchanged. [Source:
  docs/product/features/check-out.md — User journey 7]
- The "Search term must be at least 3 characters" prompt, "No Results Found" and failed-to-load states keep their
  copy. [Source: docs/product/features/check-out.md — User journey 1–2; not mentioned by ADO-429065]
- The 30 s return-home timer on Check Out Complete stays as is. [Source: docs/product/features/check-out.md —
  Business rules]

## Out of Scope

- The batch check-out endpoint and the one-call-per-visit behaviour (`docs/engineering/sources-of-truth.md` drift).
  [Source: ADO-429065 — "no backend changes"]
- Turning the success timer into a `policy` timer (ADR-0001 open question).
- The legacy wrapper.
- Translations: updating `docs/translations/check-out.xlsx` for the removed and changed strings (search label,
  placeholder, "Check Out?" strings, "Load more", success-screen visitor strings) is done later, outside this work
  item. English copy in this spec is final. [Source: Clarification 2026-12-22, native team]

## Open Questions

- **Repo baseline is stale.** `git fetch` of VMS.Kiosk.Mobile failed (GitHub authentication), so `origin/native` here
  is `67df9af5` (2026-11-18), older than the `b3b9fcaa` (2026-12-10) the check-out feature doc was written against.
  Copy and behaviour cited above were read on the stale ref; re-check on a fresh `origin/native` before `/speckit-plan`.
  The branch `feature/ADO-429065-checkpoint-app-functional-improvements` is not created yet for the same reason.
  · **Owner**: native team
- **Test case 434978 expects the removed step.** "Validate check out with a confirm step" (Tested By, state Design)
  contradicts FR-001/FR-002; QA should rewrite or retire it. · **Owner**: QA
