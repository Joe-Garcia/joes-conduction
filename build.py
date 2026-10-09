#!/usr/bin/env python3
"""Rebuild every page of Joe's Conduction from the pieces/ folder.

    python3 build.py                                   # rebuild the site in place
    python3 build.py --pieces DIR --out DIR --site-url URL   # previews and tests

Nothing is written unless every piece reads cleanly, so a bad piece never
leaves the site half-built. Lines starting "Check:" are worth confirming with
the author (a date in the future, say) but don't stop the build.
"""
import argparse
import re
import shutil
import sys
from datetime import date
from pathlib import Path

from tools import pieces, render

HERE = Path(__file__).resolve().parent
SITE_URL = "https://joe-garcia.github.io/joes-conduction/"
STATIC = ("css", "js", "images", "favicon.svg", ".nojekyll")


def build(pieces_dir, out_dir, site_url=SITE_URL, today=None):
    """Render everything in memory, then write it. Returns {relative path: text}."""
    if not re.match(r"^https?://", site_url):
        raise ValueError(f"site URL must start with https:// (got {site_url!r})")
    site_url = site_url.rstrip("/") + "/"
    found = pieces.load(pieces_dir)
    files = render.site(found, site_url, today)

    out = Path(out_dir).resolve()
    if not (out.exists() and out.samefile(HERE)):      # samefile: the same folder typed in another case
        for name in STATIC:
            src = HERE / name
            if src.is_dir():
                shutil.copytree(src, out / name, dirs_exist_ok=True)
            elif src.is_file():
                shutil.copy2(src, out / name)
    stale = out / "writings"
    if stale.is_dir():
        for old in stale.glob("*.html"):            # a removed piece's page, never a hand-made file
            if (f"writings/{old.name}" not in files
                    and render.GENERATOR in old.read_text(encoding="utf-8", errors="replace")):
                old.unlink()
    for rel, text in files.items():
        path = out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for note in pieces.warnings(found, today or date.today()):
        print(f"Check: {note}", file=sys.stderr)
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Rebuild Joe's Conduction from pieces/.")
    ap.add_argument("--pieces", default=str(HERE / "pieces"), help="folder of NNN-slug.md files")
    ap.add_argument("--out", default=str(HERE), help="where to write the site")
    ap.add_argument("--site-url", default=SITE_URL, help="public address, used in share tags and the sitemap")
    args = ap.parse_args(argv)
    try:
        files = build(args.pieces, args.out, args.site_url)
    except (pieces.PieceError, ValueError) as e:
        print(f"Not built. Fix these first:\n{e}", file=sys.stderr)
        return 1
    n = sum(1 for rel in files if rel.startswith("writings/"))
    print(f"Built {len(files)} files ({render.count_label(n)}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
