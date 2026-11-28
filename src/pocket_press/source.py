"""Read a pocket-press Markdown source into a Book.

Format:

    ---
    title: Principles
    subtitle: ...
    ---
    Text before the first "# " heading becomes the intro page.

    # Section name
    Optional text here becomes a section divider page (booklets only).

    ## Page title
    Body in Markdown.

    > A closing quote block becomes the page's "line".
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import markdown as md
import yaml


@dataclass
class Page:
    kind: str            # "content", "intro", "divider"
    title: str
    section: str = ""
    body_html: str = ""
    line: str = ""


@dataclass
class Book:
    meta: dict
    pages: list[Page] = field(default_factory=list)
    sections: list[str] = field(default_factory=list)

    @property
    def content(self) -> list[Page]:
        return [p for p in self.pages if p.kind == "content"]

    @property
    def slug(self) -> str:
        s = self.meta.get("slug") or self.meta.get("title", "book")
        return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-") or "book"


def _md(text: str) -> str:
    return md.markdown(text.strip(), extensions=["sane_lists"]) if text.strip() else ""


def _split_line(lines: list[str]) -> tuple[str, str]:
    """Pull a trailing blockquote off the body; return (body, line)."""
    while lines and not lines[-1].strip():
        lines.pop()
    quote = []
    while lines and lines[-1].lstrip().startswith(">"):
        quote.insert(0, lines.pop().lstrip()[1:].strip())
    return "\n".join(lines), " ".join(q for q in quote if q)


def load(path: str | Path) -> Book:
    text = Path(path).read_text(encoding="utf-8")
    meta: dict = {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if m:
        meta = yaml.safe_load(m.group(1)) or {}
        text = text[m.end():]

    book = Book(meta=meta)
    section = ""
    buf: list[str] = []
    current: tuple[str, str] | None = ("intro", "")   # (kind, title)

    def flush():
        nonlocal buf
        if current is None:
            buf = []
            return
        kind, title = current
        body, line = _split_line(list(buf))
        if kind == "content":
            book.pages.append(Page("content", title, section, _md(body), line))
        elif body.strip() or line:
            if kind == "intro":
                title = meta.get("intro_title", "How to use this book")
            book.pages.append(Page(kind, title, section, _md(body), line))
        buf = []

    for raw in text.splitlines():
        if raw.startswith("## "):
            flush()
            current = ("content", raw[3:].strip())
        elif raw.startswith("# "):
            flush()
            section = raw[2:].strip()
            book.sections.append(section)
            current = ("divider", section)
        else:
            buf.append(raw)
    flush()

    if not book.content:
        raise SystemExit(f"{path}: no pages found. Each page starts with a '## ' heading.")
    return book
