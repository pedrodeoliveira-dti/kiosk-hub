#!/usr/bin/env python3
"""Generate one translation workbook PER FEATURE from the native app's real string files. Standard library only.

Reads (via `git show <ref>:<path>`, never checking anything out) the Android XML strings and the iOS String
Catalogs of VMS.Kiosk.Mobile, joins them by key (then by identical text) and writes into docs/translations/:

  <feature>.xlsx   one file per feature, named like docs/product/features/<feature>.md: sheet "Strings" (Screen, ID, English,
                   Context, Placeholders, one column per language, Rev, Android key, iOS key, Parity) and a sheet
                   "How to translate", so the file can be sent to a translator on its own
  _overview.xlsx   coverage per feature and language, Parity findings, Left out (ISN.Mobile leftovers, not translated)

  python3 -I .claude/skills/kiosk-translation/scripts/strings_tables.py            write the files whose content changed
  python3 -I .claude/skills/kiosk-translation/scripts/strings_tables.py --check    write nothing; exit 1 if a file is stale, orphaned or a string file is unmapped
  python3 -I .claude/skills/kiosk-translation/scripts/strings_tables.py --ref origin/native --langs es,fr,pt

Mapping of files to features: .claude/skills/kiosk-translation/string-features.json.

What translators type is never lost on regeneration (rows are matched by feature + Screen + ID, also after the
workbook was saved by Excel or LibreOffice). When the English changes (Rev differs) an existing translation is kept
but prefixed with "⚠️ outdated:" until a translator confirms it. If the app already ships a translation
(values-<lang>/ or an .xcstrings localization) an empty cell is filled from it. A file is rewritten only when its
content would change, so formatting a translator added survives a no-op run.
"""
import argparse, collections, hashlib, json, os, re, subprocess, sys, zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape as xml_escape

def _find_hub(start):
    d = start
    while d != os.path.dirname(d):
        if os.path.isfile(os.path.join(d, "workspace.config.json")):
            return d
        d = os.path.dirname(d)
    sys.exit("workspace.config.json not found above " + start)


SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HUB = _find_hub(SKILL_DIR)
CONFIG = os.path.join(SKILL_DIR, "string-features.json")
OUT_DIR = os.path.join(HUB, "docs", "translations")
OUTDATED = "⚠️ outdated: "


# ---------- git ----------

class Repo:
    def __init__(self, path, ref):
        self.path, self.ref = path, ref

    def show(self, rel):
        r = subprocess.run(["git", "-C", self.path, "show", f"{self.ref}:{rel}"], capture_output=True)
        return r.stdout if r.returncode == 0 else None

    def ls(self, rel):
        r = subprocess.run(["git", "-C", self.path, "ls-tree", "--name-only", self.ref, rel.rstrip("/") + "/"],
                           capture_output=True, text=True)
        return [os.path.basename(x) for x in r.stdout.split("\n") if x] if r.returncode == 0 else []

    def sha(self):
        r = subprocess.run(["git", "-C", self.path, "rev-parse", "--short", self.ref], capture_output=True, text=True)
        return r.stdout.strip() or "unknown"


# ---------- parsing ----------

ANDROID_ESC = re.compile(r"\\(u[0-9a-fA-F]{4}|.)")
ANDROID_MAP = {"n": "\n", "t": "\t", "'": "'", '"': '"', "@": "@", "?": "?", "\\": "\\"}


def android_unescape(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return ANDROID_ESC.sub(lambda m: chr(int(m.group(1)[1:], 16)) if m.group(1)[0] == "u" and len(m.group(1)) == 5
                           else ANDROID_MAP.get(m.group(1), m.group(1)), s)


def parse_android(data):
    out = {}
    if not data:
        return out
    for el in ET.fromstring(data):
        name = el.get("name")
        if not name:
            continue
        translatable = el.get("translatable", "true") != "false"
        if el.tag == "string":
            forms = {"": android_unescape("".join(el.itertext()))}
        elif el.tag == "plurals":
            forms = {i.get("quantity"): android_unescape("".join(i.itertext())) for i in el.findall("item")}
        elif el.tag == "string-array":
            forms = {f"item{n}": android_unescape("".join(i.itertext())) for n, i in enumerate(el.findall("item"))}
        else:
            continue
        out[name] = {"forms": forms, "translatable": translatable}
    return out


def ios_forms(loc):
    if not loc:
        return None
    subs = loc.get("substitutions")
    if subs and "stringUnit" in loc:
        # "Pass at %1$lld%% · %#@attempts@" with a plural variation per substitution: expand to one full string
        # per plural category so it compares with Android's <plurals>.
        base = loc["stringUnit"].get("value", "")
        m = re.search(r"%#@(\w+)@", base)
        plural = (subs.get(m.group(1), {}).get("variations", {}).get("plural") if m else None)
        if plural:
            return {q: base.replace(m.group(0), v.get("stringUnit", {}).get("value", "").replace("%arg", "%lld"))
                    for q, v in plural.items()}
    if "stringUnit" in loc:
        return {"": loc["stringUnit"].get("value", "")}
    var = loc.get("variations", {})
    for kind in ("plural", "device"):
        if kind in var:
            return {q: v.get("stringUnit", {}).get("value", "") for q, v in var[kind].items()}
    return None


def parse_ios(data, langs):
    out = {}
    if not data:
        return out
    for key, e in json.loads(data).get("strings", {}).items():
        locs = e.get("localizations", {})
        forms = ios_forms(locs.get("en"))
        if forms is None:
            continue
        out[key] = {"forms": forms, "comment": e.get("comment", ""), "translatable": e.get("shouldTranslate", True),
                    "stale": e.get("extractionState") == "stale",
                    "langs": {l: ios_forms(locs.get(l)) for l in langs if ios_forms(locs.get(l))}}
    return out


# ---------- normalisation ----------

PASS_THROUGH = re.compile(r"(?:%(?:\d+\$)?(?:lld|ld|[@sdif])\s*)+")
PH = re.compile(r"%(?:(\d+)\$)?(?:\.\d+)?(lld|ld|[@sdifF])|%%")


def norm_ph(m):
    if m.group(0) == "%%":
        return "%%"
    pos, t = m.group(1), m.group(2)
    t = "s" if t in "@s" else "d" if t in ("d", "i", "lld", "ld") else "f"
    return f"%{pos + '$' if pos else ''}{t}"


def normalise(s):
    # Parity compares copy, not syntax: %1$s, %@, %d and %lld are all "an argument goes here".
    s = PH.sub(lambda m: "%%" if m.group(0) == "%%" else "%#", s)
    return re.sub(r"\s+", " ", s.replace("\u2019", "'").replace("\u2018", "'")).strip()


def norm_forms(f):
    return {k: normalise(v) for k, v in f.items()} if f else None


def placeholders(forms):
    seen = []
    for v in forms.values():
        for m in PH.finditer(v):
            t = norm_ph(m)
            if t != "%%" and t not in seen:
                seen.append(t)
    return ", ".join(f"`{t}`" for t in seen)


def show_forms(forms):
    if list(forms) == [""]:
        return forms[""]
    return "\n".join(f"{k}: {v}" for k, v in forms.items())


def pair_key(k):
    return k.replace("_", "").lower()


def snake(k):
    k = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", k)
    return re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", "_", k).lower()


def esc(s):
    return s.replace("|", "\\|").replace("\n", "<br>")


def rev(forms):
    return hashlib.sha1(json.dumps(norm_forms(forms), sort_keys=True).encode()).hexdigest()[:6]


# ---------- collection ----------

def build_sections(cfg, repo, langs):
    """Returns (sections_by_feature, leftovers, unmapped). A section is one screen/table of one feature."""
    by_feature = collections.OrderedDict((f["slug"], {"feature": f, "sections": []}) for f in cfg["features"])
    ios_files = {os.path.splitext(f)[0].lower(): f for f in repo.ls(cfg["iosStringsDir"]) if f.endswith(".xcstrings")}
    mapped_ios, mapped_android = set(), set()

    def section(slug, title, a_label, i_label, android, ios, a_prefix=""):
        rows = collections.OrderedDict()
        for k, v in android.items():
            rest = k[len(a_prefix):] if a_prefix and k.startswith(a_prefix) else k
            rows.setdefault(pair_key(rest), {})["a"] = (k, rest, v)
        for k, v in ios.items():
            rows.setdefault(pair_key(k), {})["i"] = (k, v)
        # Second pass: rows left unpaired by key are paired when their English text is identical and unique on
        # both sides (e.g. Android `continue` vs iOS `continueButton`, `continue` being a Swift keyword).
        only_a = {k: r for k, r in rows.items() if "i" not in r}
        only_i = {k: r for k, r in rows.items() if "a" not in r}
        by_text_a, by_text_i = collections.defaultdict(list), collections.defaultdict(list)
        for k, r in only_a.items():
            by_text_a[json.dumps(norm_forms(r["a"][2]["forms"]), sort_keys=True)].append(k)
        for k, r in only_i.items():
            by_text_i[json.dumps(norm_forms(r["i"][1]["forms"]), sort_keys=True)].append(k)
        for t, ka in by_text_a.items():
            ki = by_text_i.get(t, [])
            if len(ka) == 1 and len(ki) == 1:
                rows[ki[0]]["a"] = rows.pop(ka[0])["a"]
                rows[ki[0]]["via_text"] = True
        by_feature[slug]["sections"].append({"title": title, "android": a_label, "ios": i_label, "rows": rows})

    for f in cfg["features"]:
        for scr in f["screens"]:
            group, name = scr.split("/")
            a_file = f"strings_{group}_{name}.xml"
            a_path = f"{cfg['androidDir']}/values/{a_file}"
            mapped_android.add(a_file)
            android = parse_android(repo.show(a_path))
            i_table = ios_files.get(group + name)
            ios = {}
            if i_table:
                mapped_ios.add(i_table)
                ios = parse_ios(repo.show(f"{cfg['iosStringsDir']}/{i_table}"), langs)
            # app-shipped translations
            for l in langs:
                tr = parse_android(repo.show(f"{cfg['androidDir']}/values-{l}/{a_file}"))
                for k, v in tr.items():
                    if k in android:
                        android[k].setdefault("langs", {})[l] = v["forms"]
            section(f["slug"], scr, a_file if android else "—", i_table or "—", android, ios, f"{group}_{name}_")

    # kit tables (iOS only) -> common
    for path in cfg["kitTables"]:
        data = repo.show(path)
        if data:
            name = os.path.basename(path)
            section("common", f"design-system/{os.path.splitext(name)[0]}", "—", name, {}, parse_ios(data, langs))

    # general strings, claimed by prefix
    claims = sorted(((p, f["slug"]) for f in cfg["features"] for p in f["general"]), key=lambda x: -len(x[0]))
    exclude = set(cfg["generalExclude"])

    def owner(snake_key):
        if snake_key in exclude:
            return None
        for p, slug in claims:
            if snake_key == p or snake_key.startswith(p + "_"):
                return slug
        return None

    g_android = parse_android(repo.show(cfg["generalAndroid"]))
    for l in langs:
        for k, v in parse_android(repo.show(cfg["generalAndroid"].replace("/values/", f"/values-{l}/"))).items():
            if k in g_android:
                g_android[k].setdefault("langs", {})[l] = v["forms"]
    g_ios = parse_ios(repo.show(cfg["generalIos"]), langs)
    buckets = collections.defaultdict(lambda: ({}, {}))
    leftovers = {"android": [], "ios": []}
    for k, v in g_android.items():
        s = owner(k)
        (buckets[s][0].__setitem__(k, v) if s else leftovers["android"].append((k, show_forms(v["forms"]))))
    for k, v in g_ios.items():
        s = owner(snake(k))
        (buckets[s][1].__setitem__(k, v) if s else leftovers["ios"].append((k, show_forms(v["forms"]))))
    for slug, (a, i) in buckets.items():
        if slug:
            section(slug, "general", "strings.xml", "General.xcstrings", a, i)

    unmapped = [f"android: {f}" for f in repo.ls(cfg["androidDir"] + "/values")
                if f.startswith("strings_") and f not in mapped_android]
    unmapped += [f"ios: {f}" for f in ios_files.values() if f not in mapped_ios and f != "General.xcstrings"]
    return by_feature, leftovers, unmapped


# ---------- xlsx: writer and reader (zip + XML, standard library) ----------

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
RNS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
BAD_XML = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f]")


class Formula(str):
    """A cell that shows `text` (the str value) and evaluates `formula` (without the leading '=')."""
    def __new__(cls, text, formula):
        obj = super().__new__(cls, text)
        obj.formula = formula
        return obj

# cell style ids (see STYLES_XML)
S_DEFAULT, S_HEAD, S_BODY, S_INPUT, S_GREY, S_AMBER, S_RED, S_MONO, S_TITLE, S_BOLD, S_NOTE, S_NUM, S_LINK, S_GREEN, \
    S_FAINT = range(15)


def _font(extra, sz=11, name="Calibri", color=None):
    c = f'<color rgb="{color}"/>' if color else ""
    return f"<font>{extra}<sz val=\"{sz}\"/>{c}<name val=\"{name}\"/><family val=\"2\"/></font>"


def _fill(rgb):
    return f'<fill><patternFill patternType="solid"><fgColor rgb="{rgb}"/><bgColor indexed="64"/></patternFill></fill>'


def _xf(font=0, fill=0, border=0, wrap=False, v="top", h=None):
    a = f'<alignment vertical="{v}"' + (' wrapText="1"' if wrap else "") + (f' horizontal="{h}"' if h else "") + "/>"
    return (f'<xf numFmtId="0" fontId="{font}" fillId="{fill}" borderId="{border}" xfId="0" applyFont="1" '
            f'applyFill="1" applyBorder="1" applyAlignment="1">{a}</xf>')


STYLES_XML = (
    f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="{NS}">'
    '<fonts count="7">' + _font("") + _font("<b/>", color="FFFFFFFF") + _font("<b/>") + _font("", 10, "Consolas")
    + _font("<b/>", 16) + _font("<u/>", color="FF0563C1") + _font("<i/>", 10, color="FF595959") + "</fonts>"
    '<fills count="8"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
    + _fill("FF1F3864") + _fill("FFFFF9DB") + _fill("FFEDEDED") + _fill("FFFFE699") + _fill("FFF8CBAD")
    + _fill("FFE2EFDA") + "</fills>"
    '<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border><border>'
    + "".join(f'<{s} style="thin"><color rgb="FFBFBFBF"/></{s}>' for s in ("left", "right", "top", "bottom"))
    + "<diagonal/></border></borders>"
    '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
    '<cellXfs count="15">'
    + _xf() + _xf(1, 2, 1, True, "center") + _xf(0, 0, 1, True) + _xf(0, 3, 1, True) + _xf(0, 4, 1, True)
    + _xf(0, 5, 1, True) + _xf(0, 6, 1, True) + _xf(3, 0, 1, True) + _xf(4) + _xf(2, 0, 0, True) + _xf(0, 0, 0, True)
    + _xf(0, 0, 1, False, "top", "center") + _xf(5, 0, 1, False) + _xf(0, 7, 1, True) + _xf(6, 0, 0, True)
    + '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')


def col_letter(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def col_index(letters):
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n


def cell_xml(ref, value, style):
    if value is None or value == "":
        return f'<c r="{ref}" s="{style}"/>'
    if isinstance(value, Formula):
        return (f'<c r="{ref}" s="{style}" t="str"><f>{xml_escape(value.formula)}</f>'
                f'<v>{xml_escape(str(value))}</v></c>')
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f'<c r="{ref}" s="{style}"><v>{value}</v></c>'
    text = BAD_XML.sub("", str(value))
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{xml_escape(text)}</t></is></c>'


class Sheet:
    def __init__(self, name, widths, tab="FF2F75B5", filter_header=True):
        self.name, self.widths, self.tab, self.filter = name, widths, tab, filter_header
        self.rows = []      # list of (cells, height)  cells = list of (value, style)
        self.merges = []    # "A5:I5"
        self.links = []     # (row index 1-based, col, target sheet)

    def add(self, cells, height=None):
        self.rows.append(([c if isinstance(c, tuple) else (c, S_BODY) for c in cells], height))
        return len(self.rows)

    def values(self):
        return [[("" if v is None else str(v)) for v, _ in cells] for cells, _ in self.rows]

    def xml(self, first):
        ncols = max([len(c) for c, _ in self.rows] + [len(self.widths), 1])
        nrows = max(len(self.rows), 1)
        cols = "".join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(self.widths, 1))
        data = []
        for r, (cells, height) in enumerate(self.rows, 1):
            h = f' ht="{height}" customHeight="1"' if height else ""
            data.append(f'<row r="{r}"{h}>' + "".join(cell_xml(f"{col_letter(c)}{r}", v, s)
                                                       for c, (v, s) in enumerate(cells, 1)) + "</row>")
        out = [f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="{NS}" xmlns:r="{RNS}">',
               f'<sheetPr><tabColor rgb="{self.tab}"/></sheetPr><dimension ref="A1:{col_letter(ncols)}{nrows}"/>',
               '<sheetViews><sheetView workbookViewId="0"' + (' tabSelected="1"' if first else "") + ">"
               + ('<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
                  '<selection pane="bottomLeft"/>' if self.filter else "") + "</sheetView></sheetViews>",
               '<sheetFormatPr defaultRowHeight="15"/>', f"<cols>{cols}</cols>", "<sheetData>" + "".join(data) + "</sheetData>"]
        if self.filter and len(self.rows) > 1:
            out.append(f'<autoFilter ref="A1:{col_letter(ncols)}{nrows}"/>')
        if self.merges:
            out.append(f'<mergeCells count="{len(self.merges)}">' + "".join(f'<mergeCell ref="{m}"/>' for m in self.merges)
                       + "</mergeCells>")
        if self.links:
            out.append("<hyperlinks>" + "".join(
                f'<hyperlink ref="{col_letter(c)}{r}" location="{xml_escape(quote_sheet(t))}!A1" display="{xml_escape(t)}"/>'
                for r, c, t in self.links) + "</hyperlinks>")
        out.append('<pageMargins left="0.5" right="0.5" top="0.75" bottom="0.75" header="0.3" footer="0.3"/></worksheet>')
        return "".join(out)


def quote_sheet(name):
    return "'" + name.replace("'", "''") + "'"


def write_xlsx(path, sheets):
    parts = {}
    names = [s.name for s in sheets]
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
          '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
          + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                    for i in range(1, len(sheets) + 1)) + "</Types>")
    parts["[Content_Types].xml"] = ct
    parts["_rels/.rels"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    defined = "".join(
        f'<definedName name="_xlnm._FilterDatabase" localSheetId="{i}" hidden="1">{xml_escape(quote_sheet(s.name))}!$A$1:'
        f'${col_letter(max([len(c) for c, _ in s.rows] + [1]))}${len(s.rows)}</definedName>'
        for i, s in enumerate(sheets) if s.filter and len(s.rows) > 1)
    parts["xl/workbook.xml"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="{NS}" xmlns:r="{RNS}">'
        '<bookViews><workbookView activeTab="0"/></bookViews><sheets>'
        + "".join(f'<sheet name="{xml_escape(n)}" sheetId="{i}" r:id="rId{i}"/>' for i, n in enumerate(names, 1))
        + "</sheets>" + (f"<definedNames>{defined}</definedNames>" if defined else "") + "</workbook>")
    parts["xl/_rels/workbook.xml.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
                  for i in range(1, len(sheets) + 1))
        + f'<Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
    parts["xl/styles.xml"] = STYLES_XML
    for i, s in enumerate(sheets, 1):
        parts[f"xl/worksheets/sheet{i}.xml"] = s.xml(first=(i == 1))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in parts.items():  # fixed timestamp: identical input gives identical bytes
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED  # a passed ZipInfo ignores the ZipFile default (STORED)
            z.writestr(info, text.encode("utf-8"))


def _t(el):
    """Text of a shared-string item or inline string, ignoring phonetic runs."""
    out = []
    for child in el:
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "t":
            out.append(child.text or "")
        elif tag == "r":
            out.extend((t.text or "") for t in child if t.tag.rsplit("}", 1)[-1] == "t")
    return "".join(out)


def read_xlsx(path):
    """{sheet name: [[cell text, ...], ...]} for a workbook written by this script or saved by Excel/LibreOffice."""
    if not os.path.exists(path):
        return {}
    with zipfile.ZipFile(path) as z:
        n = z.namelist()
        shared = []
        if "xl/sharedStrings.xml" in n:
            shared = [_t(si) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        out = {}
        for sh in wb.find(f"{{{NS}}}sheets"):
            target = rels[sh.get(f"{{{RNS}}}id")].lstrip("/")
            target = target if target.startswith("xl/") else "xl/" + target
            rows = []
            for row in ET.fromstring(z.read(target)).iter(f"{{{NS}}}row"):
                cells = {}
                for c in row:
                    m = re.match(r"([A-Z]+)", c.get("r", ""))
                    if not m:
                        continue
                    t, v = c.get("t"), c.find(f"{{{NS}}}v")
                    if t == "inlineStr":
                        val = _t(c.find(f"{{{NS}}}is")) if c.find(f"{{{NS}}}is") is not None else ""
                    elif t == "s" and v is not None:
                        val = shared[int(v.text)]
                    else:
                        val = v.text if v is not None and v.text is not None else ""
                    cells[col_index(m.group(1))] = val
                rr = int(row.get("r", len(rows) + 1))
                while len(rows) < rr - 1:
                    rows.append([])
                rows.append([cells.get(i, "") for i in range(1, max(cells, default=0) + 1)])
            out[sh.get("name")] = rows
        return out


def norm_grid(rows):
    out = [[c.replace("\r\n", "\n").rstrip() for c in r] for r in rows]
    out = [list(r) for r in out]
    for r in out:
        while r and r[-1] == "":
            r.pop()
    while out and not out[-1]:
        out.pop()
    return out


def read_existing(cfg, langs):
    """{(feature slug, screen, ID): {"rev": ..., lang: text}} from the existing per-feature workbooks."""
    out = {}
    for f in cfg["features"]:
        rows = read_xlsx(os.path.join(OUT_DIR, f"{f['slug']}.xlsx")).get("Strings")
        if not rows or "ID" not in rows[0] or "Screen" not in rows[0]:
            continue
        idx = {h: i for i, h in enumerate(rows[0])}
        for r in rows[1:]:
            def get(h):
                return r[idx[h]] if h in idx and idx[h] < len(r) else ""
            if get("ID"):
                out[(f["slug"], get("Screen"), get("ID"))] = {"rev": get("Rev"), **{l: get(l) for l in langs if l in idx}}
    return out


# ---------- building the sheets ----------

def feature_sheet(slug, entry, cfg, langs, existing, stats):
    head = ["Screen", "ID", "English", "Context (for translators)", "Placeholders", *langs, "Rev", "Android key",
            "iOS key", "Parity"]
    sh = Sheet("Strings", [22, 28, 52, 38, 14, *[44 for _ in langs], 8, 36, 28, 40])
    sh.add([(h, S_HEAD) for h in head], 30)
    total = same = differ = only_a = only_i = 0
    issues = []
    for sec in entry["sections"]:
        for rk, r in sec["rows"].items():
            a, i = r.get("a"), r.get("i")
            translatable = not ((a and not a[2]["translatable"]) or (i and not i[1]["translatable"]))
            forms = a[2]["forms"] if a else i[1]["forms"]
            if all(PASS_THROUGH.fullmatch(v.strip()) for v in forms.values()):
                translatable = False  # the whole string is one argument ("%@"): nothing to translate
            ident = i[0] if i else a[1]
            a_txt, i_txt = (show_forms(a[2]["forms"]) if a else ""), (show_forms(i[1]["forms"]) if i else "")
            if a and i:
                if norm_forms(a[2]["forms"]) == norm_forms(i[1]["forms"]):
                    parity, pstyle, same = ("✅ keys differ" if r.get("via_text") else "✅"), S_BODY, same + 1
                else:
                    parity, pstyle, differ = f"⚠️ text differs — iOS: {i_txt}", S_AMBER, differ + 1
                    issues.append((slug, sec["title"], ident, "text differs", a_txt, i_txt))
            elif a:
                parity, pstyle, only_a = "❌ Android only", S_RED, only_a + 1
                if sec["ios"] != "—":
                    issues.append((slug, sec["title"], ident, "Android only", a_txt, ""))
            else:
                parity, pstyle, only_i = "❌ iOS only", S_RED, only_i + 1
                if sec["android"] != "—":
                    issues.append((slug, sec["title"], ident, "iOS only", "", i_txt))
            total += 1
            old = existing.get((slug, sec["title"], ident), {})
            r_hash = rev(forms)
            app_langs = {**(a[2].get("langs", {}) if a else {}), **(i[1]["langs"] if i else {})}
            cells = []
            for l in langs:
                if not translatable:
                    cells.append(("—", S_GREY)); continue
                cur = old.get(l, "")
                if not cur and l in app_langs:
                    cur = show_forms(app_langs[l])
                if cur and old.get("rev") and old["rev"] != r_hash and not cur.startswith(OUTDATED.strip()):
                    cur = OUTDATED + cur
                cells.append((cur, S_INPUT))
                stats[l]["total"] += 1
                if cur.startswith("⚠️"):
                    stats[l]["outdated"] += 1
                elif cur:
                    stats[l]["done"] += 1
            sh.add([(sec["title"], S_BODY), (ident, S_MONO), (show_forms(forms), S_GREY if not translatable else S_BODY),
                    ((i[1]["comment"] if i else "") or "", S_BODY), (placeholders(forms), S_MONO), *cells,
                    (r_hash, S_MONO), (a[0] if a else "—", S_MONO), (i[0] if i else "—", S_MONO), (parity, pstyle)])
    return sh, {"total": total, "same": same, "differ": differ, "only_a": only_a, "only_i": only_i}, issues


def howto_lines(langs):
    return [
        f"1. On the Strings sheet fill the {' / '.join(langs)} columns (yellow). Filter by Screen to work screen by screen.",
        "2. Keep placeholders exactly (%d, %s, %1$s, %@). Plural strings show one line per category (one: …, other: …): keep the "
        "category names and translate each line; add the categories the language needs (e.g. few, many).",
        "3. Grey cells ('—') are not translatable. Don't translate product names (ISN, ISNetworld, Empower, QuickCheck, WACK). "
        "Legal text (registration terms, the contractor terms) needs legal sign-off first.",
        "4. '⚠️ outdated:' in front of a translation means the English changed after it was written: update the text and delete the marker.",
        "5. Columns Rev, Android key and iOS key are for the developers who import the translation. Parity shows where Android and iPad differ.",
        "6. Re-running the script keeps what you typed (matched by Screen + ID). Save the file from Excel or LibreOffice as .xlsx.",
    ]


def note_row(sh, text, width_chars, style=S_NOTE, last_col=9):
    r = sh.add([(text, style)] + [("", style)] * (last_col - 1), 15 * max(1, -(-len(text) // width_chars)) + 3)
    sh.merges.append(f"A{r}:{col_letter(last_col)}{r}")
    return r


def howto_sheet(cfg, slug, langs, sha, total):
    sh = Sheet("How to translate", [150], "FF548235", False)
    sh.add([(cfg_title(cfg, slug), S_TITLE)], 28)
    sh.add([(f"{total} strings · generated by scripts/strings_tables.py from {cfg['repo']} @ {cfg['ref']} ({sha}). "
             f"English comes from the code: change it in the app repo, then regenerate.", S_NOTE)])
    sh.add([("", S_NOTE)])
    for line in howto_lines(langs):
        sh.add([(line, S_NOTE)])
    return sh


def overview_sheet(cfg, langs, sha, per_feature, per_lang, unmapped, n_issues, n_left):
    ncols = 8 + 2 * len(langs)
    sh = Sheet("Overview", [40, 34, 11, 12, 11, 11, 11, 11, *[12 for _ in langs for _ in (0, 1)]], "FF548235", False)
    sh.add([("VMS Kiosk — translation workbooks", S_TITLE)], 28)
    note_row(sh, f"Visitor-facing strings of the native kiosk, one workbook per feature in this folder (click a file name to "
                 f"open it). Generated by scripts/strings_tables.py from {cfg['repo']} @ {cfg['ref']} ({sha}). The app ships "
                 f"English only today; these files make a translation wave a fill-in job. English comes from the code: change "
                 f"it in the app repo, then regenerate.", 150, S_NOTE, ncols)
    sh.add([("", S_NOTE)])
    sh.add([("How to translate", S_BOLD)])
    for line in howto_lines(langs):
        note_row(sh, line, 150, S_NOTE, ncols)
    sh.add([("", S_NOTE)])
    sh.add([("Coverage", S_BOLD)])
    head = ["Feature", "File", "Strings", "Same on both", "Text differs", "Android only", "iOS only", "Translatable"]
    for l in langs:
        head += [f"{l} done", f"{l} outdated"]
    sh.add([(h, S_HEAD) for h in head], 30)
    for slug, s in per_feature.items():
        stats = per_lang[slug]
        fname = f"{slug}.xlsx"
        sh.add([(cfg_title(cfg, slug), S_BODY), (Formula(fname, f'HYPERLINK("{fname}","{fname}")'), S_LINK),
                (s["total"], S_NUM), (s["same"], S_NUM), (s["differ"], S_NUM), (s["only_a"], S_NUM), (s["only_i"], S_NUM),
                (stats[langs[0]]["total"] if langs else s["total"], S_NUM),
                *[(stats[l][k], S_NUM) for l in langs for k in ("done", "outdated")]])
    sh.add([("", S_NOTE)])
    r = sh.add([("Parity findings (sheet in this file)", S_LINK), ("Parity findings", S_LINK), (n_issues, S_NUM)])
    sh.links += [(r, 1, "Parity findings"), (r, 2, "Parity findings")]
    r = sh.add([("Left out: ISN.Mobile leftovers (sheet in this file)", S_LINK), ("Left out", S_LINK), (n_left, S_NUM)])
    sh.links += [(r, 1, "Left out"), (r, 2, "Left out")]
    if unmapped:
        sh.add([("Unmapped string files (belong to no feature in string-features.json)", S_BOLD)])
        for u in unmapped:
            sh.add([(u, S_BODY)])
    return sh


def cfg_title(cfg, slug):
    return next(f["title"] for f in cfg["features"] if f["slug"] == slug)


def build_book(cfg, langs, repo, existing):
    sections, leftovers, unmapped = build_sections(cfg, repo, langs)
    sha = repo.sha()
    files, per_feature, per_lang, issues = collections.OrderedDict(), {}, {}, []
    for slug, entry in sections.items():
        if not any(s["rows"] for s in entry["sections"]):
            continue
        stats = {l: {"total": 0, "done": 0, "outdated": 0} for l in langs}
        sh, counts, iss = feature_sheet(slug, entry, cfg, langs, existing, stats)
        files[f"{slug}.xlsx"] = [sh, howto_sheet(cfg, slug, langs, sha, counts["total"])]
        per_feature[slug], per_lang[slug] = counts, stats
        issues += iss
    parity = Sheet("Parity findings", [24, 22, 30, 14, 52, 52], "FFBF8F00")
    parity.add([(h, S_HEAD) for h in ["Feature", "Screen", "ID", "Finding", "Android text", "iOS text"]], 30)
    for slug, screen, ident, finding, a_txt, i_txt in issues:
        parity.add([slug, screen, (ident, S_MONO), (finding, S_AMBER if finding == "text differs" else S_RED), a_txt, i_txt])
    left = Sheet("Left out", [12, 52, 90], "FF7F7F7F")
    left.add([(h, S_HEAD) for h in ["Platform", "Key", "English (ISN.Mobile leftover — not translated)"]], 30)
    for platform in ("android", "ios"):
        for k, text in sorted(leftovers[platform]):
            left.add([platform, (k, S_MONO), (text, S_GREY)])
    n_left = len(leftovers["android"]) + len(leftovers["ios"])
    overview = overview_sheet(cfg, langs, sha, per_feature, per_lang, unmapped, len(issues), n_left)
    files = collections.OrderedDict([("_overview.xlsx", [overview, parity, left]), *files.items()])
    return files, {
        "sha": sha, "features": len(per_feature), "strings": sum(s["total"] for s in per_feature.values()),
        "parityFindings": len(issues), "leftovers": {k: len(v) for k, v in leftovers.items()}, "unmapped": unmapped,
        "translated": {l: sum(per_lang[s][l]["done"] for s in per_lang) for l in langs}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref")
    ap.add_argument("--langs")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(CONFIG))
    if a.ref:
        cfg["ref"] = a.ref
    langs = [x for x in (a.langs.split(",") if a.langs else cfg["languages"]) if x]
    ws = json.load(open(os.path.join(HUB, "workspace.config.json")))
    repo = Repo(os.path.join(HUB, ws["repos"][cfg["repo"]]["path"]), cfg["ref"])
    if repo.show(cfg["generalAndroid"]) is None:
        print(f"error: {cfg['ref']}:{cfg['generalAndroid']} not found in {repo.path} (run `git fetch origin native`)")
        sys.exit(2)
    files, summary = build_book(cfg, langs, repo, read_existing(cfg, langs))
    stale = []
    for fname, sheets in files.items():
        path = os.path.join(OUT_DIR, fname)
        new_grid = {sh.name: norm_grid(sh.values()) for sh in sheets}
        old_grid = {n: norm_grid(r) for n, r in read_xlsx(path).items()}
        if new_grid != old_grid:
            stale.append(fname)
            if not a.check:
                write_xlsx(path, sheets)
    orphans = sorted(f for f in (os.listdir(OUT_DIR) if os.path.isdir(OUT_DIR) else [])
                     if f.endswith(".xlsx") and f not in files and not f.startswith("~$"))
    summary.update({"ref": cfg["ref"], "dir": os.path.relpath(OUT_DIR, HUB), "files": len(files), "orphans": orphans,
                    "stale" if a.check else "written": stale})
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if a.check and (stale or orphans or summary["unmapped"]):
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError, ET.ParseError, zipfile.BadZipFile) as e:
        print(json.dumps({"error": f"{type(e).__name__}: {e}"}))
        sys.exit(2)
