#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *An Experiment with Time* (J. W. Dunne, 2nd edition, 1929).

    python3 scripts/build_epub.py      # writes build/An Experiment with Time.epub

Reads the ScanRead.AI OCR in original/, which is never edited, applies the scan-checked corrections in PROOFREADING,
and packages the text with the figures in artwork/figures/ (cropped from the full-resolution page images).

Page numbers: the OCR's `<!-- Page N -->` markers are pages of the scan PDF. PAGE_LABEL turns them into the printed
page numbers. The scan lacks the blank pages 48 and 122, so the offset changes twice.
"""
import html
import re
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OCR = ROOT / "original" / "An Experiment with Time (1929, 2nd ed.) - OCR.md"
FIGURES = ROOT / "artwork" / "figures"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
OUT = ROOT / "build" / "An Experiment with Time.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/an-experiment-with-time/1929"))


# ---------------------------------------------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------------------------------------------

FRONT_LABELS = {2: "i", 3: "ii", 4: "iii", 5: "iv", 6: "v", 7: "vi", 8: "vii", 9: "viii"}


def page_label(pdf):
    """The printed page number of a scan page."""
    if pdf in FRONT_LABELS:
        return FRONT_LABELS[pdf]
    if 10 <= pdf <= 56:
        return str(pdf - 9)      # pp. 1–47
    if 57 <= pdf <= 129:
        return str(pdf - 8)      # pp. 49–121 (p. 48, blank, is not in the scan)
    if 130 <= pdf <= 222:
        return str(pdf - 7)      # pp. 123–215 (p. 122, blank, is not in the scan)
    return None


# Parts and chapters: every chapter starts at the top of a page (scan pages, from the Vision reading of the scan).
PARTS = {
    "I": ("Definitions", 10),
    "II": ("The Puzzle", 38),
    "III": ("The Experiment", 57),
    "IV": ("Temporal Endurance and Temporal Flow", 99),
    "V": ("Serial Time", 130),
}
CHAPTER_STARTS = [
    ("I", 10), ("II", 12), ("III", 18), ("IV", 24), ("V", 30), ("VI", 38), ("VII", 48), ("VIII", 57), ("IX", 64),
    ("X", 66), ("XI", 74), ("XII", 83), ("XIII", 91), ("XIV", 97), ("XV", 99), ("XVI", 101), ("XVII", 103),
    ("XVIII", 114), ("XIX", 121), ("XX", 130), ("XXI", 133), ("XXII", 162), ("XXIII", 172), ("XXIV", 189),
    ("XXV", 199), ("XXVI", 206),
]
INDEX_PAGES = range(216, 221)
PRESS_PAGES = range(221, 223)


# ---------------------------------------------------------------------------------------------------------------
# Corrections, checked against the scan: (scan page, OCR text, corrected text). The OCR text must occur exactly
# once on that page.
# ---------------------------------------------------------------------------------------------------------------

LIST, ROW, CELL = "\x06", "\x07", "\x08"     # a short list in two columns: LIST row ROW row …, each row term CELL text


SIGNED, ADDRESS, LINE = "\x10", "\x11", "\x12"   # a signature, set right; an address, set left; a line break in them


def two_columns(*rows):
    """A list the book sets in two columns (p. 91), as one paragraph for the build."""
    return LIST + ROW.join(f"{a}{CELL}{b}" for a, b in rows)


PROOFREADING = [
    # the signatures, set as printed: the names in small capitals, the letter's address line by line
    (8, "\nJ. W. DUNNE.", "\n" + SIGNED + "J. W. DUNNE."),
    (9, '"Yours truly,\n\n"A. S. EDDINGTON.\n\n“ OBSERVATORY, “ CAMBRIDGE, “ 1928, Feb. 1.”',
     SIGNED + "“Yours truly," + LINE + "“A. S. EDDINGTON.\n\n"
     + ADDRESS + "“OBSERVATORY," + LINE + "“CAMBRIDGE," + LINE + "“1928, Feb. 1.”"),
    # p. 91: the diary of experience, a list in two columns with italic letters and primes
    (99, "a' a pre-presentation of A.\n\na'' a re-presentation (memory) of a'.\n\nA a presentation.\n\n"
         "a a re-presentation of A.",
     two_columns(("<i>a</i>′", "a pre-presentation of <i>A</i>."),
                 ("<i>a</i>″", "a re-presentation (memory) of <i>a</i>′."),
                 ("<i>A</i>", "a presentation."),
                 ("<i>a</i>", "a re-presentation of <i>A</i>."))),
    # p. 27: the OCR gives the last item of the list twice
    (36, "(3) Both processes corroborating each other.\n\n(3) Both processes corroborating each other.",
     "(3) Both processes corroborating each other."),
    # p. 14: a former owner's pencil note in the margin of the scanned copy, not part of the book
    (23, "## But why tainted\n", ""),
    # p. 61: the "hot-cross bun" is a printed symbol, which the OCR cut out as a picture
    (69, "should be marked with a sort of\n\nhot-cross bun, thus :", "should be marked with a sort of hot-cross bun, thus: ⊕"),
    # Fig. 2 and Fig. 8: the letters of the diagrams, read as text
    (123, "A B C\n\nτ — — — τ\n\n", ""),
    (145, "G O H\n\n $ \\rightarrow $ T. I\n\n### Fig. 8", '<div style="text-align: center;">Fig. 8.</div>'),
    # pp. 139 and 145: the OCR's maths markup for an italic pp′
    (146, "$ pp' $", "<i>pp′</i>"),
    (152, "$ pp' $", "<i>pp′</i>"),
    # found by comparing the OCR with two other readings of the scan (scripts/find_ocr_errors.py)
    (41, "having been invalidated home", "having been invalided home"),
    (64, "nineteenths of a", "nine-tenths of a"),
    (73, "attentively revisalizing", "attentively revisualizing"),
    (91, "as showing the 82", "as showing the"),                         # the page number at the foot
    # the OCR "corrected" the book's spelling; kept as printed (see proofreading/book-errors.md)
    (97, "soft, faintly felt", "soft, taintly felt"),
    (117, "Neither of these Relativist additions have any determining influence",
     "Neither of these Relativitist additions have any determinating influence"),
    (145, "a spatial cross-section", "a spacial cross-section"),
    (180, "relations of spatial position and spatial motion", "relations of spacial position and spacial motion"),
    (199, "shortly before the Relativist landsilde", "shortly before the Relativitist landsilde"),
    (222, "unusual that I fear it may be passed over", "unusal that I fear it may be passed over"),
    # pp. 8 and 22: run-in headings in small capitals, which the OCR gave in lower case
    (17, "Physics.—", "PHYSICS.—"),
    (31, "Generic Images.—", "GENERIC IMAGES.—"),
    # p. 212: the heading of the index to Part V
    (219, "Action, 159, 192 et seq.", "## PART V\n\nAction, 159, 192 et seq."),
]

# Footnotes the OCR left out, by the scan page where they are printed.
DROPPED_FOOTNOTES = {
    107: "I am indebted to Mr. Edwin Slosson for this piece of information.",
    122: "See also the criticism of Bergsonism in the third section of the present chapter.",
}


# ---------------------------------------------------------------------------------------------------------------
# Reading the OCR
# ---------------------------------------------------------------------------------------------------------------

# Dunne numbers his Times, fields and observers ("Time 1", "field 1", "observer 1"). The book's old-style figure 1
# looks like a capital I, and the OCR reads it either way: always a number.
NUMBERED_TERM = re.compile(r"\b(Time|field|observer)( )I(?![A-Za-z])")


ITALICS = ROOT / "proofreading" / "italics.md"
SMALL_PRINT = ROOT / "proofreading" / "small-print.md"
SMALL = "\x05"          # marks a paragraph the book sets in smaller type


def start_key(s):
    """The first letters of a paragraph, for matching it against a list whatever its spacing or hyphens."""
    return re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", s).lower())[:30]


def small_print():
    if not SMALL_PRINT.exists():
        return set()
    return {(int(p), start_key(b)) for p, b in
            re.findall(r"^\| (\d+) \| ([^|]+?) \|$", SMALL_PRINT.read_text(encoding="utf-8"), re.M)}


def apply_italics(pages):
    """Set the phrases listed in proofreading/italics.md (made by find_italics.py) in italics."""
    if not ITALICS.exists():
        return 0
    rows = re.findall(r"^\| (\d+) \| (\d+) \| (.+?) \| (?:keep)? ?\|$", ITALICS.read_text(encoding="utf-8"), re.M)
    # (rows marked `drop` do not match, and so are skipped)
    done = 0
    for pdf, n, phrase in sorted(rows, key=lambda r: (int(r[0]), -len(r[2]))):
        pdf, n = int(pdf), int(n)
        text = pages.get(pdf, "")
        # the phrase as listed has spaces where the page may have line breaks
        rx = re.compile(r"\s+".join(re.escape(w) for w in phrase.split(" ")))
        found = list(rx.finditer(text))
        if len(found) < n:
            sys.exit(f"italics.md: {phrase!r} occurs {len(found)} times on scan page {pdf}, not {n} or more")
        m = found[n - 1]
        if text.endswith("<i>", 0, m.start()):
            continue
        pages[pdf] = text[:m.start()] + "<i>" + m.group() + "</i>" + text[m.end():]
        done += 1
    paras = re.findall(r"^\| (\d+) \| ([^|]+?) \|$", ITALICS.read_text(encoding="utf-8").split("## Whole paragraphs")[-1], re.M)
    for pdf, begins in paras:
        pdf = int(pdf)
        rx = re.compile(r"(^\s*|\n\s*\n)(" + r"\s+".join(re.escape(w) for w in begins.split()) + r"(?:.|\n(?!\n))*)")
        m = rx.search(pages[pdf])
        if not m:
            sys.exit(f"italics.md: no paragraph on scan page {pdf} begins {begins!r}")
        pages[pdf] = pages[pdf][:m.start(2)] + "<i>" + m.group(2).rstrip() + "</i>" + pages[pdf][m.start(2) + len(m.group(2).rstrip()):]
        done += 1
    return done


def load_pages(italics=True):
    raw = OCR.read_text(encoding="utf-8")
    pages = {int(n): body for n, body in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", raw, re.S)}
    for pdf, wrong, right in PROOFREADING:
        n = pages[pdf].count(wrong)
        if n != 1:
            sys.exit(f"PROOFREADING: {wrong!r} occurs {n} times on scan page {pdf}, not once")
        pages[pdf] = pages[pdf].replace(wrong, right)
    pages = {pdf: NUMBERED_TERM.sub(r"\1\g<2>1", t) for pdf, t in pages.items()}
    if italics:
        apply_italics(pages)
    return pages


IMG = re.compile(r'<div[^>]*>\s*<img[^>]*>\s*</div>|<img[^>]*>')
CENTRED = re.compile(r'^<div style="text-align: center;">(.*?)</div>$', re.S)
SECTION_BREAK = re.compile(r"^(#+\s*)?(\*\s*){3,}$")
FOOTNOTE = re.compile(r"^\*\s+(?!\*)(.+)", re.S)
DROPPED_HEADING = re.compile(r"^(AN EXPERIMENT WITH TIME|(PART|CHAPTER) [IVXL]+\.?|INDEX|NOTE ON THE SECOND EDITION|"
                             r"SOME PRESS NOTICES OF THE FIRST EDITION)$")


def blocks_of(text):
    """Split a page into blocks: ('p', text), ('h', text), ('break', ''), ('fig', n), ('note', text)."""
    out = []
    for b in re.split(r"\n\s*\n", text):
        b = b.strip()
        if not b or b == "---":
            continue
        b = IMG.sub("", b).strip()
        if not b:
            continue
        m = CENTRED.match(b)
        if m:
            inner = m.group(1).strip()
            f = re.fullmatch(r"Fig\. (\d+)\.?", inner)
            if f:
                out.append(("fig", int(f.group(1))))
            continue                                     # (a), (b), lone letters: labels from inside a figure
        if SECTION_BREAK.match(b):
            out.append(("break", ""))
            continue
        m = FOOTNOTE.match(b)
        if m:
            out.append(("note", join_lines(m.group(1))))
            continue
        if b.startswith("#"):
            out.append(("h", join_lines(b.lstrip("#").strip())))
            continue
        out.append(("p", join_lines(b)))
    return out


# ---------------------------------------------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------------------------------------------

VOCAB = set()


def build_vocab(pages):
    for t in pages.values():
        VOCAB.update(w.lower() for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", t))


def join_hyphen(left, right):
    """Join a word split at a line or page end: keep the hyphen only where the book uses the hyphenated form."""
    a = re.search(r"([A-Za-z]+)-$", left)
    b = re.match(r"([A-Za-z]+)", right)
    if a and b:
        whole, hyph = (a.group(1) + b.group(1)).lower(), (a.group(1) + "-" + b.group(1)).lower()
        if hyph in VOCAB and whole not in VOCAB:
            return left + right
    return left[:-1] + right


def join_lines(b):
    lines = [l.strip() for l in b.split("\n") if l.strip()]
    s = lines[0] if lines else ""
    for l in lines[1:]:
        s = join_hyphen(s, l) if s.endswith("-") and not s.endswith("--") else s + " " + l
    return s


def double_quotes(s):
    """Curl the straight double quotes of one paragraph. A mark after a space, a dash, a bracket, an italic tag or the
    start opens; one before a space or punctuation closes. The OCR sometimes spaces a mark on both sides
    (`the " images " is`): that one is decided by whether a quotation is open."""
    out, open_, i = [], False, 0
    for m in re.finditer(r' *["“”] *', s):
        before = s[:m.start()]
        after = s[m.end():m.end() + 1]
        spaced_before = m.group().startswith(" ") or not before or before[-1] in "(—[\x04\x01" or before.endswith("<i>")
        spaced_after = m.group().endswith(" ") or not after or after in ".,;:!?)]—\x03" or s[m.end():].startswith("</i>")
        if "“" in m.group() or "”" in m.group():        # curled already: keep it, and count it
            opening = "“" in m.group()
        elif re.search(r"[:;]$", s[:m.start()].rstrip()) and after.isupper():   # enquired : " Did
            opening = True
        elif spaced_before and not spaced_after:
            opening = True
        elif spaced_after and not spaced_before:
            opening = False
        else:
            opening = not open_
        out.append(s[i:m.start()])
        if opening:
            out.append((" " if m.group().startswith(" ") and before else "") + "“")
        else:
            out.append("”" + (" " if m.group().endswith(" ") and after not in ",;:!?)]" else ""))   # ". . ." keeps its space
        open_, i = opening, m.end()
    out.append(s[i:])
    return "".join(out)


def typeset(s):
    """Escape, then set quotation marks, apostrophes, dashes and spacing."""
    s = html.unescape(s)
    s = re.sub(r"\(([a-h])\)", r"(<i>\1</i>)", s)        # the book italicizes lettered cases: (a), (b)
    s = flat_italics(s.replace("<i>", "\x01").replace("</i>", "\x02"))
    s = html.escape(s, quote=False)
    s = s.replace("\x01", "<i>").replace("\x02", "</i>")
    s = re.sub(r"\s+([:;!?])", r"\1", s)                       # "then :" -> "then:"
    s = re.sub(r"\s+,", ",", s)
    s = s.replace("--", "—")
    s = re.sub(r"\s*—\s*", "—", s)
    s = re.sub(r"\.\s?\.\s?\.", ". . .", s)
    s = s.replace("''", '"').replace("‘‘", "“").replace("’’", "”")
    s = re.sub(r"(?<![A-Za-z‘“])([A-Z])[\"”](?=[A-Z\s,.;:)—]|$)", "\\1″", s)       # O" -> O″
    s = re.sub(r"(?<![A-Za-z‘“])([A-Za-z]|([A-Za-z])\2)['’](?=[A-Z\s,.;:)?—]|$)", "\\1′", s)  # O′, a′, AA′, pp′
    # straight double quotes: opening after a space, a dash, a bracket or the start; closing otherwise
    s = double_quotes(s)
    s = re.sub(r"“\s+", "“", s)
    s = re.sub(r"\s+”", "”", s)
    s = re.sub(r"(^|[\s(—\[“\x04\x01])'", lambda m: m.group(1) + "‘", s)
    s = s.replace("'", "’")
    s = re.sub(r"‘\s+", "‘", s)
    s = re.sub(r"\s+’(?=[\s,.;:—”)]|$)", "’", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return re.sub(r"\x03([^\x04]+)\x04", lambda m: pb(m.group(1)), s)


def flat_italics(s):
    """Italics inside italics (a lettered case in an italic paragraph) are just italics."""
    out, depth = [], 0
    for ch in s:
        if ch == "\x01":
            depth += 1
            if depth > 1:
                continue
        elif ch == "\x02":
            depth -= 1
            if depth > 0:
                continue
        out.append(ch)
    return "".join(out)


def small_caps_opening(s):
    """The book sets the first word of a chapter in capitals ("THE account …"): show it in small capitals."""
    m = re.match(r"([A-Z][A-Z’'-]+)(?=[\s,.:;])", s)
    if m and len(m.group(1)) > 1:
        w = m.group(1)
        return f'<span class="sc">{w[0]}{w[1:].lower()}</span>' + s[m.end():]
    return s


def author_note(s):
    """A note that opens "Author's Note.—" (p. viii) sets those words in small capitals, as printed."""
    return re.sub(r"^Author’s Note\.—", '<span class="sc">Author’s Note</span>.—', s)


def run_in(s):
    """Paragraphs that open with a run-in heading in capitals ("MEMORY-TRAIN.—Now, …")."""
    m = re.match(r"([A-Z][A-Z\-’' ]{2,}[A-Z])\.—", s)
    if m:
        t = m.group(1).capitalize()
        return f'<span class="run-in">{t}.</span>—' + s[m.end():]
    return s


# ---------------------------------------------------------------------------------------------------------------
# Building the text
# ---------------------------------------------------------------------------------------------------------------

def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def runs_on(prev, text):
    """Does `text` continue the paragraph `prev`? Only when `prev` stops mid-sentence."""
    if any(c in prev or c in text for c in (SIGNED, ADDRESS)):
        return False
    prev = re.sub(r"\x03[^\x04]*\x04|</?i>|\x05", "", prev).rstrip()
    if not prev or prev.upper() == prev:          # a headline in capitals ("EXPEDITION AT KHARTOUM")
        return False
    if prev.endswith("-") and not prev.endswith("--"):
        return True
    if re.search(r"[;—,]$", prev) and re.match(r"(?:\x03[^\x04]*\x04)*[a-z]{2,}\b", text):
        return True                               # "seeking for trouble; | and the layman", "of Time— | aware, that is"
    return bool(re.search(r"[A-Za-z0-9,]$", prev)) and not re.match(r"\*\s", text)


class Section:
    """One file of the book: paragraphs flow from page to page; page markers go where each printed page starts."""

    def __init__(self, file, title):
        self.file, self.title = file, title
        self.items = []            # [kind, text]
        self.pending = []          # page markers waiting for the next block
        self.notes = []            # footnote texts in the order they are printed
        self.labels = []

    def page(self, label):
        if label:
            self.pending.append(f"\x03{label}\x04")
            self.labels.append(label)

    def add(self, kind, text, joinable=True):
        marks = "".join(self.pending)
        self.pending = []
        # the paragraph before, skipping a figure that interrupts it ("pictured in two [Fig. 1] dimensions")
        k = len(self.items) - 1
        while k >= 0 and self.items[k][0] == "fig":
            k -= 1
        last = self.items[k] if k >= 0 else None
        if kind == "p" and joinable and last and last[0] == "p" and runs_on(last[1], text.lstrip(SMALL)):
            text = text.lstrip(SMALL)
            # a paragraph that the OCR, a page end or a figure broke in two
            if last[1].rstrip().endswith("-"):
                left = last[1].rstrip()
                joined = join_hyphen(left, text)
                last[1] = joined[:len(left) - 1] + marks + joined[len(left) - 1:]
            else:
                last[1] = last[1].rstrip() + " " + marks + text
            return
        self.items.append([kind, marks + text if kind != "fig" else text, marks if kind == "fig" else ""])


def build_sections(pages):
    sections = []
    note_queue = []

    # front matter that is rebuilt (pp. i–iv: half-title, agents, title, contents)
    title = Section("title.xhtml", "Title Page")
    for pdf in (2, 3, 4, 5):
        title.page(page_label(pdf))
    sections.append(title)

    note = Section("note.xhtml", "Note on the Second Edition")
    letter = Section("eddington.xhtml", "From a Letter by Professor A. S. Eddington")
    chapters = []
    starts = dict((pdf, roman) for roman, pdf in CHAPTER_STARTS)
    index = Section("index.xhtml", "Index")
    press = Section("press.xhtml", "Some Press Notices of the First Edition")

    small = small_print()
    current = None
    for pdf in sorted(pages):
        if pdf <= 5 or pdf >= 223:
            continue
        if pdf in (6, 7, 8):
            current = note
        elif pdf == 9:
            current = letter
        elif pdf in starts:
            roman = starts[pdf]
            part = next((p for p, (_, s) in PARTS.items() if s == pdf), None)
            current = Section(f"ch{len(chapters) + 1:02d}.xhtml", f"Chapter {roman}")
            current.roman, current.part = roman, part
            chapters.append(current)
        elif pdf in INDEX_PAGES:
            current = index
        elif pdf in PRESS_PAGES:
            current = press
        current.page(page_label(pdf))
        for kind, text in blocks_of(pages[pdf]):
            if kind in ("h", "p") and DROPPED_HEADING.match(text):
                if not (current is index and text.startswith("PART")):
                    continue                     # running titles and chapter numbers: the build makes its own
            if kind == "note":
                current.notes.append((pdf, text))
                continue
            if kind == "p" and any(start_key(text).startswith(k) for p, k in small if p == pdf):
                text = SMALL + text
            current.add(kind, text, joinable=current is not index)
        if pdf in DROPPED_FOOTNOTES:
            current.notes.append((pdf, DROPPED_FOOTNOTES[pdf]))

    sections += [note, letter] + chapters + [index, press]
    for sec in chapters:
        fill_small_print(sec)
    return sections, chapters, index, press


def fill_small_print(sec):
    """Short paragraphs (too short to measure) between two in small print are small print too."""
    paras = [it for it in sec.items if it[0] == "p"]
    is_small = [SMALL in it[1] for it in paras]
    i = 0
    while i < len(paras):
        if is_small[i]:
            j = i + 1
            while j < len(paras) and not is_small[j] and j - i <= 3:
                j += 1
            gap = paras[i + 1:j]
            if gap and j < len(paras) and is_small[j] and all(len(re.sub(r"\x03[^\x04]*\x04", "", it[1])) < 250 for it in gap):
                for it in gap:
                    m = re.match(r"((?:\x03[^\x04]*\x04)*)", it[1])
                    it[1] = m.group(1) + SMALL + it[1][m.end():]
            i = max(j, i + 1)
        else:
            i += 1


# ---------------------------------------------------------------------------------------------------------------
# XHTML
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body, extra_head=""):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>{extra_head}
</head>
<body>
{body}
</body>
</html>
"""


FIG_ALT = {
    1: "Hinton's idea in two dimensions: wavy and straight lines running across the page through Time, a dotted "
       "vertical line AB cutting them at C to H, and a dimension-indicator with S up and down and T to the right.",
    2: "A horizontal line through the points A, B and C, with a line T—T below it.",
    3: "World-lines of particles running from left to right and ending at a dotted vertical line through A to H, "
       "with a dimension-indicator S up and down, T to the right.",
    4: "A world of Space alone: a dotted vertical line of points A to H, and a short line S—S.",
    5: "Field CD, a short vertical line, and an arrow S up and down beside it.",
    6: "(a) A horizontal band AA' of short lines crossed by a dotted vertical line at CD; (b) the same band BB', "
       "slightly aslant, crossed at C'D'. Each has a dimension-indicator S and T.",
    7: "As Fig. 6, with the dimension-indicators marked S and T.1: (a) band AA' at CD, (b) band BB' at C'D'.",
    8: "A horizontal line G—O—H, with an arrow marked T.1 below it.",
    9: "Vertical lines between G'G'' and H'H'', crossed by the horizontal line GH through O and by a diagonal line "
       "O'O''. A dotted line A—A' runs through GH. Dimension-indicator T.2 up, T.1 across.",
    10: "A block ABCDEF in perspective, with planes ruled by vertical lines at the bottom, middle and top; "
        "dimension-indicator T.1, T.2 and T.3.",
    11: "Two groups of vertical lines, A'A and B'B, between G''G' and H''H', crossed by GH and by a diagonal "
        "O'O'' that is dotted between the groups. Dimension-indicator T.2 up, T.1 across.",
    12: "Two groups of vertical lines crossed by three horizontal lines G''H'', G'H' and GH, and a diagonal O'O'' "
        "through O. Dimension-indicator T.2 up, T.1 across.",
    13: "As Fig. 12, with breaks in the vertical lines of the right-hand group near O. Dimension-indicator T.2 up, "
        "T.1 across.",
    14: "A solid figure in perspective: a parallelogram A'B'C'D' joined to points A, B, C, D, E below it, with dotted "
        "lines to e, f, g and h. Dimension-indicator S, T.1 and T.2.",
}


def figure(n, marks):
    return (f'<div class="figure" id="fig{n}">{marks}'
            f'<p class="figure-img"><img src="images/fig{n:02d}.png" alt="{html.escape(FIG_ALT[n])}"/></p>'
            f'<p class="figure-caption"><span class="sc">Fig</span>. {n}.</p></div>')


def note_ref_pattern():
    # a footnote marker: an asterisk straight after a word or a punctuation mark
    return re.compile(r"(?<=[\w.,;:!?”’)\]])\*(?=[\s”’]|$)")


def render_items(sec, first_word_caps=True):
    out = []
    ref = note_ref_pattern()
    refs = []
    first = True
    for kind, text, marks in sec.items:
        if kind == "fig":
            out.append(figure(text, typeset(marks)))
            continue
        if kind == "break":
            out.append(f'<p class="scene-break">{typeset(marks)}* * *</p>')
            first = True
            continue
        if LIST in text:
            m = re.match(r"((?:\x03[^\x04]*\x04)*)" + LIST + "(.*)", text, re.S)
            rows = "".join(f'<tr><td class="term">{typeset(a)}</td><td>{typeset(b)}</td></tr>'
                           for a, b in (r.split(CELL) for r in m.group(2).split(ROW)))
            out.append(f'{typeset(marks + m.group(1))}<table class="two-columns">{rows}</table>')
            continue
        if SIGNED in text or ADDRESS in text:
            cls = "signed" if SIGNED in text else "address"
            t = typeset(text.replace(SIGNED, "").replace(ADDRESS, "")).replace(LINE, "<br/>")
            t = re.sub(r"[A-Z][A-Z. ]*[A-Z]{2,}", lambda m: f'<span class="sc">{m.group().title()}</span>', t)
            out.append(f'<p class="{cls}">{t}</p>')
            continue
        small_type = SMALL in text
        t = typeset(text.replace(SMALL, ""))

        def mark(m):
            refs.append(1)
            k = len(refs)
            return (f'<a class="fn-ref" epub:type="noteref" role="doc-noteref" id="ref{k}" '
                    f'href="#note{k}">*</a>')
        t = ref.sub(mark, t)
        if kind == "h":
            out.append(f'<h2 class="section-heading">{t}</h2>')
            first = True
            continue
        t = after_marks(t, run_in)
        if first and first_word_caps:
            t = after_marks(t, small_caps_opening)
        cls = " ".join(c for c, on in (("first", first), ("small-print", small_type)) if on)
        out.append(f'<p class="{cls}">{t}</p>' if cls else f"<p>{t}</p>")
        first = False
    return out, len(refs)


def after_marks(t, f):
    """Apply f to a paragraph's text after any page markers it starts with."""
    m = re.match(r"((?:<span class=\"pb\"[^>]*></span>)*)(.*)", t, re.S)
    return m.group(1) + f(m.group(2))


def notes_html(sec, nrefs):
    if len(sec.notes) != nrefs:
        sys.exit(f"{sec.file}: {nrefs} footnote markers but {len(sec.notes)} footnotes")
    if not sec.notes:
        return ""
    asides = []
    for k, (pdf, text) in enumerate(sec.notes, 1):
        asides.append(f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="note{k}">'
                      f'<p><a class="fn-back" href="#ref{k}" title="Back to the text">*</a> {author_note(typeset(text))} '
                      f'<span class="fn-page">(p. {page_label(pdf)})</span></p></aside>')
    return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
            '<h2 class="footnotes-heading">Footnote' + ("s" if len(asides) > 1 else "") + "</h2>"
            + "\n".join(asides) + "</section>")


def header(kicker, h1, sub=None):
    return ('<div class="chapter-header">'
            + (f'<p class="chapter-kicker">{kicker}</p>' if kicker else "")
            + f"<h1>{h1}</h1>"
            + (f'<p class="chapter-subtitle">{sub}</p>' if sub else "")
            + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>')


def title_page(sec):
    marks = typeset("".join(sec.pending))
    return page_doc("An Experiment with Time", f"""<div class="title-page" epub:type="titlepage">{marks}
  <p class="edition-tag">1929 · Anamnesis Edition</p>
  <h1 class="book-title">An Experiment<br/>with Time</h1>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">J. W. Dunne</p>
  <p class="book-author-sub">Second Edition</p>
  <p class="colophon-small">London: A. &amp; C. Black, Ltd. · 4, 5 &amp; 6 Soho Square, W. 1 · 1929</p>
  <p class="colophon-note">First published in March, 1927. Second Edition published in 1929.</p>
  <p class="colophon-small">Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


# ---------------------------------------------------------------------------------------------------------------
# The index
# ---------------------------------------------------------------------------------------------------------------

def render_index(sec, where):
    """The book's index has one list for each Part. Its page numbers become links."""
    out = [header("", "Index"),
           '<p class="readers-note first">The 1929 index has a separate list for each Part of the book. '
           'Tap a page number to go to that page.</p>']
    nav = " · ".join(f'<a href="#idx-part{r}">Part {r}</a>' for r in PARTS)
    out.append(f'<p class="az-bar">{nav}</p>')
    part = None
    sub_of = None
    last_sub = ""
    pages_linked = 0

    def link(m):
        nonlocal pages_linked
        n = m.group(2)
        if n in where:
            pages_linked += 1
            return f'{m.group(1)}<a class="idx-link" href="{where[n]}#p{n}">{n}</a>'
        return m.group(0)

    for kind, text, marks in sec.items:
        t = typeset(text)
        if kind == "h":
            m = re.match(r"PART ([IVX]+)", re.sub(r"\x03[^\x04]*\x04", "", text))
            if m:
                part = m.group(1)
                marks = "".join(re.findall(r'<span class="pb"[^>]*></span>', t))
                out.append(f'<h2 class="idx-letter" id="idx-part{part}">{marks}Part {part}: {PARTS[part][0]}</h2>')
                sub_of = None
            continue
        t = small_caps_opening(t) if re.match(r"[A-Z]{2}", t) else t     # the book sets each list's first word in capitals
        body = re.sub(r"((?:,|;|—|–|-)\s*)(\d{1,3})(?=\s*(?:<i>)?(?:,|;|\.|$|et\b|–|-))", link, t)
        plain = re.sub(r"<[^>]+>", "", body)
        if plain.rstrip().endswith("(continued):"):
            marks = "".join(re.findall(r'<span class="pb"[^>]*></span>', body))
            if marks:
                out.append(f'<p class="idx-pb">{marks}</p>')
            continue                     # the heading repeated over a page turn: the list just carries on
        if plain.rstrip().endswith(":"):
            sub_of, last_sub = plain, ""
            out.append(f'<p class="idx-entry">{body}</p>')
            continue
        key = plain.lower().lstrip("“‘\" ")
        if sub_of and key >= last_sub:
            last_sub = key
            out.append(f'<p class="idx-entry idx-sub">{body}</p>')
        else:
            sub_of = None
            out.append(f'<p class="idx-entry">{body}</p>')
    return page_doc("Index", "\n".join(out)), pages_linked


def render_press(sec):
    out = [header("", "Some Press Notices of the First Edition")]
    for kind, text, marks in sec.items:
        t = typeset(text)
        if kind == "h":
            if text.upper() == text and "AMERICAN" in text:
                out.append(f'<h2 class="section-heading">{typeset(marks)}Two American Press Notices</h2>')
            else:
                # the reviewer's name in small capitals, as printed ("H. G. Wells in The Sunday Express")
                t = after_marks(t, lambda x: re.sub(r"^[A-Z][A-Z. ’']*[A-Z]{2,}\b",
                                                    lambda m: f'<span class="sc">{m.group().title()}</span>', x))
                out.append(f'<p class="press-source">{t}</p>')
        else:
            out.append(f'<blockquote class="press"><p class="first">{t}</p></blockquote>')
    return page_doc("Some Press Notices of the First Edition", "\n".join(out))


# ---------------------------------------------------------------------------------------------------------------
# Packaging
# ---------------------------------------------------------------------------------------------------------------


# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.5", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/an-experiment-with-time"


def edition_credit():
    """The section that says which edition this is, who prepared it, and where to find the latest version."""
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


def about_page():
    return page_doc("About This Edition", header("", "About This Edition") + """
<p class="first">This Anamnesis Edition follows the second edition of <i>An Experiment with Time</i>, published by
A. &amp; C. Black in London in 1929. It is the first edition’s text with the corrections and additions listed in
the author’s <a href="note.xhtml">Note on the Second Edition</a>; the differences from 1927 are not marked.</p>
<p>The text was read from the Internet Archive’s scan of the book (<i>DunneAnExperimentWithTime</i>) and checked
against two further readings of the same scan, and against Faded Page’s e-book of the 1939 edition. The book’s
own misprints are kept as printed. The figures are cropped from the scan’s full-resolution page
images. The 1929 page numbers are kept: your reader’s “go to page” uses them, and the index links to them.</p>
<p>The book sets some passages in smaller type, “written more especially for the critic”, as Dunne explains in
Chapter I; this edition sets them smaller too, and restores the book’s italics. Both were recovered by measuring
the scan, so an occasional one may be missing or wrong.</p>""" + edition_credit())


def toc_entries(chapters):
    """(file, title, part) for the contents and the navigation."""
    out = [("note.xhtml", "Note on the Second Edition", None),
           ("eddington.xhtml", "From a Letter by Professor A. S. Eddington", None)]
    for c in chapters:
        out.append((c.file, f"Chapter {c.roman}", c.part))
    out += [("index.xhtml", "Index", None), ("press.xhtml", "Some Press Notices of the First Edition", None),
            ("about.xhtml", "About This Edition", None)]
    return out


def contents_page(chapters):
    rows = ['<h2 class="toc-group">Front Matter</h2><ul class="toc-list">',
            '<li><a href="note.xhtml">Note on the Second Edition</a></li>',
            '<li><a href="eddington.xhtml">From a Letter by Professor A. S. Eddington</a></li></ul>']
    for c in chapters:
        if c.part:
            if rows[-1] != "</ul>" and not rows[-1].endswith("</ul>"):
                rows.append("</ul>")
            rows.append(f'<h2 class="toc-group">Part {c.part}: {PARTS[c.part][0]}</h2><ul class="toc-list">')
        rows.append(f'<li><a href="{c.file}">Chapter {c.roman}</a> <span class="toc-pg">p. {c.labels[0]}</span></li>')
    rows.append("</ul>")
    rows.append('<h2 class="toc-group">Back Matter</h2><ul class="toc-list">'
                '<li><a href="index.xhtml">Index</a></li>'
                '<li><a href="press.xhtml">Some Press Notices of the First Edition</a></li>'
                '<li><a href="about.xhtml">About This Edition</a></li></ul>')
    return page_doc("Contents", header("Anamnesis Edition", "Contents") + "\n".join(rows))


def nav_doc(chapters, page_targets):
    toc = ['<li><a href="note.xhtml">Note on the Second Edition</a></li>',
           '<li><a href="eddington.xhtml">From a Letter by Professor A. S. Eddington</a></li>']
    open_part = False
    for c in chapters:
        if c.part:
            if open_part:
                toc.append("</ol></li>")
            toc.append(f'<li><a href="{c.file}">Part {c.part}: {PARTS[c.part][0]}</a><ol>')
            open_part = True
        toc.append(f'<li><a href="{c.file}">Chapter {c.roman}</a></li>')
    toc.append("</ol></li>")
    toc += ['<li><a href="index.xhtml">Index</a></li>',
            '<li><a href="press.xhtml">Some Press Notices of the First Edition</a></li>',
            '<li><a href="about.xhtml">About This Edition</a></li>']
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="ch01.xhtml">Chapter I</a></li>
<li><a epub:type="index" href="index.xhtml">Index</a></li>
</ol></nav>
</body>
</html>
"""


def opf(files, images, has_cover):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for img in images:
        mt = "image/jpeg" if img.endswith(".jpg") else "image/png"
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="{mt}"{props}/>')
    spine = "\n".join(f'<itemref idref="{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>An Experiment with Time</dc:title>
<dc:creator>J. W. Dunne</dc:creator>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1929</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>The second edition (London: A. &amp; C. Black, 1929), rebuilt from a scan.</dc:description>
<dc:source>https://archive.org/details/DunneAnExperimentWithTime</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, linked footnotes, the printed page numbers, and a description of every figure.</meta>
<meta property="pageBreakSource">An Experiment with Time, 2nd edition, A. &amp; C. Black, 1929</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def with_dimensions(doc):
    """Give every image its width and height, which KOReader needs to lay out a page before the image loads."""
    def add(m):
        tag = m.group(0)
        src = re.search(r'src="images/([^"]+)"', tag)
        if " width=" in tag or not src:
            return tag
        name = src.group(1)
        with Image.open(COVER if name == "cover.jpg" else FIGURES / name) as im:
            w, h = im.size
        return tag.replace("<img ", f'<img width="{w}" height="{h}" ', 1)
    return re.sub(r"<img [^>]*>", add, doc)


def main():
    pages = load_pages()
    build_vocab(pages)
    sections, chapters, index, press = build_sections(pages)
    title, note, letter = sections[0], sections[1], sections[2]

    # where each printed page is, for the index and the page list
    where, page_targets = {}, []
    for s in sections:
        for l in s.labels:
            where[l] = s.file
            page_targets.append((l, s.file))

    docs = {}
    has_cover = COVER.exists()
    if has_cover:
        docs["cover.xhtml"] = page_doc("Cover", '<div class="cover"><img src="images/cover.jpg" alt="Cover"/></div>')
    docs["title.xhtml"] = title_page(title)
    docs["contents.xhtml"] = contents_page(chapters)

    stats = {"footnotes": 0, "figures": 0}
    body, n = render_items(note)
    docs["note.xhtml"] = page_doc(note.title, header("", "Note on the Second Edition") + "\n".join(body) + notes_html(note, n))
    stats["footnotes"] += n
    body, n = render_items(letter, first_word_caps=False)
    docs["eddington.xhtml"] = page_doc(letter.title, header("", "From a Letter by Professor A. S. Eddington")
                                       + "\n".join(body) + notes_html(letter, n))
    stats["footnotes"] += n
    for c in chapters:
        body, n = render_items(c)
        stats["footnotes"] += n
        stats["figures"] += sum(1 for k, *_ in c.items if k == "fig")
        kicker = (f"Part {c.part} · {PARTS[c.part][0]}" if c.part else "")
        docs[c.file] = page_doc(c.title, header(kicker, f"Chapter {c.roman}") + "\n".join(body) + notes_html(c, n))
    docs["index.xhtml"], linked = render_index(index, where)
    docs["press.xhtml"] = render_press(press)
    docs["about.xhtml"] = about_page()

    files = list(docs)
    images = (["cover.jpg"] if has_cover else []) + sorted(p.name for p in FIGURES.glob("fig*.png"))

    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    docs = {f: with_dimensions(d) for f, d in docs.items()}
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images, has_cover), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(chapters, page_targets), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        if has_cover:
            z.write(COVER, "OEBPS/images/cover.jpg", compress_type=zipfile.ZIP_STORED)
        for img in images:
            if img != "cover.jpg":
                z.write(FIGURES / img, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(chapters)} chapters, "
          f"{stats['figures']} figures, {stats['footnotes']} footnotes, {len(page_targets)} page markers, "
          f"{linked} index page links")


if __name__ == "__main__":
    main()
