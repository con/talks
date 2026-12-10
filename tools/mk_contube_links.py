#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Yaroslav Halchenko <yaroslav.o.halchenko@dartmouth.edu>
# SPDX-License-Identifier: MIT
#
# Generated with Claude Code 2.1.337 / Claude Opus 5.5
"""Link a talk's CONTube recording from its title slide.

Talk records carry the recording as ``schema:video``; tools/mk_index.py puts
it into talks.yaml as ``video:``.  This puts a small play badge + "Video" link
right after the "Live slides" URL on the deck's title slide.  The link is
``position:absolute``, so it does not reflow the title slide.

    tools/mk_contube_links.py            # report what has / lacks the link
    tools/mk_contube_links.py --apply    # add the missing links

Idempotent: a deck whose link already matches the record is left alone;
one pointing elsewhere is updated to the record's URL.  Only
decks at the repository root are edited; others (submodules, PDFs) are
listed for manual attention; video-only talks are skipped.
"""
import argparse
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent.parent

SNIPPET = (
    '<a class="contube" href="{url}"'
    ' title="Recording of this talk on CONTube"'
    ' style="position:absolute;margin-left:0.6em;white-space:nowrap">'
    '<svg viewBox="0 0 28 20" aria-hidden="true" style="height:0.9em;vertical-align:-0.08em;margin-right:0.25em">'
    '<rect width="28" height="20" rx="5" fill="#c4302b"/><path d="M11 5.5v9l8-4.5z" fill="#fff"/></svg>'
    'Video</a>'
)

EXISTING = re.compile(r'(<a class="contube" href=")([^"]*)(")')

# The first "Live slides", then the first <a>http...</a> after it (the
# "Sources" link in between does not show a URL as its text).
ANCHOR = re.compile(r'(Live slides.*?<a [^>]*>https?://[^<]*</a>)', re.S)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--apply", action="store_true", help="add the missing links")
    args = ap.parse_args()
    talks = yaml.safe_load((HERE / "talks.yaml").read_text())
    todo = 0
    for t in talks:
        if not t.get("video"):
            continue
        path = t.get("path")
        if not path:  # video-only talk: no slides to link from
            continue
        deck = HERE / path
        if not (path.endswith(".html") and "/" not in path and deck.exists()):
            print(f"manual   {path}: {t['video']}")
            continue
        url = t["video"]
        text = deck.read_text()
        m = EXISTING.search(text)
        if m and m.group(2) == url:
            print(f"has      {path}")
            continue
        if m:
            new, state = EXISTING.sub(lambda m: m.group(1) + url + m.group(3),
                                      text, count=1), "stale"
        else:
            new, n = ANCHOR.subn(lambda m: m.group(1) + SNIPPET.format(url=url),
                                 text, count=1)
            if not n:
                print(f"no-anchor {path}: no 'Live slides' URL on the title slide")
                continue
            state = "missing"
        todo += 1
        if args.apply:
            deck.write_text(new)
            print(f"fixed    {path} ({state})")
        else:
            print(f"{state:8} {path}")
    return 1 if todo and not args.apply else 0


if __name__ == "__main__":
    sys.exit(main())
