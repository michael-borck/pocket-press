"""HTML for pages, cards and print guides."""
from __future__ import annotations

import html
import markdown as md

from .source import Book, Page

E = html.escape
PALETTE = ["#2F6F55", "#8A6A1F", "#2F5D6B", "#6B3F5A", "#1B2A57", "#7A3B4A"]
GOOGLE = ('<link href="https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;600;700;800'
          '&family=Kalam:wght@400;700&display=swap" rel="stylesheet">')

# page sizes in mm (portrait) and a type scale
SIZES = {"a7": (74.25, 105.0, 1.0), "a6": (105.0, 148.5, 1.32)}

CHECK = """<script>
window.addEventListener('load', function () {
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(function () {
    document.querySelectorAll('[data-title]').forEach(function (e) {
      if (e.scrollHeight > e.clientHeight + 2) e.setAttribute('data-overflow', '1');
    });
  });
});
</script>"""


def theme(book: Book) -> dict:
    m = book.meta
    colours = dict(m.get("colours") or m.get("colors") or {})
    for i, s in enumerate(book.sections):
        colours.setdefault(s, PALETTE[i % len(PALETTE)])
    return {
        "accent": m.get("accent", "#2F6F55"),
        "ink": m.get("ink", "#1B2A57"),
        "colours": colours,
        "fonts": GOOGLE if m.get("fonts", "google") == "google" else "",
        "footer": m.get("footer", m.get("title", "")),
    }


def _root_css(t: dict) -> str:
    return (f":root{{--ink:{t['ink']};--accent:{t['accent']};--text:#17211E;--muted:#5A6763;"
            "--paper:#F6F8F3;--dot:#C9D3CB;--hl:#F4DC6B;"
            "--hand:'Kalam','Bradley Hand','Segoe Print',cursive;"
            "--sans:'Public Sans','Helvetica Neue',Helvetica,Arial,sans-serif}"
            "*{box-sizing:border-box}html,body{margin:0;padding:0}"
            "html{-webkit-print-color-adjust:exact;print-color-adjust:exact}"
            "body{font-family:var(--sans);color:var(--text);background:#fff}")


def _colour(t: dict, page: Page) -> str:
    return t["colours"].get(page.section, t["accent"])


# ---------------------------------------------------------------- pages

PAGE_CSS = """
@page{size:%(w)smm %(h)smm;margin:0}
.pg{--s:%(s)s;width:%(w)smm;height:%(h)smm;overflow:hidden;break-after:page;position:relative;
  padding:calc(6mm*var(--s)) calc(5.5mm*var(--s)) calc(4.5mm*var(--s));display:flex;flex-direction:column}
.pg:last-child{break-after:auto}
.chip{font-size:calc(5.2pt*var(--s));font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--c)}
.pg h2{font-family:var(--hand);font-weight:700;font-size:calc(15pt*var(--s));line-height:1.05;color:var(--ink);margin:calc(1mm*var(--s)) 0 calc(2.2mm*var(--s))}
.body{flex:1 1 auto;font-size:calc(7.5pt*var(--s));line-height:1.42}
.body p{margin:0 0 .55em}.body ul,.body ol{margin:0 0 .55em;padding-left:1.2em}.body li{margin:.1em 0}
.body h3{font-size:1em;margin:.6em 0 .2em;color:var(--c)}
.line{margin:0;padding-top:calc(1.6mm*var(--s));border-top:.3mm solid rgba(27,42,87,.16);
  font-family:var(--hand);font-size:calc(9.6pt*var(--s));line-height:1.22;color:var(--c)}
.foot{display:flex;justify-content:space-between;font-size:calc(5pt*var(--s));color:var(--muted);
  margin-top:calc(2mm*var(--s));letter-spacing:.04em}
.nofoot .foot{display:none}
.paper{background-color:var(--paper);background-image:radial-gradient(var(--dot) .3mm,transparent .4mm);
  background-size:calc(4.2mm*var(--s)) calc(4.2mm*var(--s))}
.cover{justify-content:space-between}
.cover .kicker{font-size:calc(5.6pt*var(--s));font-weight:800;letter-spacing:.18em;text-transform:uppercase;color:var(--accent)}
.cover h1{font-family:var(--hand);font-weight:700;font-size:calc(26pt*var(--s));line-height:.98;color:var(--ink);margin:calc(1.5mm*var(--s)) 0 0}
.cover .sub{font-size:calc(7pt*var(--s));line-height:1.4;color:var(--muted);margin-top:calc(2mm*var(--s))}
.cover .tag{font-family:var(--hand);font-weight:700;font-size:calc(11pt*var(--s));line-height:1.25;color:var(--ink);
  border:.45mm solid var(--ink);border-radius:1mm;padding:calc(2mm*var(--s)) calc(2.5mm*var(--s));transform:rotate(-1.2deg)}
.cover .by{font-size:calc(5.6pt*var(--s));color:var(--muted)}
.divider h2{margin-top:auto}
.divider h2{font-size:calc(21pt*var(--s));color:var(--c)}
.notes h2{color:var(--muted)}
.notes .rules{flex:1;background-image:linear-gradient(to top,#CFD7D2 .25mm,transparent .25mm);background-size:100%% calc(5.6mm*var(--s))}
.colophon .body{font-size:calc(6.4pt*var(--s));color:var(--muted)}
"""


def _foot(t: dict, n: int) -> str:
    return f'<div class="foot"><span>{E(str(t["footer"]))}</span><span>{n}</span></div>'


def face_cover(book: Book, t: dict) -> str:
    m = book.meta
    tag = f'<div class="tag">{E(str(m["tagline"]))}</div>' if m.get("tagline") else "<div></div>"
    kicker = E(str(m.get("kicker", "Pocket book")))
    sub = f'<div class="sub">{E(str(m["subtitle"]))}</div>' if m.get("subtitle") else ""
    by = E(str(m.get("author", "")))
    return (f'<section class="pg cover paper" data-title="cover"><div><div class="kicker">{kicker}</div>'
            f'<h1>{E(str(m.get("title", "")))}</h1>{sub}</div>{tag}<div class="by">{by}</div></section>')


def face_page(p: Page, t: dict, n: int) -> str:
    c = _colour(t, p)
    chip = f'<div class="chip">{E(p.section)}</div>' if p.section and p.kind == "content" else ""
    line = f'<p class="line">{E(p.line)}</p>' if p.line else ""
    cls = {"content": "", "intro": "", "divider": " divider paper"}[p.kind]
    return (f'<section class="pg{cls}" style="--c:{c}" data-title="{E(p.title)}">{chip}<h2>{E(p.title)}</h2>'
            f'<div class="body">{p.body_html}</div>{line}{_foot(t, n)}</section>')


def face_notes(t: dict, n: int) -> str:
    return (f'<section class="pg notes" data-title="notes"><h2>Notes</h2><div class="rules"></div>'
            f'{_foot(t, n)}</section>')


def face_colophon(book: Book, t: dict) -> str:
    m = book.meta
    body = md.markdown(str(m.get("colophon", "")).strip()) if m.get("colophon") else ""
    lic = f'<p>{E(str(m["licence"]))}</p>' if m.get("licence") else ""
    return (f'<section class="pg colophon" data-title="colophon"><h2>{E(str(m.get("colophon_title", "About this book")))}</h2>'
            f'<div class="body">{body}{lic}<p>Made with pocket-press.</p></div>'
            f'<p class="line" style="--c:var(--accent)">{E(str(m.get("tagline", "")))}</p></section>')


def faces(book: Book, t: dict, multiple: int, max_pages: int | None = None) -> list[str]:
    """Cover, intro/dividers/pages, notes padding, colophon last. Length is a multiple of `multiple`."""
    body = [p for p in book.pages]
    out = [face_cover(book, t)]
    for p in body:
        out.append(face_page(p, t, len(out) + 1))
    total = len(out) + 1
    pad = (-total) % multiple
    for _ in range(pad):
        out.append(face_notes(t, len(out) + 1))
    out.append(face_colophon(book, t))
    if max_pages and len(out) > max_pages:
        raise ValueError(f"{len(out)} pages; this format holds {max_pages}")
    return out


def pages_html(book: Book, t: dict, size: str, items: list[str]) -> str:
    w, h, s = SIZES[size]
    css = _root_css(t) + PAGE_CSS % {"w": w, "h": h, "s": s}
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'>{t['fonts']}<style>{css}</style></head>"
            f"<body>{''.join(items)}{CHECK}</body></html>")


# ---------------------------------------------------------------- cards

CARD_CSS = """
@page{size:A4;margin:9mm}
.sheet{width:192mm;display:grid;grid-template-columns:repeat(2,93mm);grid-auto-rows:67mm;gap:3mm 6mm;break-after:page}
.sheet:last-child{break-after:auto}
.card{border:.4mm dashed #B9C2BD;border-radius:3mm;padding:3.5mm 4mm;overflow:hidden;display:flex;flex-direction:column}
.top{display:flex;align-items:center;justify-content:space-between}
.chip{display:inline-block;padding:1mm 2.8mm;border-radius:5mm;background:var(--c);color:#fff;font-size:6.2pt;font-weight:800;letter-spacing:.09em;text-transform:uppercase}
.num{font-size:6.3pt;color:#8A948F;letter-spacing:.06em;font-weight:600}
.title{font-family:var(--hand);font-size:16pt;font-weight:700;line-height:1.05;margin:1.6mm 0 1.2mm;color:var(--ink)}
.body{font-size:8pt;line-height:1.36;color:#2E3A36}.body p{margin:0 0 .45em}.body ul,.body ol{margin:0 0 .45em;padding-left:1.1em}
.line{margin-top:auto;padding-top:1.4mm;border-top:.3mm solid rgba(27,42,87,.15);font-family:var(--hand);font-size:10pt;line-height:1.2;color:var(--c)}
.card.cover{border-style:solid;border-color:var(--ink);background-color:var(--paper);
  background-image:radial-gradient(var(--dot) .35mm,transparent .45mm);background-size:4.2mm 4.2mm;padding:5mm 6mm}
.cover .kicker{font-size:6.3pt;font-weight:800;letter-spacing:.18em;color:var(--accent);text-transform:uppercase}
.cover h1{font-family:var(--hand);font-size:24pt;line-height:1;color:var(--ink);margin:1.5mm 0 0}
.cover .sub{font-size:7.6pt;line-height:1.4;color:var(--muted);margin-top:1.5mm}
.cover .tag{margin-top:auto;font-family:var(--hand);font-size:12pt;font-weight:700;color:var(--ink)}
.cover .tag span{background:linear-gradient(transparent 14%,var(--hl) 14% 86%,transparent 86%);padding:0 1mm}
"""


def cards_html(book: Book, t: dict) -> str:
    m = book.meta
    cards = book.content
    n = len(cards)
    tag = f'<div class="tag"><span>{E(str(m["tagline"]))}</span></div>' if m.get("tagline") else ""
    sub = f'<div class="sub">{E(str(m["subtitle"]))}</div>' if m.get("subtitle") else ""
    cells = [f'<div class="card cover" data-title="cover"><div class="kicker">{E(str(m.get("deck_kicker", "Deck")))} &middot; {n} cards</div>'
             f'<h1>{E(str(m.get("title", "")))}</h1>{sub}{tag}</div>']
    for i, p in enumerate(cards, 1):
        line = f'<p class="line">{E(p.line)}</p>' if p.line else ""
        chip = f'<span class="chip">{E(p.section)}</span>' if p.section else "<span></span>"
        cells.append(f'<div class="card" style="--c:{_colour(t, p)}" data-title="{E(p.title)}">'
                     f'<div class="top">{chip}<span class="num">{i:02d} / {n}</span></div>'
                     f'<h2 class="title">{E(p.title)}</h2><div class="body">{p.body_html}</div>{line}</div>')
    sheets = "".join('<div class="sheet">' + "".join(cells[i:i + 8]) + "</div>" for i in range(0, len(cells), 8))
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'>{t['fonts']}"
            f"<style>{_root_css(t)}{CARD_CSS}</style></head><body>{sheets}{CHECK}</body></html>")


# ---------------------------------------------------------------- guides

def guides_html(sheets: list[str], landscape: bool) -> str:
    """One A4 page per item; each item is absolutely positioned guide markup."""
    size = "297mm 210mm" if landscape else "210mm 297mm"
    w, h = ("297mm", "210mm") if landscape else ("210mm", "297mm")
    css = (f"@page{{size:{size};margin:0}}html,body{{margin:0;padding:0}}"
           f".a4{{position:relative;width:{w};height:{h};break-after:page;overflow:hidden}}"
           ".a4:last-child{break-after:auto}"
           ".cut{position:absolute;border:0 dashed #9AA7A1}.fold{position:absolute;border:0 dotted #B5C0BA}"
           ".lab{position:absolute;font:600 5.5pt/1 Helvetica,Arial,sans-serif;color:#7C8984;letter-spacing:.06em;"
           "background:#fff;padding:.3mm .8mm;white-space:nowrap}")
    pages = "".join(f'<div class="a4">{s}</div>' for s in sheets)
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{pages}</body></html>"


def hline(cls: str, top: float, left: float, width: float) -> str:
    return f'<div class="{cls}" style="top:{top}mm;left:{left}mm;width:{width}mm;border-top-width:.3mm"></div>'


def vline(cls: str, left: float, top: float, height: float) -> str:
    return f'<div class="{cls}" style="left:{left}mm;top:{top}mm;height:{height}mm;border-left-width:.3mm"></div>'


def label(text: str, left: float, top: float, rotate: int = 0) -> str:
    tr = f"transform:rotate({rotate}deg);transform-origin:0 0;" if rotate else ""
    return f'<span class="lab" style="left:{left}mm;top:{top}mm;{tr}">{E(text)}</span>'
