#!/usr/bin/env python3
"""Compare the edition with Faded Page's text of the book, word by word, and write proofreading/retyped.md.

    python3 scripts/compare_retyped.py

The worklist (find_ocr_errors.py) lists a word when both of the scan's other readings, the Internet Archive's OCR and
Apple Vision's, disagree with the edition. A misreading that the OCR shares with one of them is not listed there.
Faded Page's e-book (Distributed Proofreaders Canada, 2018) was proofread by hand, so its mistakes are not an OCR's:
where it differs from the edition, and one of the readings has its word, the edition is probably wrong. Those are
the worklist part of this file, which must be cleared like the worklist: fix the edition in PROOFREADING, or record
the reading in proofreading/book-errors.md as `Retyped: word, p. N`.

Faded Page's text is of the 1939 "new edition", which is the third (1934) with its new introduction, notes and
appendix: those show up as longer passages. The other differences are its slips, its spellings, and Dunne's small
changes after 1929, listed for reading through, not for clearing.

The Faded Page text is in the public domain in Canada, not everywhere, so it is not in the repository: save
https://www.fadedpage.com/books/20181016/html.php as original/An Experiment with Time (1939) - FadedPage text.html
to run this. Without it, the script says so and leaves retyped.md as it is.
"""
import html
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_epub import page_label  # noqa: E402
from find_ocr_errors import align, edition_pages, reading, tokens  # noqa: E402

RETYPED = ROOT / "original" / "An Experiment with Time (1939) - FadedPage text.html"
BODY_PAGES = range(6, 223)          # as in find_ocr_errors.py: pp. i–iv are rebuilt as the title page
READINGS = ("ia", "vision")
OUT = ROOT / "proofreading" / "retyped.md"
SETTLED = ROOT / "proofreading" / "book-errors.md"
LONG = 12          # a run longer than this is a passage one text has and the other lacks


def retyped_tokens():
    """Faded Page's text, each footnote put back after the paragraph that refers to it (the edition's are at the
    foot of their page, which is near)."""
    h = RETYPED.read_text(encoding="utf-8")
    h = h[h.find("<body"):]
    notes = {}

    def note(m):
        notes[m.group(1)] = m.group(2)
        return ""
    h = re.sub(r"<div class='footnote'>.*?id='(f[\d_]+)'.*?</td><td>(.*?)</td></tr>\s*</table>\s*</div>", note, h,
               flags=re.S)
    out = []
    for para in re.split(r"(?=<p\b|<h\d|<div)", h):
        refs = re.findall(r"<a href='#(f[\d_]+)'[^>]*>.*?</a>", para, flags=re.S)
        para = re.sub(r"<a href='#f[\d_]+'[^>]*>.*?</a>", "", para, flags=re.S)
        out.append(para + "".join(" " + notes.get(r, "") for r in refs))
    text = html.unescape(re.sub(r"<[^>]+>", " ", "\n".join(out)))
    return tokens(text)


def settled():
    out = set()
    if SETTLED.exists():
        for word, page in re.findall(r"Retyped: `?([^`,|]+?)`?, p\. ([0-9ivx]+)", SETTLED.read_text(encoding="utf-8")):
            out.add((page, " ".join(tokens(word))))
    return out


def main():
    if not RETYPED.exists():
        print(f"No {RETYPED.relative_to(ROOT)} (it is not in the repository): {OUT.relative_to(ROOT)} left as it is")
        return
    pages = edition_pages()
    ed, where, ga, vi = [], [], [], []           # the edition's words, their page, and the readings' words there
    for pdf in BODY_PAGES:
        label = page_label(pdf)
        if label not in pages:
            continue
        words = tokens(pages[label])
        a, b = (tokens(reading(kind, pdf)) for kind in READINGS)
        ma, ia = align(words, a) if a else ([None] * len(words), {})
        mb, ib = align(words, b) if b else ([None] * len(words), {})
        for i, w in enumerate(words):
            ed.append(w)
            where.append((label, pdf))
            ga.append((ma[i], ia.get(i, [])))
            vi.append((mb[i], ib.get(i, [])))
    rt = retyped_tokens()
    done = settled()

    def readings_have(i1, i2, want):
        """Does either reading of the edition's words i1:i2 give Faded Page's words?"""
        for r in (ga, vi):
            got = []
            for i in range(i1, i2):
                got += r[i][1] + ([r[i][0]] if r[i][0] else [])
            if i2 < len(r):
                got += r[i2][1]                   # words the reading has before the next edition word
            if got == want:
                return True
        return False

    def ctx(i, n=5):
        return " ".join(ed[max(0, i - n):i])

    suspect, other, passages = [], [], []
    for op, i1, i2, j1, j2 in SequenceMatcher(None, ed, rt, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        k = min(i1, len(ed) - 1)
        label, pdf = where[k]
        edw, rtw = " ".join(ed[i1:i2]), " ".join(rt[j1:j2])
        if max(i2 - i1, j2 - j1) > LONG:
            passages.append((label, i2 - i1, j2 - j1, ctx(i1), edw[:80], rtw[:80]))
            continue
        if op == "delete" and all(w.isdigit() or w == "fig" for w in ed[i1:i2]):
            continue       # captions and note numbers
        if edw.replace(" ", "") == rtw.replace(" ", ""):
            continue       # a word broken by a page marker ("border ing"), or joined differently ("dream images")
        row = (f"p. {label} (scan {pdf})", edw or "—", rtw or "—",
               f"{ctx(i1)} *{edw or '^'}* {' '.join(ed[i2:i2 + 5])}")        # not bold: a bold number is a count
        if readings_have(i1, i2, rt[j1:j2]) and (label, edw) not in done:
            suspect.append(row)
        else:
            other.append(row)

    lines = ["# The edition and Faded Page's text", "",
             "Written by `scripts/compare_retyped.py`: the edition compared word by word with Faded Page's e-book of "
             "the 1939 edition, proofread by hand. Check the first list against the scan: fix the edition in "
             "`PROOFREADING` in `scripts/build_epub.py`, or record the edition's word in "
             "`proofreading/book-errors.md` as `Retyped: word, p. N`.", "",
             f"- Faded Page and a reading of the scan disagree with the edition: **{len(suspect)}**", "",
             f"## Faded Page and a reading of the scan disagree with the edition ({len(suspect)})", ""]
    lines += [f"- {p}: edition `{e}`, Faded Page `{r}` — {c}" for p, e, r, c in suspect] or ["_None._"]
    lines += ["", f"## Other differences ({len(other)})", "",
              "Slips in Faded Page's text, its spellings, Dunne's later changes, and misprints kept as printed: for "
              "reading, not clearing.", ""]
    lines += [f"- {p}: edition `{e}`, Faded Page `{r}` — {c}" for p, e, r, c in other]
    lines += ["", f"## Longer passages ({len(passages)})", "",
              "Runs of more than a dozen words: the front matter, the 1934 additions, and notes placed apart.", ""]
    # Faded Page's wording of these is left out: its later text is not in the public domain everywhere
    lines += [f"- p. {p}: {n} words in the edition, {m} in Faded Page, after “{c}”" + (f": edition `{e}…`" if n else "")
              for p, n, m, c, e, r in passages]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(suspect)} to check, {len(other)} other differences, "
          f"{len(passages)} longer passages")


if __name__ == "__main__":
    main()
