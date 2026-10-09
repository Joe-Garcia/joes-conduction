import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import pieces  # noqa: E402

ESSAY = ("---\ntitle: First Light\nformat: essay\ndate: 2026-10-12\n---\n"
         "First paragraph here. Another sentence.\n\nSecond paragraph.\n")


def write(folder, name, text):
    (Path(folder) / name).write_text(text, encoding="utf-8")


class Parse(unittest.TestCase):
    def test_reads_header_and_body(self):
        p = pieces.parse(ESSAY, "001-first-light.md", 1, "first-light")
        self.assertEqual((p.no, p.slug, p.fmt, p.date, p.title, p.lang),
                         (1, "first-light", "essay", date(2026, 10, 12), "First Light", "en"))
        self.assertEqual(p.body, "First paragraph here. Another sentence.\n\nSecond paragraph.")

    def test_colons_and_quotes_in_values(self):
        p = pieces.parse('---\ntitle: "Note: On Colons"\nformat: Essay\ndate: 2026-01-02\n---\nx', "f", 2, "note")
        self.assertEqual((p.title, p.fmt), ("Note: On Colons", "essay"))

    def test_quotes_that_belong_to_the_text_are_kept(self):
        def header(value):
            return pieces.parse(f"---\ntitle: {value}\nformat: essay\ndate: 2026-01-02\n---\nx", "f", 2, "q").title
        self.assertEqual(header('"Fear" and "Faith"'), '"Fear" and "Faith"')
        self.assertEqual(header('"Go," she said. "Now."'), '"Go," she said. "Now."')
        self.assertEqual(header('"\\"Fear\\" and Faith"'), '"Fear" and Faith')        # YAML escapes
        self.assertEqual(header("'It''s Time'"), "It's Time")
        self.assertEqual(header("Mami's 'House'"), "Mami's 'House'")

    def test_bom_and_windows_line_endings(self):
        p = pieces.parse("﻿" + ESSAY.replace("\n", "\r\n"), "f", 1, "s")
        self.assertEqual(p.title, "First Light")
        self.assertNotIn("\r", p.body)

    def test_journal_may_skip_title(self):
        p = pieces.parse("---\nformat: journal\ndate: 2015-03-03\nplace: Freeport\n---\nWoke early.", "f", 3, "j")
        self.assertEqual(p.raw_title(), "Tuesday, March 3, 2015")
        self.assertEqual(p.raw_title(full=False), "Tuesday, March 3")
        self.assertEqual(p.place, "Freeport")

    def test_errors_name_the_file_and_problem(self):
        cases = {
            "title: x\nformat: essay\ndate: 2026-01-01": None,
            "format: novel\ntitle: x\ndate: 2026-01-01": "format must be one of",
            "format: essay\ntitle: x\ndate: Oct 12, 2026": "date must look like 2026-10-12",
            "format: essay\ndate: 2026-01-01": "needs a title",
            "fromat: essay\ntitle: x\ndate: 2026-01-01": "line 2",
        }
        for header, msg in cases.items():
            text = f"---\n{header}\n---\nbody"
            if msg is None:
                pieces.parse(text, "007-x.md", 7, "x")
                continue
            with self.assertRaises(pieces.PieceError) as cm:
                pieces.parse(text, "007-x.md", 7, "x")
            self.assertIn("007-x.md", str(cm.exception))
            self.assertIn(msg, str(cm.exception))

    def test_error_wording(self):
        for header, msg in (("title:\nformat: essay\ndate: 2026-01-01", "an essay needs a title"),
                            ("title:\nformat: poem\ndate: 2026-01-01", "a poem needs a title"),
                            ("title: x\nformat: essay\ndate: 2026-02-30", "date 2026-02-30 isn't a real day"),
                            ("title: A\ntitle: B\nformat: essay\ndate: 2026-01-01", "line 3: title is given twice"),
                            ("title: x\nformat: essay\ndate: 2026-01-01\nlang: Spanish!", "lang must be")):
            with self.assertRaises(pieces.PieceError) as cm:
                pieces.parse(f"---\n{header}\n---\nbody", "007-x.md", 7, "x")
            self.assertIn(msg, str(cm.exception))

    def test_lang(self):
        p = pieces.parse("---\ntitle: x\nformat: poem\ndate: 2026-01-01\nlang: es\n---\nx", "f", 1, "s")
        self.assertEqual(p.lang, "es")

    def test_pasted_invisible_whitespace(self):
        def body(text):
            return pieces.parse(f"---\ntitle: x\nformat: poem\ndate: 2026-01-01\n---\n{text}", "f", 1, "s")
        p = body("first\n\u00a0\nsecond\n\u00a0\u00a0\u00a0\u00a0indented")
        self.assertEqual(p.body, "first\n\nsecond\n    indented")
        p = body("line one\u2028line two\nline three")
        self.assertEqual((p.body, p.lines), ("line one\nline two\nline three", 3))

    def test_missing_header_and_empty_body(self):
        for text, msg in (("no header", "must start with"),
                          ("---\ntitle: x\n", "closing"),
                          ("---\ntitle: x\nformat: essay\ndate: 2026-01-01\n---\n\n  \n", "no text")):
            with self.assertRaises(pieces.PieceError) as cm:
                pieces.parse(text, "f.md", 1, "f")
            self.assertIn(msg, str(cm.exception))


class Derived(unittest.TestCase):
    def piece(self, fmt, body, **kw):
        return pieces.Piece(no=7, slug="s", fmt=fmt, date=date(2026, 10, 4), body=body, **kw)

    def test_label_and_href(self):
        p = self.piece("essay", "x", title="T")
        self.assertEqual((p.label, p.href), ("No. 07", "writings/s.html"))

    def test_notes(self):
        self.assertEqual(self.piece("essay", "word " * 461, title="T").note, "Essay · 3 min read")
        self.assertEqual(self.piece("reflection", "short", title="T").note, "Reflection · 1 min read")
        self.assertEqual(self.piece("poem", "a\nb\n\nc", title="T").note, "Poem · 3 lines")
        self.assertEqual(self.piece("poem", "a", title="T").note, "Poem · 1 line")
        self.assertEqual(self.piece("journal", "x", place="Freeport").note, "Journal · Freeport")
        self.assertEqual(self.piece("journal", "x").note, "Journal")

    def test_summary_of_a_piece_that_is_only_a_quote(self):
        p = self.piece("reflection", '> "Be still."\n> -- Psalm 46:10', title="T")
        self.assertEqual(p.summary, "“Be still.” — Psalm 46:10")

    def test_poem_summary_with_emphasis_across_lines(self):
        self.assertEqual(self.piece("poem", "*italic across\ntwo lines*\nthree", title="T").summary,
                         "italic across / two lines")

    def test_summary(self):
        self.assertEqual(self.piece("essay", "x", title="T", excerpt='Given "line"').summary, "Given “line”")
        self.assertEqual(self.piece("essay", "## Head\n\nFirst *one*. Two.", title="T").summary, "First one. Two.")
        self.assertEqual(self.piece("poem", "a\nb\nc", title="T").summary, "a / b")
        self.assertEqual(self.piece("poem", "*for my father* -- [x](https://x.y)\n> the river & <b>\nc",
                                    title="T").summary, "for my father — x / > the river & <b>")


class Load(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def test_newest_number_first_and_ignores_other_files(self):
        write(self.d, "001-a.md", ESSAY)
        write(self.d, "002-b.md", ESSAY)
        write(self.d, ".gitkeep", "")
        write(self.d, "notes.txt", "x")
        self.assertEqual([p.no for p in pieces.load(self.d)], [2, 1])

    def test_empty_folder_is_launch_state(self):
        self.assertEqual(pieces.load(self.d), [])

    def test_missing_folder_is_an_error(self):
        with self.assertRaises(pieces.PieceError):
            pieces.load(self.d / "nope")

    def test_reports_every_problem_at_once(self):
        for name in ("1-bad-name.md", "002-Caps.md", "003-a.md", "003-b.md", "004-a.md", "000-zero.md"):
            write(self.d, name, ESSAY)
        write(self.d, "005-broken.md", "no header")
        with self.assertRaises(pieces.PieceError) as cm:
            pieces.load(self.d)
        msg = str(cm.exception)
        for bit in ("1-bad-name.md", "002-Caps.md", "share the number 003", "writings/a.html",
                    "000-zero.md", "005-broken.md"):
            self.assertIn(bit, msg)

    def test_wrong_extensions_are_reported_and_hidden_files_skipped(self):
        for name in ("001-upper.MD", "002-saved.md.txt", "003-long.markdown"):
            write(self.d, name, ESSAY)
        write(self.d, "._004-apple.md", "\x00binary")
        write(self.d, "005-ok.md", ESSAY)
        with self.assertRaises(pieces.PieceError) as cm:
            pieces.load(self.d)
        msg = str(cm.exception)
        self.assertIn("001-upper.MD: piece files end in .md (rename it to 001-upper.md)", msg)
        self.assertIn("002-saved.md.txt", msg)
        self.assertIn("003-long.markdown", msg)
        self.assertNotIn("._004", msg)
        self.assertNotIn("005-ok.md", msg)

    def test_non_utf8_file(self):
        (self.d / "001-a.md").write_bytes(b"\xff\xfe\x00bad")
        with self.assertRaises(pieces.PieceError) as cm:
            pieces.load(self.d)
        self.assertIn("UTF-8", str(cm.exception))


class Warnings(unittest.TestCase):
    def test_dates_and_single_newline_paste(self):
        today = date(2026, 10, 9)
        ps = [pieces.Piece(no=1, slug="ok", fmt="essay", date=date(2026, 10, 9), body="a\n\nb", title="T"),
              pieces.Piece(no=2, slug="soon", fmt="essay", date=date(2062, 10, 1), body="a", title="T"),
              pieces.Piece(no=3, slug="old", fmt="journal", date=date(1999, 1, 1), body="a"),
              pieces.Piece(no=4, slug="paste", fmt="journal", date=date(2026, 1, 1), body="one\ntwo"),
              pieces.Piece(no=5, slug="verse", fmt="poem", date=date(2026, 1, 1), body="one\ntwo", title="T")]
        notes = pieces.warnings(ps, today)
        self.assertEqual(len(notes), 3)
        self.assertIn("002-soon.md: dated 2062-10-01", notes[0])
        self.assertIn("003-old.md: dated 1999-01-01, before the journals began in 2013", notes[1])
        self.assertIn("004-paste.md: has line breaks but no blank line between paragraphs", notes[2])


if __name__ == "__main__":
    unittest.main()
