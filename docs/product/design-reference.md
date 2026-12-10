# Design reference — Kiosk 2.0 (Figma)

Source: Figma file *Kiosk (VMS) - 222303*, page **➔ V 2.0.0 - PI 12 (⌛ In Progress)**, section *Kiosk 2.0*
(`https://www.figma.com/design/liRwdTApoJtMs0x2gyh7cx/?node-id=15707-16324`). Captured 2026-11-26 into
`docs/product/figma/`. The page is still in progress: re-capture when the design changes, and treat Figma as the visual
source and the repo's `native-ux.md` / `design-system.md` as the implementation rules. Other pages in the file:
*V 1.0.0 (Done)*, *7/8/25 UI Review*, *Old Handoff*, *HIFI Review*, *LOFI*, *Future Enhancements*, *Sandbox*.

**Canvas: every screen is 1194 × 834 pt**, i.e. an 11" iPad in landscape. Scrollable screens grow taller (up to
1395 pt). There are no portrait frames, so portrait layouts are derived (docs/engineering/tablet-guidelines.md §1).

## Overview

**[Open the interactive overview](figma/overview.html)** (local HTML, open it in a browser): zoom and pan the whole
Kiosk 2.0 canvas, click a section to open its screens in a zoomable viewer, with a link to the node in Figma. The
sections are positioned from the real Figma coordinates; all 10 sections have their own capture
(`figma/section-*.png`, up to 6000 px on the long edge).

[![Kiosk 2.0 — all flows](figma/00-kiosk-2.0-overview.png)](figma/overview.html)

## Shared chrome

- **Top bar:** HC logo (left, when configured), language picker (`English ▾`), ISN mark (right).
- **Stepper** under the top bar in every flow (e.g. Check-In: *Search → Requirements → Review*).
- **Bottom bar:** `← Back` (left), `Cancel` + primary `Next` (right); `Next` is disabled until the step is valid.
- **Modals** are centred cards over a dimmed screen, title + close `×`, actions right-aligned (secondary outlined,
  primary filled).
- **Errors** inline as a red left-bordered banner at the top of the content or the modal.

## Screens and flows

| # | Screen | Image | Figma section (node) |
|---|---|---|---|
| 1 | Home: clock + date, "Welcome to <location>", **New Visit**, **Pre-Scheduled Visit**, **Check-Out** (plus **ISN Contractor** when contractor badging is on — the "four button" home) | ![](figma/01-home.png) | Start Point (15714:59843) |
| 2 | Check-In search: search by visitor name or company, **ISN Contractor Scan In**, **Not Scheduled? Register Here** | ![](figma/02-check-in-search-results.png) | Check-In (15729:39616), Show all Visitors (18612:37083) |
| 3 | "Is This You?" modal — scheduled visit found (Cancel / Not Me / Yes, Check Me In), with inline error state | ![](figma/03-is-this-you-modal.png) | Is This You - Modal Scenarios (16920:17019) |
| 4 | Contractor checked in (success, auto-return home) | ![](figma/04-contractor-checked-in.png) | ISN Contractor (15730:31530) |
| 5 | "Are you still there?" inactivity modal — 30 s countdown, Go Home / Yes, I'm Still Here | ![](figma/05-inactivity-timeout-modal.png) | Register a New Visit (21338:23471) |
| 6 | ISN Contractor scan screen with "Suspended by <HC>" modal (scan preview, manual ISN ID search, Help Me Find My ISN-ID, I Don't Have an ISN-ID) | ![](figma/06-contractor-suspended.png) | ISN Contractor, Blocked or lapsed subscription (21836:27295) |
| 7 | Missing contact information (mobile) | ![](figma/07-missing-contact-mobile.png) | Capture Contractor Contact Info (19235:39066) |
| 8 | Requirements — training groups, "Complete One to Pass", blocked state "Contact ISN Admin" | ![](figma/08-requirements-training-groups.png) | Training Groups (16484:34291) |

Flow strips (whole sections, small):
[Check-In](figma/flow-check-in.png) · [Check-Out](figma/flow-check-out.png) ·
[Register a New Visit](figma/flow-register-new-visit.png) · [ISN Contractor](figma/flow-isn-contractor.png)

Screen counts per section: Check-In 28 · Check-Out 14 · Register a New Visit 47 · ISN Contractor 53 · Training Groups
16 · Self-Assign updates (WIP) 16 · Is This You scenarios 11 · Show all Visitors 12 · Blocked/lapsed 3 · Contact info 5.

## Designer annotations (business rules written on the canvas)

Timers
- Success screens (check-in, check-out, contractor checked in): "After [#] seconds, this screen will automatically
  close and return to Home Screen" — the number is not set in Figma.
- **Inactivity modal after 2 minutes of inactivity at any point in a flow, 30 s countdown**; letting it run out closes
  the flow and returns home. Copy: "To protect visitor privacy, this session will end in 30 seconds".
- A contractor modal note asks "Timeout on this modal to cancel the flow. 90 seconds?" (open).

Check-In search
- One query at a time.
- Results: first visitors with a visit **scheduled today**, then **All Visitors** from the directory (normal visitors
  and ISN contractors). **No duplicates**: someone with a scheduled visit doesn't appear under All Visitors.
- "Today's Visits" and "All Visitors" are separate calls that can fail independently; each has its own error
  placeholder plus an alert at the top. If All Visitors returns nothing, the section is hidden (the error placeholder
  shows only on failure).

Register a New Visit
- Choosing **Contractor** requires a **Purpose of Visit** (reporting).
- Coming from the barcode screen with an ISN ID, the stepper skips *Visitor Type* and starts at *Purpose of Visit*
  (Contractor preselected); other visitor types show *Visitor Type* normally.
- ISN-ID lookup searches only connected contractor-company users.
- "Is This You?" has three scenario families: visitor with a scheduled visit · visitor without a scheduled visit but
  registered in VMS · visitor registered only in ISNetworld.

ISN Contractor
- If the contractor is already scheduled today, link to that visit instead of creating a new one.
- **"Watch Here"** (complete OT on the kiosk) shows only when the location setting allowing OT on the kiosk is on.
- The action page appears only when the contractor must do something ("View Document", "Watch Here").
- *Additional requirements* track items like D&A (drug & alcohol), background check, IMSS; show their titles and
  follow the same rules as D&A.
- Self-assignment "so it doesn't stop them in their tracks": after identity is confirmed on the scan screen, a modal
  asks whether to assign and continue or exit the check-in.
- No ISNetworld photo → grey default avatar.
- Training groups error: no OT and/or WACK assigned → contact ISN Admin.

Self-assign updates (work in progress, two options under discussion)
- Option 1: no UI change; a modal on landing says they will be self-assigning.
- Option 2: requirements copy and button text call out self-assignment. Badge vs disabled-button variants.

## Drift to resolve

| Topic | Figma | Elsewhere | Action |
|---|---|---|---|
| Inactivity warning | 2 min idle + 30 s countdown | Web kiosk decided **90 s + 30 s** (ace PBIs 379123, 393701); Mockoon `policy` matches | **Resolved: Figma note is outdated**; use `policy` |
| Success auto-return | "[#] seconds" | Web kiosk: **30 s**, Done cancels (ace PBI 379119) | Resolved: 30 s via `policy` |
| Home buttons | New Visit / Pre-Scheduled Visit / Check-Out (+ ISN Contractor) | Wiki: Register / Check In / Check Out (+ ISN Contractor) | naming differs; follow Figma copy + repo strings |
