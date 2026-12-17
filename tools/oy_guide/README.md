# OpenYAMM Guide

One player guide for every world OpenYAMM plays: a book per game (MM6, MM7, MM8, MM9, Xeen) and one for the MAW
ruleset, picked from the bar on top; each book keeps its own sections in the left rail. The plan and its phases:
[PLAN.md](PLAN.md).

```sh
python3 tools/mm9_site/build_site.py --skip-images     # each book's own build first (see its README)
python3 tools/xeen_site/build_site.py --skip-images
python3 tools/mm678_site/build_site.py --world all --skip-images
python3 tools/maw_site/build_site.py --skip-images
python3 tools/oy_guide/build.py                        # about 5 s: assembles output/oy_guide
```

Open `output/oy_guide/index.html` directly or serve the folder (`python3 -m http.server -d output/oy_guide`). A book
whose build is missing is left out of the bar, and the build names it.

Public copy: https://jasicek.net/openyamm/guide/, published by `tools/oy_guide/deploy.sh` (the books' own `deploy.sh`
call it). It assembles `output/oy_guide_public` with `build.py --public`, which leaves out the books marked `"draft":
True` in `BOOKS` (none now; Hesper was one until 2026-11-27), uploads it to the server's `~/oy-guide-upload` and
installs it with sudo into `/var/www/html/openyamm/guide/`. The old separate guides' folders (`mm9-guide/`,
`xeen-guide/`, `maw-guide/`) hold one redirect page each, which keeps the route: `mm9-guide/#map-x` opens
`guide/#mm9/map-x`. Their last standalone copies are on the server in `~/guide-backups-20261127/`.

## How it fits together

- **Books.** `build.py` `BOOKS` lists them in the bar's order with their front-page cards. Each book is the output of
  its own generator (`output/<book>_site/`): `data/guide.js` is copied to `<book>/data/guide.js` as
  `window.GUIDES[<book>]`, its asset paths (`img/...`) moved under `<book>/`, and its `img/` folder hard-linked to
  `<book>/img/`. Links to the old separate guides in the data (`https://jasicek.net/openyamm/mm9-guide/#map-x`) become
  links into this one (`#mm9/map-x`).
- **Front ends.** Two apps render books: `world.js` (`tools/mm9_site/web/app.js`: MM6–MM9 and Xeen, one data schema)
  and `maw.js` (`tools/maw_site/web/app.js`). Each exposes `OYGuideApps.<name>(data, env)` and still runs on its own
  in its book's standalone build. The stylesheet is the world guides' `style.css` plus `web/shell.css` (the book bar,
  the front page, and MAW's own components scoped to `[data-book="maw"]` in the shared look).
- **Shell.** `web/shell.js` owns the hash: `#<book>/<route>`. It loads a book's data the first time the book is
  opened, mounts the book's app with an `AbortController` signal for its document-wide listeners (aborted when another
  book is opened), and passes `here` / `go` / `replace` for the book's route. A book's links stay book-relative
  (`#map-x`); the shell rewrites every such anchor that appears in the page, rail, search results or map dialog to
  `#<book>/map-x`, and a bare hash typed or kept from an old link opens in the book on show. The theme switch is the
  shell's (`oyguide.theme`).
- `page.html` is the page body; `index.html` wraps it for local use (an artifact host adds its own skeleton).

## Routes

`#` is the front page; `#<book>/` a book's home; after the slash, the book's own routes (`#mm9/quest-<id>`,
`#xeen/map-<map>-<poi>`, `#maw/classes`, `#maw/tips/<heading>`; see the books' READMEs).

`#maw/teachers-Summoning` filters the Skills without teachers table to Summoning and shows the promotion requirements. The composite build adds
the Standard explanation to individual world books and expands their promotion quests using the engine's class
layers. The MAW book also counts honorary promotions. Rebuild the MAW book before assembling the guide when
the class layers change.
