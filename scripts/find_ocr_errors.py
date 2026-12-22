#!/usr/bin/env python3
"""Compare the edition with two independent readings of the scan, word by word, and write proofreading/worklist.md.

    python3 scripts/find_ocr_errors.py

The edition's text comes from the built EPUB, so the worklist checks what readers get, after the build's own
changes. The readings are the Internet Archive's OCR and Apple Vision (proofreading/readings/, made by
read_scan.py). Each printed page of the edition is aligned with each reading; a word is listed when

  - both readings agree with each other and not with the edition ("Both readings disagree"), or
  - both readings have words at the same place that the edition lacks ("Missing from the edition"), or
  - neither reading has the edition's word ("Only in the edition").

Two OCRs rarely make the same mistake, so the first two kinds are usually the edition's mistakes. Settled cases go
into proofreading/book-errors.md as "Reading:" rows, with the page and the word, and are not listed again.
"""
import html
import unicodedata
import re
import sys
import zipfile
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_epub import page_label  # noqa: E402

EPUB = ROOT / "build" / "An Experiment with Time.epub"
READINGS = ROOT / "proofreading" / "readings"
OUT = ROOT / "proofreading" / "worklist.md"
SETTLED = ROOT / "proofreading" / "book-errors.md"


def norm_word(w):
    w = w.lower().replace("’", "'").replace("‘", "'")
    w = re.sub(r"^'+|'+$", "", w)
    return w


def tokens(text):
    """Words, case and punctuation ignored. Hyphens are dropped, so "enor-/mous" and "sought-for" compare equal
    whichever way a line end split them."""
    text = text.replace("′", "'").replace("″", "''")
    text = re.sub(r"-\s*\n\s*", "", text)          # line-end hyphens in the readings
    text = re.sub(r"(?<=\w)-(?=\w)", "", text)
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))     # Brahmā
    text = text.replace("æ", "ae").replace("Æ", "Ae").replace("œ", "oe").replace("Œ", "Oe")      # anæsthesia
    return [norm_word(w) for w in re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)*", text) if norm_word(w)]


# ---------------------------------------------------------------------------------------------------------------
# The edition, page by page
# ---------------------------------------------------------------------------------------------------------------

def edition_pages():
    z = zipfile.ZipFile(EPUB)
    opf = z.read("OEBPS/package.opf").decode()
    items = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)"', opf))
    spine = [items[i] for i in re.findall(r'<itemref idref="([^"]+)"', opf)]
    pages, foot = defaultdict(str), defaultdict(str)
    for f in spine:
        x = z.read(f"OEBPS/{f}").decode()
        x = re.sub(r'<div class="chapter-header">.*?</div>', "", x, flags=re.S)
        x = re.sub(r'<p class="(readers-note|az-bar)[^"]*">.*?</p>', "", x, flags=re.S)
        x = re.sub(r'<h2 class="idx-letter"[^>]*>(<span class="pb"[^>]*></span>)*[^<]*</h2>',
                   lambda m: m.group(1) or "", x)
        # footnotes go back to the page they are printed on
        notes = re.findall(r'<aside class="footnote".*?</aside>', x, flags=re.S)
        x = re.sub(r'<section class="footnotes".*?</section>', "", x, flags=re.S)
        for n in notes:
            m = re.search(r'\(p\. ([^)]+)\)</span>', n)
            foot[m.group(1)] += "\n" + re.sub(r"<[^>]+>", " ", n.replace(m.group(0), ""))
        x = re.sub(r'<a class="fn-ref"[^>]*>\*</a>', "", x)
        x = x[x.find("<body"):]
        parts = re.split(r'<span class="pb" id="p([^"]+)"[^>]*></span>', x)
        for k in range(1, len(parts), 2):
            pages[parts[k]] += "\n" + html.unescape(re.sub(r"<[^>]+>", " ", parts[k + 1]))
    for label, t in foot.items():                     # footnotes are printed at the foot of the page
        pages[label] += "\n" + html.unescape(t)
    return pages


# ---------------------------------------------------------------------------------------------------------------
# The readings
# ---------------------------------------------------------------------------------------------------------------

HEAD = re.compile(r"^\s*(\d{1,3}\]?|[0-9IlO]{1,3}|[ivx]+)?\s*(AN EXPERIMENT WITH TIME)?\s*(\d{1,3}|[0-9IlO!]{1,3}\.?|[ivx]+)?\s*$")


def reading(kind, pdf):
    f = READINGS / kind / f"{pdf:03d}.txt"
    if not f.exists():
        return ""
    lines = f.read_text(encoding="utf-8").splitlines()
    out = []
    for i, l in enumerate(lines):
        s = l.strip()
        if i < 3 and (HEAD.match(s) or "EXPERIMENT WITH" in s.upper()):
            continue                                  # running title and page number
        if re.fullmatch(r"(PART\.? [IVX]+|CHAPTER [IVXL]+|[*•%.\s]+|NOTE ON THE SECOND EDITION)", s):
            continue
        out.append(l)
    return "\n".join(out)


def align(ed, rd):
    """For each edition word: the reading's word at that place, "" if the reading has none, None if unclear.
    Also the words the reading has before each edition word that the edition lacks."""
    mapped = [None] * len(ed)
    inserted = defaultdict(list)
    for op, i1, i2, j1, j2 in SequenceMatcher(None, ed, rd, autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                mapped[i1 + k] = rd[j1 + k]
        elif op == "delete":
            for k in range(i1, i2):
                mapped[k] = ""
        elif op == "insert":
            inserted[i1] += rd[j1:j2]
    return mapped, inserted


# ---------------------------------------------------------------------------------------------------------------

def settled():
    """(page, word) pairs already checked: "Reading: word, p. N" rows in book-errors.md."""
    out = set()
    if SETTLED.exists():
        for word, page in re.findall(r"Reading: `?([^`,|]+?)`?, p\. ([0-9ivx]+)", SETTLED.read_text(encoding="utf-8")):
            out.add((page, norm_word(word.strip())))
    return out


OLDSTYLE = str.maketrans("ilo", "110")


def context(ed, i, n=5):
    return " ".join(ed[max(0, i - n):i]) + " **" + " ".join(ed[i:i + 1]) + "** " + " ".join(ed[i + 1:i + 1 + n])


def main():
    if not EPUB.exists():
        sys.exit("Build the EPUB first: python3 scripts/build_epub.py")
    pages = edition_pages()
    done = settled()
    disagree, missing, only = [], [], []
    for pdf in range(6, 223):                         # pp. i–iv are rebuilt as the title page
        label = page_label(pdf)
        if label not in pages:
            continue
        ed = tokens(pages[label])
        a, b = tokens(reading("ia", pdf)), tokens(reading("vision", pdf))
        if not ed or not a or not b:
            continue
        ma, ia = align(ed, a)
        mb, ib = align(ed, b)
        where = f"p. {label} (scan {pdf})"
        for i, w in enumerate(ed):
            x, y = ma[i], mb[i]
            if (label, w) in done:
                continue
            if w.isdigit() and x and x.translate(OLDSTYLE) == w:
                continue                                  # the readings take old-style figures for letters (i2, ioi)
            if x and y and x == y and x != w and not (x.startswith(w) and re.fullmatch(r"[0-9il]+", x[len(w):])):
                disagree.append((where, w, x, context(ed, i)))
            elif x == "" and y == "" and not w.isdigit() and w != "fig":    # captions: the readings garble "FIG."
                only.append((where, w, context(ed, i)))
        for i in sorted(set(ia) & set(ib)):
            common = [w for w in ia[i] if w in ib[i] and not re.fullmatch(r"[0-9il]+|[a-z]", w)]   # single letters: labels in a figure
            if " ".join(common) == "some press notices of the first edition":
                continue                                  # the title, which the edition gives as a heading
            if common and not all((label, w) in done for w in common):
                missing.append((where, " ".join(common), context(ed, i) if i < len(ed) else "(end of page)"))

    lines = ["# Proofreading worklist", "",
             "Written by `scripts/find_ocr_errors.py`: the edition compared word by word with two other readings of "
             "the scan (the Internet Archive's OCR and Apple Vision). Check each against the scan. Fix the edition's "
             "mistakes in `PROOFREADING` in `scripts/build_epub.py`; record a reading that is right as printed in "
             "`proofreading/book-errors.md` as `Reading: word, p. N`.", "",
             f"- Both readings disagree with the edition: **{len(disagree)}**",
             f"- Missing from the edition: **{len(missing)}**",
             f"- Only in the edition: **{len(only)}**", ""]
    lines += [f"## Both readings disagree with the edition ({len(disagree)})", ""]
    lines += [f"- {p}: edition `{w}`, readings `{x}` — {c}" for p, w, x, c in disagree] or ["_None._"]
    lines += ["", f"## Missing from the edition ({len(missing)})", ""]
    lines += [f"- {p}: readings have `{w}` before — {c}" for p, w, c in missing] or ["_None._"]
    lines += ["", f"## Only in the edition ({len(only)})", ""]
    lines += [f"- {p}: `{w}` — {c}" for p, w, c in only] or ["_None._"]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(disagree)} disagreements, {len(missing)} missing, {len(only)} only in the edition")


if __name__ == "__main__":
    main()
