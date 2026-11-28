"""Checks that need no Chrome: page order for folded sheets, and the source parser."""
from pathlib import Path

from pocket_press.impose import saddle_order
from pocket_press.source import load


def test_saddle_order_pairs_pages_on_the_same_leaf():
    n = 16
    order = saddle_order(n)
    assert len(order) == 4
    seen = []
    for (fl, fr), (bl, br) in order:
        assert fl + fr == n + 1 and bl + br == n + 1   # facing pages add to n + 1
        assert bl == fr + 1 and br == fl - 1           # each page backs its neighbour
        seen += [fl, fr, bl, br]
    assert sorted(seen) == list(range(1, n + 1))


def test_parser_reads_sections_pages_and_lines(tmp_path: Path):
    src = tmp_path / "b.md"
    src.write_text("---\ntitle: T\n---\nIntro.\n# One\n## A\nBody.\n\n> Line A\n## B\nBody B.\n", encoding="utf-8")
    book = load(src)
    assert [p.kind for p in book.pages] == ["intro", "content", "content"]
    a = book.content[0]
    assert (a.section, a.title, a.line) == ("One", "A", "Line A")
    assert "<p>Body.</p>" in a.body_html
    assert book.slug == "t"


def test_examples_parse():
    root = Path(__file__).resolve().parents[1] / "examples"
    assert len(load(root / "principles" / "principles.md").content) == 22
    assert len(load(root / "quickstart" / "quickstart.md").content) == 6
