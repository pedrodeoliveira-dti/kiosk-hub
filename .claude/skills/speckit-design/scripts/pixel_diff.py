#!/usr/bin/env python3
"""Pixel diff between a Figma baseline PNG and a device screenshot PNG. Standard library only.

Usage:
  python3 -I .claude/skills/speckit-design/scripts/pixel_diff.py --figma <baseline.png> --actual <screenshot.png> --out <dir>
         [--ignore-top-pct 3.0] [--tolerance 40] [--threshold 98]

- Decodes 8-bit RGB/RGBA/greyscale, non-interlaced PNGs (what Figma, `xcrun simctl io screenshot` and
  `adb exec-out screencap -p` produce). Alpha is composited over white.
- The actual image is resized (nearest neighbour) to the baseline size. If the aspect ratios differ by more than
  2% (e.g. a 16:10 Android tablet against the 1194x834 iPad canvas) the result is flagged `aspect_mismatch` and
  is advisory only.
- `--ignore-top-pct` masks the status bar band (the device draws it, Figma doesn't). Default 3% of the height
  (~24pt on a 834pt-tall iPad canvas).
- A pixel differs when any channel differs by more than `--tolerance` (absorbs anti-aliasing and font hinting).
- Writes <out>/diff.png (baseline faded, differing pixels red) and <out>/result.json; prints the JSON.
"""
import argparse, json, os, struct, sys, zlib


def read_png(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path}: not a PNG")
    pos, idat, w = 8, [], None
    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", chunk)
            if depth != 8 or interlace != 0 or color not in (0, 2, 4, 6):
                raise ValueError(f"{path}: unsupported PNG (depth={depth}, color={color}, interlace={interlace})")
        elif ctype == b"IDAT":
            idat.append(chunk)
        elif ctype == b"IEND":
            break
    bpp = {0: 1, 2: 3, 4: 2, 6: 4}[color]
    raw = zlib.decompress(b"".join(idat))
    stride = w * bpp
    out = bytearray(h * stride)
    prev = bytearray(stride)
    i = 0
    for y in range(h):
        ft = raw[i]; i += 1
        line = bytearray(raw[i:i + stride]); i += stride
        if ft == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 255
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif ft == 3:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        out[y * stride:(y + 1) * stride] = line
        prev = line
    # Normalise to RGB over white.
    rgb = bytearray(w * h * 3)
    for p in range(w * h):
        s = p * bpp
        if color == 2:
            r, g, b, a = out[s], out[s + 1], out[s + 2], 255
        elif color == 6:
            r, g, b, a = out[s], out[s + 1], out[s + 2], out[s + 3]
        elif color == 0:
            r = g = b = out[s]; a = 255
        else:
            r = g = b = out[s]; a = out[s + 1]
        if a != 255:
            r = (r * a + 255 * (255 - a)) // 255
            g = (g * a + 255 * (255 - a)) // 255
            b = (b * a + 255 * (255 - a)) // 255
        rgb[p * 3:p * 3 + 3] = bytes((r, g, b))
    return w, h, rgb


def write_png(path, w, h, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * w * 3:(y + 1) * w * 3]) for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--figma", required=True)
    ap.add_argument("--actual", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ignore-top-pct", type=float, default=3.0)
    ap.add_argument("--tolerance", type=int, default=40)
    ap.add_argument("--threshold", type=float, default=98.0)
    ap.add_argument("--region", help="x,y,w,h in actual-screenshot pixels: crop the screenshot before comparing "
                                     "(use with a section/modal baseline)")
    a = ap.parse_args()

    bw, bh, base = read_png(a.figma)
    aw, ah, act = read_png(a.actual)
    if a.region:
        rx, ry, rw, rh = (int(v) for v in a.region.split(","))
        rx, ry = max(0, rx), max(0, ry)
        rw, rh = min(rw, aw - rx), min(rh, ah - ry)
        cropped = bytearray(rw * rh * 3)
        for y in range(rh):
            s = ((ry + y) * aw + rx) * 3
            cropped[y * rw * 3:(y + 1) * rw * 3] = act[s:s + rw * 3]
        aw, ah, act = rw, rh, cropped
        a.ignore_top_pct = 0.0  # a section crop has no status bar
    aspect_mismatch = abs((aw / ah) - (bw / bh)) / (bw / bh) > 0.02
    top = int(bh * a.ignore_top_pct / 100)
    diff_img = bytearray(bw * bh * 3)
    differing = compared = 0
    xmap = [min(aw - 1, x * aw // bw) for x in range(bw)]
    for y in range(bh):
        sy = min(ah - 1, y * ah // bh)
        for x in range(bw):
            bi = (y * bw + x) * 3
            ai = (sy * aw + xmap[x]) * 3
            r, g, b = base[bi], base[bi + 1], base[bi + 2]
            grey = 255 - ((255 - (r * 30 + g * 59 + b * 11) // 100) // 4)
            if y < top:
                diff_img[bi:bi + 3] = bytes((grey, grey, grey))
                continue
            compared += 1
            if max(abs(r - act[ai]), abs(g - act[ai + 1]), abs(b - act[ai + 2])) > a.tolerance:
                differing += 1
                diff_img[bi:bi + 3] = b"\xff\x00\x00"
            else:
                diff_img[bi:bi + 3] = bytes((grey, grey, grey))
    os.makedirs(a.out, exist_ok=True)
    write_png(os.path.join(a.out, "diff.png"), bw, bh, diff_img)
    similarity = round(100.0 * (1 - differing / compared), 2) if compared else 0.0
    verdict = "advisory" if aspect_mismatch else ("pass" if similarity >= a.threshold else "fail")
    result = {
        "figma": a.figma, "actual": a.actual, "baseline_size": [bw, bh], "actual_size": [aw, ah],
        "aspect_mismatch": aspect_mismatch, "ignored_top_px": top, "tolerance": a.tolerance,
        "differing_px": differing, "compared_px": compared, "similarity_pct": similarity,
        "threshold_pct": a.threshold, "verdict": verdict, "diff_png": os.path.join(a.out, "diff.png"),
    }
    with open(os.path.join(a.out, "result.json"), "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(2)
