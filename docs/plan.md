# Plan: An Experiment with Time — Anamnesis Edition

Folder: `~/Projects/Anamnesis Editions/Dunne - An Experiment with Time (1929)` (created, empty). Modelled on the Stout & Allied Families project.

## Decisions
- Edition: the 1929 second edition (A. & C. Black). It is the 1927 text plus a contents list, an introductory note,
  an extract from Eddington's 1928 letter, a new footnote, an index by Parts and press notices.
  It is the fuller book with no extra rights questions.
- The 1927 → 1929 differences are not marked; the note on the text names the edition and lists what 1929 added.
- Repo: the same GitHub account (djstout), private for now; titled "An Experiment with Time — Anamnesis Edition", as Stout's is.

## 1. Sources and rights
- Dunne died in 1949: public domain in the UK and EU since 2020; in the US the 1929 edition has been free since 2025.
- Download the Internet Archive scan of the 1929 edition and check it is complete (every page, legible plates).
- Use a 1927 scan only to settle doubtful readings.
- Leave out the 1934 3rd edition and later ones: some of their changes may still be in US copyright.
- FadedPage has a Distributed Proofreaders transcription: check which edition it is. If it is 1929, use it as a further reading in the comparison, never as the source.

## 2. Layout (as in Stout)
- `original/`: the scan PDF, and the OCR text with `<!-- Page N -->` markers.
- `scripts/`: build_epub.py with a PROOFREADING list, check_epub.py, find_ocr_errors.py, read_scan.py, scan_lines.py, make_release.py.
- `proofreading/`: worklist.md, book-errors.md, readings/ and PROGRESS.md; `docs/`; `build/`; README.md; GitHub Actions check.
- Copy the general tools from Stout; drop the genealogy parts (codes, person cards, GEDCOM, family index).

## 3. Text pipeline
- OCR the scan, then compare it with the scan's text layer and Apple Vision (and FadedPage, if it is 1929).
- Prose-specific checks: hyphenation at line ends, ligatures, running heads and page numbers in the text, broken paragraphs, quotation marks, section and footnote numbering.
- The diagrams are redrawn as SVG, or cropped cleanly from the scan.
- Symbolic passages are checked by hand.

## 4. Reader aids
- A linked contents list; Dunne's section numbers kept as anchors; the 1929 index linked to its pages.
- Footnotes linked both ways; figures with captions and alt text; original page numbers kept as markers.
- A short note on the text.

## 5. Outputs
- EPUB (EPUBCheck clean) and a print-style PDF; private GitHub releases made with make_release.py.
