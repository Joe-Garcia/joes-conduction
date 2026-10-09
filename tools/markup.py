"""Plain text -> HTML for Joe's Conduction pieces.

The syntax is deliberately small (see README): a blank line starts a new
paragraph; "## " (or "# ") and "### " start headings; "> " lines are a quote; a
line of "* * *" (or "***", "---") is a section break -- headings, quotes and
breaks need no blank line around them; *italic*, **bold**, [text](url). A line
starting with "- ", "* " or "1. " keeps its own line (lists).
Poems keep every line exactly as written: a blank line starts a new stanza and
leading spaces indent a line. Straight quotes, "--" and "..." are typeset;
nothing else about the words changes.
"""
import html
import re

WJ = "⁠"   # word joiner: keeps an em dash from starting a line

_BREAK = re.compile(r"^[ \t]*(?:\*[ \t]*\*[ \t]*\*[ \t*]*|-{3,}|_{3,})[ \t]*$")
_HEADING = re.compile(r"^[ \t]*(#{1,6})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
_ITEM = re.compile(r"^[ \t]*(?:[-*+•][ \t]|\d{1,2}[.)][ \t])")
_LINK = re.compile(r"\[([^\]\n]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)")   # one level of (...) in the URL
# Emphasis never opens or closes inside a word, so "f**k" and "snake_case" stay as written.
# The mixed forms come first so that bold and italic always nest properly.
_O, _C = r"(?<![^\W_]|\*)", r"(?![^\W_]|\*)"            # not after / before a letter, digit or *
_EMPHASIS = [(re.compile(p, re.S), r) for p, r in (
    (rf"{_O}\*\*\*(?=[^\s*])(.+?)(?<=[^\s*])\*\*\*{_C}", r"<strong><em>\1</em></strong>"),
    (rf"{_O}\*\*\*(?=[^\s*])(.+?)(?<=[^\s*])\*\*(?!\*)(.+?)(?<=[^\s*])\*{_C}", r"<em><strong>\1</strong>\2</em>"),
    (rf"{_O}\*\*\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?!\*)(.+?)(?<=[^\s*])\*\*{_C}", r"<strong><em>\1</em>\2</strong>"),
    (rf"{_O}\*(?=[^\s*])(.+?)(?<=\s)\*\*(?=[^\s*])(.+?)(?<=[^\s*])\*\*\*{_C}", r"<em>\1<strong>\2</strong></em>"),
    (rf"{_O}\*\*(?=\S)(.+?)(?<=\S)\*\*{_C}", r"<strong>\1</strong>"),
)]
_UNTAGGED = r"(?:(?!</?strong>).|<strong>(?:(?!</?strong>).)*</strong>)"   # never half of a <strong>
_ITAL = re.compile(rf"{_O}\*(?=[^\s*])({_UNTAGGED}+?)(?<=[^\s*])\*{_C}"
                   rf"|(?<![\w_])_(?=[^\s_])({_UNTAGGED}+?)(?<=[^\s_])_(?![\w_])", re.S)
_ELISION = re.compile(r"(^|[\s(\[{—–¿¡\"“*_…])'(?=(?:til|cause|cos|cuz|coz|em|bout|round|nuff|twas|tis|n"
                      r"|fore|cept|kay|tá|tás|ta|toy|tamo|tamos)\b)", re.I)
_SENTENCE_END = re.compile(r"[.?!…][”’)\]]*(?=\s|$)")
_ABBREVIATION = re.compile(r"(?:^|[\s(“‘])(?:Dr|Mr|Mrs|Ms|St|Sr|Jr|Sra|Srta|vs|[A-HJ-Z])\.$")
_STASH = re.compile("\x00(\\d+)\x00")


def typeset(text):
    """Curly quotes, em dashes and ellipses for plain text (never HTML)."""
    t = re.sub("-{2,}", "—", text).replace("...", "…")
    t = re.sub(r"'(?=\d\ds?\b)", "’", t)                      # '90s, '09
    t = _ELISION.sub(r"\1’", t)                               # 'cause, 'til, rock 'n' roll, 'tá
    t = re.sub(r'(^|[\s(\[{—–¿¡⁠…:])([*_]*)"(?!\s|$)', r"\1\2“", t)
    t = t.replace('"', "”")
    t = re.sub(r"(^|[\s(\[{—–¿¡“⁠…])([*_]*)'(?!\s|$)", r"\1\2‘", t)
    return t.replace("'", "’")


def _safe_url(url):
    if re.search(r"[\x00-\x20\x7f]", url):                    # browsers strip these, hiding a scheme
        return False
    scheme = re.match(r"([A-Za-z][A-Za-z0-9+.-]*):", url)
    return scheme is None or scheme.group(1).lower() in ("http", "https", "mailto")


def _emphasis(s, tags=True):
    """Apply (tags=True) or strip (tags=False) *italic* and **bold**."""
    for pattern, repl in _EMPHASIS:
        s = pattern.sub(repl if tags else (lambda m: "".join(m.groups())), s)

    def ital(m):
        inner = m.group(1) or m.group(2)
        return f"<em>{inner}</em>" if tags else inner
    return _ITAL.sub(ital, s)


def _text(s):
    s = _emphasis(html.escape(typeset(s), quote=False))
    return re.sub("(?<!⁠)—", WJ + "—", s)


def inline(text, links=True):
    """One run of plain text -> safe inline HTML (emphasis, links, typography).
    links=False keeps only a link's text (for titles that sit inside another link)."""
    found = []

    def stash(m):
        found.append((m.group(1), m.group(2)))
        return f"\x00{len(found) - 1}\x00"

    def unstash(m):
        label, url = found[int(m.group(1))]
        label = _text(label)
        return f'<a href="{html.escape(url)}">{label}</a>' if links and _safe_url(url) else label

    out = _text(_LINK.sub(stash, text.replace("\x00", "")))
    return _STASH.sub(unstash, out)


def _blocks(body):
    body = body.replace("\r\n", "\n").replace("\r", "\n").replace("\x00", "")
    return [b.strip("\n") for b in re.split(r"\n[ \t]*\n", body.strip("\n")) if b.strip()]


def _is_quote(lines):
    return all(line.lstrip().startswith(">") for line in lines)


def _prose_blocks(body):
    """Prose -> blocks (lists of lines). Blank lines separate blocks; a heading or a
    section break is always a block of its own, and quote lines never share a block
    with ordinary lines, so none of them needs a blank line around it."""
    out = []
    for block in _blocks(body):
        cur = []
        for line in block.split("\n"):
            single = _HEADING.match(line) or _BREAK.match(line)
            if cur and (single or line.lstrip().startswith(">") != _is_quote(cur)):
                out.append(cur)
                cur = []
            cur.append(line)
            if single:
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    return out


def _join(lines):
    """Lines of one paragraph -> inner HTML: soft wraps become spaces; hard breaks
    (two trailing spaces, a trailing backslash, or a list line next) become <br>."""
    buf = ""
    for i, raw in enumerate(lines):
        buf += raw.strip().rstrip("\\").rstrip()
        if i < len(lines) - 1:
            hard = raw.endswith("  ") or raw.endswith("\\") or _ITEM.match(lines[i + 1])
            buf += "\n" if hard else " "
    return "<br>".join(inline(part) for part in buf.split("\n"))


def paragraph(raw):
    """A raw paragraph (may span lines) -> its inner HTML, without the <p>."""
    return _join(raw.replace("\r\n", "\n").split("\n"))


def prose(body, dropcap=False):
    """Prose (essay, reflection, journal) -> HTML blocks joined by newlines."""
    out, first = [], True
    for lines in _prose_blocks(body):
        if _BREAK.match(lines[0]):
            out.append('<hr class="omit">')
            continue
        head = _HEADING.match(lines[0])
        if head:
            level = 2 if len(head.group(1)) <= 2 else 3
            out.append(f"<h{level}>{inline(head.group(2))}</h{level}>")
            continue
        if _is_quote(lines):
            groups, cur = [], []
            for line in (re.sub(r"^[ \t]*>[ \t]?", "", line) for line in lines):
                if line.strip():
                    cur.append(line)
                elif cur:
                    groups.append(cur)
                    cur = []
            if cur:
                groups.append(cur)
            out.append("<blockquote>" + "".join(f"<p>{_join(g)}</p>" for g in groups) + "</blockquote>")
            continue
        # A drop cap needs a letter to drop: *Abuela* and [links] qualify; quotes, ¿ and ¡ don't.
        opening = re.sub(r"^[*_\[]+", "", lines[0].lstrip())
        cls = ' class="dropcap"' if dropcap and first and opening[:1].isalnum() else ""
        out.append(f"<p{cls}>{_join(lines)}</p>")
        first = False
    return "\n".join(out)


def _carry(lines):
    """Per-line HTML whose <em>/<strong> may run across lines -> every line closes
    what it opened and reopens what it inherited, so each line stands alone."""
    out, open_ = [], []
    for seg in lines:
        head = "".join(f"<{t}>" for t in open_)
        for m in re.finditer(r"<(/?)(em|strong)>", seg):
            if not m.group(1):
                open_.append(m.group(2))
            elif open_ and open_[-1] == m.group(2):
                open_.pop()
        out.append(head + seg + "".join(f"</{t}>" for t in reversed(open_)))
    return out


def poem_lines(body):
    """Poem -> stanzas, each a list of (leading spaces, inner HTML) per line.
    Like a paragraph in Obsidian, *emphasis* may run across the lines of a stanza."""
    stanzas = []
    for block in _blocks(body.expandtabs(4)):
        raws = [line for line in block.split("\n") if line.strip()]
        htmls = _carry(inline("\n".join(r.strip() for r in raws)).split("\n"))
        stanzas.append([(len(r) - len(r.lstrip(" ")), h) for r, h in zip(raws, htmls)])
    return stanzas


def poem(body, limit=None):
    """Poem -> stanzas, every line kept exactly. limit=N: first N lines, then '…' if more."""
    stanzas = poem_lines(body)
    numbered = limit is None and sum(len(st) for st in stanzas) >= 10
    out, n = [], 0
    for st in stanzas:
        spans = []
        for depth, inner in st:
            n += 1
            if limit is not None and n > limit:
                break
            cls = "ln-wrap" + ("" if depth < 2 else " in1" if depth < 4 else " in2" if depth < 8 else " in3")
            ln = f' data-ln="{n}"' if numbered and n % 5 == 0 else ""
            spans.append(f'<span class="{cls}"{ln}>{inner}</span>')
        if spans:
            out.append(spans)
        if limit is not None and n > limit:      # the '…' closes the last stanza shown
            if not out:
                out.append([])
            out[-1].append('<span class="ln-wrap ellip">…</span>')
            break
    return "\n".join('<p class="stanza">' + "".join(spans) + "</p>" for spans in out)


def plain(text):
    """Markup -> plain, typeset text: for excerpts, descriptions and word counts."""
    paras = []
    for lines in _prose_blocks(text):
        kept = []
        for line in lines:
            if _BREAK.match(line):
                continue
            head = _HEADING.match(line)
            line = head.group(2) if head else re.sub(r"^[ \t]*>[ \t]?", "", line)
            kept.append(line[:-1] if line.endswith("\\") else line)
        s = re.sub(r"\s+", " ", " ".join(kept)).strip()        # soft wraps first, as on the page
        s = _emphasis(_LINK.sub(r"\1", s), tags=False)
        if s:
            paras.append(s)
    return typeset(" ".join(paras))


def first_paragraph(body):
    """The first ordinary paragraph of a prose body, as raw markup ('' if none)."""
    for lines in _prose_blocks(body):
        if not (_BREAK.match(lines[0]) or _HEADING.match(lines[0]) or _is_quote(lines)):
            return "\n".join(lines)
    return ""


def clip(text, limit):
    """Shorten plain text to whole sentences within limit; else whole words + '…'."""
    if len(text) <= limit:
        return text
    head = text[:limit + 1]
    ends = [m.end() for m in _SENTENCE_END.finditer(head)
            if m.end() <= limit and not _ABBREVIATION.search(text[:m.start() + 1])]   # not "Dr." or "J."
    if ends and ends[-1] >= limit * 0.4:
        return text[:ends[-1]]
    cut = head.rfind(" ")
    return text[:cut if cut > 0 else limit].rstrip(" ,;:—⁠") + "…"
