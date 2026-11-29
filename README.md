# pocket-press

Markdown in, print-and-fold pocket books and card decks out.

Write one Markdown file. pocket-press turns it into PDFs you print on an
ordinary A4 printer, then cut and fold into something that fits in a pocket:

| Format | Pages | How you make it |
|---|---|---|
| **A7 book** (`a7`) | any length, in fours | Print double-sided. Cut each sheet into quarters, stack by the printed numbers, fold, staple. 16 pages per A4 sheet. |
| **A6 book** (`a6`) | any length, in fours | Print double-sided. Cut each sheet in half, stack, fold, staple. 8 pages per A4 sheet. Easier to read. |
| **Zine** (`zine`) | exactly 8 | Print one side. One cut, fold into a booklet. No staples. |
| **Card deck** (`cards`) | one card per page | Print one side, 8 cards (93 × 67 mm) per sheet, cut out. Cover card first. |

The same source builds all four, so a book and its deck never drift apart.

## Install

Needs Python 3.9+.

```sh
uv tool install pocket-press     # or: pipx install pocket-press
```

pocket-press uses a Chrome-family browser, headless, to make the PDFs. If you
have Google Chrome, Chromium or Microsoft Edge installed, that's all you need.
Check with:

```sh
pocket-press setup
```

**No Chrome?** Install the full version, which lets pocket-press download its
own copy of Chromium (about 150 MB) through Playwright:

```sh
uv tool install "pocket-press[full]"    # or: pipx install "pocket-press[full]"
pocket-press setup                      # downloads Chromium once
```

pocket-press looks for a browser in this order: the `CHROME` environment
variable, a browser installed on the computer, then Playwright's Chromium. To
use a particular browser, set `CHROME=/path/to/chrome`.

Try it without installing: `uvx pocket-press new mybook.md`.

## Use

```sh
pocket-press new mybook.md          # starter file
pocket-press build mybook.md        # every format, into dist/
pocket-press build mybook.md -f a7  # one format
pocket-press build mybook.md -f cards -f a6 -o print/
```

The tool warns you when a page's text doesn't fit.

## The source format

```markdown
---
title: Principles
subtitle: One line under the title.
tagline: The line on the cover.
author: Your name
colophon: |
  Credits and sources, shown on the last page.
---

Text before the first section becomes a "How to use this book" page.

# Section

Text here becomes a divider page in the books (cards skip it).

## Page title

The page, in Markdown. An A7 page holds about 80 words.

> A closing quote becomes the page's line, at the foot in handwriting.
```

- `# ` starts a section. Its name and colour run along the top of each page and card.
- `## ` starts a page in the books and a card in the deck.
- The cover and the back page come from the settings at the top. Blank pages
  needed to make up the count become lined Notes pages.

Optional settings: `kicker` (small label above the title), `deck_kicker`,
`footer`, `accent`, `ink`, `colours` (a colour per section name), `licence`,
`intro_title`, `colophon_title`, and `fonts: system` to avoid loading Google Fonts.

## Printing and folding

**Always print at 100% / Actual size**, with "Fit to page" off.

**Books.** Print double-sided, flip on the **long edge**.
- A7: cut each sheet into quarters along the dashed lines. Each piece carries a
  small number such as `1/7`. Stack them in order with 1 on the outside, fold in
  half at the marks, and staple twice through the fold.
- A6: the same, but cut each sheet in half.

Your printer may shift the back side by a millimetre or two. The page margins
allow for it.

**Zine.** Print one side. Crease the sheet into eighths, cut the dashed slit
across the middle two panels, fold it in half the long way, and push the ends
together until it folds into a booklet.

**Cards.** Print one side and cut along the dashed lines.

## Examples

- [`examples/principles`](examples/principles): nine personal principles and
  Benjamin Franklin's thirteen virtues, as an A7 book, an A6 book and a deck.
- [`examples/quickstart`](examples/quickstart): this README as an 8-page zine.

Built PDFs are in each example's `dist/` folder.

## How it works

Pages are laid out in HTML and CSS and printed to PDF by headless Chrome. The
imposition (placing pages on the sheet in fold order, turned the right way for
double-sided printing) is done with [pypdf](https://pypi.org/project/pypdf/).

## Licence

Code: MIT. See `LICENSE`. Example content has its own licence, stated in each
example.
