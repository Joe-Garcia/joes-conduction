import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

SITE = "https://example.test/jc/"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
FIXTURES = {
    "001-first-light.md": "---\ntitle: First Light\nformat: essay\ndate: 2026-10-01\n---\n"
                          "Opening line. More.\n\n## A turn\n\nBody.\n",
    "002-spider.md": "---\ntitle: Spider\nformat: poem\ndate: 2026-10-03\n---\na\n  b\n\nc\n",
    "003-morning.md": "---\nformat: journal\ndate: 2015-03-03\nplace: Freeport\n---\n¿Qué pasó? I woke at five.\n",
    "004-trust.md": "---\ntitle: Trust\nformat: reflection\ndate: 2026-10-08\n---\nShort *thought*, "
                    "after [First Light](first-light.html#piece-title).\n",
}


class Scan(HTMLParser):
    """Collects ids and href/src values, and checks every non-void tag is closed in order."""

    def __init__(self):
        super().__init__()
        self.refs, self.ids, self.stack, self.errors = [], set(), [], []

    def _attrs(self, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                self.refs.append(a[k])

    def handle_starttag(self, tag, attrs):
        self._attrs(attrs)
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self._attrs(attrs)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unexpected </{tag}> (open: {self.stack[-3:]})")
        else:
            self.stack.pop()


def scan(path):
    s = Scan()
    s.feed(path.read_text(encoding="utf-8"))
    s.close()
    return s


class Build(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pieces, self.out = Path(tmp.name, "pieces"), Path(tmp.name, "out")
        self.pieces.mkdir()
        self.out.mkdir()
        for name, text in FIXTURES.items():
            (self.pieces / name).write_text(text, encoding="utf-8")

    def run_build(self):
        return build.build(self.pieces, self.out, SITE)

    def test_writes_every_page_and_copies_assets(self):
        self.run_build()
        for rel in ("index.html", "writings.html", "404.html", "sitemap.xml", "robots.txt", "css/style.css",
                    "js/theme.js", "favicon.svg", "images/og.png", ".nojekyll",
                    "writings/first-light.html", "writings/morning.html"):
            self.assertTrue((self.out / rel).is_file(), rel)
        self.assertIn("¿Qué pasó?", (self.out / "writings/morning.html").read_text(encoding="utf-8"))

    def test_every_page_is_well_formed_and_every_link_resolves(self):
        self.run_build()
        base = urlsplit(SITE).path
        pages = sorted(self.out.rglob("*.html"))
        self.assertGreaterEqual(len(pages), 7)
        for page in pages:
            s = scan(page)
            self.assertEqual(s.errors, [], page.name)
            self.assertEqual(s.stack, [], page.name)
            for ref in s.refs:
                parts = urlsplit(ref)
                if parts.scheme or ref.startswith("//"):
                    continue
                if parts.path.startswith("/"):
                    self.assertTrue(parts.path.startswith(base), f"{page.name}: {ref}")
                    target = self.out / parts.path[len(base):]
                else:
                    target = (page.parent / parts.path).resolve() if parts.path else page
                self.assertTrue(target.is_file(), f"{page.name}: {ref}")
                if parts.fragment:
                    self.assertIn(parts.fragment, scan(target).ids, f"{page.name}: {ref}")

    def test_a_bad_piece_writes_nothing(self):
        (self.pieces / "005-bad.md").write_text("---\nformat: essay\n---\nx", encoding="utf-8")
        with self.assertRaises(build.pieces.PieceError):
            self.run_build()
        self.assertEqual(list(self.out.iterdir()), [])

    def test_removed_piece_page_is_deleted(self):
        self.run_build()
        (self.pieces / "004-trust.md").unlink()
        (self.out / "writings" / "notes.txt").write_text("keep", encoding="utf-8")
        (self.out / "writings" / "reading-list.html").write_text("<p>made by hand</p>", encoding="utf-8")
        self.run_build()
        self.assertFalse((self.out / "writings/trust.html").exists())
        self.assertTrue((self.out / "writings/first-light.html").exists())
        self.assertTrue((self.out / "writings/notes.txt").exists())
        self.assertTrue((self.out / "writings/reading-list.html").exists())

    def test_building_in_place_leaves_the_static_files_alone(self):
        site = Path(self.out.parent, "Site")
        for name in build.STATIC:
            src = build.HERE / name
            if src.is_dir():
                shutil.copytree(src, site / name)
            elif src.is_file():
                site.mkdir(exist_ok=True)
                shutil.copy2(src, site / name)
        with mock.patch.object(build, "HERE", site.resolve()):
            build.build(self.pieces, site, SITE)
            same_folder = site.parent / "SITE"         # another spelling, on a case-insensitive disk
            if same_folder.exists():
                build.build(self.pieces, same_folder, SITE)
        self.assertTrue((site / "writings/trust.html").is_file())
        self.assertTrue((site / "css/style.css").is_file())

    def test_dates_worth_checking_are_printed_but_still_build(self):
        (self.pieces / "005-soon.md").write_text("---\ntitle: Soon\nformat: essay\ndate: 2031-05-05\n---\nx\n",
                                                 encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            build.build(self.pieces, self.out, SITE, today=date(2026, 10, 9))
        self.assertIn("Check: 005-soon.md: dated 2031-05-05", err.getvalue())
        self.assertTrue((self.out / "writings/soon.html").is_file())

    def test_cli_reports_errors_and_exit_code(self):
        (self.pieces / "005-bad.md").write_text("nope", encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = build.main(["--pieces", str(self.pieces), "--out", str(self.out), "--site-url", SITE])
        self.assertEqual(code, 1)
        self.assertIn("005-bad.md", err.getvalue())

    def test_cli_success_and_url_without_trailing_slash(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = build.main(["--pieces", str(self.pieces), "--out", str(self.out),
                               "--site-url", "https://example.test/jc"])
        self.assertEqual(code, 0)
        self.assertIn("4 pieces", out.getvalue())
        self.assertIn("https://example.test/jc/writings.html", (self.out / "sitemap.xml").read_text())

    def test_rejects_site_url_without_scheme(self):
        with self.assertRaises(ValueError):
            build.build(self.pieces, self.out, "example.test/jc/")


if __name__ == "__main__":
    unittest.main()
