# An Experiment with Time — Reader's Edition

A Reader's Edition of J. W. Dunne's *An Experiment with Time*, second edition (A. & C. Black, London, 1929), built
from a scan of the printed book.

**Work in progress.** Nothing is released yet. The EPUB builds and passes EPUBCheck; proofreading against the scan
has not started.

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
python3 scripts/build_epub.py     # the EPUB: build/An Experiment with Time.epub
python3 scripts/check_epub.py     # structure, links, footnotes, figures, and OCR leftovers: all should be 0
python3 scripts/build_pdf.py      # a 6 × 9 inch PDF made from the EPUB (brew install weasyprint)
epubcheck "build/An Experiment with Time.epub"
```

The figures in `artwork/figures/` are cropped from the scan's full-resolution page images by
`scripts/crop_figures.py`. `scripts/read_scan.py` makes two independent readings of every page (the Internet
Archive's OCR and Apple Vision) in `proofreading/readings/`, to check the OCR against.

### What the build does

- The 26 chapters in their five Parts, the Note on the Second Edition, Eddington's letter, the index and the press
  notices, each a file of its own, with a linked contents list.
- The 1929 page numbers kept as page markers; "go to page" uses them, and the index's 761 page numbers link to them.
- Paragraphs rejoined where the OCR, a page end or a figure broke them, and words hyphenated at line ends mended.
- The 15 footnotes linked both ways, including two the OCR missed (pp. 99 and 114).
- The 14 figures, each with a description for screen readers.
- The book's run-in headings ("Memory-train.—") and chapter openings set in small capitals.

Not yet: the book's italics (the OCR has none) and its passages in smaller type are not shown.
