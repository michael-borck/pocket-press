"""pocket-press: Markdown in, print-and-fold pocket books and card decks out."""
from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

from . import __version__, chrome, impose, render
from .source import load

FORMATS = ("cards", "a7", "a6", "zine")

HOW = {
    "cards": "Print single-sided at 100%. Cut along the dashed lines. The first card is the cover.",
    "a7": ("Print double-sided, flip on LONG edge, at 100%. Cut each sheet into quarters on the dashed lines. "
           "Stack the pieces by the small numbers (1 outside), fold in half on the marks, staple twice on the fold."),
    "a6": ("Print double-sided, flip on LONG edge, at 100%. Cut each sheet in half on the dashed line. "
           "Stack the halves by the small numbers (1 outside), fold in half, staple twice on the fold."),
    "zine": ("Print single-sided at 100%. Crease into eighths, cut the dashed slit in the middle, "
             "fold long-ways and push the ends together into a book."),
}


def _render(html: str, work: Path, name: str, check: bool = True) -> Path:
    src = work / f"{name}.html"
    src.write_text(html, encoding="utf-8")
    pdf = work / f"{name}.pdf"
    chrome.to_pdf(src, pdf)
    if check:
        over = chrome.overflowing(src)
        if over:
            print(f"  warning: text does not fit on: {', '.join(dict.fromkeys(over))}", file=sys.stderr)
    return pdf


def _booklet_guides(sheets: int, folded: int, size: str) -> str:
    items = []
    for k in range(sheets):
        g = []
        slots = range(k * (2 if size == "a6" else 4), min(folded, (k + 1) * (2 if size == "a6" else 4)))
        if size == "a6":
            g.append(render.hline("cut", 148.5, 0, 210))
            for i, s in enumerate(slots):
                top = 0 if i == 0 else 148.5
                g.append(render.vline("fold", 105, top, 4))
                g.append(render.vline("fold", 105, top + 144.5, 4))
                g.append(render.label(f"{s + 1}/{folded}", 106, top + 140))
        else:
            g.append(render.vline("cut", 105, 0, 297))
            g.append(render.hline("cut", 148.5, 0, 210))
            for i, s in enumerate(slots):
                left = [0, 105, 0, 105][i]
                top = [0, 0, 148.5, 148.5][i]
                mid = top + 74.25
                g.append(render.hline("fold", mid, left, 4))
                g.append(render.hline("fold", mid, left + 101, 4))
                g.append(render.label(f"{s + 1}/{folded}", left + 5, mid - 0.2, -90))
        items.append("".join(g))
    return render.guides_html(items, landscape=False)


def build(source: Path, out: Path, formats: list[str]) -> list[Path]:
    book = load(source)
    chrome.find_chrome()   # fail early, with install help, if there is no browser
    t = render.theme(book)
    out.mkdir(parents=True, exist_ok=True)
    made: list[Path] = []
    with tempfile.TemporaryDirectory(prefix="pocket-press-") as tmp:
        work = Path(tmp)
        for fmt in formats:
            target = out / f"{book.slug}-{'booklet-' + fmt if fmt in ('a6', 'a7') else fmt}.pdf"
            if fmt != "zine":
                print(f"{fmt}: {target}")
            if fmt == "cards":
                pdf = _render(render.cards_html(book, t), work, "cards")
                shutil.copy(pdf, target)
            elif fmt in ("a6", "a7"):
                items = render.faces(book, t, multiple=4)
                pages = _render(render.pages_html(book, t, fmt, items), work, f"pages-{fmt}")
                folded = len(items) // 4
                per = 2 if fmt == "a6" else 4
                sheets = (folded + per - 1) // per
                guides = _render(_booklet_guides(sheets, folded, fmt), work, f"guides-{fmt}", check=False)
                impose.booklet(str(pages), str(target), fmt, str(guides))
                print(f"  {len(items)} pages, {sheets} A4 sheet(s), {folded} folded piece(s)")
            elif fmt == "zine":
                try:
                    items = render.faces(book, t, multiple=8, max_pages=8)
                except ValueError as e:
                    print(f"zine: skipped, {e}. Use a7 or a6 for longer books.")
                    continue
                print(f"zine: {target}")
                pages = _render(render.pages_html(book, t, "a7", items), work, "pages-zine")
                g = (render.hline("cut", 105, 74.25, 148.5)
                     + "".join(render.vline("fold", x, 0, 210) for x in (74.25, 148.5, 222.75))
                     + render.label("cut", 146, 103))
                guides = _render(render.guides_html([g], landscape=True), work, "guides-zine", check=False)
                impose.zine(str(pages), str(target), str(guides))
            print(f"  {HOW[fmt]}")
            made.append(target)
    return made


TEMPLATE = """---
title: My Pocket Book
subtitle: One line about what this is for.
kicker: Pocket book
author: Your name
tagline: The one line you want to remember.
licence: Your licence, if you share it.
colophon: |
  Where the ideas came from. Credit your sources here.
---

Text up here, before the first section, becomes a "How to use this book" page.

# First section

Text here becomes a divider page in the booklets. Leave it out if you don't want one.

## A page title

Write the page in Markdown. Keep it short: an A7 page holds about 80 words.

> A closing quote becomes the line at the foot of the page or card.

## Another page

- Lists work
- So does **bold** and *italic*

> One line to carry.
"""


def setup() -> int:
    """Report the browser in use, or download Playwright's Chromium if there is none."""
    path, where = chrome.locate()
    if path:
        label = {"CHROME": "from $CHROME", "system": "installed on this computer",
                 "playwright": "downloaded by Playwright"}[where]
        print(f"Ready. Using the browser {label}:\n  {path}")
        return 0
    if not chrome.has_playwright():
        print(chrome.INSTALL_HELP, file=sys.stderr)
        return 1
    print("No Chrome found. Downloading Chromium with Playwright (about 150 MB)...")
    if chrome.install_playwright_chromium():
        print(f"Ready. Using:\n  {chrome.playwright_browser_cached()}")
        return 0
    print("The download failed. See the messages above.", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="pocket-press", description=__doc__)
    ap.add_argument("--version", action="version", version=f"pocket-press {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build printable PDFs from a Markdown source")
    b.add_argument("source", type=Path)
    b.add_argument("-f", "--format", action="append", choices=FORMATS + ("all",),
                   help="cards, a7, a6, zine or all (default: all). Repeat for several.")
    b.add_argument("-o", "--out", type=Path, help="output folder (default: dist/ next to the source)")
    n = sub.add_parser("new", help="write a starter Markdown source")
    n.add_argument("path", type=Path)
    sub.add_parser("setup", help="check for Chrome, or download Chromium if there is none")
    args = ap.parse_args(argv)

    if args.cmd == "setup":
        return setup()

    if args.cmd == "new":
        if args.path.exists():
            ap.error(f"{args.path} already exists")
        args.path.write_text(TEMPLATE, encoding="utf-8")
        print(f"wrote {args.path}. Edit it, then: pocket-press build {args.path}")
        return 0

    fmts = args.format or ["all"]
    formats = list(FORMATS) if "all" in fmts else list(dict.fromkeys(fmts))
    out = args.out or args.source.parent / "dist"
    if not args.source.exists():
        ap.error(f"{args.source} not found")
    try:
        build(args.source, out, formats)
    except chrome.BrowserNotFound as e:
        print(e, file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
