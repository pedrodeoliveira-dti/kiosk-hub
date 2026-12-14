#!/usr/bin/env python3
"""Builds kit-parameters.html (A4 portrait) from the Android captures in ./cap and the iPad captures in ./icap.

Spike 430058. origin/native b3b9fcaa, local Mockoon (vms-kiosk.json, port 3002), taken 2026-12-14.
  cap/   Android tablet emulator, 1920x1200 landscape, opened with isnkiosk://open?target=<target>.
  icap/  iPad (A16) simulator, iOS 27.2, 2360x1640 landscape, Debug build, opened with the KIOSK_OPEN_TARGET launch
         environment; interactive states driven through scripts/agent_bridge.py. Device locale pt-BR (24 h clock).

Rebuild the PDF:
  python3 build.py
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
      --no-pdf-header-footer --allow-file-access-from-files \
      --print-to-pdf="$PWD/../kit-parameters.pdf" "file://$PWD/kit-parameters.html"
"""
import html, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CAP = os.path.join(HERE, "cap")
ICAP = os.path.join(HERE, "icap")
FW, FH = 1920, 1200   # Android
IW, IH = 2360, 1640   # iPad; pass the name as "i:<name>"
PAGE_W = 700  # usable width in CSS px

def crop(name, x0, y0, x1, y1, w=PAGE_W, caption=None):
    s = w / (x1 - x0)
    h = round((y1 - y0) * s)
    ipad = name.startswith("i:")
    fw, fh = (IW, IH) if ipad else (FW, FH)
    url = "file://" + (os.path.join(ICAP, name[2:] + ".png") if ipad else os.path.join(CAP, name + ".png"))
    st = (f"width:{w}px;height:{h}px;background-image:url('{url}');"
          f"background-size:{fw*s:.1f}px {fh*s:.1f}px;background-position:{-x0*s:.1f}px {-y0*s:.1f}px")
    cap = f'<figcaption>{caption}</figcaption>' if caption else ""
    return f'<figure><div class="shot" style="{st}"></div>{cap}</figure>'

def full(name, w=PAGE_W, caption=None):
    return crop(name, 0, 0, *((IW, IH) if name.startswith("i:") else (FW, FH)), w, caption)

def table(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'

def tag(t, kind="ok"):
    return f'<span class="tag {kind}">{t}</span>'

NEW, PROP, DEBT, KEEP = tag("new", "new"), tag("proposed", "prop"), tag("debt", "debt"), tag("as is", "ok")

pages = []
def page(section, title, body, lead=""):
    pages.append((section, title, lead, body))

# ---------------------------------------------------------------- cover
COVER = f"""
<section class="cover">
  <div class="eyebrow">CheckPoint kiosk · Spike 430058</div>
  <h1>UI kit: Odyssey components,<br>bottom sheets and candidates</h1>
  <p class="sub">Which components already exist in the kiosk kit (Odyssey), every bottom sheet variation, and a walk through
  every flow showing, screen by screen, what is kit and what is built in the screen and could become a new component.</p>
  {crop('kitDemo', 459, 160, 1461, 1130, 520)}
  <table class="meta">
    <tr><td>Source</td><td>VMS.Kiosk.Mobile <code>origin/native</code> @ b3b9fcaa (2026-12-04). Read-only, no product code changed.</td></tr>
    <tr><td>Screens</td><td>Android tablet emulator, 1920×1200 landscape, launched with <code>isnkiosk://open?target=…</code>;
      iPad (A16) simulator, iOS 27.2, 2360×1640 landscape, Debug build. Both against local Mockoon (<code>vms-kiosk.json</code>, port 3002).</td></tr>
    <tr><td>Path</td><td>A: the kiosk keeps its Odyssey visuals; Empower provides method and API naming only.</td></tr>
    <tr><td>Date</td><td>2026-12-14</td></tr>
  </table>
  <div class="legend"><b>Parts:</b> Overview · A Odyssey kit · B Bottom sheets · C Flows · D Candidates<br>{KEEP} exists in the kit · {PROP} parameter change proposed · {NEW} new kit component proposed · {DEBT} debt to fix, not to copy</div>
</section>"""

# ---------------------------------------------------------------- part A: existing kit
page("A · Odyssey kit", "1 · Anatomy and shared parameters", f"""
<p>Every kit component on both tablets follows the same shape. Keeping it is what lets a screen swap one component
for another without learning a new API.</p>
{table(['Parameter','Type','Rule','Android','iPad'], [
 ['<code>testTag</code>','String','Required, no default. Screen code passes a constant from <code>&lt;Screen&gt;TestTags</code>.','✔','✔ (<code>accessibilityIdentifier</code>)'],
 ['<code>modifier</code>','Modifier','Always the first optional parameter, default <code>Modifier</code>.','✔','— (view modifiers)'],
 ['<code>enabled</code>','Boolean','Default <code>true</code>. Disabled uses the <code>*Disabled</code> tokens, never alpha.','✔','partial: fields, dropdown and back have none ' + DEBT],
 ['<code>tone</code>','KioskTone','One enum for every coloured state (banner, pill, row, success icon).','✔','✔'],
 ['<code>required</code>','Boolean','Adds the red asterisk to the label.','✔ (16 call sites)','missing ' + DEBT],
 ['<code>errorText</code>','String?','Non-null shows the error line and the error border.','✔ 17','✔ 42'],
 ['content slot','@Composable / ViewBuilder','Last parameter, trailing-lambda friendly.','✔','✔'],
])}
<h3>Layers</h3>
{table(['Layer','Android','iPad'], [
 ['Tokens','<code>shared/…/ui/design</code> (common Kotlin)','Swift copies in <code>iosApp/iosApp/DesignSystem/Tokens</code> ' + DEBT],
 ['Components','<code>composeApp/…/ui/kit</code>: agreement, components, core, flow, keyboard, searchlist','<code>iosApp/iosApp/DesignSystem</code>: Agreement, Components, Core, Flow, Loading, SearchList'],
 ['Demo','<code>isnkiosk://open?target=kitDemo</code> (all builds)','Debug builds only, <code>-kitDemoSection</code>'],
], 'compact')}
""", "Common rules the rest of the document assumes.")

TONES = [('Success','#008437','#ECF8F1',21,18),('Error','#ED0707','#FDF2F2',48,19),('Warning','#B45309','#FFF7ED',17,12),
         ('Info','#7F30D9','#F7F0FE',3,2),('Action','#2355E7','#F0F3FA',0,0),('Neutral','#48505B','#F5F5F5',6,4)]
sw = "".join(f'<div class="sw"><div class="chip" style="background:{b}"></div><div class="chip" style="background:{s};border:1px solid #ddd"></div>'
             f'<b>{n}</b><span>{b} · {s}</span><span>Android {a} · iPad {i}</span></div>' for n,b,s,a,i in TONES)
page("A · Odyssey kit", "2 · KioskTone", f"""
<p><code>enum KioskTone {{ Success, Error, Warning, Info, Action, Neutral }}</code>: bold colour for icon, border and pill
text; subtle colour for the fill. Counts are explicit <code>tone =</code> uses in screen code.</p>
<div class="swatches">{sw}</div>
{crop('kit9', 440, 1060, 1470, 1180, 560, 'Status pills, every tone (kit demo)')}
{crop('kit10', 440, 380, 1470, 920, 560, 'Feedback banners: Error, Warning, Success, Info')}
<div class="note"><b>For discussion.</b> <code>Action</code> has no use in screen code on either tablet, and
<code>Info</code> has 3 / 2. Keep both, since Figma draws them, but no new tone without a Figma source.
Neutral has no subtle token of its own: it borrows <code>surfaceSecondary</code> and <code>bordersDefault</code>.</div>
""", "One enum colours every state.")

page("A · Odyssey kit", "3 · KioskButton", f"""
<div class="row2">{crop('kit2', 440, 520, 1250, 1170, 300, 'Large, ActionBar, Small (kit demo)')}
{crop('kit3', 440, 150, 1300, 1000, 300, 'Small, Text, OutlinedWide, Back, icon')}</div>
{table(['Parameter','Type','Default','Notes'], [
 ['<code>text</code>','String','—','Required.'],
 ['<code>onClick</code>','() → Unit','—','Required.'],
 ['<code>variant</code>','KioskButtonVariant','<code>ActionBar</code>','Large 31/19 · Small 7/9 · Text 17/19 · OutlinedWide 5/4 · ActionBar = default.'],
 ['<code>enabled</code>','Boolean','true','Disabled = <code>surfaceButtonPrimaryBoldDisabled</code>.'],
 ['<code>leadingIcon</code>','Painter?','null','Set Location pin, Back arrow.'],
 ['<code>fillsWidth</code>','Bool','false','iPad only ' + DEBT],
])}
<h3>Proposal {PROP}</h3>
<p>The variant mixes three ideas: emphasis, size and width. Split it, keeping the old names as presets so no call site changes:</p>
{table(['New parameter','Values','Today’s variant'], [
 ['<code>style</code>','Filled · Outlined · Text','Large/ActionBar/Small = Filled, OutlinedWide = Outlined, Text = Text'],
 ['<code>size</code>','Large (56) · Medium (48) · Small (36)','Large, ActionBar, Small'],
 ['<code>width</code>','Hug · Fill','OutlinedWide = Fill; iPad <code>fillsWidth</code>'],
], 'compact')}
""", "Five variants, one parameter to split.")

page("A · Odyssey kit", "4 · Text fields and dropdown", f"""
<div class="row2">{crop('kit4', 459, 160, 1500, 1170, 340, 'KioskTextField, KioskPhoneField, KioskSearchField')}
{crop('kit5', 459, 160, 1500, 900, 340, 'Search error state, KioskDropdown')}</div>
{table(['Parameter','Text','Phone','Search','Dropdown','iPad'], [
 ['<code>value / onValueChange</code>','✔','✔','✔','<code>selected / onSelect</code>','✔'],
 ['<code>label, placeholder</code>','✔','✔','✔','✔','✔'],
 ['<code>required</code>','✔','✔','✔','✔','missing ' + DEBT],
 ['<code>enabled</code>','✔','✔','✔','✔','missing ' + DEBT],
 ['<code>errorText / isError</code>','✔','✔','✔','✔','✔'],
 ['<code>onClear</code>','✔ 17','✔','✔','—','✔ 5'],
 ['<code>sanitize</code>','✔ 3','built in','—','—','✔ 6'],
 ['<code>keyboardOptions, visualTransformation, onSubmit</code>','✔','fixed','fixed','—','platform'],
], 'compact')}
<h3>Proposal {PROP}</h3>
<p>Three wrappers that differ only in keyboard, mask and leading icon. One <code>KioskTextField(kind = Text | Email | Phone | Search | Multiline)</code>
covers them, and <code>Multiline</code> absorbs the hand-built description field (see B9).</p>
""", "Same frame, four wrappers.")

page("A · Odyssey kit", "5 · Selection", f"""
<div class="row2">{crop('kit7', 440, 380, 1470, 1170, 340, 'CandidateTile, single select')}
{crop('kit6', 440, 340, 1460, 1170, 340, 'KioskCheckbox, HomeTile')}</div>
{crop('checkOutResults', 459, 430, 1461, 821, 520, 'CandidateTile in the check-out screen, multi select')}
{table(['Component','Parameters','Notes'], [
 ['<code>KioskCheckbox</code>','label, checked, onCheckedChange, testTag, enabled','—'],
 ['<code>OptionCard</code>','title, selected, onSelect, description, pill: OptionCardPill(label, tone), enabled, testTag','Two screens rebuild it by hand (B5).'],
 ['<code>CandidateTile</code>','name, selected, onClick, testTag, subtitle, details, statusLabel, statusTone = Neutral, selectionMode = Single, photo, enabled','The multi-select checkbox sits outside the card.'],
 ['<code>HomeTile</code>','text, icon, onClick, testTag, enabled','Home only.'],
], 'compact')}
""", "Choosing one or many.")

page("A · Odyssey kit", "6 · Cards, rows and progress", f"""
<div class="row2">{crop('kit9', 440, 480, 1470, 1000, 340, 'PersonCard, StepTracker')}
{crop('kit11', 440, 180, 1470, 600, 340, 'RequirementRow: pill, Small button, Text action')}</div>
{table(['Component','Parameters','Notes'], [
 ['<code>PersonCard</code>','name, testTag, lines, photo','—'],
 ['<code>RequirementRow</code>','title, testTag, description, statusLabel, statusTone, actionLabel, onAction, actionEnabled, actionVariant = Small, content','Same on iPad, including the <code>content</code> slot.'],
 ['<code>StepTracker</code>','steps, currentIndex, testTag, onStepClick','Publishes the current step title to the top bar.'],
 ['<code>StatusPill</code>','text, tone, testTag, showIcon = true','<code>showIcon = false</code> has no use: drop it or keep it for Figma.'],
], 'compact')}
<div class="note"><b>Gap.</b> There is no plain card surface in the Android kit (G4). Four screen components each redraw
the same <code>surfacePrimary</code> + hairline <code>bordersDefault</code> + <code>shapes.control</code> + <code>spacing.md</code> box (B3, B4).</div>
""", "Read-only blocks.")

page("A · Odyssey kit", "7 · Feedback", f"""
{crop('kit10', 440, 380, 1470, 920, 500, 'FeedbackBanner per tone')}
{crop('kit11', 440, 620, 1470, 1120, 340, 'FullScreenLoader (boxed in the demo)')}
{table(['Component','Parameters','Notes'], [
 ['<code>FeedbackBanner</code>','message, tone, testTag, title, actionLabel, onAction, actionTestTag','—'],
 ['<code>FullScreenLoader</code>','testTag, message, overlay = false','overlay = true 8 / 11.'],
 ['Toast','—','Not in the kit. Android: M3 Snackbar on Location. iPad: <code>IsnToast</code> from ISN.Mobile. See B11.'],
], 'compact')}
""", "Banner, loader, and the missing toast.")

page("A · Odyssey kit", "8 · KioskModal", f"""
{crop('cancelModal', 523, 416, 1397, 779, 500, 'KioskModal as the check-in cancel modal')}
{table(['Parameter','Type','Default','Usage'], [
 ['<code>title</code>','String','—','—'],
 ['<code>onDismissRequest</code>','() → Unit','—','—'],
 ['<code>closeContentDescription</code>','String?','null','null hides the ✕. Set in 15 / 5.'],
 ['<code>confirmLabel / onConfirm / confirmEnabled</code>','—','—','—'],
 ['<code>cancelLabel / onCancel</code>','—','—','—'],
 ['<code>dismissOnScrimTap</code>','Boolean','false','true 1 / 1.'],
 ['<code>confirmRole</code>','ButtonRole?','—','iPad only, 17 ' + DEBT],
 ['<code>presentation</code>','alert · sheet','alert','iPad only (<code>KioskModalPresentation</code>).'],
 ['content','slot','—','—'],
], 'compact')}
<p>28 Android files outside the kit call <code>KioskModal</code>; 13 of them are the same cancel-flow modal (B1).</p>
""", "One dialog, 28 callers.")

page("A · Odyssey kit", "9 · Chrome: top bar and action bar", f"""
{crop('registerPurpose', 0, 53, 1920, 160, 700, 'KioskTopBar in a flow: back, title, Cancel, language')}
{crop('checkOut', 0, 53, 1920, 160, 700, 'KioskTopBar without back: title, Cancel, logo')}
{crop('home', 0, 53, 1920, 160, 700, 'SessionHomeTopBar: hand-built, Android only (B8)')}
{table(['Part','Android','iPad'], [
 ['Top bar','Material 3 <code>TopAppBar</code>, 78 high: back, title, language, Cancel, menu, logo. Each hides when the screen gives no value.','System navigation bar. Menu and language parameters on <code>KioskTopBar</code> are deprecated.'],
 ['Action bar','Not a bottom bar: Back and Cancel move to the top bar; the filled button becomes a Large button at the end of the content.','“The primary action is never a bar item.”'],
 ['Unused','7 chrome dimens and <code>shadowActionBar</code> have no reader ' + DEBT,'—'],
], 'compact')}
""", "Native chrome on each tablet.")

page("A · Odyssey kit", "10 · The same kit on iPad", f"""
{{igrid_kit}}
{table(['','iPad kit demo (Debug build, <code>-kitDemoSection</code>)'], [
 ['Same','Every Android kit component has a SwiftUI twin with the same look: tones, pills, banners, option cards, candidate tiles, requirement rows, step tracker, loader, home tiles.'],
 ['Chrome','Back and Cancel sit in the system navigation bar, so the kit Back button is not drawn on the page.'],
 ['Dropdown','The field is the same; it opens a system <code>Menu</code>, not a sheet (S1).'],
 ['Modal','<code>KioskModal</code> has a <code>presentation: alert | sheet</code> parameter; the cancel and sign-out confirmations use system alerts instead (Part C).'],
], 'compact')}
""", "iPad simulator, Debug kit demo. Same Odyssey visuals, native chrome.")

# ---------------------------------------------------------------- chips and thumbnails used by the new parts
KIT_C = tag("Odyssey kit", "ok")
WRAP_C = tag("kit + screen copy", "wrap")
SCR_C = tag("screen only", "scr")
NAT_C = tag("platform", "nat")
LEG_C = tag("ISN.Mobile", "leg")
SAME_C, DIFF_C, PLAT_C = tag("same", "ok"), tag("differs", "debt"), tag("platform", "nat")
def NEWB(b):
    return tag("new · " + b, "new")
def PROPB(b):
    return tag("proposed · " + b, "prop")

SCREEN = (0, 40, 1920, 1170)  # status bar and gesture bar cut off

def thumb(name, label, w=222, box=SCREEN):
    return crop(name, *box, w=w, caption=label)

def grid(items, cols=3, w=None):
    w = w or {2: 340, 3: 222, 4: 165}[cols]
    cells = "".join(f'<div>{thumb(n, l, w)}</div>' for n, l in items)
    return f'<div class="grid g{cols}">{cells}</div>'

ISCREEN = (0, 66, 2360, 1640)          # iPad status bar cut off
ISHEET = (500, 100, 1860, 1560)         # centre of the iPad screen, where sheets and alerts sit
IKIT = (480, 120, 1880, 1640)           # content column of the iPad kit demo

def igrid(items, cols=3, box=ISCREEN, w=None):
    w = w or {2: 340, 3: 222, 4: 165}[cols]
    cells = "".join(f'<div>{crop("i:" + n, *box, w=w, caption=l)}</div>' for n, l in items)
    return f'<div class="grid g{cols}">{cells}</div>'

def built(*parts):
    """parts: (name, chip, note)"""
    return "<br>".join(f"<b>{n}</b> {c}{(' ' + t) if t else ''}" for n, c, t in parts)

# ---------------------------------------------------------------- overview (what exists vs what could be created)
EXISTS = [
 ("Foundations", "KioskTheme tokens (colours, type, spacing, shapes, dimens) · <code>KioskTone</code>"),
 ("Actions", "<code>KioskButton</code> (Large, ActionBar, Small, Text, OutlinedWide) · <code>KioskBackButton</code>"),
 ("Inputs", "<code>KioskTextField</code> · <code>KioskPhoneField</code> · <code>KioskSearchField</code> · <code>KioskDropdown</code> · <code>KioskCheckbox</code>"),
 ("Selection", "<code>OptionCard</code> · <code>CandidateTile</code> · <code>HomeTile</code> · <code>SelectionIndicator</code>"),
 ("Display", "<code>PersonCard</code> · <code>RequirementRow</code> · <code>StatusPill</code> · <code>KioskAvatar</code>"),
 ("Feedback", "<code>FeedbackBanner</code> · <code>FullScreenLoader</code> · <code>StepTracker</code>"),
 ("Overlays", "<code>KioskModal</code> · <code>KioskDropdownSheet</code> (internal to the dropdown)"),
 ("Layout", "<code>KioskScaffold</code> · <code>KioskTopBar</code> · <code>ActionBar</code> · <code>KioskFlowScaffold</code> · <code>KioskSearchList</code> · <code>AgreementStep</code>"),
]
CREATE = [
 ("B1", "KioskCancelFlowModal", "the “Cancel this flow?” modal", "13 / 13", "new"),
 ("B2", "KioskResultHeader", "icon + title + message of the result screens", "3 / 3", "new"),
 ("B3", "KioskSummaryCard", "label / value rows on review and success", "4 / 4", "new"),
 ("B4", "KioskCard", "the bordered card surface", "≥ 6 / kit", "new"),
 ("B5", "OptionCard (kit)", "two screens redraw it by hand", "2 / 2", "use kit"),
 ("B6", "KioskPickerSheet", "pick one item from a list in a sheet", "3 / 2", "new"),
 ("B7", "KioskSegmentedControl", "Email / Phone switch", "1 / 1", "new"),
 ("B8", "KioskTopBar, session variant", "menu + language + logo bar", "2 / 0", "parameter"),
 ("B9", "KioskTextField(kind = Multiline)", "visit description", "1 / 1", "parameter"),
 ("B10", "KioskAutocompleteField", "company type-ahead", "1 / 1", "new"),
 ("B11", "KioskToast", "Set Location failure", "1 / 1", "new"),
 ("B12", "KioskConfirmSheet", "“Is This You?” sheets", "4 / 4", "new"),
 ("B13", "KioskClockHeader", "time and date on Location and Home", "2 / 2", "new"),
]
ov_exists = "".join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a, b in EXISTS)
ov_create = "".join(
    f'<tr><td>{b}</td><td><code>{n}</code><br><span class="small">{d}</span></td><td>{f}</td><td>{ {"new": tag("new","new"), "use kit": tag("use kit","ok"), "parameter": tag("parameter","prop")}[k] }</td></tr>'
    for b, n, d, f, k in CREATE)
page("Overview", "What exists and what could be created", f"""
<p>The kiosk already has a component kit on both tablets, drawn from the <b>Odyssey</b> Figma library (Android
<code>composeApp/…/ui/kit</code>, iPad <code>iosApp/iosApp/DesignSystem</code>). Screens are mostly built from it. Where a
screen still draws its own UI, the same piece often appears in several screens: those are the candidates for new kit components.</p>
<div class="two">
<div><h3>{KIT_C} Exists today</h3><table class="compact">{ov_exists}</table>
<p class="small">About 30 components, paired on both tablets. Part A documents their parameters.</p></div>
<div><h3>{tag("new","new")} Possible to create</h3><table class="compact"><thead><tr><th>#</th><th>Component</th><th>Files A / i</th><th></th></tr></thead>{ov_create}</table>
<p class="small">Part D has one page per candidate. The chips used on the flow pages are explained on the next page.</p></div>
</div>
""", "One page to see the whole picture before the details.")

page("Overview", "Where each flow stands", f"""
{{scorecard}}
<p class="small">Counted from the Android screen code on <code>origin/native</code>: each row of the flow pages (Part C) is one piece of
UI, classified with the chips below. iPad mirrors the same screens file by file; each flow page is followed by its iPad page, which says where it differs.</p>
<div class="note"><b>Reading it.</b> Every flow is built mostly from the Odyssey kit. What each screen still draws itself falls into a
short list of repeated patterns: the cancel modal (in every flow), result headers, summary cards, option cards and the sheets.</div>
<h3>How to read the chips</h3>
{table(['Chip','Meaning','What to do'], [
 [KIT_C,'The screen calls a kit component directly.','Nothing.'],
 [WRAP_C,'A small screen file that only feeds copy or test tags into a kit component (e.g. a banner with its text).','Nothing: this is the intended use.'],
 [NEWB('Bx'),'Hand-built UI that repeats across screens; Part D proposes the kit component.','Build Bx, then swap the screen code.'],
 [PROPB('Bx'),'A kit component exists but needs a new parameter or variant.','Extend the kit component.'],
 [SCR_C,'UI that only this screen has (welcome text, build line, facts row).','Keep in the screen.'],
 [NAT_C,'Platform view: camera, web view, PDF renderer, system menu.','Keep native; not a kit concern.'],
 [LEG_C,'Carried over from the ISN Mobile app.','Replace with the kit when the screen is touched.'],
 [DEBT,'Inconsistency to fix, not to copy into the kit.','Fix on the way.'],
], 'compact')}
""", "Odyssey kit vs hand-built, per flow.")

# ---------------------------------------------------------------- part B: bottom sheets
page("B · Bottom sheets", "Bottom sheets: every variation", f"""
<p>A bottom sheet slides up from the bottom edge over a dimmed screen. The kiosk uses two kinds: <b>picker sheets</b>
(choose one item from a list) and <b>confirmation sheets</b> (“Is This You?”: confirm a lookup result before going on).
There is no sheet component in the kit: each one below calls Material 3 <code>ModalBottomSheet</code> on Android and <code>.sheet</code> on iPad.</p>
{table(['#','Variation','Where','Android today','Kit?','Captured'], [
 ['S1','Picker: options list','Every <code>KioskDropdown</code> (country code, host company…)','<code>KioskDropdownSheet</code>', KIT_C + ' internal','✔'],
 ['S2','Picker: list with filter and Close','Location select','<code>SessionLocationPickerSheet</code> + header + row', NEWB('B6'),'✔'],
 ['S3','Picker: list with Close','SSO login, organisation','<code>SessionSsoPickerSheet</code> + header + row', NEWB('B6'),'✔'],
 ['S4','Confirm: one person (card)','Contractor gate after scan','<code>ContractorGateSheet</code> / <code>ContractorGateIdentitySheet</code>', NEWB('B12'),'✔'],
 ['S5','Confirm: several people (radio list)','ISN-ID lookup, two matches','<code>ContractorLookupMatchesSheet</code> → same identity sheet', NEWB('B12'),'✔'],
 ['S6','Confirm: scheduled visit','Register, visitor info (last name Doe)','<code>RegisterInfoMatchSheet</code> / <code>ScheduledVisitMatchSheet</code>', NEWB('B12'),'✔'],
 ['S7','Confirm: ISN contractor','Register, visitor info (Lee)','<code>RegisterInfoMatchSheet</code> / contractor match', NEWB('B12'),'✔'],
 ['S8','Confirm: existing profile','Register, visitor info (Patel)','<code>RegisterInfoMatchSheet</code> / <code>ProfileMatchSheet</code>', NEWB('B12'),'✔'],
 ['—','Searchable list, half height','None','<code>ui/components/SearchableListSheet</code>', LEG_C + ' unused','—'],
], 'compact')}
<h3>What every sheet shares</h3>
{table(['Part','Today'], [
 ['Drag handle, rounded top corners, <code>surfacePrimary</code>','Material default on all; same look on every sheet.'],
 ['Opens fully expanded','<code>skipPartiallyExpanded = true</code> on all eight. The unused legacy sheet opens half height.'],
 ['Scrim','Kit <code>scrim</code> token on S1, S4–S8. S2 and S3 keep the Material default ' + DEBT],
 ['Width','Content column width, centred on the tablet (not full width).'],
 ['Dismiss','Swipe down, scrim tap and system Back all call the same <code>onDismiss</code> as Cancel / Close.'],
], 'compact')}
""", "Eight sheets on the tablet, in two families.")

page("B · Bottom sheets", "S1–S3 · Picker sheets", f"""
<div class="row3">{crop('sheetDropdown', 459, 0, 1461, 1200, 225, 'S1 · KioskDropdownSheet (country code)')}
{crop('locationSheet', 459, 600, 1461, 1200, 225, 'S2 · Location: Close + filter')}
{crop('sheetSso', 459, 750, 1461, 1200, 225, 'S3 · SSO: Close, no filter')}</div>
{table(['','S1 Dropdown','S2 Location','S3 SSO'], [
 ['Title','Field label (“Country Code”)','“Select a Visitor Location”','“Choose your organization”'],
 ['Close action','— (swipe / scrim)','Text button “Close”','Text button “Close”'],
 ['Filter field','—','Yes: M3 <code>OutlinedTextField</code>, not <code>KioskSearchField</code> ' + DEBT,'—'],
 ['Rows','Kit option rows, selected row tinted','M3 <code>ListItem</code> (<code>SessionLocationPickerRow</code>)','M3 <code>ListItem</code> (<code>SessionSsoPickerRow</code>)'],
 ['Header file','inside the kit','<code>SessionLocationPickerSheetHeader</code>','<code>SessionSsoPickerSheetHeader</code> (same code)'],
 ['Opened from','<code>KioskDropdown</code>','<code>SessionLocationPickerField</code>: M3 field drawn to look like a dropdown ' + DEBT,'“Continue” after the work email'],
 ['iPad','System <code>Menu</code> (no sheet)','<code>.sheet</code>','<code>.sheet</code> (<code>SessionSsoPickerPresentation</code>)'],
], 'compact')}
<p><b>Why one component.</b> S2 and S3 are the same sheet twice (header + Close + list of rows), and S1 is the same idea inside
the kit. <code>KioskPickerSheet</code> (B6) covers all three: filter on or off, Close label on or off, the row look from the kit dropdown.</p>
""", "Choose one item from a list.")

page("B · Bottom sheets", "S4–S8 · Confirmation sheets: “Is This You?”", f"""
<div class="row3">{crop('contractorGate', 459, 560, 1461, 1200, 225, 'S4 · Gate: one person')}
{crop('sheetLookupMulti', 459, 560, 1461, 1200, 225, 'S5 · Lookup: two people')}
{crop('sheetMatchDoe', 459, 560, 1461, 1200, 225, 'S6 · Scheduled visit')}</div>
<div class="row2">{crop('sheetMatchLee', 459, 560, 1461, 1200, 225, 'S7 · ISN contractor')}
{crop('sheetMatchPatel', 459, 560, 1461, 1200, 225, 'S8 · Existing profile')}</div>
{table(['','Body','Buttons (Text · Text · Small)','Code'], [
 ['S4','Message, hint, <code>PersonCard</code> with photo','Cancel · Yes, Continue','<code>ContractorGateIdentitySheet</code> → <code>ContractorGateSheet</code>'],
 ['S5','Message, hint, <code>CandidateTile</code> radio list; confirm disabled until a pick','Cancel · Yes, Continue','same, from <code>ContractorLookupMatchesSheet</code>'],
 ['S6','Message, hint, <code>PersonCard</code> with visit time','Cancel · Not Me · Yes, Check Me In','<code>ScheduledVisitMatchSheet</code> → <code>RegisterInfoMatchSheet</code>'],
 ['S7','Message, hint, <code>PersonCard</code> with ISN ID','Cancel · No, Continue as New Visitor · Yes, Continue','<code>RegisterInfoModals</code> → <code>RegisterInfoMatchSheet</code>'],
 ['S8','Message, <code>PersonCard</code> name + company','Cancel · No, Continue as New Visitor · Yes, Continue','<code>ProfileMatchSheet</code> → <code>RegisterInfoMatchSheet</code>'],
], 'compact')}
<div class="note">{DEBT} <code>ContractorGateSheet</code> and <code>RegisterInfoMatchSheet</code> are the same 110 lines in two folders
(title H3, content, button row, kit scrim). Every S4–S8 variation is “title + message + hint? + one card or a radio list + 2–3 buttons”:
one <code>KioskConfirmSheet</code> (B12) with a single / multiple body covers all five.</div>
""", "Confirm a lookup result before going on.")

page("B · Bottom sheets", "The same sheets on iPad", f"""
{{igrid_sheets}}
{table(['#','Variation','iPad container','Compared with Android'], [
 ['S1','Dropdown options','System <code>Menu</code> next to the field (not captured: view state)', PLAT_C],
 ['S2','Location picker','<code>.sheet</code> (not captured: opened by <code>@State</code>, out of reach of the agent bridge)','—'],
 ['S3','SSO organisation','Centred form sheet: “Close” leading, title, inset grouped list', DIFF_C + ' bottom sheet on Android'],
 ['S4, S5','Contractor identity, one or several','Form sheet with a toolbar: Cancel · title · “Yes, Continue”; card or radio list', DIFF_C + ' buttons at the top, not the bottom'],
 ['S6–S8','Register matches','Centred card sized to content, buttons at the bottom right', SAME_C + ' content, ' + DIFF_C + ' container'],
 ['—','Cancel flow, sign-out','System alerts (red destructive action)', DIFF_C + ' KioskModal on Android'],
], 'compact')}
<div class="note"><b>What this changes for the proposal.</b> The iPad has no bottom sheets: it presents the same content as centred sheets,
and already uses two layouts for the same “Is This You?” confirmation. <code>KioskSheet</code> / <code>KioskConfirmSheet</code> should fix one
layout per tablet: Android bottom sheet, iPad centred sheet, with the buttons in the same order and place on both.</div>
""", "No bottom sheets on the iPad: centred sheets, a menu and system alerts.")

page("B · Bottom sheets", "Proposal: one sheet family in the kit", f"""
<p>Three layers, each built on the one before, so a screen only picks the level it needs:</p>
{table(['Layer','Covers','Parameters'], [
 ['<code>KioskSheet</code> ' + tag('new','new'),'Every sheet: handle, scrim, full expansion, width, dismiss','title, onDismissRequest, testTag, closeLabel?, actions slot, content slot'],
 ['<code>KioskPickerSheet&lt;T&gt;</code> (B6)','S1, S2, S3','items, itemLabel, selected?, onPick, filterPlaceholder? (null = no filter)'],
 ['<code>KioskConfirmSheet</code> (B12)','S4 to S8','message, hint?, people: one → card, several → radio list; selectedIndex, confirmLabel, onConfirm, secondaryLabel?, onSecondary, cancelLabel, onCancel'],
], 'compact')}
<h3>Native on each tablet</h3>
{table(['','Android','iPad'], [
 ['Container','M3 <code>ModalBottomSheet</code>, <code>skipPartiallyExpanded = true</code>, kit scrim','<code>.sheet</code>; confirm sheets sized to content (<code>.form.fitted</code> + detents, as RegisterInfoMatchSheet does today)'],
 ['Dropdown options','Sheet (S1)','System <code>Menu</code>: keep, it is the iPad convention'],
 ['“Open in Empower” (course)','<code>KioskModal</code> dialog','<code>.sheet</code> (<code>RequirementsCourseEmpowerSheet</code>) ' + DEBT + ' pick one'],
 ['<code>KioskModal</code> as sheet','—','<code>presentation: .sheet</code> exists: decide if it merges into <code>KioskSheet</code>'],
], 'compact')}
<div class="note"><b>Order.</b> <code>KioskSheet</code> first (no visible change: it is the shared container), then move S2/S3 to
<code>KioskPickerSheet</code>, then S4–S8 to <code>KioskConfirmSheet</code>. The legacy <code>SearchableListSheet</code> has no caller on either tablet: delete it.</div>
""", "KioskSheet → KioskPickerSheet and KioskConfirmSheet.")

# ---------------------------------------------------------------- part C: flows
NOCAP = "<i>not captured</i>"
IPAD = {
 "Session (1/2) · Sign in": ([
   ('landing', '1 · Landing'), ('ssoStep1', '2 · SSO: work email'), ('sheetSso', '3 · SSO: organisation (S3)'),
   ('accountPicker', '4 · Choose an account')], [
   ['Landing', 'Same welcome, Large + OutlinedWide buttons, build line.', SAME_C],
   ['SSO email', 'Back sits in the navigation bar; field and Continue as on Android.', SAME_C + ' ' + PLAT_C + ' chrome'],
   ['SSO organisation', 'Centred <b>form sheet</b>: “Close” at the leading edge, title in the middle, inset grouped list. Android: bottom sheet with M3 ListItem rows.', DIFF_C + ' S3'],
   ['Choose an account', 'Kit OptionCard rows with the “No kiosk access” pill, Continue under the list.', SAME_C],
  ], ""),
 "Session (2/2) · Location and Home": ([
   ('locationSelect', '5 · Location select'), ('homeReal', '7 · Home'), ('signoutDialog', '8 · Sign-out confirmation')], [
   ['Location select', 'Picker field + Set Location button; a second, disabled “Set Location” sits in the navigation bar. Clock without time zone, as on Android.', SAME_C + ' ' + PLAT_C + ' chrome'],
   ['Location picker (S2)', NOCAP + ': opened by view state (<code>@State isPickerPresented</code>), which the agent bridge cannot reach. <code>.sheet</code> in code.', '—'],
   ['Home', 'Clock with time zone, “Welcome to North Gate”, two Home tiles, Check Out. Menu icon at the leading edge, logo at the trailing edge; no “English” label.', SAME_C],
   ['Sign-out menu', 'System <code>Menu</code> from the menu icon (' + NOCAP + ', view state).', PLAT_C],
   ['Sign-out confirmation', '<b>System alert</b> “Please Confirm”: Cancel · Sign Out (red, destructive). Android: <code>KioskModal</code>.', DIFF_C],
  ], "The clocks show 24 h and “Monday, 14 December” because the simulator runs in pt-BR; Android runs in en-US. Both follow the device locale: not a parity bug."),
 "Register a new visitor (1/2)": ([
   ('register', '1 · Terms'), ('registerTypeSel', '2 · Visitor type'), ('registerPurpose', '3 · Purpose'),
   ('regFilledDoe', '4 · Visitor info'), ('sheetMatchDoe', '5 · Match: scheduled (S6)'), ('sheetMatchLee', '5 · Match: contractor (S7)'),
   ('sheetMatchPatel', '5 · Match: profile (S8)'), ('cancelModal', '6 · Cancel (system alert)')], [
   ['Terms', 'AgreementStep with the step tracker on top; “I Agree” disabled until checked.', SAME_C],
   ['Visitor type, purpose', 'Option cards with a radio, selected card tinted; “Waiver required” pill on purpose.', SAME_C + ' (B5 on both)'],
   ['Visitor info', 'Same fields and order; country code is a system <code>Menu</code>, not a sheet.', SAME_C + ' ' + PLAT_C + ' S1'],
   ['Match sheets S6–S8', '<b>Centred card</b> sized to content (<code>.form.fitted</code>), buttons at the bottom right: Cancel · Not Me / No, Continue as New Visitor · Yes. Android: bottom sheet, same buttons.', DIFF_C + ' container only'],
   ['Cancel', '<b>System alert</b> with a red destructive “Cancel …” and “Go Back”. Android: <code>KioskModal</code> (B1).', DIFF_C],
  ], "On the iPad the ✕ at the left edge is the Debug-only floating dev button; it is not part of the screen."),
 "Register a new visitor (2/2)": ([
   ('regHostList', '7 · Visit details: host list'), ('regDetailsFilled', '7 · Visit details: filled'), ('registerReview', '8 · Review & submit'),
   ('registerSuccess', '9 · Success'), ('registerSuccessFailed', '10 · Registered, not checked in')], [
   ['Visit details', 'Host search with an inline list and “Load more”, description with a character counter, date/time and location rows.', SAME_C],
   ['Review & submit', 'Two bordered label / value sections (Visit Details, Visitor Info), Submit.', SAME_C + ' (B3 on both)'],
   ['Success', 'Green check, title, message, Success banner, Done.', SAME_C + ' (B2 on both)'],
   ['Not checked in', 'Warning-toned icon and message, Done.', SAME_C],
  ], ""),
 "Check in (prescheduled or returning visitor)": ([
   ('checkInResults', '1 · Search'), ('visitReq05', '2 · Requirements'), ('checkInReview', '3 · Review'),
   ('checkInSuccess', '4 · Success'), ('cancelModal', 'Cancel (system alert)')], [
   ['Search', 'Links to Register and ISN Contractor Scan In, search field, CandidateTile list with status pills.', SAME_C],
   ['Requirements', 'PersonCard, error banner, RequirementRows; the site-requirement input (licence plate) is drawn under the rows, not in the row slot.', SAME_C + ' ' + DEBT + ' G9 on both'],
   ['Review', 'Bordered label / value card with the requirements pill.', SAME_C + ' (B3)'],
   ['Success', 'Result header and Done.', SAME_C + ' (B2)'],
   ['Cancel', 'System alert “Cancel Check In” / “Go Back”.', DIFF_C],
  ], ""),
 "Check out": ([
   ('checkOut', '1 · Search'), ('checkOutResults', '2 · Results, multi select'), ('checkOutSuccess', '3 · Success')], [
   ['Search', 'Search field and the disabled Check Out button.', SAME_C],
   ['Results', 'PersonCard rows with the checkbox outside the card, as on Android.', SAME_C],
   ['Success', 'Result header, “Thank you for visiting”, Done.', SAME_C + ' (B2)'],
  ], ""),
 "ISN contractor": ([
   ('contractorScan', '1 · Scan'), ('lookupFilled', '2 · ISN-ID lookup'), ('sheetLookupMulti', '3 · Matches (S5)'),
   ('contractorGate', '4 · Identity (S4)'), ('contractorTerms', '5 · Terms'), ('contractorQuickCheck', '6 · QuickCheck')], [
   ['Scan', 'The simulator has no camera: the preview shows “The camera is not available”. Help / No ISN-ID buttons and manual field as on Android.', PLAT_C],
   ['ISN-ID lookup', 'Email / Phone switch is the native segmented <code>Picker</code> (B7).', SAME_C + ' ' + PLAT_C],
   ['Identity sheets S4, S5', '<b>Form sheet with a toolbar</b>: Cancel at the leading edge, “Is This You?”, “Yes, Continue” at the trailing edge. Not the same container as S6–S8 on the same tablet.', DIFF_C + ' ' + DEBT],
   ['Terms, QuickCheck', 'Agreement text; QuickCheck module cards with nested rows and Complete pills.', SAME_C],
  ], "<b>For B12.</b> The iPad already shows two looks for “Is This You?”: toolbar form sheet (contractor) and centred card with bottom buttons (register). One <code>KioskConfirmSheet</code> picks one."),
 "Requirements": ([
   ('visitReq12', '1 · Requirements list'), ('acknowledgement', '2 · Acknowledgement'), ('course', '3 · Course'),
   ('customRequirements', '4 · Site requirements'), ('photoCapture', '5 · Photo'), ('scanner', '6 · Barcode scanner')], [
   ['List', 'PersonCard, error banner, rows with View Document / Add Photo.', SAME_C],
   ['Acknowledgement', 'Document list and agreement on the left, PDF on the right.', SAME_C + ' ' + PLAT_C + ' PDF'],
   ['Course', 'Preview image, facts row, consent, I agree.', SAME_C],
   ['Site requirements', 'Licence plate field and Done.', SAME_C],
   ['Photo, scanner', 'No camera in the simulator: “The camera could not be started” banner; black scanner with the permission text.', PLAT_C],
  ], ""),
}
FLOWS = []
def flow(title, lead, shots, rows, cols=3, note="", ipad=None, idiff=None, inote=""):
    FLOWS.append((title, rows))
    body = grid(shots, cols) + table(['#', 'Screen', 'Odyssey kit used', 'Built in the screen'], rows, 'compact flow') + (f'<div class="note">{note}</div>' if note else '')
    page("C · Flows", title, body, lead)
    if ipad is None and title in IPAD:
        ipad, idiff, inote = IPAD[title]
    if ipad:
        ibody = igrid(ipad, 3) + table(['Screen', 'On the iPad', 'Same as Android?'], idiff, 'compact flow ipad') + (f'<div class="note">{inote}</div>' if inote else '')
        page("C · Flows", title + " · iPad", ibody, "The same screens on the iPad simulator. Same SwiftUI kit, native chrome.")

flow("Session (1/2) · Sign in", "From the welcome screen to the chosen account.", [
 ('landing', '1 · Landing'), ('ssoStep1', '2 · SSO: work email'), ('sheetSso', '3 · SSO: organisation (S3)'),
 ('accountPicker', '4 · Choose an account')], [
 ['1', 'Landing', 'KioskButton (Large, OutlinedWide) · FullScreenLoader',
  built(('SessionLandingActions', WRAP_C, ''), ('SessionLandingWelcome, SessionLandingBuildLine', SCR_C, 'title and version line'))],
 ['2', 'SSO email', 'KioskScaffold · KioskTopBar · KioskTextField · KioskButton · FeedbackBanner',
  built(('SessionSsoEmailField, SessionSsoNoticeBanner', WRAP_C, ''))],
 ['3', 'SSO organisation', '—',
  built(('SessionSsoPickerSheet + Header + Row', NEWB('B6'), 'M3 sheet, M3 ListItem rows'))],
 ['4', 'Choose an account', 'KioskTopBar · OptionCard · FeedbackBanner · KioskButton · FullScreenLoader',
  built(('SessionAccountRow', WRAP_C, 'OptionCard + “No kiosk access” pill'), ('SessionAccountsBlockerDialog', LEG_C, 'ISN Mobile <code>AlertType</code> dialog, not KioskModal'))],
], cols=2)

flow("Session (2/2) · Location and Home", "Choosing the kiosk location, then the home screen visitors see.", [
 ('locationSelect', '5 · Location select'), ('locationSheet', '6 · Location picker (S2)'),
 ('home', '7 · Home'), ('homeMenu', '8 · Home, sign-out menu')], [
 ['5', 'Location select', 'KioskButton · FeedbackBanner · FullScreenLoader',
  built(('SessionLocationTopBar, MenuIcon, LanguageLabel', PROPB('B8'), 'M3 TopAppBar'),
        ('SessionLocationClock', NEWB('B13'), 'no time zone, Home has one ' + DEBT),
        ('SessionLocationPickerField', NEWB('B6'), 'M3 field drawn as a dropdown'),
        ('SessionLocationSnackbarHost', NEWB('B11'), 'failure toast'),
        ('SessionLocationLoadFailedBanner', WRAP_C, ''), ('SessionLocationEmptyNote, NoMatchesNote', SCR_C, ''))],
 ['6', 'Location picker', '—',
  built(('SessionLocationPickerSheet + Header + Row + FilterField', NEWB('B6'), 'filter is M3, not KioskSearchField'))],
 ['7', 'Home', 'HomeTile · KioskButton (OutlinedWide)',
  built(('SessionHomeTopBar, MenuIcon, LanguageLabel', PROPB('B8'), 'same as Location, copied'),
        ('SessionHomeClockBlock', NEWB('B13'), ''), ('SessionHomeTiles, SessionHomeActions', WRAP_C, ''),
        ('SessionHomeWelcome', SCR_C, '“Welcome to North Gate”'))],
 ['8', 'Sign-out menu', 'KioskModal (confirm)',
  built(('SessionSignoutMenuButton', NAT_C, 'M3 DropdownMenu'), ('SessionSignoutDialog', WRAP_C, ''))],
], cols=2, note="“English” in the top bar is a label with no action on Android (tapping it does nothing): see G7 in the spike.")

flow("Register a new visitor (1/2)", "Terms → visitor type → purpose → visitor info, with the three “Is This You?” results.", [
 ('register', '1 · Terms'), ('registerType', '2 · Visitor type'), ('registerPurpose', '3 · Purpose'),
 ('registerInfo', '4 · Visitor info'), ('sheetMatchDoe', '5 · Match: scheduled (S6)'), ('cancelModal', '6 · Cancel (every step)')], [
 ['1', 'Terms', 'AgreementStep · KioskCheckbox · KioskButton · KioskFlowScaffold', built(('—', KIT_C, 'fully kit'))],
 ['2', 'Visitor type', 'KioskFlowStep · KioskButton · SelectionIndicator',
  built(('RegisterTypeOptionCard', PROPB('B5'), 'redraws kit OptionCard'), ('RegisterTypeCancelDialog', NEWB('B1'), ''))],
 ['3', 'Purpose', 'KioskFlowStep · KioskButton · FeedbackBanner · SelectionIndicator',
  built(('PurposeOptionCard', PROPB('B5'), 'tag = kit pill'), ('RegisterCancelDialog', NEWB('B1'), ''))],
 ['4', 'Visitor info', 'KioskTextField · KioskDropdown (S1) · KioskButton · FeedbackBanner',
  built(('CompanyPicker', NEWB('B10'), 'type-ahead'), ('PhoneNumberTransformation', DEBT, 'KioskTextField + own mask, not KioskPhoneField'),
        ('CustomDivider', LEG_C, ''))],
 ['5', 'Match sheets', 'PersonCard · CandidateTile · KioskButton',
  built(('RegisterInfoMatchSheet, ScheduledVisit/Profile/Contractor match', NEWB('B12'), 'S6–S8'), ('RegisterInfoBodyText, SheetButtons', SCR_C, ''))],
 ['6', 'Cancel modal', 'KioskModal', built(('one per step', NEWB('B1'), '13 files per tablet'))],
])

flow("Register a new visitor (2/2)", "Visit details → review & submit → result.", [
 ('registerDetailsHost', '7 · Visit details'), ('registerReviewFull', '8 · Review & submit'),
 ('registerSuccess', '9 · Success'), ('registerSuccessFailed', '10 · Registered, not checked in')], [
 ['7', 'Visit details', 'KioskSearchField · KioskSearchList parts · CandidateTile · KioskFieldFrame · FeedbackBanner',
  built(('RegisterHostPicker', WRAP_C, 'kit search list pieces assembled in the screen'), ('RegisterDescriptionField', PROPB('B9'), 'multi-line + counter'),
        ('RegisterVisitSummary', NEWB('B3'), 'date/time + location rows'), ('RegisterCancelModal', NEWB('B1'), ''))],
 ['8', 'Review & submit', 'KioskFlowStep · KioskButton · FeedbackBanner · KioskModal',
  built(('ReviewSection, ReviewRow', NEWB('B3'), 'bordered label/value card'), ('RegisterReviewCancelModal', NEWB('B1'), ''))],
 ['9', 'Success', 'KioskScaffold · KioskTopBar · KioskButton · FeedbackBanner',
  built(('RegisterSuccessIcon', NEWB('B2'), 'Success tone'))],
 ['10', 'Not checked in', 'same', built(('RegisterSuccessIcon', NEWB('B2'), 'Warning tone: the only tone switch today'))],
], cols=2)

flow("Check in (prescheduled or returning visitor)", "Search → requirements → review → success.", [
 ('checkInResults', '1 · Search'), ('visitReq05', '2 · Requirements'), ('checkInReview', '3 · Review'),
 ('checkInSuccessSummary', '4 · Success')], [
 ['1', 'Search', 'KioskSearchList · CandidateTile · KioskButton · KioskModal',
  built(('CheckinSearchTile', WRAP_C, 'CandidateTile + status'), ('CheckinSearchHeader', WRAP_C, 'links to Register / Contractor'), ('CheckinSearchCancelDialog', NEWB('B1'), ''))],
 ['2', 'Requirements', 'PersonCard · RequirementRow · FeedbackBanner · KioskButton',
  built(('CheckinRequirementsHeader, CheckinRequirementItem, banners', WRAP_C, ''),
        ('Site requirements input', DEBT, 'drawn under the rows, not in the RequirementRow slot (G9)'), ('CheckinRequirementsCancelModal', NEWB('B1'), ''))],
 ['3', 'Review', 'FeedbackBanner · KioskButton · KioskModal',
  built(('CheckinReviewCard, Row, RowFrame, StatusRow', NEWB('B3'), 'on a hand-drawn card (B4)'), ('CheckinReviewSuspendedModal', WRAP_C, ''), ('CheckinReviewCancelModal', NEWB('B1'), ''))],
 ['4', 'Success', 'KioskScaffold · KioskTopBar · KioskButton',
  built(('CheckinSuccessIcon', NEWB('B2'), ''), ('CheckinSuccessSummary, Row', NEWB('B3'), ''))],
], cols=2)

flow("Check out", "Search → select one or more visitors → done.", [
 ('checkOut', '1 · Search'), ('checkOutResults', '2 · Results, multi select'), ('checkOutSuccess', '3 · Success')], [
 ['1', 'Search', 'KioskScaffold · KioskTopBar · KioskSearchList · KioskButton · FullScreenLoader',
  built(('CheckinCheckoutCancelDialog', NEWB('B1'), ''))],
 ['2', 'Results', 'PersonCard · KioskSearchList · KioskModal',
  built(('CheckinCheckoutTile', WRAP_C, 'PersonCard + checkbox'), ('CheckinCheckoutConfirmDialog', WRAP_C, 'KioskModal + PersonCard'), ('CheckinCheckoutNoticeBanner', WRAP_C, ''))],
 ['3', 'Success', 'KioskScaffold · KioskTopBar · KioskButton · PersonCard', built(('CheckoutSuccessIcon', NEWB('B2'), ''))],
])

flow("ISN contractor", "Scan the ISN-ID or look it up → confirm identity → terms → QuickCheck requirements.", [
 ('contractorScan', '1 · Scan'), ('isnIdLookup', '2 · ISN-ID lookup'), ('sheetLookupMulti', '3 · Matches (S5)'),
 ('contractorGate', '4 · Identity (S4)'), ('contractorTerms', '5 · Terms'), ('contractorQuickCheck', '6 · QuickCheck')], [
 ['1', 'Scan', 'KioskFlowStep · KioskButton · KioskTextField · FeedbackBanner · KioskModal',
  built(('ContractorScanCameraArea, MaxScreenBrightness', NAT_C, 'camera'), ('ManualField, StatusLine, Escapes, HelpFind/CameraSettings dialogs', WRAP_C, ''), ('ContractorScanCancelDialog', NEWB('B1'), ''))],
 ['2', 'ISN-ID lookup', 'KioskTextField · KioskDropdown · KioskButton · FeedbackBanner',
  built(('ContractorLookupModeToggle', NEWB('B7'), 'M3 segmented button'), ('ContractorLookupCancelDialog', NEWB('B1'), ''))],
 ['3–4', 'Identity sheets', 'PersonCard · CandidateTile · KioskButton',
  built(('ContractorGateSheet, IdentitySheet, LookupMatchesSheet', NEWB('B12'), 'S4, S5'))],
 ['4', 'Gate (other steps)', 'KioskTextField · KioskPhoneField · KioskDropdown · FeedbackBanner · KioskModal',
  built(('ContractorGateContactForm, NoticeStep, Person', WRAP_C, ''), ('ContractorGateBlockModal', WRAP_C, ''), ('ContractorGateCancelModal', NEWB('B1'), ''))],
 ['5', 'Terms', 'AgreementStep · KioskButton · KioskModal', built(('ContractorTermsCancelDialog', NEWB('B1'), ''))],
 ['6', 'QuickCheck', 'PersonCard · RequirementRow (with content slot) · FeedbackBanner · KioskModal',
  built(('HeaderCard, ModuleCard, LineItemRow, BannerView, NoticeView', WRAP_C, 'module card = row with nested rows'),
        ('ContactAdmin, SelfAssign, Suspended modals', WRAP_C, ''), ('QuickcheckScreenCancelModal', NEWB('B1'), ''))],
])

flow("Requirements", "The pages a visitor opens from a requirement row.", [
 ('visitReq12', '1 · Requirements list'), ('acknowledgement', '2 · Acknowledgement'), ('course', '3 · Course'),
 ('customRequirements', '4 · Site requirements'), ('photoCapture', '5 · Photo'), ('scanner', '6 · Barcode scanner')], [
 ['1', 'List', 'PersonCard · RequirementRow · FeedbackBanner', built(('see Check in, step 2', WRAP_C, ''))],
 ['2', 'Acknowledgement', 'KioskScaffold · KioskTopBar · RequirementRow · KioskCheckbox · FeedbackBanner',
  built(('DocumentList, Agreement, Header', WRAP_C, ''), ('RequirementsAcknowledgementViewer', NAT_C, 'PDF pages'), ('PdfPages', LEG_C, 'renderer'))],
 ['3', 'Course', 'KioskScaffold · KioskTopBar · KioskCheckbox · KioskModal · FeedbackBanner',
  built(('CourseWebView, PlayerScreen, ChromeClient', NAT_C, 'web view'), ('CourseFacts, PreviewImage, QrImage', SCR_C, ''),
        ('CourseEmpowerModal', DEBT, 'KioskModal here, a sheet on iPad'), ('CourseLeaveModal, Consent', WRAP_C, ''))],
 ['4', 'Site requirements', 'KioskScaffold · KioskTopBar · KioskTextField · KioskButton',
  built(('CustomRequirementInputList, InputField', WRAP_C, 'G9: belongs in the RequirementRow slot'))],
 ['5', 'Photo', 'KioskScaffold · KioskTopBar · KioskButton · KioskModal · FeedbackBanner',
  built(('CameraView, OvalGuide, Frame', NAT_C, 'camera'), ('PhotoNotice, DiscardDialog', WRAP_C, ''))],
 ['6', 'Scanner', '—', built(('ScanViewfinder, FrameOverlay, TorchToggle…', NAT_C, 'camera, M3 icon buttons'))],
])

def _scorecard():
    merged = {}
    for title, frows in FLOWS:
        merged.setdefault(title.split(" (")[0].split(" ·")[0], []).extend(frows)
    cls = [("tag wrap",), ("tag new", "tag prop"), ("tag scr", "tag nat"), ("tag leg", "tag debt")]
    rows = []
    for title, frows in merged.items():
        kit = set()
        for r in frows:
            for n in re.split(r"\s*·\s*", re.sub(r"\([^)]*\)", "", r[2])):
                n = n.strip()
                if n and n not in ("—", "same"):
                    kit.add(n.replace(" parts", ""))
        screens = len({r[0] for r in frows})
        cells = [title, str(screens), str(len(kit))]
        for c in cls:
            cells.append(str(sum(r[3].count(x) for r in frows for x in c)))
        bs = sorted({m for r in frows for m in re.findall(r"(B\d+)", r[3])}, key=lambda b: int(b[1:]))
        cells.append(" ".join(bs) or "—")
        rows.append(cells)
    head = ["Flow", "Screens", "Odyssey kit components used", "Kit wrappers in the screen", "→ new / proposed",
            "Screen only / platform", "ISN.Mobile / debt", "Candidates it needs"]
    return table(head, rows)

# ---------------------------------------------------------------- part D: candidates
page("D · Candidates", "B · Candidate components in screen code", table(
 ['#','Proposed kit component','Today (Android / iPad)','Files A / i','Gap','Value'], [
 ['B1','<code>KioskCancelFlowModal</code>','13 cancel modals, three suffixes on iPad (Alert, Modal, Dialog)','13 / 13','G1','High'],
 ['B2','<code>KioskResultHeader</code>','CheckinSuccessIcon, CheckoutSuccessIcon, RegisterSuccessIcon + title/body','3 / 3','G2','High'],
 ['B3','<code>KioskSummaryCard</code>','CheckinReviewCard, ReviewSection, CheckinSuccessSummary, RegisterVisitSummary','4 / 4','G3','High'],
 ['B4','<code>KioskCard</code> (surface)','Same box redrawn in B3 and in option cards','≥ 6 / kit','G4','Medium'],
 ['B5','Kit <code>OptionCard</code> (no new component)','RegisterTypeOptionCard, PurposeOptionCard','2 / 2','DG1','High'],
 ['B6','<code>KioskPickerSheet</code>','SessionLocationPickerSheet, SessionSsoPickerSheet, KioskDropdownSheet','3 / 2','G5, DG15','High'],
 ['B7','<code>KioskSegmentedControl</code>','ContractorLookupModeToggle','1 / 1','DG17','Low'],
 ['B8','<code>KioskTopBar</code> session variant','SessionHomeTopBar, SessionLocationTopBar','2 / 0','DG11','Medium'],
 ['B9','<code>KioskTextField(kind = Multiline)</code>','RegisterDescriptionField','1 / 1','T9','Medium'],
 ['B10','<code>KioskAutocompleteField</code>','CompanyPicker','1 / 1','T10','Low'],
 ['B11','<code>KioskToast</code>','SessionLocationSnackbarHost / SessionLocationFailureToast (ISN.Mobile)','1 / 1','DG10','Medium'],
 ['B12','<code>KioskConfirmSheet</code>','ContractorGateSheet, RegisterInfoMatchSheet (+ 4 bodies)','4 / 4','G6','High'],
 ['B13','<code>KioskClockHeader</code>','SessionHomeClockBlock, SessionLocationClock (iPad: …ClockView)','2 / 2','—','Low'],
]) + """
<p class="small">Files counted on <code>origin/native</code>. “Value” weighs reuse count against the risk of the change: a
component used once is still worth promoting only when Figma draws it as a library component.</p>
<div class="note"><b>How to read the next pages.</b> Each page shows the component as it renders today on the Android tablet,
where it is repeated, and the parameters the kit version would take. Names follow the kit’s existing
<code>Kiosk*</code> prefix. Nothing here is built: the pages size WI-1 and its follow-ups.</div>
""", "Thirteen pieces of UI that are built inside screens today.")

page("D · Candidates", "B1 · KioskCancelFlowModal " + NEW, f"""
{crop('cancelModal', 0, 0, 1920, 1200, 520, 'Check-in review → Cancel. Same layout in every flow.')}
{table(['Android file','iPad file'], [
 ['CheckinSearchCancelDialog','CheckinSearchCancelAlert'],['CheckinRequirementsCancelModal','CheckinRequirementsCancelAlert'],
 ['CheckinReviewCancelModal','CheckinReviewCancelModal'],['CheckinCheckoutCancelDialog','CheckinCheckoutCancelAlert'],
 ['RegisterTypeCancelDialog','RegisterTypeCancelDialog'],['RegisterCancelDialog (purpose)','RegisterPurposeCancelDialog'],
 ['RegisterCancelModal (details)','RegisterCancelModal'],['RegisterReviewCancelModal','RegisterReviewCancelModal'],
 ['ContractorScanCancelDialog','ContractorScanCancelAlert'],['ContractorLookupCancelDialog','ContractorLookupCancelAlert'],
 ['ContractorGateCancelModal','ContractorGateCancelAlert'],['ContractorTermsCancelDialog','ContractorTermsCancelAlert'],
 ['QuickcheckScreenCancelModal','QuickcheckScreenCancelAlert'],
], 'compact two')}
{table(['Parameter','Type','Default','Notes'], [
 ['<code>flow</code>','KioskFlow','—','CheckIn · CheckOut · Register · Contractor · QuickCheck. Picks title, body and confirm label from the kit’s own strings (today each modal carries its own keys).'],
 ['<code>onConfirm</code>','() → Unit','—','Leaves the flow (back to Home).'],
 ['<code>onDismiss</code>','() → Unit','—','“Go Back”, ✕, back gesture.'],
 ['<code>testTag</code>','String','—','—'],
], 'compact')}
<div class="note">{DEBT} Three names for one thing on iPad (Alert / Modal / Dialog), two on Android. Rename on the move, not before.</div>
""", "The same “are you sure?” built 26 times.")

page("D · Candidates", "B2 · KioskResultHeader " + NEW, f"""
<div class="row3">{crop('checkInSuccess', 491, 380, 1429, 900, 225, 'Check-in success')}
{crop('registerSuccess', 470, 300, 1450, 900, 225, 'Registration success')}
{crop('checkOutSuccess', 470, 330, 1450, 900, 225, 'Check-out success')}</div>
<p>Three icon components with the same body (<code>tone.bannerIcon</code>, tinted <code>tone.colors.accent</code>, one size),
each followed by the same title + body text block, written again in every success screen.</p>
{table(['Parameter','Type','Default','Notes'], [
 ['<code>title</code>','String','—','h2.'],
 ['<code>message</code>','String?','null','Body, centred.'],
 ['<code>tone</code>','KioskTone','Success','Register already passes a tone (Warning when the host was not notified).'],
 ['<code>testTag</code>','String','—','Icon gets <code>"$testTag.icon"</code>.'],
 ['content','slot','empty','Banner or summary card under the text (Registration success shows a banner).'],
], 'compact')}
<p>Replaces CheckinSuccessIcon, CheckoutSuccessIcon and RegisterSuccessIcon on both tablets.</p>
""", "Success and result screens.")

page("D · Candidates", "B3 · KioskSummaryCard " + NEW, f"""
{crop('checkInReview', 459, 384, 1461, 768, 520, 'CheckinReviewCard: label / value rows and a status pill')}
{table(['Today','Where','Shape'], [
 ['CheckinReviewCard','Check-in review','title?, rows slot'],
 ['ReviewSection','Register review','title, fields: List&lt;ReviewField&gt;'],
 ['CheckinSuccessSummary','Check-in success','details object'],
 ['RegisterVisitSummary','Register details','visitTime, locationName (no border)'],
], 'compact')}
{table(['Parameter','Type','Default','Notes'], [
 ['<code>rows</code>','List&lt;KioskSummaryRow&gt;','—','<code>KioskSummaryRow(label, value: String | pill: StatusPill, testTag)</code>. Empty values are skipped.'],
 ['<code>title</code>','String?','null','Section heading inside the card.'],
 ['<code>bordered</code>','Boolean','true','false covers RegisterVisitSummary.'],
 ['<code>testTag</code>','String','—','—'],
], 'compact')}
<p class="small">Label column width and row spacing come from the kit, so the four screens stop drifting from each other.</p>
""", "Label/value blocks on review and success screens.")

page("D · Candidates", "B4 · KioskCard surface " + NEW, f"""
<div class="row2">{crop('registerType', 459, 437, 1461, 789, 340, 'RegisterTypeOptionCard')}
{crop('checkInReview', 459, 384, 1461, 768, 340, 'CheckinReviewCard')}</div>
<p>The same box, written out each time:</p>
<pre>.background(KioskTheme.colors.surfacePrimary, KioskTheme.shapes.control)
.border(KioskTheme.dimens.hairline, KioskTheme.colors.bordersDefault, shape)
.padding(KioskTheme.spacing.md)</pre>
{table(['Parameter','Type','Default','Notes'], [
 ['<code>selected</code>','Boolean','false','<code>bordersFocus</code> + <code>surfaceSelected</code>, as in option cards.'],
 ['<code>onClick</code>','(() → Unit)?','null','Non-null makes it a button with the kit ripple and min touch target.'],
 ['<code>padding</code>','KioskSpacing','md','—'],
 ['<code>testTag</code>','String','—','—'],
 ['content','slot','—','—'],
], 'compact')}
<p>iPad already has a card surface in <code>DesignSystem/Components</code>; Android is the side that lacks it (G4). This is the base
B3 and the option cards build on, so it goes first.</p>
""", "The base box that B3 and B5 repeat.")

page("D · Candidates", "B5 · Option cards → kit OptionCard " + KEEP, f"""
<div class="row2">{crop('registerType', 459, 437, 1461, 789, 340, 'RegisterTypeOptionCard (screen code)')}
{crop('registerPurpose', 459, 437, 1461, 843, 340, 'PurposeOptionCard (screen code)')}</div>
{table(['Screen component','Parameters','Kit OptionCard equivalent'], [
 ['RegisterTypeOptionCard','title, selected, onClick, testTag, description?','title, selected, onSelect, testTag, description'],
 ['PurposeOptionCard','title, selected, onClick, testTag, description?, tag: String?','… + <code>pill = OptionCardPill(tag, Warning)</code>'],
], 'compact')}
<p>No new component: both screens can call the kit <code>OptionCard</code> today. The only API gap is the purpose
“Waiver required” tag, which the kit models as a toned pill.</p>
<div class="note">{DEBT} Rename <code>onClick</code> → <code>onSelect</code> on the way, to match the kit.</div>
""", "Two screens rebuild a component the kit already has.")

page("D · Candidates", "B6 · KioskPickerSheet " + NEW, f"""
{crop('locationSheet', 459, 693, 1461, 1200, 460, 'SessionLocationPickerSheet: title, Close, filter, list')}
{table(['Today','Items','Filter'], [
 ['SessionLocationPickerSheet','locations','yes'],['SessionSsoPickerSheet','SSO connections','no'],['KioskDropdownSheet (kit, internal)','dropdown options','no'],
], 'compact')}
{table(['Parameter','Type','Default','Notes'], [
 ['<code>title</code>','String','—','—'],
 ['<code>items</code>','List&lt;T&gt;','—','—'],
 ['<code>itemLabel</code>','(T) → String','—','—'],
 ['<code>selected</code>','T?','null','Check mark on the row.'],
 ['<code>onPick</code>','(T) → Unit','—','Closes the sheet.'],
 ['<code>onDismiss</code>','() → Unit','—','—'],
 ['<code>filterPlaceholder</code>','String?','null','Non-null shows the filter field.'],
 ['<code>testTag</code>','String','—','—'],
], 'compact')}
<p>Built on <code>KioskSheet</code> (Part B). <code>KioskDropdown</code> then opens it instead of its own internal sheet, and the
Location field becomes a real <code>KioskDropdown</code> instead of an M3 field drawn to look like one. All three picker
variations (S1–S3) are compared on the Part B pages.</p>
""", "Pick one item from a list, in a sheet.")

page("D · Candidates", "B7 · KioskSegmentedControl " + NEW, f"""
{crop('isnIdLookup', 459, 495, 1461, 600, 600, 'ContractorLookupModeToggle: M3 SegmentedButton with kit colours')}
{table(['Parameter','Type','Default','Notes'], [
 ['<code>options</code>','List&lt;T&gt;','—','2–3 options.'],
 ['<code>selected</code>','T','—','—'],
 ['<code>onSelect</code>','(T) → Unit','—','—'],
 ['<code>optionLabel</code>','(T) → String','—','—'],
 ['<code>enabled</code>','Boolean','true','—'],
 ['<code>testTag</code>','String','—','Each segment gets <code>"$testTag.$index"</code>.'],
], 'compact')}
<p>Native control on each side: M3 <code>SingleChoiceSegmentedButtonRow</code> on Android, <code>Picker(.segmented)</code> on iPad,
coloured with <code>surfaceSelected</code> / <code>bordersDefault</code>. Used once today; promote it only if Figma draws a second use.</p>
""", "Two-way switch on ISN-ID lookup.")

page("D · Candidates", "B8 · Session top bar → KioskTopBar " + PROP, f"""
{crop('home', 0, 53, 1920, 160, 700, 'SessionHomeTopBar: menu, language, logo')}
{crop('locationSelect', 0, 53, 1920, 160, 700, 'SessionLocationTopBar: menu (can be disabled), language, logo')}
{crop('registerPurpose', 0, 53, 1920, 160, 700, 'KioskTopBar in a flow, for comparison')}
<p>Both session bars are Material 3 <code>TopAppBar</code>s with a sign-out menu as the navigation icon. <code>KioskTopBar</code> already
takes a menu and a language, so the two can become calls to it. iPad uses the navigation bar and needs nothing.</p>
{table(['Parameter on KioskTopBar','Type','Default','Notes'], [
 ['<code>navigation</code>','Back · Menu · None','None','Menu carries <code>menuEnabled</code> and <code>onSignOut</code>.'],
 ['<code>title</code>','String?','null','Empty on Home.'],
 ['<code>showLanguage</code>','Boolean','true','—'],
 ['<code>onCancel</code>','(() → Unit)?','null','Flows only.'],
 ['<code>showLogo</code>','Boolean','true','Flows hide it when Cancel is shown.'],
], 'compact')}
""", "Two Android-only bars that the kit bar can absorb.")

page("D · Candidates", "B9 · Multiline text field " + PROP, f"""
{crop('registerDetails2', 474, 560, 1446, 790, 560, 'RegisterDescriptionField: label, multi-line box, character counter')}
<p>Built on the kit’s internal <code>KioskFieldFrame</code>, so the label and border already match. Only the line count and the counter are extra.</p>
{table(['Parameter','Type','Default','Notes'], [
 ['<code>kind</code>','… · Multiline','Text','On <code>KioskTextField</code> (page 4).'],
 ['<code>minLines</code>','Int','3','Multiline only.'],
 ['<code>maxLength</code>','Int?','null','Hard cap (5000 here).'],
 ['<code>showCounter</code>','Boolean','false','“Character count (n/max)”.'],
], 'compact')}
<div class="note">The 5000 limit is one of the known contract/mock/app drifts in <code>sources-of-truth.md</code>; fix the number before it moves into the kit.</div>
""", "Visit description.")

page("D · Candidates", "B10 · KioskAutocompleteField " + NEW, f"""
{crop('registerInfo', 459, 395, 1461, 512, 560, 'CompanyPicker: empty')}
{crop('companyPicker2', 459, 400, 1461, 530, 560, 'CompanyPicker: typed, before suggestions')}
<div class="drawn"><div class="dd-field">Acme<span>✕</span></div><div class="dd-list"><div>Acme Refining</div><div>Acme Deliveries</div><div class="muted">Not listed? Keep typing to use “Acme”</div></div><figcaption>Drawn: suggestion list (the mock returned none for “ac”)</figcaption></div>
{table(['Parameter','Type','Default','Notes'], [
 ['<code>query / onQueryChange</code>','String','—','—'],
 ['<code>suggestions</code>','List&lt;T&gt;','—','—'],
 ['<code>suggestionLabel</code>','(T) → String','—','—'],
 ['<code>status</code>','Idle · Loading · Empty · Error','Idle','Today <code>CompanySearchStatus</code>.'],
 ['<code>onSuggestionTap</code>','(T) → Unit','—','—'],
 ['<code>label, required, errorText, enabled, testTag</code>','','','As in text fields.'],
], 'compact')}
""", "Type-ahead company field.")

page("D · Candidates", "B11 · KioskToast " + NEW, f"""
<div class="drawn"><div class="toast dark">The location could not be set. Please try again.<b>Try Again</b><span>✕</span></div>
<figcaption>Drawn from SessionLocationSnackbarHost (Android): M3 Snackbar, <code>textBasePrimary</code> fill, <code>feedbackActionSubtle</code> action</figcaption></div>
<div class="drawn"><div class="toast err"><i>!</i>The location could not be set. Please try again.<b>Try Again</b><span>✕</span></div>
<figcaption>Drawn from SessionLocationFailureToast (iPad): <code>IsnToast</code> from ISN.Mobile, style <code>.error</code>, 5 s dwell</figcaption></div>
<p>Only the Set Location failure uses a toast today, and the two tablets render it differently: dark snackbar on
Android, error-toned toast on iPad. A failure is only captured by forcing the Set Location request to fail, so both are drawn from code.</p>
{table(['Parameter','Type','Default','Notes'], [
 ['<code>message</code>','String','—','—'],
 ['<code>tone</code>','KioskTone','Neutral','Error for failures; picks icon and colours on both tablets.'],
 ['<code>actionLabel / onAction</code>','String? / (() → Unit)?','null','“Try Again”.'],
 ['<code>dismissible</code>','Boolean','true','✕.'],
 ['<code>duration</code>','Short · Long · Indefinite','Short','iPad hard-codes 5 s: “not in the design”.'],
], 'compact')}
<div class="note"><b>Decide first.</b> Android follows Material, iPad follows ISN.Mobile. Pick which one is the reference before building.</div>
""", "Transient message, two looks today.")


page("D · Candidates", "B12 · KioskConfirmSheet " + NEW, f"""
<div class="row3">{crop('contractorGate', 459, 560, 1461, 1200, 225, 'One person: card')}
{crop('sheetLookupMulti', 459, 560, 1461, 1200, 225, 'Several: radio list')}
{crop('sheetMatchLee', 459, 560, 1461, 1200, 225, 'Three buttons')}</div>
<p>The “Is This You?” sheet: five variations (S4–S8, Part B) over two identical wrappers,
<code>ContractorGateSheet</code> and <code>RegisterInfoMatchSheet</code>.</p>
{table(['Parameter','Type','Default','Notes'], [
 ['<code>title</code>','String','—','“Is This You?”'],
 ['<code>message / hint</code>','String / String?','— / null','Hint is the secondary line (“If this is not you…”).'],
 ['<code>people</code>','List&lt;KioskPersonSummary&gt;','—','One → <code>PersonCard</code>, already picked. Several → <code>CandidateTile</code> radio list.'],
 ['<code>selectedIndex / onSelect</code>','Int? / (Int) → Unit','null','Confirm stays disabled until a pick (several only).'],
 ['<code>confirmLabel / onConfirm</code>','String / () → Unit','—','Small filled button.'],
 ['<code>secondaryLabel / onSecondary</code>','String? / (() → Unit)?','null','“Not Me”, “No, Continue as New Visitor”.'],
 ['<code>cancelLabel / onCancel</code>','String / () → Unit','—','Also swipe, scrim tap, Back.'],
 ['<code>testTag</code>','String','—','Rows keep <code>&lt;testTag&gt;.profile&lt;index&gt;</code>.'],
], 'compact')}
<div class="row2">{crop('i:sheetLookupMulti', *ISHEET, w=200, caption='iPad S5: toolbar form sheet')}
{crop('i:sheetMatchLee', *ISHEET, w=200, caption='iPad S7: centred card, bottom buttons')}</div>
<p>Built on <code>KioskSheet</code>. The iPad already shows two layouts for this sheet (above): pick the centred card with bottom buttons, which
keeps the button order of Android, and move the contractor sheets to it.</p>
""", "One sheet for every lookup result.")

page("D · Candidates", "B13 · KioskClockHeader " + NEW, f"""
{crop('home', 0, 180, 900, 360, 500, 'Home: time · time zone, date')}
{crop('locationSelect', 0, 180, 900, 360, 500, 'Location select: time, date (no time zone)')}
<p>Each tablet draws the same clock block twice, at the top left of the two session screens: Android
<code>SessionHomeClockBlock</code> (98 lines) and <code>SessionLocationClock</code> (48 lines), iPad <code>SessionHomeClockView</code> and
<code>SessionLocationClockView</code>. On Android they already disagree: only Home shows the time zone.</p>
{table(['Parameter','Type','Default','Notes'], [
 ['<code>timeZone</code>','TimeZone','location’s','Shown after the time (“5:49 AM · CST”).'],
 ['<code>showTimeZone</code>','Boolean','true','Decide with design whether Location shows it ' + DEBT],
 ['<code>testTag</code>','String','—','—'],
], 'compact')}
<div class="row2">{crop('i:homeReal', 0, 250, 760, 470, 300, 'iPad Home (pt-BR simulator)')}
{crop('i:locationSelect', 0, 250, 760, 470, 300, 'iPad Location select')}</div>
<p>Small, but it sits on the two screens every kiosk shows all day. Low priority; worth doing together with B8 (the session top bar).
The iPad shows the same split (time zone on Home only). Its 24 h clock comes from the simulator’s pt-BR locale, not from the code.</p>
""", "Time and date on the session screens.")

page("Discussion", "For discussion and next steps", """
<ol class="disc">
<li><b>Order.</b> B4 card surface → B3 summary card and B5 option cards → B1 cancel modal and B2 result header →
KioskSheet → B6 picker sheet and B12 confirm sheet → B8 top bar and B13 clock → B9/B10 fields → B11 toast → B7 segmented control.</li>
<li><b>iPad containers</b> (Part B, iPad page): no bottom sheets on the iPad; the “Is This You?” confirmation has two layouts there,
and every cancel / sign-out confirmation is a system alert while Android uses <code>KioskModal</code>. Decide per tablet once, in <code>KioskSheet</code> and B1.</li>
<li><b>Sheets</b> (Part B): S2/S3 use the Material scrim, not the kit one; the location filter is not <code>KioskSearchField</code>; the course
“Open in Empower” is a dialog on Android and a sheet on iPad. Fix while moving to <code>KioskSheet</code>.</li>
<li><b>iPad parameter gaps</b> (<code>required</code>, <code>enabled</code> on fields, dropdown and back) are fixed
in the same change that touches each component, not as a separate sweep.</li>
<li><b>Button split</b> (page 3) keeps the old variant names as presets: zero call-site change in the first step.</li>
<li><b>Toast reference</b> (B11): Material snackbar or ISN.Mobile toast. Product or design decision.</li>
<li><b>Single-use candidates</b> (B7, B10) only enter the kit if Figma Kiosk 2.0 draws them as library components.</li>
<li><b>Naming debt</b>: Alert / Modal / Dialog for the same cancel modal; <code>onClick</code> vs <code>onSelect</code>.</li>
<li><b>Unused chrome tokens</b> (7 dimens, <code>shadowActionBar</code>): delete or wire, decided in step 1.6 of the spike.</li>
</ol>
<h3>How these screenshots were taken</h3>
<p class="small">Android emulator <i>Resizable_Experimental</i>, 1920×1200 landscape, density 240, app last installed 2026-12-08.
Screens opened with <code>adb shell am start -a android.intent.action.VIEW -d "isnkiosk://open?target=&lt;target&gt;"</code>,
data from a local Mockoon CLI (<code>mockoon-configs/kiosk/vms-kiosk.json</code>, port 3002). Interactive states (sheet, cancel modal,
check-out results, every bottom sheet, the register flow to Review) reached with <code>adb shell input</code> and
uiautomator, using the Mockoon levers (last name Doe / Lee / Patel, lookup <code>Twin</code>, visits <code>…0005</code> and <code>…0012</code>). Captured with <code>screencap -d &lt;display&gt;</code>. Crops are CSS-only;
pixels are not edited.
iPad (A16) simulator, iOS 27.2, 2360×1640 landscape, Debug build, locale pt-BR: screens opened with the <code>KIOSK_OPEN_TARGET</code> launch environment
(<code>xcrun simctl launch</code>), interactive states driven through <code>scripts/agent_bridge.py</code> against the same Mockoon. Not captured on the iPad:
the location picker, the sign-out menu and the dropdown menu, which open from view state the bridge cannot reach. The simulator has no camera.
B10 suggestions and B11 toasts are drawn from code.
Per-screen component lists (Part C) come from each screen folder’s imports on <code>origin/native</code>.</p>
""")

# ---------------------------------------------------------------- render
CSS = """
@page { size: A4 portrait; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font: 11.5px/1.45 -apple-system, 'Helvetica Neue', Arial, sans-serif; color: #0B0F14; }
.pg { width: 210mm; height: 296.5mm; padding: 14mm 14mm 12mm; position: relative; page-break-after: always; overflow: hidden; }
.hd { display: flex; justify-content: space-between; font-size: 9.5px; color: #48505B; text-transform: uppercase; letter-spacing: .08em;
      border-bottom: 2px solid #2355E7; padding-bottom: 5px; margin-bottom: 12px; }
h2 { font-size: 22px; margin: 0 0 2px; } .lead { color: #48505B; margin: 0 0 12px; font-size: 12.5px; }
h3 { font-size: 13px; margin: 14px 0 6px; }
code { font: 10.5px/1.3 Menlo, monospace; background: #F0F3FA; padding: 0 3px; border-radius: 3px; }
pre { font: 10px/1.4 Menlo, monospace; background: #F5F5F5; padding: 8px; border-radius: 4px; margin: 6px 0; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 10.5px; }
th { text-align: left; background: #F0F3FA; color: #2355E7; font-weight: 600; padding: 5px 6px; border-bottom: 1px solid #CACBCE; }
td { padding: 4px 6px; border-bottom: 1px solid #E6E7E9; vertical-align: top; }
table.compact td, table.compact th { padding: 3px 5px; font-size: 10px; }
table.two td { width: 50%; }
figure { margin: 6px auto 8px; text-align: center; } .shot { margin: 0 auto; border: 1px solid #CACBCE; border-radius: 4px; }
figcaption { font-size: 9.5px; color: #48505B; margin-top: 3px; }
.row2, .row3 { display: flex; gap: 12px; justify-content: center; align-items: flex-start; }
.note { background: #FFF7ED; border-left: 3px solid #B45309; padding: 7px 10px; margin: 10px 0; font-size: 10.5px; }
.small { font-size: 10px; color: #48505B; }
.tag { display: inline-block; font-size: 9px; font-weight: 700; padding: 1px 6px; border-radius: 9px; vertical-align: middle; text-transform: uppercase; letter-spacing: .04em; }
.tag.ok { background: #ECF8F1; color: #008437; } .tag.prop { background: #F0F3FA; color: #2355E7; }
.tag.new { background: #F7F0FE; color: #7F30D9; } .tag.debt { background: #FFF7ED; color: #B45309; }
.tag.wrap { background: #E8F6F3; color: #0E7C66; } .tag.scr { background: #F5F5F5; color: #48505B; }
.tag.nat { background: #EEF0F3; color: #2E3A48; border: 1px solid #CACBCE; } .tag.leg { background: #F3EDE6; color: #7A5230; }
.grid { display: grid; gap: 6px 10px; justify-content: center; margin-bottom: 4px; } .grid.g2 { grid-template-columns: repeat(2, 340px); }
.grid.g3 { grid-template-columns: repeat(3, 222px); } .grid.g4 { grid-template-columns: repeat(4, 165px); }
.grid figure { margin: 2px 0; } .two { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; } .two table td { font-size: 9.5px; }
table.flow td { font-size: 9.5px; line-height: 1.35; } table.flow td:nth-child(1) { width: 22px; } table.flow td:nth-child(2) { width: 90px; font-weight: 600; }
table.flow td:nth-child(3) { width: 180px; color: #48505B; }
table.ipad td:nth-child(1) { width: 120px; font-weight: 600; } table.ipad td:nth-child(2) { width: auto; font-weight: 400; color: #0B0F14; }
table.ipad td:nth-child(3) { width: 150px; color: #48505B; }
.swatches { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 8px 0 10px; }
.sw { border: 1px solid #E6E7E9; border-radius: 6px; padding: 8px; display: grid; grid-template-columns: 26px 26px 1fr; gap: 2px 6px; align-items: center; }
.sw .chip { width: 26px; height: 26px; border-radius: 4px; grid-row: span 3; } .sw b { grid-column: 3; } .sw span { grid-column: 3; font-size: 9.5px; color: #48505B; }
.cover { width: 210mm; height: 296.5mm; padding: 22mm 18mm; page-break-after: always; overflow: hidden; }
.cover .eyebrow { color: #2355E7; font-weight: 700; text-transform: uppercase; letter-spacing: .1em; font-size: 11px; }
.cover h1 { font-size: 34px; line-height: 1.15; margin: 8px 0 10px; } .cover .sub { font-size: 14px; color: #48505B; max-width: 150mm; }
.meta td:first-child { width: 22mm; color: #48505B; font-weight: 600; } .legend { margin-top: 10px; font-size: 10.5px; }
.ft { position: absolute; bottom: 7mm; left: 14mm; right: 14mm; font-size: 9px; color: #9A9DA3; display: flex; justify-content: space-between; }
.drawn { margin: 8px auto 10px; width: 520px; text-align: center; }
.dd-field { border: 1px solid #2355E7; border-radius: 4px; padding: 8px 10px; text-align: left; display: flex; justify-content: space-between; font-size: 12px; }
.dd-list { border: 1px solid #CACBCE; border-top: 0; border-radius: 0 0 4px 4px; text-align: left; font-size: 12px; box-shadow: 0 2px 6px rgba(0,0,0,.08); }
.dd-list div { padding: 8px 10px; border-top: 1px solid #F0F0F0; } .dd-list .muted { color: #48505B; font-size: 11px; }
.toast { display: flex; align-items: center; gap: 12px; padding: 12px 14px; border-radius: 4px; font-size: 12px; text-align: left; }
.toast b { margin-left: auto; } .toast span { opacity: .8; }
.toast.dark { background: #0B0F14; color: #fff; } .toast.dark b { color: #F0F3FA; }
.toast.err { background: #FDF2F2; border: 1px solid #ED0707; color: #0B0F14; } .toast.err b { color: #2355E7; }
.toast.err i { font-style: normal; background: #ED0707; color: #fff; border-radius: 50%; width: 18px; height: 18px; display: inline-flex; align-items: center; justify-content: center; font-weight: 700; }
ol.disc li { margin-bottom: 7px; }
"""

def render():
    out = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Kiosk kit parameters</title><style>{CSS}</style></head><body>", COVER]
    order = ["Overview", "A · Odyssey kit", "B · Bottom sheets", "C · Flows", "D · Candidates", "Discussion"]
    ordered = sorted(pages, key=lambda p: order.index(p[0]))
    total = len(ordered)
    for i, (section, title, lead, body) in enumerate(ordered, 1):
        body = (body.replace("{scorecard}", _scorecard())
                .replace("{igrid_kit}", igrid([('kit_buttons','Buttons'), ('kit_textFields','Text fields'), ('kit_dropdown','Dropdown, agreement'),
                    ('kit_candidateTile','Candidate tiles'), ('kit_optionCard','Option cards, person card'), ('kit_requirementRow','Requirement rows, modal'),
                    ('kit_banner','Feedback banners'), ('kit_stepTracker','Step tracker, banners'), ('kit_homeTile','Home tiles')], 3, IKIT, 200))
                .replace("{igrid_sheets}", igrid([('sheetSso','S3 · SSO'), ('sheetLookupMulti','S5 · Lookup, two people'), ('contractorGate','S4 · Identity, one person'),
                    ('sheetMatchDoe','S6 · Scheduled visit'), ('sheetMatchLee','S7 · ISN contractor'), ('sheetMatchPatel','S8 · Existing profile'),
                    ('cancelModal','Cancel flow (alert)'), ('signoutDialog','Sign out (alert)')], 4, ISHEET)))
        out.append(f"""<section class="pg"><div class="hd"><span>CheckPoint kiosk · UI kit</span><span>{section}</span></div>
<h2>{title}</h2>{'<p class="lead">'+lead+'</p>' if lead else ''}{body}
<div class="ft"><span>Spike 430058 · origin/native b3b9fcaa · Android + iPad captures 2026-12-14 · Odyssey = existing kiosk kit</span><span>{i} / {total}</span></div></section>""")
    out.append("</body></html>")
    return "\n".join(out)

if __name__ == "__main__":
    with open(os.path.join(HERE, "kit-parameters.html"), "w") as f:
        f.write(render())
    print("pages:", len(pages) + 1)
