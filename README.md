# Joe's Conduction

The personal writing site of Joseph J. Garcia — *Attending my way toward freedom.*

Live at https://joe-garcia.github.io/joes-conduction/

Plain HTML and CSS, plus a few lines of JavaScript for the day/night switch. Every page is generated from the `pieces/` folder by `build.py` (Python 3, standard library only — nothing to install).

## Adding a piece

1. Create `pieces/NNN-short-title.md`, where `NNN` is the next unused number. It becomes the piece's permanent "No." and never changes; the rest of the name becomes its address (`writings/short-title.html`).
2. Start the file with a header, then the text:

   ```
   ---
   title: First Light
   format: essay
   date: 2026-10-12
   ---
   First paragraph…
   ```

   `format` is `essay`, `reflection`, `journal` or `poem`. `date` is the date the piece is dated (for a journal entry, the journal date). A journal entry may leave out `title` — its date becomes the title — and may add `place:`. Any piece may add `excerpt:` (one line for the index and link previews; otherwise the opening is used) and `lang: es` when it's written in Spanish. Header values never need quotes; one pair wrapped around a whole value is dropped.
3. Text rules: a blank line between paragraphs; `## ` for a section heading; `> ` for a quote; a line of `* * *` for a section break (headings, quotes and breaks need no blank line around them); lines starting `- ` or `1. ` keep their own line; `*italic*`, `**bold**`, `[text](https://…)` — to link another piece, use its file name, e.g. `[First Light](first-light.html)`. In a poem every line is kept exactly — a blank line starts a new stanza and leading spaces indent a line. Straight quotes and `--` are typeset automatically. Keep the author's words exactly as sent; point out typos rather than fixing them.
4. `python3 build.py`. Any `Check:` line it prints (a date in the future or before 2013, paragraphs with no blank line between them) is worth confirming with the author before publishing. Preview, run `python3 -m unittest discover -s tests`, commit, and push `main` — GitHub Pages publishes it.

## Files

```
pieces/            one Markdown file per piece (the only thing that changes week to week)
build.py           writes every page from pieces/
tools/             markup.py (text → HTML), pieces.py (reading piece files), render.py (page templates), og-card.html (share-image source)
css/ js/ images/   stylesheet, day/night script, share image
index.html, writings.html, writings/, 404.html, sitemap.xml, robots.txt   generated — don't edit by hand
tests/             python3 -m unittest discover -s tests
```
