import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import markup  # noqa: E402

WJ = markup.WJ


class Typeset(unittest.TestCase):
    def test_double_quotes_curl(self):
        self.assertEqual(markup.typeset('She said "go."'), "She said “go.”")

    def test_apostrophes_and_single_quotes(self):
        self.assertEqual(markup.typeset("I don't know 'why'"), "I don’t know ‘why’")

    def test_elisions_and_decades(self):
        self.assertEqual(markup.typeset("'cause the '90s, rock 'n' roll"),
                         "’cause the ’90s, rock ’n’ roll")
        self.assertEqual(markup.typeset('"\'Cause I said so," she said.'), "“’Cause I said so,” she said.")
        self.assertEqual(markup.typeset("Back in '09 we moved."), "Back in ’09 we moved.")
        self.assertEqual(markup.typeset("*'til* ¿'cause?"), "*’til* ¿’cause?")
        self.assertEqual(markup.typeset("'1998'"), "‘1998’")

    def test_closing_quote_after_em_dash(self):
        self.assertEqual(markup.typeset('"I was going to--" she started.'), "“I was going to—” she started.")
        self.assertEqual(markup.typeset('She paused--"or not."'), "She paused—“or not.”")
        self.assertEqual(markup.typeset("'Wait--' he said"), "‘Wait—’ he said")

    def test_dashes_and_ellipsis(self):
        self.assertEqual(markup.typeset("wait--no... yes---ok"), "wait—no… yes—ok")

    def test_spanish_punctuation_survives(self):
        self.assertEqual(markup.typeset('¿Qué pasó? "¡Ay, bendito!"'), "¿Qué pasó? “¡Ay, bendito!”")

    def test_opening_quote_after_ellipsis_or_colon(self):
        self.assertEqual(markup.typeset('And then..."Joe?"'), "And then…“Joe?”")
        self.assertEqual(markup.typeset('He said:"Go."'), "He said:“Go.”")
        self.assertEqual(markup.typeset("Wait...'no'"), "Wait…‘no’")
        self.assertEqual(markup.typeset('"Well..." he said'), "“Well…” he said")

    def test_more_elisions(self):
        self.assertEqual(markup.typeset("Todo 'tá bien, 'toy aquí"), "Todo ’tá bien, ’toy aquí")
        self.assertEqual(markup.typeset("'cuz I can, 'fore dawn"), "’cuz I can, ’fore dawn")

    def test_long_dash_runs_become_one_em_dash(self):
        self.assertEqual(markup.typeset("x ---- y"), "x — y")


class Inline(unittest.TestCase):
    def test_escapes_html(self):
        self.assertEqual(markup.inline("a <b> & c"), "a &lt;b&gt; &amp; c")

    def test_emphasis(self):
        self.assertEqual(markup.inline("*soft* and **hard**"), "<em>soft</em> and <strong>hard</strong>")

    def test_underscore_italic_but_not_inside_words(self):
        self.assertEqual(markup.inline("_quiet_ snake_case_name"), "<em>quiet</em> snake_case_name")

    def test_lone_asterisks_stay(self):
        self.assertEqual(markup.inline("5 * 3 * 2"), "5 * 3 * 2")

    def test_link(self):
        self.assertEqual(markup.inline("see [the mat](https://example.com/a?b=1&c=2)"),
                         'see <a href="https://example.com/a?b=1&amp;c=2">the mat</a>')

    def test_link_with_parentheses_in_url(self):
        self.assertEqual(markup.inline("[Freeport](https://en.wikipedia.org/wiki/Freeport,_New_York_(village)) is home."),
                         '<a href="https://en.wikipedia.org/wiki/Freeport,_New_York_(village)">Freeport</a> is home.')
        self.assertEqual(markup.inline("[a](x.html) (aside)"), '<a href="x.html">a</a> (aside)')

    def test_link_url_quotes_are_escaped(self):
        self.assertEqual(markup.inline('[x](https://a.com/"onmouseover="alert)'),
                         '<a href="https://a.com/&quot;onmouseover=&quot;alert">x</a>')

    def test_links_off_keeps_the_text(self):
        self.assertEqual(markup.inline("See [the mat](https://example.com) today", links=False), "See the mat today")

    def test_asterisks_inside_words_stay(self):
        text = "What the f**k is this, and why the f**k now?"
        self.assertEqual(markup.inline(text), text)
        self.assertEqual(markup.inline("f*ck it, f*ck it"), "f*ck it, f*ck it")
        self.assertEqual(markup.inline("_**both**_"), "<em><strong>both</strong></em>")

    def test_unsafe_link_keeps_only_text(self):
        self.assertEqual(markup.inline("[click](javascript:alert)"), "click")
        self.assertEqual(markup.inline("[click](\x01javascript:alert)"), "click")

    def test_bold_italic_nests_correctly(self):
        self.assertEqual(markup.inline("***both***"), "<strong><em>both</em></strong>")
        self.assertEqual(markup.inline("**I said *no***"), "<strong>I said <em>no</em></strong>")
        self.assertEqual(markup.inline("***I said** no*"), "<em><strong>I said</strong> no</em>")
        self.assertEqual(markup.inline("***I* said**"), "<strong><em>I</em> said</strong>")
        self.assertEqual(markup.inline("*I said **no***"), "<em>I said <strong>no</strong></em>")
        self.assertEqual(markup.inline("*a **b** c*"), "<em>a <strong>b</strong> c</em>")

    def test_overlapping_emphasis_never_misnests(self):
        self.assertEqual(markup.inline("I was **so *tired** of it* all."),
                         "I was <strong>so *tired</strong> of it* all.")

    def test_quotes_inside_emphasis_curl_correctly(self):
        self.assertEqual(markup.inline('*"Fear,"* she wrote.'), "<em>“Fear,”</em> she wrote.")
        self.assertEqual(markup.inline('**"Faith"**'), "<strong>“Faith”</strong>")
        self.assertEqual(markup.inline('"I said *no*"'), "“I said <em>no</em>”")

    def test_quotes_around_link_curl_correctly(self):
        self.assertEqual(markup.inline('"[home](a.html)" he said'), '“<a href="a.html">home</a>” he said')

    def test_word_joiner_before_em_dash(self):
        self.assertEqual(markup.inline("mat--cushion"), f"mat{WJ}—cushion")


class Prose(unittest.TestCase):
    def test_paragraphs_and_soft_wraps(self):
        self.assertEqual(markup.prose("one\ntwo\n\nthree"), "<p>one two</p>\n<p>three</p>")

    def test_hard_break_with_two_spaces(self):
        self.assertEqual(markup.prose("line one  \nline two"), "<p>line one<br>line two</p>")

    def test_headings_even_without_blank_line_after(self):
        self.assertEqual(markup.prose("## The mat\nWe roll."), "<h2>The mat</h2>\n<p>We roll.</p>")

    def test_heading_quote_and_break_need_no_blank_line_before(self):
        self.assertEqual(markup.prose("Intro line.\n## The mat\nWe roll."),
                         "<p>Intro line.</p>\n<h2>The mat</h2>\n<p>We roll.</p>")
        self.assertEqual(markup.prose("He said:\n> be still\nand I listened."),
                         "<p>He said:</p>\n<blockquote><p>be still</p></blockquote>\n<p>and I listened.</p>")
        self.assertEqual(markup.prose("a\n* * *\nb\n---\nc"),
                         '<p>a</p>\n<hr class="omit">\n<p>b</p>\n<hr class="omit">\n<p>c</p>')

    def test_other_heading_levels(self):
        self.assertEqual(markup.prose("# One\n\n#### Four"), "<h2>One</h2>\n<h3>Four</h3>")
        self.assertEqual(markup.prose("#1 priority"), "<p>#1 priority</p>")

    def test_list_lines_keep_their_lines(self):
        self.assertEqual(markup.prose("Thankful for:\n- my family\n- my health\n* the mat"),
                         "<p>Thankful for:<br>- my family<br>- my health<br>* the mat</p>")
        self.assertEqual(markup.prose("1. one\n2) two"), "<p>1. one<br>2) two</p>")

    def test_h3(self):
        self.assertEqual(markup.prose("### Small"), "<h3>Small</h3>")

    def test_heading_closing_hashes_need_a_space(self):
        self.assertEqual(markup.prose("## I love C#"), "<h2>I love C#</h2>")
        self.assertEqual(markup.prose("### Small ###"), "<h3>Small</h3>")

    def test_quote_block(self):
        self.assertEqual(markup.prose("> first\n> still first\n>\n> second"),
                         "<blockquote><p>first still first</p><p>second</p></blockquote>")

    def test_section_breaks(self):
        for mark in ("* * *", "***", "---"):
            self.assertEqual(markup.prose(f"a\n\n{mark}\n\nb"), '<p>a</p>\n<hr class="omit">\n<p>b</p>')

    def test_dropcap_on_first_paragraph_only(self):
        self.assertEqual(markup.prose("Alpha\n\nBeta", dropcap=True), '<p class="dropcap">Alpha</p>\n<p>Beta</p>')

    def test_no_dropcap_when_paragraph_opens_with_punctuation(self):
        self.assertEqual(markup.prose('"Go," she said.', dropcap=True), "<p>“Go,” she said.</p>")
        self.assertEqual(markup.prose("¿Qué pasa?", dropcap=True), "<p>¿Qué pasa?</p>")

    def test_dropcap_through_emphasis_and_links(self):
        self.assertEqual(markup.prose("*Abuela* said", dropcap=True), '<p class="dropcap"><em>Abuela</em> said</p>')
        self.assertEqual(markup.prose("[Home](a.html) is", dropcap=True), '<p class="dropcap"><a href="a.html">Home</a> is</p>')

    def test_windows_line_endings(self):
        self.assertEqual(markup.prose("a\r\n\r\nb"), "<p>a</p>\n<p>b</p>")


class Poem(unittest.TestCase):
    def test_lines_and_stanzas_kept(self):
        self.assertEqual(markup.poem("one\ntwo\n\nthree"),
                         '<p class="stanza"><span class="ln-wrap">one</span><span class="ln-wrap">two</span></p>\n'
                         '<p class="stanza"><span class="ln-wrap">three</span></p>')

    def test_indentation_levels(self):
        out = markup.poem("a\n  b\n    c\n        d")
        self.assertIn('<span class="ln-wrap">a</span>', out)
        self.assertIn('<span class="ln-wrap in1">b</span>', out)
        self.assertIn('<span class="ln-wrap in2">c</span>', out)
        self.assertIn('<span class="ln-wrap in3">d</span>', out)

    def test_tabs_count_as_four_spaces(self):
        self.assertIn('<span class="ln-wrap in2">x</span>', markup.poem("a\n\tx"))

    def test_emphasis_across_lines_of_a_stanza(self):
        self.assertEqual(markup.poem("*italic across\ntwo lines*\n  plain"),
                         '<p class="stanza"><span class="ln-wrap"><em>italic across</em></span>'
                         '<span class="ln-wrap"><em>two lines</em></span><span class="ln-wrap in1">plain</span></p>')
        self.assertEqual(markup.poem("**one\n*two* three\nfour** five"),
                         '<p class="stanza"><span class="ln-wrap"><strong>one</strong></span>'
                         '<span class="ln-wrap"><strong><em>two</em> three</strong></span>'
                         '<span class="ln-wrap"><strong>four</strong> five</span></p>')

    def test_markdown_looking_lines_stay_literal(self):
        out = markup.poem("## not a heading\n* * *\n> not a quote")
        self.assertIn(">## not a heading<", out)
        self.assertIn(">* * *<", out)
        self.assertIn(">&gt; not a quote<", out)

    def test_line_numbers_every_fifth_line_on_long_poems_only(self):
        short = markup.poem("\n".join(f"l{i}" for i in range(1, 10)))
        self.assertNotIn("data-ln", short)
        long = markup.poem("\n".join(f"l{i}" for i in range(1, 11)))
        self.assertIn('data-ln="5">l5<', long)
        self.assertIn('data-ln="10">l10<', long)
        self.assertEqual(long.count("data-ln"), 2)

    def test_limit_shows_first_lines_then_ellipsis(self):
        self.assertEqual(markup.poem("a\nb\nc\nd", limit=3),
                         '<p class="stanza"><span class="ln-wrap">a</span><span class="ln-wrap">b</span>'
                         '<span class="ln-wrap">c</span><span class="ln-wrap ellip">…</span></p>')

    def test_limit_never_adds_ellipsis_to_a_short_poem(self):
        self.assertNotIn("ellip", markup.poem("a\nb\nc", limit=3))

    def test_limit_at_a_stanza_end_keeps_ellipsis_in_that_stanza(self):
        self.assertEqual(markup.poem("one\ntwo\nthree\n\nfour", limit=3),
                         '<p class="stanza"><span class="ln-wrap">one</span><span class="ln-wrap">two</span>'
                         '<span class="ln-wrap">three</span><span class="ln-wrap ellip">…</span></p>')


class Plain(unittest.TestCase):
    def test_strips_markup(self):
        self.assertEqual(markup.plain("## Head\n> *quoted* [link](x.html)\n\n* * *\n\n**bold** text"),
                         "Head quoted link bold text")

    def test_emphasis_and_links_across_soft_wraps(self):
        self.assertEqual(markup.plain("*a\nb*"), "a b")
        self.assertEqual(markup.plain("*I was\nafraid.* And **bold\nacross** and [a link\nlabel](https://e.com/a)."),
                         "I was afraid. And bold across and a link label.")
        self.assertEqual(markup.plain("*a\n\nb*"), "*a b*")       # emphasis never spans paragraphs
        self.assertEqual(markup.plain("the f**k"), "the f**k")

    def test_first_paragraph_skips_headings_quotes_breaks(self):
        self.assertEqual(markup.first_paragraph("## H\n\n> q\n\n* * *\n\nReal one.\nStill.\n\nNext."),
                         "Real one.\nStill.")

    def test_paragraph_inner_html(self):
        self.assertEqual(markup.paragraph("one\n*two*"), "one <em>two</em>")

    def test_clip_keeps_whole_sentences(self):
        text = "First sentence here. Second sentence is longer than the limit allows."
        self.assertEqual(markup.clip(text, 40), "First sentence here.")

    def test_clip_never_ends_on_an_abbreviation(self):
        self.assertEqual(markup.clip("Dr. Smith went to Washington. " * 10, 200),
                         ("Dr. Smith went to Washington. " * 6).strip())
        self.assertEqual(markup.clip("Then so did I. And more words follow here to pass the limit.", 20), "Then so did I.")

    def test_clip_falls_back_to_words(self):
        self.assertEqual(markup.clip("one two three four five six", 13), "one two three…")

    def test_clip_leaves_short_text_alone(self):
        self.assertEqual(markup.clip("short.", 40), "short.")


if __name__ == "__main__":
    unittest.main()
