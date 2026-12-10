---
description: Review talk records with a CONTube recording and add a video link to the title slides of their decks
---

Talk records in `sourcedata/con-site-specific/metadata/records/XYZPublication/`
carry a recording as a `schema:video` attribute (a CONTube URL); `tools/mk_index.py`
copies it into `talks.yaml` as `video:`. Every deck with a recording should show
it on its title slide.

1. Make sure `talks.yaml` is current: if the record store changed since the last
   index commit, regenerate it as in CLAUDE.md step 10 (never edit by hand).
2. Report: `python3 tools/mk_contube_links.py` — one line per talk with a video:
   - `has` — title slide already links it;
   - `missing` — a root deck that lacks the link;
   - `stale` — the link is there but differs from the record's URL (fix the
     record if the URL should change, then regenerate and re-apply);
   - `manual` — not a root deck (PDF via `pdfdeck.html`, a submodule webinar
     like `*/index.html`); list these for the user, do not edit submodules;
   - `no-anchor` — the deck has no "Live slides" URL; place the snippet from the
     tool by hand next to wherever the deck shows its live URL.
3. `python3 tools/mk_contube_links.py --apply` adds the link (a red play badge +
   "Video", `position:absolute` right after the Live-slides URL, so nothing on
   the title slide moves). Idempotent.
4. Verify each changed deck's title slide with a Playwright screenshot at
   1400×1050: the badge is visible, inside the slide, and does not overlap
   anything. Point out any older "YouTube:" line on the same slide that the new
   link makes redundant; leave it unless the user says to drop it.
5. Commit the changed decks (`.git-meta/COMMIT_MSG`, `git commit -F`).
