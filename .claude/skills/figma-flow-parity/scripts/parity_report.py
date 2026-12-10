#!/usr/bin/env python3
"""Figma x Android x iPad parity report: report.json -> report.html -> PDF (headless Chrome).

Used by the figma-flow-parity skill. The spec format is documented in
.claude/skills/figma-flow-parity/references/report-spec.md, with a full worked example beside it.

    python3 -I .claude/skills/figma-flow-parity/scripts/parity_report.py RUN/report.json              # writes RUN/report.html and the PDF
    python3 -I .claude/skills/figma-flow-parity/scripts/parity_report.py RUN/report.json --html-only
    python3 -I .claude/skills/figma-flow-parity/scripts/parity_report.py RUN/report.json --out ~/Desktop/x.pdf

Page 1 stacks one flowchart per lane (Figma, Android, iPad): screenshot nodes joined by arrows, numbered markers
under each node. Then three screens per page side by side with the numbered descriptions, then the functional table.
Image paths are relative to the folder of report.json. Standard library only; Python 3.9.
"""
import argparse
import html
import json
import os
import shutil
import subprocess
import sys

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]
KINDS = ("ui", "functional", "platform")
KIND_CLASS = {"ui": "", "functional": " fx", "platform": " ip"}
LANES = {"figma": ("f", "#7a5af8"), "android": ("a", "#2e7d32"), "ios": ("i", "#0e7490")}
RESULT_CLASS = {"same": "", "different": " f", "no-design": " x", "untested": " x"}

LABELS = {
    "en": {
        "legend_ui": "UI vs Figma", "legend_functional": "functional vs Figma", "legend_platform": "iPad vs Android",
        "legend_where": "described on pages 2 to {last}",
        "all_screens": "On every screen: ",
        "details_title": "Screen by screen",
        "details_intro": "Figma, Android and iPad side by side; the description is on the right. {ui} UI difference from "
                         "Figma: the grey line says when it follows a rule in the app repository, the teal line says how "
                         "the iPad does it. {functional} functional difference. {platform} iPad vs Android difference.",
        "ipad": "iPad",
        "col_path": "Path", "col_figma": "Figma", "col_android": "Android (what was tested)",
        "col_ios": "iPad (what was tested)", "col_result": "Result",
        "how_tested": "How it was tested",
    },
    "pt-BR": {
        "legend_ui": "interface × Figma", "legend_functional": "funcionalidade × Figma",
        "legend_platform": "iPad × Android", "legend_where": "descrição nas páginas 2 a {last}",
        "all_screens": "Diferenças em todas as telas: ",
        "details_title": "Diferenças tela a tela",
        "details_intro": "Figma, Android e iPad lado a lado; descrição à direita. {ui} diferença de interface em relação "
                         "ao Figma: a linha cinza diz quando ela segue uma regra do repositório do app, e a linha "
                         "azul-petróleo diz como fica no iPad. {functional} diferença de funcionalidade. {platform} "
                         "diferença entre iPad e Android.",
        "ipad": "iPad",
        "col_path": "Caminho", "col_figma": "Figma", "col_android": "Android (o que foi testado)",
        "col_ios": "iPad (o que foi testado)", "col_result": "Resultado",
        "how_tested": "Como foi testado",
    },
}

# Geometry of page 1 (CSS px). Width matches A3 landscape at 96 dpi; height grows with the lanes.
PW, M = 1587, 36
HEADER_H = 146
LANE_GAP = 44
ROW_GAP = 58
CAP, MK = 34, 24
DETAIL_PAGE_H = 1123
BLOCKS_PER_PAGE = 3

CSS = """
@page{size:1587px 1123px;margin:0}
@page tall{size:1587px %(tall)dpx;margin:0}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#fff;color:#101828;font:14px/1.45 "Open Sans",Helvetica,Arial,sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{position:relative;width:1587px;height:1123px;overflow:hidden;page-break-after:always;break-after:page;padding:28px 36px}
.page.tall{page:tall;height:%(tall)dpx}
.page:last-child{page-break-after:auto;break-after:auto}
h1{font-size:30px;line-height:1.1;margin:0;font-weight:800;letter-spacing:-.01em}
h2{font-size:22px;line-height:1.15;margin:0 0 4px;font-weight:800}
.sub{color:#475467;font-size:13.5px;margin:4px 0 0}
.verdict{position:absolute;right:36px;top:22px;width:620px;border-radius:10px;padding:10px 14px}
.verdict.warn{background:#fffaeb;border:2px solid #dc6803;color:#7a2e0e}
.verdict.ok{background:#ecfdf3;border:2px solid #067647;color:#054f31}
.verdict b{display:block;font-size:16px}
.verdict span{font-size:12.5px}
.lane-t{position:absolute;left:36px;font-size:16px;font-weight:800;display:flex;gap:10px;align-items:center}
.lane-t .ls{font-weight:600;font-size:13px;color:#475467}
.tag{font-size:11.5px;font-weight:700;padding:3px 8px;border-radius:5px;color:#fff}
.tag.f{background:#7a5af8}.tag.a{background:#2e7d32}.tag.i{background:#0e7490}
.lane-n{position:absolute;right:36px;font-size:12.5px;color:#475467}
.div{position:absolute;left:36px;right:36px;height:0;border-top:2px dashed #d0d5dd}
svg.ar{position:absolute;left:0;top:0;z-index:0}
.node{position:absolute;z-index:1}
.th{border:1.5px solid #98a2b3;border-radius:6px;background:#f2f4f7;overflow:hidden;display:flex;align-items:center;justify-content:center}
.th img{width:100%%;height:100%%;object-fit:contain;display:block}
.th.ph{border-style:dashed;color:#667085;font-size:11.5px;text-align:center;padding:8px;background:#f9fafb}
.th.fx{border:3px solid #dc6803}
.cap{margin-top:4px;line-height:1.2}
.cap b{display:block;font-size:12.5px}
.cap small{display:block;font-size:11px;color:#475467}
.mk{display:flex;flex-wrap:wrap;gap:3px;margin-top:4px}
.n{display:inline-flex;align-items:center;justify-content:center;min-width:19px;height:19px;padding:0 4px;border-radius:10px;background:#d92d20;color:#fff;font-size:10.5px;font-weight:800;vertical-align:middle}
.n.fx{background:#dc6803}
.n.ip{background:#0e7490}
.pill{position:absolute;z-index:2;transform:translate(-50%%,-50%%);background:#1677ff;color:#fff;font-size:10.5px;font-weight:700;line-height:1.2;padding:3px 7px;border-radius:9px;text-align:center;white-space:pre}
.pill.r{background:#d92d20}
.pill.l{transform:translate(0,-50%%)}
.note{position:absolute;z-index:2;transform:translateX(-50%%);font-size:10.5px;color:#667085;font-style:italic;white-space:nowrap}
.blk{display:grid;grid-template-columns:285px 285px 285px minmax(0,1fr);gap:18px;align-items:start;border-top:1px solid #e4e7ec;padding:14px 0 12px;height:322px}
.blk h3{font-size:17px;margin:0 0 8px;font-weight:800}
.shot .lbl{font-size:12px;font-weight:700;color:#475467;margin-bottom:4px}
.shot .lbl i{font-style:normal;display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px}
.shot .img{width:285px;height:198px;border:1.5px solid #98a2b3;border-radius:6px;background:#f2f4f7;display:flex;align-items:center;justify-content:center;overflow:hidden}
.shot .img img{width:100%%;height:100%%;object-fit:contain}
.shot .img.ph{border-style:dashed;color:#667085;font-size:12px;padding:14px;text-align:center;background:#f9fafb}
.shot .cp{font-size:11.5px;color:#475467;margin-top:4px}
.items{display:grid;gap:7px}
.it{display:grid;grid-template-columns:26px minmax(0,1fr);gap:8px;align-items:start}
.it .n{margin-top:1px}
.it p{margin:0;font-size:12.5px;line-height:1.4}
.it p b{font-size:13px}
.it small{display:block;color:#667085;font-size:11.5px;margin-top:1px}
.it small .ipn{color:#0e7490;font-weight:600}
.it.fx p{background:#fffaeb;border-left:4px solid #dc6803;padding:6px 10px;border-radius:4px}
.same{background:#ecfdf3;border-left:4px solid #067647;padding:8px 12px;border-radius:4px;font-size:12.5px}
table{border-collapse:collapse;width:100%%;margin-top:12px}
th,td{text-align:left;vertical-align:top;padding:7px 9px;border-bottom:1px solid #e4e7ec;font-size:12.5px;line-height:1.38}
th{font-size:12px;color:#475467;background:#f9fafb}
td.res{font-weight:700;color:#067647}
td.res.x{color:#2457e6}
td.res.f{color:#dc6803}
tr.fx td{background:#fffaeb}
.how{color:#344054;font-size:12.5px;max-width:1400px;margin:4px 0 0}
.how p{margin:0 0 4px}
.foot{position:absolute;left:36px;right:36px;bottom:16px;font-size:11px;color:#98a2b3;display:flex;justify-content:space-between}
"""


class SpecError(Exception):
    pass


def esc(text):
    return html.escape(str(text or ""), quote=True)


def rich(text):
    """Escapes text but keeps <b>, <i> and <br> so a description can stress a word."""
    out = esc(text)
    for tag in ("b", "i"):
        out = out.replace(f"&lt;{tag}&gt;", f"<{tag}>").replace(f"&lt;/{tag}&gt;", f"</{tag}>")
    return out.replace("&lt;br&gt;", "<br>").replace("\n", "<br>")


class Report:
    def __init__(self, spec, base_dir):
        self.spec = spec
        self.base = base_dir
        self.missing = []
        lang = spec.get("lang", "en")
        self.L = dict(LABELS.get(lang, LABELS["en"]))
        self.L.update(spec.get("labels", {}))
        self.diffs = {}
        for key, d in spec.get("differences", {}).items():
            kind = d.get("kind", "ui")
            if kind not in KINDS:
                raise SpecError(f"difference {key}: kind must be one of {KINDS}, got {kind!r}")
            self.diffs[int(key)] = d
        self.title = spec["title"]

    # ---------- helpers ----------
    def kind(self, n):
        if n not in self.diffs:
            raise SpecError(f"marker {n} is used but not described in differences")
        return self.diffs[n].get("kind", "ui")

    def marker(self, n):
        return f'<span class="n{KIND_CLASS[self.kind(n)]}">{n}</span>'

    def markers(self, nums):
        return "".join(self.marker(n) for n in nums or [])

    def img(self, path):
        if path and not os.path.exists(os.path.join(self.base, path)):
            self.missing.append(path)
        return esc(path)

    def first_of(self, kind):
        found = sorted(n for n, d in self.diffs.items() if d.get("kind", "ui") == kind)
        return found[0] if found else None

    def foot(self, page):
        return f'<div class="foot"><span>{esc(self.title)}</span><span>{page}</span></div>'

    # ---------- page 1 ----------
    def flow_page(self, last_detail_page):
        lanes = self.spec["lanes"]
        cols = self.spec.get("columns", 6)
        cw = (PW - 2 * M) / cols
        main_w = min(172, cw - 80)
        main = {"w": main_w, "th": round(main_w * 0.70)}
        br_w = round(main_w * 0.884)
        branch = {"w": br_w, "th": round(br_w * 0.70)}
        h_main = main["th"] + CAP + MK
        h_br = branch["th"] + CAP + MK

        def lane_height(lane):
            rows = max(n.get("row", 1) for n in lane["nodes"].values())
            return 38 + h_main + (rows - 1) * (ROW_GAP + h_br)

        y = HEADER_H
        tops = []
        for lane in lanes:
            tops.append(y)
            y += lane_height(lane) + LANE_GAP
        page_h = int(y - LANE_GAP + 92)

        svg = [f'<svg class="ar" width="{PW}" height="{page_h}" viewBox="0 0 {PW} {page_h}"><defs>'
               '<marker id="ab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
               '<path d="M0 0L10 5L0 10z" fill="#1677ff"/></marker>'
               '<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
               '<path d="M0 0L10 5L0 10z" fill="#d92d20"/></marker></defs>']
        out = []

        def line(points, red):
            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
            colour, mark = ("#d92d20", "arr") if red else ("#1677ff", "ab")
            svg.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="2.2" '
                       f'marker-end="url(#{mark})"/>')

        def pill(x, y, text, red, left=False):
            cls = "pill" + (" r" if red else "") + (" l" if left else "")
            out.append(f'<div class="{cls}" style="left:{x:.1f}px;top:{y:.1f}px">{esc(text)}</div>')

        for lane, y0 in zip(lanes, tops):
            key = lane["key"]
            if key not in LANES:
                raise SpecError(f"lane key must be one of {list(LANES)}, got {key!r}")
            tag = LANES[key][0]
            r1 = y0 + 38
            out.append(f'<div class="lane-t" style="top:{y0}px"><span class="tag {tag}">{esc(lane["title"])}</span>'
                       f'<span class="ls">{esc(lane.get("subtitle"))}</span></div>')
            if lane.get("allScreens"):
                out.append(f'<div class="lane-n" style="top:{y0 + 2}px">{esc(self.L["all_screens"])}'
                           f'{self.markers(lane["allScreens"])}</div>')
            geo = {}
            for nid, node in lane["nodes"].items():
                row = node.get("row", 1)
                size = main if row == 1 else branch
                cx = M + cw * (node["col"] + 0.5)
                top = r1 if row == 1 else r1 + h_main + ROW_GAP + (row - 2) * (h_br + ROW_GAP)
                x = cx - size["w"] / 2
                geo[nid] = {"x": x, "y": top, "w": size["w"], "th": size["th"],
                            "h": h_main if row == 1 else h_br, "cx": cx}
                marks = node.get("marks", [])
                highlight = key != "figma" and any(self.kind(n) == "functional" for n in marks)
                style = f'width:{size["w"]}px;height:{size["th"]}px'
                if node.get("img"):
                    thumb = (f'<div class="th{" fx" if highlight else ""}" style="{style}">'
                             f'<img src="{self.img(node["img"])}" alt=""></div>')
                else:
                    thumb = f'<div class="th ph" style="{style}">{esc(node.get("placeholder"))}</div>'
                sub = f'<small>{esc(node["sub"])}</small>' if node.get("sub") else ""
                mk = f'<div class="mk">{self.markers(marks)}</div>' if marks else ""
                out.append(f'<div class="node" style="left:{x:.1f}px;top:{top:.1f}px;width:{size["w"]}px">{thumb}'
                           f'<div class="cap"><b>{esc(node["title"])}</b>{sub}</div>{mk}</div>')

            for edge in lane.get("edges", []):
                a, b = geo.get(edge["from"]), geo.get(edge["to"])
                if a is None or b is None:
                    raise SpecError(f'lane {key}: edge {edge["from"]} -> {edge["to"]} names an unknown node')
                kind, red, label = edge.get("type", "right"), edge.get("error", False), edge.get("label", "")
                if kind == "right":
                    yy, x1, x2 = a["y"] + a["th"] / 2, a["x"] + a["w"], b["x"]
                    line([(x1, yy), (x2 - 2, yy)], red)
                    pill((x1 + x2) / 2, yy, label, red)
                    if edge.get("note"):
                        out.append(f'<div class="note" style="left:{(x1 + x2) / 2:.1f}px;top:{yy + 18:.1f}px">'
                                   f'{esc(edge["note"])}</div>')
                elif kind in ("down", "down-left"):
                    xx = a["cx"] + (-34 if kind == "down-left" else 0)
                    y1, y2 = a["y"] + a["h"] - 6, b["y"]
                    line([(xx, y1), (xx, y2 - 2)], red)
                    pill(xx + 8, (y1 + y2) / 2, label, red, left=True)
                elif kind == "elbow":
                    x1, y1 = a["cx"] + 34, a["y"] + a["h"] - 6
                    ym, x2 = (a["y"] + a["h"] + b["y"]) / 2, b["cx"]
                    line([(x1, y1), (x1, ym), (x2, ym), (x2, b["y"] - 2)], red)
                    pill((x1 + x2) / 2 + 20, ym, label, red)
                elif kind == "up":
                    xx, y1, y2 = a["cx"], a["y"] - 3, b["y"] + b["th"] + CAP + 4
                    line([(xx, y1), (xx, y2)], red)
                    pill(xx + 8, (y1 + y2) / 2, label, red, left=True)
                else:
                    raise SpecError(f"edge type must be right, down, down-left, elbow or up; got {kind!r}")
        svg.append("</svg>")

        legend = []
        for kind in KINDS:
            n = self.first_of(kind)
            if n is not None:
                legend.append(f'{self.marker(n)} {esc(self.L["legend_" + kind])}')
        legend_line = " &nbsp; ".join(legend)
        if legend_line:
            legend_line += f' &nbsp;·&nbsp; {esc(self.L["legend_where"].format(last=last_detail_page))}'
        verdict = self.spec.get("verdict")
        box = ""
        if verdict:
            tone = verdict.get("tone", "warn")
            box = (f'<div class="verdict {"ok" if tone == "ok" else "warn"}"><b>{esc(verdict["title"])}</b>'
                   f'<span>{rich(verdict["text"])}</span></div>')
        dividers = "".join(f'<div class="div" style="top:{t - 14}px"></div>' for t in tops[1:])
        page = (f'<div class="page tall"><h1>{esc(self.title)}</h1>'
                f'<p class="sub" style="max-width:880px">{rich(self.spec.get("subtitle"))}<br>{legend_line}</p>{box}'
                f'{"".join(svg)}{"".join(out)}{dividers}{self.foot(1)}</div>')
        return page, page_h

    # ---------- detail pages ----------
    def item(self, n):
        d = self.diffs[n]
        small = [esc(d["rule"])] if d.get("rule") else []
        if d.get("ipad"):
            small.append(f'<span class="ipn">{esc(self.L["ipad"])}: {esc(d["ipad"])}</span>')
        small_html = f'<small>{" · ".join(small)}</small>' if small else ""
        fx = " fx" if d.get("kind") == "functional" else ""
        return (f'<div class="it{fx}">{self.marker(n)}<p><b>{esc(d["title"])}.</b> {rich(d.get("text"))}'
                f'{small_html}</p></div>')

    def shot(self, block, key):
        tag, colour = LANES[key]
        label = {"figma": "Figma", "android": "Android", "ios": "iPad"}[key]
        s = block.get(key)
        head = f'<div class="lbl"><i style="background:{colour}"></i>{label}</div>'
        if s and s.get("img"):
            return (f'<div class="shot">{head}<div class="img"><img src="{self.img(s["img"])}" alt=""></div>'
                    f'<div class="cp">{esc(s.get("caption"))}</div></div>')
        placeholder = (s or {}).get("placeholder", "")
        return f'<div class="shot">{head}<div class="img ph">{esc(placeholder)}</div></div>'

    def detail_pages(self, first_page):
        blocks = self.spec.get("blocks", [])
        pages = []
        page = first_page
        for i in range(0, len(blocks), BLOCKS_PER_PAGE):
            body = []
            if i == 0:
                fmt = {k: (self.marker(self.first_of(k)) if self.first_of(k) is not None else "") for k in KINDS}
                intro = esc(self.L["details_intro"]).replace("{ui}", fmt["ui"]) \
                    .replace("{functional}", fmt["functional"]).replace("{platform}", fmt["platform"])
                body.append(f'<h2>{esc(self.L["details_title"])}</h2>'
                            f'<p class="sub" style="margin-bottom:8px">{intro}</p>')
            for block in blocks[i:i + BLOCKS_PER_PAGE]:
                items = "".join(self.item(n) for n in block.get("marks", []))
                same = f'<div class="same">{rich(block["same"])}</div>' if block.get("same") else ""
                body.append(f'<div class="blk">{self.shot(block, "figma")}{self.shot(block, "android")}'
                            f'{self.shot(block, "ios")}<div><h3>{esc(block["title"])}</h3>'
                            f'<div class="items">{items}{same}</div></div></div>')
            pages.append(f'<div class="page">{"".join(body)}{self.foot(page)}</div>')
            page += 1
        return pages

    # ---------- functional page ----------
    def functional_page(self, page):
        f = self.spec.get("functional")
        if not f:
            return ""
        rows = []
        for r in f.get("rows", []):
            kind = r.get("kind", "same")
            if kind not in RESULT_CLASS:
                raise SpecError(f"functional row kind must be one of {list(RESULT_CLASS)}, got {kind!r}")
            tr = ' class="fx"' if kind == "different" else ""
            rows.append(f'<tr{tr}><td><b>{esc(r["path"])}</b></td><td>{rich(r.get("figma"))}</td>'
                        f'<td>{rich(r.get("android"))}</td><td>{rich(r.get("ios"))}</td>'
                        f'<td class="res{RESULT_CLASS[kind]}">{esc(r.get("result"))}</td></tr>')
        how = "".join(f'<p><b>{esc(label)}:</b> {rich(text)}</p>' for label, text in f.get("howTested", []))
        how_block = (f'<h2 style="margin-top:18px;font-size:17px">{esc(self.L["how_tested"])}</h2>'
                     f'<div class="how">{how}</div>') if how else ""
        L = self.L
        return (f'<div class="page"><h2>{esc(f["title"])}</h2>'
                f'<p class="sub" style="max-width:1300px">{rich(f.get("intro"))}</p>'
                f'<table><thead><tr><th style="width:11%">{esc(L["col_path"])}</th>'
                f'<th style="width:19%">{esc(L["col_figma"])}</th><th style="width:27%">{esc(L["col_android"])}</th>'
                f'<th style="width:27%">{esc(L["col_ios"])}</th><th style="width:16%">{esc(L["col_result"])}</th>'
                f'</tr></thead><tbody>{"".join(rows)}</tbody></table>{how_block}{self.foot(page)}</div>')

    def render(self):
        n_detail = -(-len(self.spec.get("blocks", [])) // BLOCKS_PER_PAGE)
        flow, page_h = self.flow_page(last_detail_page=1 + n_detail)
        details = self.detail_pages(first_page=2)
        functional = self.functional_page(page=2 + n_detail)
        lang = esc(self.spec.get("lang", "en"))
        return (f'<!DOCTYPE html>\n<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n<title>{esc(self.title)}</title>\n'
                '<link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600;700;800&display=swap" '
                f'rel="stylesheet">\n<style>{CSS % {"tall": page_h}}</style>\n</head>\n<body>\n'
                f'{flow}\n{"".join(details)}\n{functional}\n</body>\n</html>\n')


def find_chrome():
    for path in CHROME_CANDIDATES:
        if os.path.exists(path):
            return path
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec", help="report.json")
    parser.add_argument("--out", help="PDF path (default: <spec folder>/<pdfName or report>.pdf)")
    parser.add_argument("--html-only", action="store_true")
    args = parser.parse_args()

    spec_path = os.path.abspath(args.spec)
    base = os.path.dirname(spec_path)
    with open(spec_path, encoding="utf-8") as handle:
        spec = json.load(handle)
    report = Report(spec, base)
    try:
        page = report.render()
    except (SpecError, KeyError) as problem:
        raise SystemExit(f"report.json: {problem}")
    html_path = os.path.join(base, "report.html")
    with open(html_path, "w", encoding="utf-8") as handle:
        handle.write(page)
    print(f"html: {html_path}")
    if report.missing:
        print("missing images (rendered empty):", *sorted(set(report.missing)), sep="\n  ", file=sys.stderr)
    if args.html_only:
        return 1 if report.missing else 0

    chrome = find_chrome()
    if not chrome:
        raise SystemExit("no Chrome/Chromium/Edge found: open report.html and print it to PDF by hand")
    pdf = os.path.abspath(os.path.expanduser(args.out or os.path.join(base, spec.get("pdfName", "report") + ".pdf")))
    result = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                             "--virtual-time-budget=8000", f"--print-to-pdf={pdf}", "file://" + html_path],
                            capture_output=True, text=True)
    if result.returncode != 0 or not os.path.exists(pdf):
        raise SystemExit(f"Chrome failed ({result.returncode}): {result.stderr.strip()[-600:]}")
    print(f"pdf: {pdf}")
    return 1 if report.missing else 0


if __name__ == "__main__":
    sys.exit(main())
