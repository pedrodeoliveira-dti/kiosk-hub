#!/usr/bin/env python3
"""Build the design review PDF of a work item from its refinement images. Standard library + macOS `sips`.

Usage:
  python3 -I .claude/skills/speckit-finish/scripts/design_review_pdf.py <work item folder | refinement folder>
         [--out <file.pdf>] [--max-px 1600]

Pages, in order:
  1. Cover: the finish.md title, its VMS.Kiosk.Mobile verdict, date and head lines.
  2. Android vs iPad: one page per row of finish.md's "**Screenshot map**" table, both images side by side.
  3. Figma baselines: refinement/screenshots/*.png, labelled with design.md's node table.
  4. Other evidence: every other PNG in refinement/smoke-tests-screenshots/, except portrait captures (ADR-0002),
     `finding-*` (defect evidence) and files whose name contains `stg` (real data).

Default output: <refinement>/design-review-ADO-<id>.pdf. The hub's .gitignore ignores *.pdf; never commit it.
Each PNG is converted to JPEG (longest side --max-px) with `sips`, then embedded as DCTDecode, so the PDF stays small.
"""
import argparse, datetime, os, re, shutil, struct, subprocess, sys, tempfile

PAGE_W, PAGE_H, MARGIN = 1190.55, 841.89, 36.0  # A3 landscape, in points
CAPTION = 28.0
EXCLUDE = re.compile(r"portrait|^finding-|stg", re.IGNORECASE)
TEXT_MAP = {"—": "-", "–": "-", "✓": "check", "✕": "x", "→": "->", "’": "'", "“": '"', "”": '"', "…": "..."}


def pdf_text(s):
    out = []
    for ch in s:
        ch = TEXT_MAP.get(ch, ch)
        out.append(ch if all(ord(c) < 256 for c in ch) else "?")
    s = "".join(out)
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def jpeg_size(data):
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h, data[i + 9]
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    raise ValueError("no SOF marker")


class Pdf:
    def __init__(self):
        self.objects, self.pages = [], []

    def add(self, body):
        self.objects.append(body)
        return len(self.objects)

    def image(self, jpeg):
        w, h, comps = jpeg_size(jpeg)
        space = "/DeviceGray" if comps == 1 else "/DeviceRGB"
        head = (f"<< /Type /XObject /Subtype /Image /Width {w} /Height {h} /ColorSpace {space} "
                f"/BitsPerComponent 8 /Filter /DCTDecode /Length {len(jpeg)} >>\nstream\n").encode()
        return self.add(head + jpeg + b"\nendstream"), w, h

    def page(self, ops, images):
        content = "\n".join(ops).encode("latin-1")
        cid = self.add(f"<< /Length {len(content)} >>\nstream\n".encode() + content + b"\nendstream")
        xobj = " ".join(f"/Im{n} {oid} 0 R" for n, oid in images)
        self.pages.append((cid, xobj))

    def write(self, path):
        font = self.add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
        bold = self.add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
        pages_id = len(self.objects) + len(self.pages) + 1
        kids = []
        for cid, xobj in self.pages:
            res = f"<< /Font << /F1 {font} 0 R /F2 {bold} 0 R >> /XObject << {xobj} >> >>"
            kids.append(self.add(f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_W} {PAGE_H}] "
                                 f"/Resources {res} /Contents {cid} 0 R >>".encode()))
        self.add(f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {len(kids)} >>".encode())
        catalog = self.add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode())
        out, offsets = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"), []
        for n, body in enumerate(self.objects, 1):
            offsets.append(len(out))
            out += f"{n} 0 obj\n".encode() + body + b"\nendobj\n"
        xref = len(out)
        out += f"xref\n0 {len(self.objects) + 1}\n0000000000 65535 f \n".encode()
        out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
        out += f"trailer\n<< /Size {len(self.objects) + 1} /Root {catalog} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
        with open(path, "wb") as f:
            f.write(out)


def text(x, y, size, s, bold=False):
    return f"BT /{'F2' if bold else 'F1'} {size} Tf {x:.1f} {y:.1f} Td ({pdf_text(s)}) Tj ET"


def to_jpeg(png, tmp, max_px):
    out = os.path.join(tmp, f"{len(os.listdir(tmp))}.jpg")
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "80", "-Z", str(max_px), png,
                    "--out", out], check=True, capture_output=True)
    with open(out, "rb") as f:
        return f.read()


def place(pdf, page_imgs, ops, jpeg, x, y, w, h, caption):
    oid, iw, ih = pdf.image(jpeg)
    scale = min(w / iw, (h - CAPTION) / ih)
    dw, dh = iw * scale, ih * scale
    dx, dy = x + (w - dw) / 2, y + (h - CAPTION - dh)
    n = len(page_imgs)
    page_imgs.append((n, oid))
    ops.append(f"q {dw:.2f} 0 0 {dh:.2f} {dx:.2f} {dy:.2f} cm /Im{n} Do Q")
    ops.append(f"0.6 G 0.5 w {dx:.2f} {dy:.2f} {dw:.2f} {dh:.2f} re S 0 G")
    ops.append(text(x, y + h - 16, 11, caption))


def header(ops, title, subtitle):
    ops.append(text(MARGIN, PAGE_H - MARGIN - 18, 18, title, bold=True))
    if subtitle:
        ops.append(text(MARGIN, PAGE_H - MARGIN - 38, 11, subtitle))


def screenshot_map(finish):
    rows, inside = [], False
    for line in finish.splitlines():
        if line.startswith("**Screenshot map**"):
            inside = True
            continue
        if inside:
            if not line.startswith("|"):
                if rows:
                    break
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 3 or set(cells[1]) <= set("-: ") or cells[0].lower() == "row":
                continue
            pick = lambda c: (re.search(r"[\w.\-]+\.png", c) or [None])[0]
            rows.append((cells[0], pick(cells[1]), pick(cells[2])))
    return rows


def figma_labels(design):
    labels = {}
    for line in design.splitlines():
        m = re.match(r"\|\s*(\d+:\d+)\s*\|\s*([^|]+)\|\s*([^|]*)\|", line)
        if m and m.group(1) not in labels:
            labels[m.group(1)] = f"{m.group(2).strip()} - {m.group(3).strip()}".strip(" -")
    return labels


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out")
    ap.add_argument("--max-px", type=int, default=1600)
    a = ap.parse_args()
    if not shutil.which("sips"):
        sys.exit("sips not found (macOS only)")
    ref = a.folder if os.path.basename(os.path.normpath(a.folder)) == "refinement" else os.path.join(a.folder, "refinement")
    read = lambda n: open(os.path.join(ref, n), encoding="utf-8").read() if os.path.exists(os.path.join(ref, n)) else ""
    finish, design = read("finish.md"), read("design.md")
    shots, base = os.path.join(ref, "smoke-tests-screenshots"), os.path.join(ref, "screenshots")
    wid = (re.search(r"ADO-(\d+)", os.path.abspath(ref)) or [None, "work-item"])[1]
    out = a.out or os.path.join(ref, f"design-review-ADO-{wid}.pdf")

    pdf, tmp, used = Pdf(), tempfile.mkdtemp(), set()
    try:
        title = (re.search(r"^# Finish: (.+)$", finish, re.M) or [None, f"ADO-{wid}"])[1]
        verdict = (re.search(r"^## Verdict — VMS\.Kiosk\.Mobile\n\*\*Verdict\*\*: ([^\n]+)", finish, re.M) or [None, ""])[1]
        head = (re.search(r"^\*\*Date\*\*:[^\n]+", finish, re.M) or [""])[0].replace("**", "")
        ops = [text(MARGIN, PAGE_H / 2 + 60, 28, "Design review", bold=True), text(MARGIN, PAGE_H / 2 + 20, 18, title),
               text(MARGIN, PAGE_H / 2 - 10, 12, f"Verdict: {verdict.split('. ')[0].rstrip('.:')[:150]}"), text(MARGIN, PAGE_H / 2 - 30, 12, head),
               text(MARGIN, PAGE_H / 2 - 50, 12, f"Generated {datetime.date.today().isoformat()} - landscape only; "
                                                 "live data on the devices differs from Figma by design")]
        pdf.page(ops, [])

        for label, android, ipad in screenshot_map(finish):
            ops, imgs = [], []
            header(ops, label, "Android tablet (left) vs iPad (right)")
            box_w, box_h = (PAGE_W - 3 * MARGIN) / 2, PAGE_H - 2 * MARGIN - 60
            for i, (name, platform) in enumerate(((android, "Android"), (ipad, "iPad"))):
                x = MARGIN + i * (box_w + MARGIN)
                if name and os.path.exists(os.path.join(shots, name)):
                    used.add(name)
                    place(pdf, imgs, ops, to_jpeg(os.path.join(shots, name), tmp, a.max_px), x, MARGIN, box_w, box_h,
                          f"{platform}: {name}")
                else:
                    ops.append(text(x, MARGIN + box_h - 16, 11, f"{platform}: no capture"))
            pdf.page(ops, imgs)

        labels = figma_labels(design)
        for name in sorted(f for f in os.listdir(base) if f.endswith(".png")) if os.path.isdir(base) else []:
            node = name.replace("-figma.png", "").replace("-", ":", 1)
            ops, imgs = [], []
            header(ops, f"Figma {node}", labels.get(node, ""))
            place(pdf, imgs, ops, to_jpeg(os.path.join(base, name), tmp, a.max_px), MARGIN, MARGIN,
                  PAGE_W - 2 * MARGIN, PAGE_H - 2 * MARGIN - 60, name)
            pdf.page(ops, imgs)

        others = sorted(f for f in os.listdir(shots) if f.endswith(".png") and f not in used
                        and not EXCLUDE.search(f)) if os.path.isdir(shots) else []
        for name in others:
            ops, imgs = [], []
            header(ops, "Other evidence", name)
            place(pdf, imgs, ops, to_jpeg(os.path.join(shots, name), tmp, a.max_px), MARGIN, MARGIN,
                  PAGE_W - 2 * MARGIN, PAGE_H - 2 * MARGIN - 60, name)
            pdf.page(ops, imgs)

        pdf.write(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{out}  ({len(pdf.pages)} pages, {os.path.getsize(out) // 1024} KB)")


if __name__ == "__main__":
    main()
