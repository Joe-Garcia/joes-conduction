"""Read pieces/NNN-slug.md into Piece records with every derived field.

A piece file is a short header between '---' lines, then the body:

    ---
    title: First Light
    format: essay
    date: 2026-10-12
    ---
    Body text…

format is essay | reflection | journal | poem. date is YYYY-MM-DD: the date the
piece is dated (for a journal entry, the journal date). Optional: place (shown on
journal entries), excerpt (one line for the index and share previews) and lang
(the piece's language, e.g. es; English if left out). A journal entry may leave
out title; its date becomes the title. Values need no quotes; one pair wrapped
around a whole value is dropped. NNN is the piece's permanent number ("No. 07")
and never changes once published.
"""
import html
import math
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from . import markup

FORMATS = ("essay", "reflection", "journal", "poem")
KEYS = ("title", "format", "date", "place", "excerpt", "lang")
NAME = re.compile(r"^(\d{3})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LANG = re.compile(r"^[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$")
LINE_BREAKS = re.compile("[\v\f\x1c\x1d\x1e\x85\u2028\u2029]")   # other ways text says "new line"
WORDS_PER_MINUTE = 230
FIRST_YEAR = 2013          # the journals began then; an earlier date is probably a typo


class PieceError(ValueError):
    """A piece that can't be published as written. The message names the file."""


@dataclass(frozen=True)
class Piece:
    no: int
    slug: str
    fmt: str
    date: date
    body: str
    title: str = ""
    place: str = ""
    excerpt: str = ""
    lang: str = "en"

    @property
    def label(self):
        return f"No. {self.no:02d}"

    @property
    def href(self):
        return f"writings/{self.slug}.html"

    def raw_title(self, full=True):
        """The title as written, or for an untitled journal entry its date."""
        if self.title:
            return self.title
        d = self.date
        return f"{d:%A}, {d:%B} {d.day}" + (f", {d.year}" if full else "")

    @property
    def words(self):
        return len(markup.plain(self.body).split())

    @property
    def minutes(self):
        return max(1, math.ceil(self.words / WORDS_PER_MINUTE))

    @property
    def lines(self):
        return sum(1 for line in self.body.split("\n") if line.strip())

    @property
    def note(self):
        """The format line under an index title: 'Essay · 4 min read', 'Poem · 10 lines'."""
        if self.fmt == "poem":
            return f"Poem · {self.lines} line{'' if self.lines == 1 else 's'}"
        if self.fmt == "journal":
            return f"Journal · {markup.plain(self.place)}" if self.place else "Journal"
        return f"{self.fmt.capitalize()} · {self.minutes} min read"

    @property
    def summary(self):
        """Plain one-or-two-sentence description for the index and share previews."""
        if self.excerpt:
            return markup.plain(self.excerpt)
        if self.fmt == "poem":
            # The first two lines as the poem renders them ('## ' and '> ' stay literal), tags dropped.
            first = [inner for stanza in markup.poem_lines(self.body) for _, inner in stanza][:2]
            text = " / ".join(re.sub(r"<[^>]+>", "", inner) for inner in first)
            return markup.clip(html.unescape(text.replace(markup.WJ, "")), 200)
        # The opening paragraph; a piece that is only a quote (or a heading) is described by that.
        return markup.clip(markup.plain(markup.first_paragraph(self.body)) or markup.plain(self.body), 200)


def _unquote(value):
    """Drop one pair of quotes wrapped around the whole value (a YAML habit), with
    YAML's escapes inside it (\\" or ''). '"Fear" and "Faith"' is two quoted
    phrases, not one wrapped value, so it is kept as written."""
    q = value[:1]
    if len(value) >= 2 and q in "\"'" and value[-1] == q:
        inner, escaped = value[1:-1], ('\\"' if q == '"' else "''")
        if q not in inner.replace(escaped, ""):
            return inner.replace(escaped, q)
    return value


def _clean(body):
    """Invisible differences in pasted text -> plain ones: a line of only (non-breaking)
    spaces is blank, and spaces of any kind at the start of a line count as spaces."""
    lines = []
    for line in body.split("\n"):
        words = line.lstrip()
        lead = line[:len(line) - len(words)]
        lines.append(re.sub(r"[^\S\t]", " ", lead) + words if words else "")
    return "\n".join(lines)


def parse(text, source, no, slug):
    """One piece file's text -> Piece. Raises PieceError naming `source`."""
    text = LINE_BREAKS.sub("\n", text.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n"))
    if not text.startswith("---\n"):
        raise PieceError(f"{source}: must start with a '---' line, then the header")
    end = re.search(r"^---[ \t]*$", text[4:], re.M)
    if not end:
        raise PieceError(f"{source}: the header needs a closing '---' line")
    header, body = text[4:4 + end.start()], text[4 + end.end():]

    fields = {}
    for n, line in enumerate(header.split("\n"), 2):
        if not line.strip():
            continue
        key, sep, value = line.partition(":")
        key = key.strip().lower()
        if not sep or key not in KEYS:
            raise PieceError(f"{source}, line {n}: expected one of {', '.join(KEYS)} "
                             f"followed by ':' (got {line.strip()!r})")
        if key in fields:
            raise PieceError(f"{source}, line {n}: {key} is given twice")
        fields[key] = _unquote(value.strip())

    fmt = fields.get("format", "").lower()
    if fmt not in FORMATS:
        raise PieceError(f"{source}: format must be one of {', '.join(FORMATS)} "
                         f"(got {fields.get('format', 'nothing')!r})")
    raw_date = fields.get("date", "")
    if not ISO_DATE.match(raw_date):
        raise PieceError(f"{source}: date must look like 2026-10-12 (got {raw_date or 'nothing'!r})")
    try:
        when = date.fromisoformat(raw_date)
    except ValueError:
        raise PieceError(f"{source}: date {raw_date} isn't a real day") from None
    title = fields.get("title", "")
    if not title and fmt != "journal":
        article = "an" if fmt[0] in "aeiou" else "a"
        raise PieceError(f"{source}: {article} {fmt} needs a title (only journal entries may leave it out)")
    lang = fields.get("lang", "") or "en"
    if not LANG.match(lang):
        raise PieceError(f"{source}: lang must be a language code like es or en (got {lang!r})")
    body = _clean(body).strip("\n")
    if not body.strip():
        raise PieceError(f"{source}: the piece has no text after the header")
    return Piece(no=no, slug=slug, fmt=fmt, date=when, body=body, title=title,
                 place=fields.get("place", ""), excerpt=fields.get("excerpt", ""), lang=lang)


def load(folder):
    """Every piece in `folder`, newest number first. Raises PieceError listing every problem."""
    folder = Path(folder)
    if not folder.is_dir():
        raise PieceError(f"{folder}: pieces folder not found")
    loaded, problems = [], []
    for path in sorted(folder.iterdir()):
        if path.name.startswith(".") or not path.is_file():      # .gitkeep, .DS_Store, ._ copies
            continue
        if not path.name.endswith(".md"):
            if re.match(r"\d{3}-", path.name) or re.search(r"\.(md|markdown)\b", path.name, re.I):
                problems.append(f"{path.name}: piece files end in .md "
                                f"(rename it to {path.name.split('.')[0]}.md)")
            continue
        m = NAME.match(path.name)
        if not m:
            problems.append(f"{path.name}: file names look like 001-some-title.md "
                            "(3-digit number, then lowercase words joined by hyphens)")
            continue
        if int(m.group(1)) == 0:
            problems.append(f"{path.name}: numbers start at 001")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{path.name}: not saved as UTF-8 text")
            continue
        try:
            loaded.append((parse(text, path.name, int(m.group(1)), m.group(2)), path.name))
        except PieceError as e:
            problems.append(str(e))
    by_no, by_slug = {}, {}
    for p, name in loaded:
        if p.no in by_no:
            problems.append(f"{name} and {by_no[p.no]} share the number {p.no:03d}")
        else:
            by_no[p.no] = name
        if p.slug in by_slug:
            problems.append(f"{name} and {by_slug[p.slug]} would both be writings/{p.slug}.html")
        else:
            by_slug[p.slug] = name
    if problems:
        raise PieceError("\n".join(problems))
    return sorted((p for p, _ in loaded), key=lambda p: p.no, reverse=True)


def warnings(pieces, today):
    """Things to confirm with the author before publishing; none of them stops the build."""
    out = []
    for p in sorted(pieces, key=lambda p: p.no):
        name = f"{p.no:03d}-{p.slug}.md"
        if p.date > today:
            out.append(f"{name}: dated {p.date.isoformat()}, which hasn't happened yet (a typo in the year?)")
        elif p.date.year < FIRST_YEAR:
            out.append(f"{name}: dated {p.date.isoformat()}, before the journals began in {FIRST_YEAR} "
                       "(a typo in the year?)")
        if p.fmt != "poem" and "\n" in p.body and not re.search(r"\n[ \t]*\n", p.body):
            out.append(f"{name}: has line breaks but no blank line between paragraphs, so it shows as "
                       "one paragraph (put a blank line between paragraphs)")
    return out
