#!/usr/bin/env python3
"""Find the passages the book sets in smaller type, and write proofreading/small-print.md.

    python3 scripts/find_small_print.py

Dunne set some paragraphs in smaller print, "written more particularly for specialists" (Chapter I). The OCR does
not say which. Smaller type fits more letters on a line, so this measures, in the Internet Archive's hOCR, the letters
per pixel of every full-width line: about 33 per 1,000 pixels in the main text, 36 and more in the small print. A
paragraph with two or more such lines counts as small print; a short paragraph (no full lines to measure) counts as
small print when the paragraphs either side of it do, and once a stretch of small print has begun, 35 is enough. Footnotes are left out: the edition sets them small anyway.

The paragraphs found are matched to the OCR's by aligning the two texts word by word, and listed by scan page and the
words they begin with. The build sets them in a smaller size.
"""
import html
import re
import statistics
import sys
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_epub  # noqa: E402

HOCR = ROOT / "original" / "An Experiment with Time (1929, 2nd ed.) - Internet Archive hOCR.html"
OUT = ROOT / "proofreading" / "small-print.md"
SMALL = 36.0
WORD = re.compile(r"[A-Za-z0-9]+")


def hocr_paragraphs():
    """{scan page: [(letters per 1,000 px or None, words)]}"""
    text = HOCR.read_text(encoding="utf-8")
    out = {}
    for pdf, page in enumerate(re.split(r'<div class="ocr_page"', text)[1:], 1):
        pars = []
        for par in re.split(r'class="ocr_par"', page)[1:]:
            lines = []
            for m in re.finditer(r'class="ocr_line"[^>]*bbox (\d+) (\d+) (\d+) (\d+)(.*?)(?=class="ocr_line"|$)', par, re.S):
                words = [html.unescape(w) for w in re.findall(r'class="ocrx_word"[^>]*>([^<]*)<', m.group(5))]
                lines.append((int(m.group(3)) - int(m.group(1)), " ".join(words)))
            pars.append(lines)
        widest = max((w for p in pars for w, _ in p), default=0)
        result = []
        for p in pars:
            dens = [len(t) / w * 1000 for w, t in p if w > 0.9 * widest and len(t) > 20]
            result.append((statistics.median(dens) if len(dens) >= 2 else None, " ".join(t for _, t in p)))
        out[pdf] = result
    return out


def main():
    pages = build_epub.load_pages(italics=False)
    hocr = hocr_paragraphs()
    # a flat run of paragraphs through the book, so that short ones can follow their neighbours across pages
    flat = [(pdf, d, t) for pdf in sorted(hocr) if 10 <= pdf <= 215 for d, t in hocr[pdf] if t.strip()]
    small = [d is not None and d >= SMALL for _, d, _ in flat]
    for i in range(1, len(flat)):                     # a stretch of small print carries on down to 35
        d = flat[i][1]
        if not small[i] and d is not None and d >= SMALL - 1 and small[i - 1]:
            small[i] = True
    for i, (_, d, t) in enumerate(flat):
        if d is None and 0 < i < len(flat) - 1 and small[i - 1] and small[i + 1]:
            small[i] = True
    rows = []
    for pdf in sorted({p for p, _, _ in flat}):
        text = pages.get(pdf, "")
        if not text:
            continue
        scan_tok, scan_small = [], []
        for (p, d, t), s in zip(flat, small):
            if p == pdf:
                is_note = t.lstrip(" -|").startswith("*")
                for w in WORD.findall(t):
                    scan_tok.append(w.lower())
                    scan_small.append(s and not is_note)
        ocr = [(m.group().lower(), m.start(), m.end()) for m in WORD.finditer(text)]
        flag = [False] * len(ocr)
        for op, i1, i2, j1, j2 in SequenceMatcher(None, [t for t, _, _ in ocr], scan_tok, autojunk=False).get_opcodes():
            if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
                for k in range(i2 - i1):
                    flag[i1 + k] = scan_small[j1 + k]
        for m in re.finditer(r"[^\n](?:.|\n(?!\n))*", text):
            block = m.group()
            if block.startswith(("<", "#", "* ")) or re.fullmatch(r"[*\s]+", block):
                continue
            inside = [i for i, (_, a, b) in enumerate(ocr) if m.start() <= a and b <= m.end()]
            if inside and sum(flag[i] for i in inside) > 0.6 * len(inside):
                rows.append((pdf, " ".join(block.split()[:8])))
    lines = ["# Small print", "",
             "Written by `scripts/find_small_print.py`: the paragraphs the book sets in smaller type, found by the "
             "number of letters on a line. The build sets them smaller. Delete a wrong row, or add a missed one.", "",
             f"{len(rows)} paragraphs.", "",
             "| scan page | paragraph begins |", "| --- | --- |"]
    lines += [f"| {p} | {b} |" for p, b in rows]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(rows)} paragraphs")


if __name__ == "__main__":
    main()
