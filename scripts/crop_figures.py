#!/usr/bin/env python3
"""Crop the book's 14 figures from the full-resolution page images into artwork/figures/fig01.png … fig14.png.

    python3 scripts/crop_figures.py

Each figure sits between the last line of text above it and its caption ("FIG. 1."). Apple Vision finds those lines
on the page image (scripts/tools/vision_boxes.swift, compiled on first use); the crop is then trimmed to the ink, and
the paper is whitened. Needs the page images (original/…page images.zip, see read_scan.py), macOS with Xcode's
command-line tools, opj_decompress (brew install openjpeg) and Pillow.
"""
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "original" / "An Experiment with Time (1929, 2nd ed.) - page images.zip"
HELPER_SRC = ROOT / "scripts" / "tools" / "vision_boxes.swift"
OUT = ROOT / "artwork" / "figures"

# scan page of each figure
FIGURE_PAGES = {1: 110, 2: 123, 3: 125, 4: 126, 5: 136, 6: 139, 7: 142, 8: 145, 9: 147, 10: 156, 11: 167, 12: 173,
                13: 190, 14: 209}


def prose(t):
    """A line of the text rather than a label inside a figure."""
    return bool(re.search(r"\)\.$", t)) or len(re.findall(r"\b[a-z]{2,}\b", t)) >= 2 or len(t) > 25


def main():
    if not IMAGES.exists():
        sys.exit(f"Needs the page images: {IMAGES.relative_to(ROOT)} (see scripts/read_scan.py)")
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        exe = tmp / "vision_boxes"
        subprocess.run(["swiftc", "-O", str(HELPER_SRC), "-o", str(exe)], check=True)
        z = zipfile.ZipFile(IMAGES)
        jp2 = sorted(n for n in z.namelist() if n.endswith(".jp2"))       # leaf 0 is scan page 1
        for n, pdf in FIGURE_PAGES.items():
            src, png = tmp / "page.jp2", tmp / f"p{pdf}.png"
            src.write_bytes(z.read(jp2[pdf - 1]))
            subprocess.run(["opj_decompress", "-i", str(src), "-o", str(png)], capture_output=True, check=True)
            lines = []
            for row in subprocess.run([str(exe), str(png)], capture_output=True, text=True, check=True).stdout.splitlines()[1:]:
                x0, y0, x1, y1, t = row.split("\t", 4)
                lines.append((int(x0), int(y0), int(x1), int(y1), t))
            cap = next(l for l in lines if re.match(r"F[iI]G[.,]?\s", l[4]))
            wide = [l for l in lines if l[2] - l[0] > 900]
            top = max(l[3] for l in lines if l[3] < cap[1] - 20 and prose(l[4])) + 8
            left, right = min(l[0] for l in wide) - 20, max(l[2] for l in wide) + 20
            region = Image.open(png).convert("L").crop((left, top, right, cap[1] - 5))
            ink = region.point(lambda v: 255 if v < 140 else 0).getbbox()
            pad = 25
            fig = region.crop((max(0, ink[0] - pad), max(0, ink[1] - pad),
                               min(region.width, ink[2] + pad), min(region.height, ink[3] + pad)))
            fig = fig.point(lambda v: 255 if v > 215 else int(v * 255 / 215))
            fig.convert("RGB").save(OUT / f"fig{n:02d}.png", optimize=True)    # RGB: KOReader shows grayscale as a blank box
            print(f"Fig. {n}: scan page {pdf}, {fig.width} × {fig.height}")


if __name__ == "__main__":
    main()
