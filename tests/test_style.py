"""Stylesheet rules that QA found missing. Layout itself is checked by eye in a browser;
these pin the rules so they can't quietly disappear."""
import re
import unittest
from pathlib import Path

CSS = (Path(__file__).resolve().parents[1] / "css" / "style.css").read_text(encoding="utf-8")


def rules(selector):
    """Every declaration block whose selector list is exactly `selector`, joined."""
    pattern = r"(?:^|[{};/])\s*" + re.escape(selector) + r"\s*\{([^}]*)\}"
    return " ".join(re.findall(pattern, CSS, re.M))


class Style(unittest.TestCase):
    def test_journal_blocks_take_whole_ruled_lines(self):
        self.assertIn("height: calc(var(--lh) * 3em)", rules(".journal-body .omit"))
        self.assertIn("margin: 0 0 0 1.6em", rules(".journal-body blockquote"))
        self.assertIn("font-size: 1em", rules(".journal-body h2, .journal-body h3"))
        self.assertIn("margin-top: calc(var(--lh) * 1em)", rules(".journal-body * + :is(h2, h3)"))

    def test_long_words_wrap(self):
        self.assertIn("overflow-wrap: break-word", rules("body"))
        self.assertIn("grid-template-columns: minmax(0, 1fr)", rules(".pn__in"))
        self.assertNotRegex(CSS, r"grid-template-columns:\s*1fr")

    def test_a_lone_pager_link_stays_left(self):
        self.assertIn("text-align: right", rules(".pn a + a"))
        self.assertNotIn(".pn a:last-child", CSS)

    def test_poem_meta_never_slides_over_line_numbers(self):
        self.assertIn("position: static", rules(".piece--poem .piece__meta"))

    def test_poem_wraps_turn_over_deeper_than_any_indent(self):
        self.assertIn("padding-left: 6em; text-indent: -6em", rules(".poem:has(.in1, .in2, .in3) .ln-wrap"))
        for cls, start in (("in1", "4.5em"), ("in2", "3em"), ("in3", "1.5em")):
            self.assertIn(f"padding-left: 6em; text-indent: -{start}", rules(f".poem .ln-wrap.{cls}"))

    def test_title_focus_ring_hugs_the_title(self):
        self.assertIn("padding-block: 0", rules(".entry__title a:focus-visible"))


if __name__ == "__main__":
    unittest.main()
