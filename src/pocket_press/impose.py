"""Put rendered pages onto A4 sheets in fold order (imposition)."""
from __future__ import annotations

from pypdf import PageObject, PdfReader, PdfWriter, Transformation

MM = 72 / 25.4
A4 = (210 * MM, 297 * MM)


def place(sheet: PageObject, src: PageObject, x: float, y: float, w: float, h: float, rot: int = 0) -> None:
    """Draw `src` into the box (x, y, w, h), in points, rotated by `rot` degrees (CCW positive)."""
    pw, ph = float(src.mediabox.width), float(src.mediabox.height)
    if rot in (0, 180):
        s = min(w / pw, h / ph)
    else:
        s = min(h / pw, w / ph)
    sw, sh = pw * s, ph * s
    t = Transformation().scale(s, s)
    if rot == 0:
        t = t.translate(x, y)
    elif rot == 180:
        t = t.rotate(180).translate(x + sw, y + sh)
    elif rot == -90:                       # clockwise: page head points right
        t = t.rotate(-90).translate(x, y + sw)
    elif rot == 90:                        # anticlockwise: page head points left
        t = t.rotate(90).translate(x + sh, y)
    else:
        raise ValueError(rot)
    sheet.merge_transformed_page(src, t)


def saddle_order(n: int) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    """For n pages (a multiple of 4), each folded sheet's (front L, R) and (back L, R), 1-based."""
    assert n % 4 == 0
    out = []
    for s in range(n // 4):
        out.append(((n - 2 * s, 1 + 2 * s), (2 + 2 * s, n - 1 - 2 * s)))
    return out


def booklet(pages_pdf: str, out_pdf: str, size: str, guides_pdf: str | None = None) -> int:
    """Duplex A4 sheets (flip on long edge). Returns the number of A4 sheets.

    a6: each A4 side holds 2 folded sheets (top and bottom halves), 2 A6 pages each.
    a7: each A4 side holds 4 folded sheets (quadrants), 2 A7 pages each, turned 90 degrees.
    """
    src = PdfReader(pages_pdf).pages
    n = len(src)
    order = saddle_order(n)
    per = 2 if size == "a6" else 4
    guides = PdfReader(guides_pdf).pages if guides_pdf else None
    W, H = A4
    out = PdfWriter()
    sheets = (len(order) + per - 1) // per

    for k in range(sheets):
        front = PageObject.create_blank_page(width=W, height=H)
        back = PageObject.create_blank_page(width=W, height=H)
        for slot in range(per):
            idx = k * per + slot
            if idx >= len(order):
                break
            (fl, fr), (bl, br) = order[idx]
            if size == "a6":
                y = H / 2 if slot == 0 else 0
                pw, ph = W / 2, H / 2
                place(front, src[fl - 1], 0, y, pw, ph)
                place(front, src[fr - 1], pw, y, pw, ph)
                place(back, src[bl - 1], 0, y, pw, ph)
                place(back, src[br - 1], pw, y, pw, ph)
            else:
                qw, qh = W / 2, H / 2
                fx = [0, qw, 0, qw][slot]
                bx = [qw, 0, qw, 0][slot]           # long-edge flip mirrors left and right
                qy = [qh, qh, 0, 0][slot]
                half = qh / 2
                # front: left page on top, right page below, heads to the right
                place(front, src[fl - 1], fx, qy + half, qw, half, -90)
                place(front, src[fr - 1], fx, qy, qw, half, -90)
                # back: heads to the left; the page behind each front page
                place(back, src[br - 1], bx, qy + half, qw, half, 90)
                place(back, src[bl - 1], bx, qy, qw, half, 90)
        if guides is not None:
            front.merge_page(guides[k])
        out.add_page(front)
        out.add_page(back)
    with open(out_pdf, "wb") as f:
        out.write(f)
    return sheets


def zine(pages_pdf: str, out_pdf: str, guides_pdf: str | None = None) -> None:
    """One-sheet 8-page zine, single-sided, A4 landscape.

    Bottom row left to right: 6 7 8 1. Top row (upside down): 5 4 3 2.
    """
    src = PdfReader(pages_pdf).pages
    if len(src) != 8:
        raise ValueError("a zine needs exactly 8 pages")
    W, H = A4[1], A4[0]
    cw, rh = W / 4, H / 2
    sheet = PageObject.create_blank_page(width=W, height=H)
    for col, p in enumerate([6, 7, 8, 1]):
        place(sheet, src[p - 1], col * cw, 0, cw, rh)
    for col, p in enumerate([5, 4, 3, 2]):
        place(sheet, src[p - 1], col * cw, rh, cw, rh, 180)
    if guides_pdf:
        sheet.merge_page(PdfReader(guides_pdf).pages[0])
    out = PdfWriter()
    out.add_page(sheet)
    with open(out_pdf, "wb") as f:
        out.write(f)
