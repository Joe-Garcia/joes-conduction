"""Every page of Joe's Conduction as HTML strings. Nothing here touches the disk.

Markup and class names follow the approved Morning Pages mockup
(mockups/morning-pages/), so css/style.css applies unchanged.
"""
import html
import json
import re
from datetime import date
from urllib.parse import urljoin, urlsplit

from . import markup

FONTS = ("https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@"
         "0,6..72,400;0,6..72,500;1,6..72,400&family=IBM+Plex+Mono:wght@400&display=swap")
HOME_LIMIT = 6
SITE_NAME = "Joe’s Conduction"
TAGLINE = "Attending my way toward freedom"
AUTHOR = "Joseph J. Garcia"
EMAIL = "joe.garcia606@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/joseph-garcia-0a181451/"
HOME_DESC = "Attending my way toward freedom. The personal reflections of Joseph J. Garcia."
ARCHIVE_DESC = "Every piece on Joe’s Conduction, by the year it was written."
GENERATOR = '<meta name="generator" content="Joe’s Conduction build.py">'   # build.py deletes only pages with this
PAPER = {"light": "#F4EDE1", "dark": "#0C1B33"}   # browser toolbar tint per theme (js/theme.js uses the same pair)


def esc(s):
    return html.escape(s, quote=True)


def wj(s):
    """Word joiner before every em dash in the hand-written HTML below."""
    return s.replace("—", markup.WJ + "—")


def count_label(n):
    return f"{n} piece" if n == 1 else f"{n} pieces"


def lang_attr(lang, around="en"):
    """lang="…" for text whose language differs from the text around it."""
    return "" if lang == around else f' lang="{esc(lang)}"'


# ---------------------------------------------------------------- fixed copy

SIGNOFF = ('<p class="signoff__thanks">Thankful for my family, life, and blessings.</p>\n'
           f'      <p class="signoff__love">With love, <span class="signoff__name">{AUTHOR}</span></p>')

HERO = f"""
<section class="hero" aria-labelledby="name">
  <div class="col">
    <div class="rel">
      <p class="mn mn--hand hero__kicker">The personal reflections of</p>
      <h1 class="hero__name" id="name"><span class="nw">Joseph J.</span> Garcia</h1>
    </div>
    <p class="hero__tagline">{TAGLINE}</p>
    <div class="hero__ruled ruled">
      <p class="hero__line">Thirteen years of journals, 1,393 pages and counting. I don’t figure it out. I write through it. I endure.</p>
    </div>
  </div>
</section>
"""

ABOUT = wj(f"""
<section class="sec about" id="about" aria-labelledby="about-h">
  <div class="sec__head crossline">
    <div class="col rel">
      <p class="mn" aria-hidden="true"><span class="folio">ii</span></p>
      <h2 class="sec__title" id="about-h">About the <em>Conduction</em></h2>
    </div>
  </div>
  <div class="col">
    <p class="lede rel"><span class="mn mn--hand gloss" aria-hidden="true">The name</span>The name comes from Ta-Nehisi Coates’ <em>The Water Dancer</em>, where conduction is a supernatural gift. Mine is not supernatural, but daily: the practice of learning and listening to what life gives me—a meditation, a roll on the mat, a conversation with someone sharper than me, a book that rewires my thinking, the birth of my children—and letting it conduct me toward something freer.</p>
    <p class="rel"><span class="mn mn--hand gloss" aria-hidden="true">Freeport</span>I grew up in Freeport, Long Island—Dominican, low-income. EBT cards, Section 8, single-parent household. My grandmother’s house in the Bronx was the refuge: boleros playing, everyone fed, everyone welcomed. I was practically raising my younger siblings by nine. She died one day after I wrote my first journal entry. Everything I’ve written since has been, in some way, building back the home she gave me.</p>
    <p class="rel"><span class="mn mn--hand gloss" aria-hidden="true">The work</span>I transferred from community college to NYU. I taught math with Teach For America—sixth grade in Jacksonville, AP Calculus in Brooklyn—worked with the Clinton Foundation in Haiti, earned an MBA from Stern, spent four years at Meta, and now build products at Unity. The trajectory looks like ambition. From the inside it felt like searching—for the place where what I do and who I am stop being separate things.</p>
    <p class="rel"><span class="mn mn--hand gloss" aria-hidden="true">One practice</span>I train Brazilian Jiu Jitsu—the one practice I’ve never abandoned across all thirteen years. I meditate. I go to church. I read physics and philosophy. I surf, play guitar, and study Heidegger in the same week. I’m a father of two boys. I live on Long Island with Samantha. I write about all of it, because I don’t believe you get to separate who you are into categories. The mat, the cushion, the keyboard, the page—it’s all one practice.</p>
    <blockquote class="pull" aria-hidden="true"><p><span class="hang">“</span>The mat, the cushion, the keyboard, the page—it’s all one practice.”</p></blockquote>
    <p class="rel"><span class="mn mn--hand gloss" aria-hidden="true">The personas</span>My early journals were signed by personas—SuperNova, SuperJoe, Superfine, AugustNova—names I invented because my own didn’t feel like enough. By 2020 the personas fell away and I started signing as myself. The journals taught me that growth is not a line but a spiral: you return to the same questions—fear, authenticity, discipline, freedom—and meet them each time as a slightly different person.</p>
    <p class="lead-to rel"><span class="mn mn--hand gloss" aria-hidden="true">The close</span>Every entry here closes the same way I close my journal every morning:</p>
    <div class="signoff">
      {SIGNOFF}
    </div>
  </div>
</section>
""")

ARROW = ('<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M4.5 11.5l7-7M6 4.5h5.5V10" '
         'fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')

CONNECT = wj(f"""
<section class="sec connect" id="connect" aria-labelledby="connect-h">
  <div class="sec__head crossline">
    <div class="col rel">
      <p class="mn" aria-hidden="true"><span class="folio">iv</span></p>
      <h2 class="sec__title" id="connect-h">Connect</h2>
    </div>
  </div>
  <div class="col">
    <p class="connect__note">I’m always open to conversation—about anything I write here, about ideas, about life. If something resonated, or if you want to push back on it, reach out.</p>
    <dl class="connect__links">
      <div><dt class="mn">Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
      <div><dt class="mn">LinkedIn</dt><dd><a href="{LINKEDIN}">{AUTHOR} {ARROW}<span class="vh"> on LinkedIn</span></a></dd></div>
    </dl>
  </div>
</section>
""")

BLANK = """    <div class="blank">
      <p class="mn" aria-hidden="true"><span class="blank__no">No. 01</span> <span class="blank__date">Date<span class="blank__field"></span></span></p>
      <div class="blank__page ruled">
        <p>A clean page, on purpose. I took the old pieces down to start fresh.</p>
        <p>New writing will show up here as I finish it.</p>
      </div>
    </div>
"""

TOGGLE = ('<button class="theme-toggle" type="button" aria-pressed="false">\n'
          '    <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="8.25" '
          'fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M12 3.75a8.25 8.25 0 0 1 0 16.5z" '
          'fill="currentColor"/></svg>\n'
          '    <span class="vh">Dark theme</span>\n'
          '  </button>')


# ---------------------------------------------------------------- frame

def masthead(kind, root, attr=""):
    """kind: 'home' | 'archive' | 'piece' | 'other'. root: prefix that reaches the site root."""
    if kind == "home":
        mark, about, connect, writings = "#top", "#about", "#connect", 'href="#writings"'
    else:
        mark, about, connect = f"{root}index.html", f"{root}index.html#about", f"{root}index.html#connect"
        writings = f'href="{root}writings.html"' + (' aria-current="page"' if kind == "archive" else "")
    return f"""<header class="masthead"{attr}>
  <a class="wordmark" href="{mark}"><span><em>Joe’s</em> Conduction</span></a>
  <nav class="nav" aria-label="Primary">
    <ul>
      <li><a href="{about}"><span class="fol" aria-hidden="true">ii</span>About</a></li>
      <li><a {writings}><span class="fol" aria-hidden="true">iii</span>Writings</a></li>
      <li><a href="{connect}"><span class="fol" aria-hidden="true">iv</span>Connect</a></li>
    </ul>
  </nav>
  {TOGGLE}
</header>"""


def footer(year, attr=""):
    return f"""<footer class="foot crossline"{attr}>
  <div class="col rel">
    <p class="mn">© {year}</p>
    <p class="foot__mark"><em>Joe’s</em> Conduction <span class="foot__tag">{TAGLINE}</span></p>
    <p class="foot__meta">{AUTHOR} · <a href="#top">Back to top <span aria-hidden="true">↑</span></a></p>
  </div>
</footer>"""


def layout(*, title, desc, root, kind, main, year, canonical=None, og_title=None, og_type="website",
           image=None, published=None, jsonld=None, noindex=False, lang="en"):
    """A whole page. lang is the page's language; the site's English chrome is marked as English."""
    tags = [f"<title>{esc(title)}</title>", f'<meta name="description" content="{esc(desc)}">', GENERATOR]
    if canonical:
        tags += [f'<link rel="canonical" href="{esc(canonical)}">',
                 f'<meta property="og:site_name" content="{SITE_NAME}">',
                 f'<meta property="og:type" content="{og_type}">',
                 f'<meta property="og:title" content="{esc(og_title or title)}">',
                 f'<meta property="og:description" content="{esc(desc)}">',
                 f'<meta property="og:url" content="{esc(canonical)}">']
        if image:
            tags += [f'<meta property="og:image" content="{esc(image)}">',
                     '<meta property="og:image:width" content="1200">',
                     '<meta property="og:image:height" content="630">',
                     f'<meta property="og:image:alt" content="{SITE_NAME} — {AUTHOR}. {TAGLINE}.">',
                     '<meta name="twitter:card" content="summary_large_image">']
        if published:
            tags.append(f'<meta property="article:published_time" content="{published}">')
    if noindex:
        tags.append('<meta name="robots" content="noindex">')
    if jsonld:
        tags.append('<script type="application/ld+json">'
                    + json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    head = "\n".join(tags)
    chrome = lang_attr("en", around=lang)
    return f"""<!doctype html>
<html lang="{esc(lang)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{head}
<meta name="theme-color" content="{PAPER["light"]}" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="{PAPER["dark"]}" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<script>try{{var t=localStorage.getItem("jc-theme");if(t==="light"||t==="dark"){{document.documentElement.setAttribute("data-theme",t);for(var m=document.querySelectorAll('meta[name="theme-color"]'),i=0;i<m.length;i++)m[i].setAttribute("content",t==="dark"?"{PAPER["dark"]}":"{PAPER["light"]}");}}}}catch(e){{}}</script>
<script src="{root}js/theme.js" defer></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{esc(FONTS)}">
<link rel="stylesheet" href="{root}css/style.css">
</head>
<body>
<a class="skip" href="#main"{chrome}>Skip to content</a>
<div class="sheet" id="top">
{masthead(kind, root, chrome)}
<main id="main">
{main}
</main>
{footer(year, chrome)}
</div>
</body>
</html>
"""


# ---------------------------------------------------------------- the index

def from_root(fragment, p):
    """A piece's own HTML (its links written for writings/) re-pointed for a page at the site root."""
    return re.sub(r'href="([^"]*)"', lambda m: f'href="{esc(urljoin(p.href, html.unescape(m.group(1))))}"',
                  fragment)


def teaser(p):
    """The few lines under an index title, shaped by format ('' when there is nothing to show)."""
    lang = lang_attr(p.lang)
    if p.fmt == "poem" and not p.excerpt:
        return f'        <div class="poem"{lang}>\n{from_root(markup.poem(p.body, limit=3), p)}\n        </div>'
    if p.fmt == "reflection" and not p.excerpt:
        first = markup.first_paragraph(p.body)
        if first and len(markup.plain(first).split()) <= 120:
            return f'        <p class="entry__text"{lang}>{from_root(markup.paragraph(first), p)}</p>'
    if not p.summary:
        return ""
    cls = {"essay": "entry__dek", "reflection": "entry__text",
           "journal": "entry__text ruled", "poem": "entry__dek"}[p.fmt]
    return f'        <p class="{cls}"{lang}>{wj(esc(p.summary))}</p>'


def entry(p, level):
    d = p.date
    title = markup.inline(p.raw_title(full=False), links=False)   # it sits inside the entry's own link
    lines = [
        f'      <li class="entry entry--{p.fmt}">',
        f'        <p class="mn"><span class="entry__no">{p.label}</span> <time class="entry__date" '
        f'datetime="{d.isoformat()}">{d:%b} {d.day}<span class="entry__yr">, {d.year}</span></time></p>',
        f'        <p class="entry__fmt">{esc(p.note)}</p>',
        f'        <h{level} class="entry__title"{lang_attr(p.lang)}><a href="{p.href}">{title}</a></h{level}>',
        teaser(p),
        '      </li>',
    ]
    return "\n".join(line for line in lines if line)


def section_head(pieces, folio, title_tag, cross=True):
    count = f'<span class="lbl">{count_label(len(pieces))}</span>' if pieces else ""
    return f"""  <div class="sec__head{' crossline' if cross else ''}">
    <div class="col rel">
      <p class="mn"><span class="folio" aria-hidden="true">{folio}</span>{count}</p>
      <{title_tag} class="sec__title" id="writings-h">Writings</{title_tag}>
    </div>
  </div>
"""


def writings_home(pieces):
    if not pieces:
        body = BLANK
    else:
        items = "\n".join(entry(p, 3) for p in pieces[:HOME_LIMIT])
        body = f'    <ol class="index index--flat">\n{items}\n    </ol>\n'
        if len(pieces) > HOME_LIMIT:
            body += ('    <p class="index__more"><a href="writings.html">All writings, by year '
                     '<span aria-hidden="true">→</span></a></p>\n')
    return (f'<section class="sec writings" id="writings" aria-labelledby="writings-h">\n'
            f'{section_head(pieces, "iii", "h2")}  <div class="col">\n{body}  </div>\n</section>')


def year_groups(pieces):
    years = {}
    for p in sorted(pieces, key=lambda p: (p.date, p.no), reverse=True):
        years.setdefault(p.date.year, []).append(p)
    groups = []
    for y, ps in years.items():
        items = "\n".join(entry(p, 3) for p in ps)
        groups.append(f"""    <section class="year">
      <h2 class="year__n" id="y{y}">{y}</h2>
      <ol class="index">
{items}
      </ol>
    </section>""")
    return "\n".join(groups) + "\n"


# ---------------------------------------------------------------- pages

def home(pieces, site, year):
    main = HERO + ABOUT + writings_home(pieces) + "\n" + CONNECT
    person = {"@context": "https://schema.org", "@type": "Person", "name": AUTHOR, "url": site,
              "sameAs": [LINKEDIN]}
    return layout(title=f"{SITE_NAME} — {AUTHOR}", desc=HOME_DESC, root="", kind="home", main=main,
                  year=year, canonical=site, og_title=SITE_NAME, image=site + "images/og.png", jsonld=person)


def archive(pieces, site, year):
    body = year_groups(pieces) if pieces else BLANK
    main = (f'<section class="archive writings" aria-labelledby="writings-h">\n'
            f'{section_head(pieces, "iii", "h1", cross=False)}  <div class="col">\n{body}  </div>\n</section>')
    return layout(title=f"Writings — {SITE_NAME}", desc=ARCHIVE_DESC, root="", kind="archive", main=main,
                  year=year, canonical=site + "writings.html", image=site + "images/og.png")


def piece_meta(p):
    d = p.date
    parts = [f'<span class="piece__fmt">{p.fmt.capitalize()}</span>']
    if p.title or p.fmt != "journal":          # an untitled journal's date is its title
        parts.append(f'<time class="jdate" datetime="{d.isoformat()}"><span class="jdate__dow">{d:%A}</span> '
                     f'<span class="jdate__mon">{d:%B}</span> <span class="jdate__day">{d.day}</span> '
                     f'<span class="jdate__yr">{d.year}</span></time>')
    parts.append(f'<span class="piece__no">{p.label}</span>')
    if p.fmt == "journal" and p.place:
        parts.append(f'<span class="piece__place-m">{esc(markup.plain(p.place))}</span>')
    if p.fmt in ("essay", "reflection"):
        parts.append(f'<span class="piece__read">{p.minutes} min read</span>')
    if p.fmt == "poem":
        parts.append(f'<span class="piece__read">{p.lines} line{"" if p.lines == 1 else "s"}</span>')
    return "\n      ".join(parts)


def piece_body(p):
    if p.fmt == "essay":
        return f'    <div class="prose">\n{markup.prose(p.body, dropcap=True)}\n    </div>'
    if p.fmt == "reflection":
        return f'    <div class="reflection-body prose">\n{markup.prose(p.body)}\n    </div>'
    if p.fmt == "journal":
        return f'    <div class="journal-body ruled">\n{markup.prose(p.body)}\n    </div>'
    return f'    <div class="poem">\n{markup.poem(p.body)}\n    </div>'


def pager(older, newer, attr=""):
    def end(arrow_first):
        k = ('<span aria-hidden="true">←</span> The index' if arrow_first
             else 'The index <span aria-hidden="true">→</span>')
        return f'<a href="../writings.html"><span class="pn__k">{k}</span><span class="pn__t">All writings</span></a>'

    def link(p, rel):
        lab = f"{p.label} · {p.fmt.capitalize()}"
        k = (f'<span aria-hidden="true">←</span> Older · {lab}' if rel == "prev"
             else f'Newer · {lab} <span aria-hidden="true">→</span>')
        return (f'<a href="{p.slug}.html" rel="{rel}"><span class="pn__k">{k}</span>'
                f'<span class="pn__t pn__t--{p.fmt}"{lang_attr(p.lang)}>'
                f'{markup.inline(p.raw_title(full=False), links=False)}</span></a>')

    if older is None and newer is None:
        links = end(True)
    else:
        links = (link(older, "prev") if older else end(True)) + "\n    " + (link(newer, "next") if newer else end(False))
    return f"""<nav class="pn crossline" aria-label="More writing"{attr}>
  <div class="col col--wide pn__in">
    {links}
  </div>
</nav>"""


def piece_page(p, older, newer, site, year):
    title = markup.plain(p.raw_title())
    long = " piece__title--long" if len(title) > 60 else ""
    en = lang_attr("en", around=p.lang)          # the site's own English words on a page in another language
    if p.title:
        h1 = markup.inline(p.title)
    else:
        d = p.date
        h1 = (f'<time datetime="{d.isoformat()}"{en}><span class="nw">{d:%A},</span> '
              f'<span class="nw">{d:%B} {d.day}, {d.year}</span></time>')
    main = f"""<article class="piece piece--{p.fmt}" aria-labelledby="piece-title">
  <aside class="piece__aside" aria-label="About this piece"{en}>
    <div class="piece__meta">
      {piece_meta(p)}
    </div>
  </aside>
  <div class="piece__main">
    <h1 class="piece__title{long}" id="piece-title">{h1}</h1>
{piece_body(p)}
    <footer class="signoff"{en}>
      {SIGNOFF}
    </footer>
  </div>
</article>
{pager(older, newer, en)}"""
    url = site + p.href
    post = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": title,
            "datePublished": p.date.isoformat(), "description": p.summary, "url": url, "inLanguage": p.lang,
            "author": {"@type": "Person", "name": AUTHOR, "url": site}}
    return layout(title=f"{title} — {SITE_NAME}", desc=p.summary, root="../", kind="piece", main=main,
                  year=year, canonical=url, og_title=title, og_type="article", image=site + "images/og.png",
                  published=p.date.isoformat(), jsonld=post, lang=p.lang)


def not_found(site, year):
    root = urlsplit(site).path or "/"
    main = f"""<section class="archive" aria-labelledby="nf-h">
  <div class="sec__head">
    <div class="col rel">
      <p class="mn" aria-hidden="true"><span class="folio">404</span></p>
      <h1 class="sec__title" id="nf-h">Not in the journal</h1>
    </div>
  </div>
  <div class="col">
    <p class="connect__note">This page isn’t here. It may have moved, or the address may have a typo.</p>
    <p class="index__more"><a href="{root}index.html">Back to the front page <span aria-hidden="true">→</span></a></p>
    <p class="index__more"><a href="{root}writings.html">All writings <span aria-hidden="true">→</span></a></p>
  </div>
</section>"""
    return layout(title=f"Not found — {SITE_NAME}", desc="This page isn’t here.", root=root, kind="other",
                  main=main, year=year, noindex=True)


def sitemap(pieces, site):
    urls = [f"  <url><loc>{esc(site)}</loc></url>", f"  <url><loc>{esc(site)}writings.html</loc></url>"]
    # No <lastmod>: a piece's date is when it was written, not when its page last changed.
    urls += [f"  <url><loc>{esc(site + p.href)}</loc></url>" for p in pieces]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")


def robots(site):
    return f"User-agent: *\nAllow: /\n\nSitemap: {site}sitemap.xml\n"


def site(pieces, site_url, today=None):
    """Every generated file as {relative path: text}. site_url is absolute and ends with '/'."""
    year = (today or date.today()).year
    pieces = sorted(pieces, key=lambda p: p.no, reverse=True)
    files = {
        "index.html": home(pieces, site_url, year),
        "writings.html": archive(pieces, site_url, year),
        "404.html": not_found(site_url, year),
        "sitemap.xml": sitemap(pieces, site_url),
        "robots.txt": robots(site_url),
    }
    for i, p in enumerate(pieces):          # newest first: i-1 is newer, i+1 is older
        newer = pieces[i - 1] if i > 0 else None
        older = pieces[i + 1] if i + 1 < len(pieces) else None
        files[p.href] = piece_page(p, older, newer, site_url, year)
    return files
