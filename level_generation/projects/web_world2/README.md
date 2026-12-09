# Web of Worlds, planet two: Kore (concept, 2026-12-04)

The user asked for a second Web of Worlds planet in the manner of Hesper, but not a Kreegan "dark" world. Three
proposals were drafted in parallel and judged; **Kore, the Garden Under the Ice** won, the user confirmed it
("OK I like Kore"), and it was taken to a verified baseline and a production plan: start with
`kore/BASELINE.md`, then `kore/PLAN.md` (the orchestrator), `kore/lanes/` (eight lane workers) and
`kore/views/` (the intended views every map is built to and judged against). Nothing is
built or installed.

- Published page: https://claude.ai/artifact/FnyHKCkBfnbZ8TCvJgmK9Z (source `kore/site/index.html`).
- `BRIEF.md`: the user's constraints and the brief the three proposals were written to.
- `proposals/garden`, `proposals/empyrean` (Phosphor, the Long Morning), `proposals/cataclysm` (Solstice, the
  Longest Day): each a `PROPOSAL.md` and its paintings.
- `kore/kore_data.py`: the design tables (maps with layout coordinates, 14 dungeons with room flows, bestiary,
  Cradles, Directives, engine list, build order, open questions). Edit this, then run `python3 kore/build_page.py`,
  which converts new paintings to WebP and rewrites `kore/site/index.html` (`page.css`, `page.js` beside it).
- `kore/art/STYLE.md` and `kore/art/make_briefs.py`: the shared painting style and every image brief
  (`make_briefs.py --cmd <batch>` prints the `codex exec` command). `layout_png.py` draws the map diagrams the
  painted atlases were made from. PNGs are in `kore/art/raw/` (git-ignored).

Spending so far: Codex images only. Budgets granted for production: Meshy 5,000, ElevenLabs 90,000, Codex
unlimited (K-31); the ledger is `kore/SPENDING.md`.
