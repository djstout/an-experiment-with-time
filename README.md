# An Experiment with Time — Reader's Edition

A Reader's Edition of J. W. Dunne's *An Experiment with Time*, second edition (A. & C. Black, London, 1929), built
from a scan of the printed book.

**Work in progress.** Nothing is released yet. The EPUB builds and passes EPUBCheck, and the text has been checked
word by word against two other readings of the scan.

## Why the second edition

The 1929 edition is the 1927 text with Dunne's own corrections: the typographical errors fixed, a few sentences made
clearer (he lists each one in his "Note on the Second Edition"), three explanatory footnotes, an extract from a letter
by A. S. Eddington, and an index. The 1934 third edition and later ones were revised more heavily and are not used.

## Sources

In `original/`:

- **1929 second edition** — scan and its OCR from the Internet Archive
  ([DunneAnExperimentWithTime](https://archive.org/details/DunneAnExperimentWithTime)). 223 leaves; every printed
  page is present except the blank backs of two part titles (pp. 48 and 122).
- **1927 first edition** (Macmillan, New York) — Google's scan of the Indiana University copy
  ([Internet Archive](https://archive.org/details/an-experiment-with-time),
  [HathiTrust](https://babel.hathitrust.org/cgi/pt?id=inu.30000007118205)), used only to settle doubtful readings.

## Rights

J. W. Dunne died in 1949. The 1929 edition is in the public domain in the United States (published before 1930) and
in the UK and EU (author dead more than 70 years).

## Building it

Everything is built from the ScanRead.AI OCR in `original/`, which is never edited: corrections live in
`PROOFREADING` in `scripts/build_epub.py`, each checked against the scan.

```sh
python3 scripts/build_epub.py       # the EPUB: build/An Experiment with Time.epub
python3 scripts/check_epub.py       # structure, links, footnotes, figures, and OCR leftovers: all should be 0
python3 scripts/find_ocr_errors.py  # the proofreading worklist
python3 scripts/build_pdf.py        # a 6 × 9 inch PDF made from the EPUB (brew install weasyprint)
epubcheck "build/An Experiment with Time.epub"
```

### What the build does

- The 26 chapters in their five Parts, the Note on the Second Edition, Eddington's letter, the index and the press
  notices, each a file of its own, with a linked contents list.
- The 1929 page numbers kept as page markers; "go to page" uses them, and the index's 761 page numbers link to them.
- Paragraphs rejoined where the OCR, a page end or a figure broke them, and words hyphenated at line ends mended.
- The 15 footnotes linked both ways, including two the OCR missed (pp. 99 and 114).
- The 14 figures, each with a description for screen readers.
- The book's italics, its passages in smaller type, and its run-in headings ("Memory-train.—") and chapter openings
  in small capitals.
- Dunne's numbered terms (Time 1, field 1, observer 1) always as numbers: the book's old-style figure 1 looks like a
  capital I, and the OCR reads it either way.

### Proofreading

| | |
|---|---|
| `scripts/read_scan.py` | Two more readings of every page: the Internet Archive's OCR and Apple Vision, in `proofreading/readings/` |
| `scripts/find_ocr_errors.py` | Compares the edition word by word with both readings and writes `proofreading/worklist.md`: where both readings agree with each other and not with the edition |
| `proofreading/book-errors.md` | The book's own misprints and spellings, kept as printed, and readings checked and found wrong |
| `scripts/read_slant.py`, `scripts/find_italics.py` | The italics, which the OCR lost: each word on the scan is measured for slant, and the italic phrases are listed in `proofreading/italics.md`, which the build applies |
| `scripts/find_small_print.py` | The paragraphs in smaller type, found by the letters per line in the Internet Archive's OCR, listed in `proofreading/small-print.md` |
| `scripts/crop_figures.py` | The figures in `artwork/figures/`, cropped from the scan's full-resolution page images |

The lists in `proofreading/` are generated, but they are proofreading files too: a wrong row can be deleted and a
missed one added.

The proofreading found that the OCR had quietly modernised Dunne's spelling (*spatial* for his *spacial*,
*Relativist* for *Relativitist*) and corrected three of the book's misprints; the edition restores the book as
printed.
