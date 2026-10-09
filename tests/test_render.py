import hashlib
import re
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import pieces, render  # noqa: E402

SITE = "https://example.test/jc/"
TODAY = date(2026, 10, 9)
# Private words that must never reach the public site, kept here only as SHA-256
# digests of the lowercase word so this public file doesn't publish them either.
PRIVATE = {"8535e86c8118bbbb0a18ac72d15d3a2b37b18d1bce1611fc60165f322cf57386",
           "c3c0a114bf9769f107003aca3157da439936a06b03e2d6f0e05965e742453bf2",
           "7e48b820f4c8f67210bf2f416e533b3a2a24ccc7ab6c1d297d56b3d209ba3e6e"}


def P(no, fmt="essay", d=(2026, 10, 1), title=None, body="Body text here. More.", **kw):
    t = title if title is not None else ("" if fmt == "journal" else f"Piece {no}")
    return pieces.Piece(no=no, slug=f"p{no}", fmt=fmt, date=date(*d), body=body, title=t, **kw)


def site(ps):
    return render.site(sorted(ps, key=lambda p: p.no, reverse=True), SITE, TODAY)


class Home(unittest.TestCase):
    def test_launch_state(self):
        html = site([])["index.html"]
        self.assertIn('class="blank"', html)
        self.assertIn("No. 01", html)
        self.assertNotIn('class="index', html)
        self.assertNotIn("All writings", html)

    def test_lists_newest_six_flat(self):
        html = site([P(n) for n in range(1, 9)])["index.html"]
        self.assertEqual(html.count('<li class="entry'), 6)
        self.assertLess(html.index("Piece 8"), html.index("Piece 3"))
        self.assertNotIn(">Piece 2<", html)
        self.assertIn('class="index index--flat"', html)
        self.assertIn('<a href="writings/p8.html">Piece 8</a>', html)
        self.assertIn('<a href="writings.html">All writings, by year', html)
        self.assertIn("8 pieces", html)

    def test_no_archive_link_at_six_or_fewer(self):
        self.assertNotIn("All writings, by year", site([P(n) for n in range(1, 7)])["index.html"])

    def test_about_copy(self):
        html = site([])["index.html"]
        self.assertIn("father of two boys", html)
        for wrong in ("Amazon", "Florida", "Y. Garcia", "six years"):
            self.assertNotIn(wrong, html)
        words = {hashlib.sha256(w.encode()).hexdigest() for w in re.findall(r"[a-z]+", html.lower())}
        self.assertEqual(words & PRIVATE, set())
        self.assertIn("I grew up in Freeport, Long Island", html)
        self.assertIn("Attending my way toward freedom", html)
        self.assertIn("Thankful for my family, life, and blessings.", html)

    def test_head_tags(self):
        html = site([])["index.html"]
        self.assertIn('<link rel="canonical" href="https://example.test/jc/">', html)
        self.assertIn('<meta property="og:image" content="https://example.test/jc/images/og.png">', html)
        self.assertIn('"@type": "Person"', html)
        self.assertIn('href="css/style.css"', html)


class Teasers(unittest.TestCase):
    def test_formats(self):
        html = site([
            P(1, fmt="poem", body="one\ntwo\nthree\nfour"),
            P(2, fmt="journal", body="Woke at five. Wrote."),
            P(3, fmt="reflection", body="Short *thought*.\n\nSecond."),
            P(4, body="Opening line. Then more."),
        ])["index.html"]
        self.assertIn('<span class="ln-wrap ellip">…</span>', html)
        self.assertIn('<p class="entry__text ruled">Woke at five. Wrote.</p>', html)
        self.assertIn('<p class="entry__text">Short <em>thought</em>.</p>', html)
        self.assertIn('<p class="entry__dek">Opening line. Then more.</p>', html)
        self.assertIn("Poem · 4 lines", html)
        self.assertIn('<span class="entry__yr">, 2026</span>', html)

    def test_text_is_escaped_and_dashes_join(self):
        files = site([P(1, excerpt="a <b> & c"), P(2, body="The mat--the cushion. More.")])
        for html in (files["index.html"], files["writings/p1.html"]):     # JSON-LD is JSON, not HTML
            self.assertNotIn("<b>", re.sub(r'<script type="application/ld\+json">.*?</script>', "", html))
        self.assertIn('<p class="entry__dek">a &lt;b&gt; &amp; c</p>', files["index.html"])
        self.assertIn('<meta name="description" content="a &lt;b&gt; &amp; c">', files["writings/p1.html"])
        self.assertIn('<meta property="og:description" content="a &lt;b&gt; &amp; c">', files["writings/p1.html"])
        self.assertIn('<p class="entry__dek">The mat\u2060—the cushion. More.</p>', files["index.html"])

    def test_relative_links_in_teasers_point_into_writings(self):
        html = site([P(1), P(2, fmt="reflection", body="See [one](p1.html), [home](../index.html#about) "
                                                         "and [away](https://e.com/x)."),
                     P(3, fmt="poem", body="[one](p1.html)\nb\nc\nd")])["index.html"]
        self.assertIn('<a href="writings/p1.html">one</a>, <a href="index.html#about">home</a> '
                      'and <a href="https://e.com/x">away</a>', html)
        self.assertIn('<span class="ln-wrap"><a href="writings/p1.html">one</a></span>', html)

    def test_a_piece_with_nothing_to_tease_has_no_teaser(self):
        html = site([P(1, fmt="journal", body="* * *")])["index.html"]
        self.assertNotIn("entry__text", html)

    def test_links_in_titles_never_nest(self):
        files = site([P(1, title="Read [Coates](https://example.com/c) Again"), P(2)])
        self.assertIn('<a href="writings/p1.html">Read Coates Again</a>', files["index.html"])
        self.assertIn(">Read Coates Again</span></a>", files["writings/p2.html"])


class Archive(unittest.TestCase):
    def test_groups_by_year_written_newest_first(self):
        html = site([P(1, d=(2026, 1, 5)), P(2, fmt="journal", d=(2015, 3, 3)), P(3, d=(2026, 9, 1))])["writings.html"]
        self.assertLess(html.index('id="y2026"'), html.index('id="y2015"'))
        self.assertLess(html.index("Piece 3"), html.index("Piece 1"))
        self.assertIn('<h2 class="year__n" id="y2015">2015</h2>', html)
        self.assertIn('aria-current="page"', html)
        self.assertIn('<section class="year">', html)          # headings, not a landmark per year
        self.assertNotIn("aria-labelledby=\"y", html)

    def test_launch_state(self):
        self.assertIn('class="blank"', site([])["writings.html"])


class PiecePage(unittest.TestCase):
    def test_essay_page(self):
        html = site([P(1), P(2, title="Fear & <Faith>"), P(3)])["writings/p2.html"]
        self.assertIn("<title>Fear &amp; &lt;Faith&gt; — Joe’s Conduction</title>", html)
        self.assertIn('id="piece-title">Fear &amp; &lt;Faith&gt;</h1>', html)
        self.assertIn('<p class="dropcap">', html)
        self.assertIn('href="../css/style.css"', html)
        self.assertIn('<link rel="canonical" href="https://example.test/jc/writings/p2.html">', html)
        self.assertIn('<a href="p1.html" rel="prev">', html)
        self.assertIn('<a href="p3.html" rel="next">', html)
        self.assertIn('With love, <span class="signoff__name">Joseph J. Garcia</span>', html)
        self.assertIn('"@type": "BlogPosting"', html)
        self.assertIn('<meta property="og:type" content="article">', html)

    def test_ends_link_to_the_index(self):
        html = site([P(1), P(2)])["writings/p1.html"]
        self.assertIn('<a href="../writings.html"><span class="pn__k">', html)
        self.assertIn('<a href="p2.html" rel="next">', html)

    def test_single_piece_has_one_pager_link(self):
        self.assertEqual(site([P(1)])["writings/p1.html"].count('href="../writings.html"'), 2)  # nav + pager

    def test_untitled_journal(self):
        html = site([P(4, fmt="journal", d=(2015, 3, 3), place="Freeport")])["writings/p4.html"]
        self.assertIn('<time datetime="2015-03-03"><span class="nw">Tuesday,</span> '
                      '<span class="nw">March 3, 2015</span></time>', html)
        self.assertIn("<title>Tuesday, March 3, 2015 — Joe’s Conduction</title>", html)
        self.assertIn('class="journal-body ruled"', html)
        self.assertNotIn('class="jdate"', html)
        self.assertIn("Freeport", html)

    def test_long_titles_step_down(self):
        self.assertIn("piece__title--long", site([P(1, title="x" * 61)])["writings/p1.html"])

    def test_poem_page(self):
        html = site([P(5, fmt="poem", body="a\n  b\n\nc")])["writings/p5.html"]
        self.assertIn('<span class="ln-wrap in1">b</span>', html)
        self.assertIn("3 lines", html)

    def test_language_of_a_piece(self):
        files = site([P(1, title="¿Dónde está la mañana?", lang="es", body="¿Qué es la vida?"), P(2)])
        page = files["writings/p1.html"]
        self.assertIn('<html lang="es">', page)
        for chrome in ('<header class="masthead" lang="en">', '<footer class="foot crossline" lang="en">',
                       '<footer class="signoff" lang="en">', 'aria-label="About this piece" lang="en">',
                       'aria-label="More writing" lang="en">', '<a class="skip" href="#main" lang="en">'):
            self.assertIn(chrome, page)
        self.assertIn('"inLanguage": "es"', page)
        self.assertIn('<h3 class="entry__title" lang="es">', files["index.html"])
        self.assertIn('<p class="entry__dek" lang="es">', files["index.html"])
        self.assertIn('<span class="pn__t pn__t--essay" lang="es">', files["writings/p2.html"])
        self.assertIn('<html lang="en">', files["writings/p2.html"])
        self.assertNotIn('masthead" lang', files["writings/p2.html"])

    def test_generator_mark_and_toolbar_tint(self):
        html = site([P(1)])["writings/p1.html"]
        self.assertIn(render.GENERATOR, html)
        self.assertIn('querySelectorAll(\'meta[name="theme-color"]\')', html)
        self.assertIn('t==="dark"?"#0C1B33":"#F4EDE1"', html)

    def test_jsonld_cannot_close_script(self):
        self.assertNotIn("a </script>", site([P(1, title="a </script> b")])["writings/p1.html"])


class Other(unittest.TestCase):
    def test_404_uses_absolute_paths_and_noindex(self):
        html = site([])["404.html"]
        self.assertIn('href="/jc/css/style.css"', html)
        self.assertIn('href="/jc/index.html"', html)
        self.assertIn('<meta name="robots" content="noindex">', html)
        self.assertNotIn("canonical", html)

    def test_sitemap_and_robots(self):
        files = site([P(1, d=(2026, 2, 3))])
        self.assertIn("<url><loc>https://example.test/jc/writings/p1.html</loc></url>", files["sitemap.xml"])
        self.assertNotIn("lastmod", files["sitemap.xml"])     # a piece's date isn't when its page changed
        self.assertIn("<loc>https://example.test/jc/writings.html</loc>", files["sitemap.xml"])
        self.assertEqual(files["robots.txt"],
                         "User-agent: *\nAllow: /\n\nSitemap: https://example.test/jc/sitemap.xml\n")

    def test_footer_year(self):
        self.assertIn("© 2026", site([])["index.html"])


if __name__ == "__main__":
    unittest.main()
