<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: An Experiment with Time, by J. W. Dunne, 1929" width="260">
</p>

<h1 align="center">An Experiment with Time</h1>

<p align="center">
  <em>by J. W. Dunne, second edition (London: A. &amp; C. Black, 1929)</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/an-experiment-with-time/releases/latest/download/An.Experiment.with.Time.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/an-experiment-with-time/releases/latest/download/An.Experiment.with.Time.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/an-experiment-with-time/releases/latest/download/An.Experiment.with.Time.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/DunneAnExperimentWithTime/Dunne-AnExperimentWithTime.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/an-experiment-with-time/releases">All releases</a>
</p>

---

*An Experiment with Time* is J. W. Dunne's account of dreams that seemed to show events before they happened, of
the experiment he devised so that anyone could test it, and of "Serialism", the theory of time he built to explain
it. First published in 1927, it was widely read and argued over, and it left its mark on J. B. Priestley's time
plays and on writers from Tolkien to Borges. This edition rebuilds the 1929 second edition from a scan, so you can
read it comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/an-experiment-with-time/releases/latest/download/An.Experiment.with.Time.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: footnotes pop up, and the contents, figures and index are a tap away. |
| [**PDF**](https://github.com/djstout/an-experiment-with-time/releases/latest/download/An.Experiment.with.Time.pdf) | For a computer, or for printing: 200 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/an-experiment-with-time/releases/latest/download/An.Experiment.with.Time.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/DunneAnExperimentWithTime/Dunne-AnExperimentWithTime.pdf) | The 1929 second edition as scanned, page by page. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/DunneAnExperimentWithTime). The scan, and the
AI OCR text this edition is built from (made with ScanRead.AI), are in [`original/`](original/).

## Why the second edition

The 1929 edition is the 1927 text with Dunne's own corrections: the misprints fixed, a few sentences made clearer
(he lists each one in his Note on the Second Edition), three explanatory footnotes, an extract from a letter by
A. S. Eddington, and an index. The 1934 third edition and later ones were revised more heavily and are not used. The
differences from 1927 are not marked.

## What the edition adds

- **The book's structure.** The 26 chapters in their five Parts, the Note on the Second Edition, Eddington's letter,
  the index and the press notices, each a tap away from a linked contents list.
- **All fourteen figures.** Dunne's diagrams of Time and its observers, cropped cleanly from the full-resolution scan,
  each with a description for screen readers.
- **Footnotes that pop up.** All 15, linked both ways, including two the OCR missed.
- **A working index.** The 1929 index, by Part, and each of its 761 page numbers jumps to that page.
- **The 1929 page numbers.** Each original page is marked, and "go to page" in your reader uses the printed numbers,
  so you can cite the book or check the scan.
- **The book's typography.** Its italics and the passages Dunne set in smaller type "for specialists", both recovered
  from the scan; its run-in headings, signatures and reviewers' names in small capitals; the diary of experience
  (p. 91) in its two columns; and the primes of the diagrams' labels (*a*′, AA′, O′O″), as printed.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

The text comes from an AI reading (OCR) of the scan, made with ScanRead.AI. Every word has then been compared with two
independent readings of the same scan, the Internet Archive's OCR and Apple Vision, and every place where both
disagreed with the edition was checked against the scan. Then it was compared with
[Faded Page's e-book](https://www.fadedpage.com/books/20181016/html.php), proofread by hand from the 1939 edition:
every place where it and one of the readings disagreed with the edition was checked too, and the other differences,
mostly Dunne's revisions of 1934, were read through. It found a line the OCR had given twice (p. 27) and three
paragraphs split in two.

- 23 corrections checked against the scan live in `PROOFREADING` in `scripts/build_epub.py`. Among them are places
  where the OCR had quietly modernised Dunne's spelling (*spatial* for his *spacial*, *Relativist* for
  *Relativitist*) or corrected the book's own misprints; the edition restores the book as printed.
- [`proofreading/book-errors.md`](proofreading/book-errors.md) records the 1929 book's misprints (*taintly*,
  *lampshape*, *Benton's* for Burton's, *landsilde*, *unusal*), which this edition keeps as printed.
- [`proofreading/worklist.md`](proofreading/worklist.md), the word-by-word comparison, is at none, and so is the
  list to check in [`proofreading/retyped.md`](proofreading/retyped.md), the comparison with Faded Page's text.
  Faded Page's text is in the public domain in Canada but not everywhere, so it is not in this repository: to rerun
  the comparison, save its HTML page as `original/An Experiment with Time (1939) - FadedPage text.html`.
- The italics were found by measuring the slant of every word on the scan
  ([`proofreading/italics.md`](proofreading/italics.md)), and the small print by the letters per line
  ([`proofreading/small-print.md`](proofreading/small-print.md)). Both lists were checked on samples rather than row
  by row, so an occasional italic may be missing or wrong.

A misreading that all three other readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/an-experiment-with-time/issues) with the page number, what the edition
says, and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the ScanRead.AI OCR file in `original/`, which is never edited. All corrections live in the
scripts and the lists in `proofreading/`, so every change to the text can be traced.

You'll need Python 3. The EPUB needs nothing else. The PDF needs [WeasyPrint](https://weasyprint.org), and checking
needs [EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), Pillow, OpenJPEG and the scan's page images (see `scripts/read_scan.py`).

```sh
python3 scripts/build_epub.py       # the EPUB, in a few seconds
python3 scripts/check_epub.py       # should report 0 XML errors, 0 broken links and 0 leftovers
python3 scripts/build_pdf.py        # the PDF (brew install weasyprint)
python3 scripts/find_ocr_errors.py  # the proofreading worklist
python3 scripts/compare_retyped.py  # the comparison with Faded Page's text (needs its HTML page in original/)
epubcheck "build/An Experiment with Time.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the 1929 scan, the Internet Archive's OCR, and the ScanRead.AI OCR text, as received;
                 and the 1927 first edition, to settle doubtful readings
artwork/         the cover and the 14 figures (figures/fig01.png …)
scripts/
  build_epub.py        turns the OCR into the EPUB: every correction is here
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  find_ocr_errors.py   the proofreading worklist: the edition against two other readings of the scan
  compare_retyped.py   the edition against Faded Page's e-book of the 1939 edition
  read_scan.py         those two readings (the Internet Archive's OCR and Apple Vision)
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the list of italics
  find_small_print.py  the paragraphs in smaller type
  crop_figures.py      crops the figures from the scan
  make_release.py      builds, checks and publishes a GitHub release
  tools/               the Apple Vision helpers the scripts compile
proofreading/    the worklist, the comparison with Faded Page's text, the book's own mistakes, the italics and small-print lists, and the scan readings
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

J. W. Dunne died in 1949. The 1929 edition is in the public domain in the United States (published before 1930) and
in the UK and EU (author dead more than 70 years). The 1934 and later editions are not part of this project.

The scan comes from the [Internet Archive](https://archive.org/details/DunneAnExperimentWithTime). Every printed page
is there except the blank backs of two part titles (pp. 48 and 122). The 1927 first edition (Macmillan, New York) is
Google's scan of the Indiana University copy ([Internet Archive](https://archive.org/details/an-experiment-with-time),
[HathiTrust](https://babel.hathitrust.org/cgi/pt?id=inu.30000007118205)).
