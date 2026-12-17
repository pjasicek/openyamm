# Dire Wolf Yearling (Rise of Baa 910-912): reuses MM8's wolf, no model (lane L8)

Decision (user, 2026-12-10): reuse the installed MM8 wolf, `worlds/mm8/models/mm8_wolf.glb`, skin `wolf_a`, for
the Dire Wolf Yearling rows 910-912. No model and no lease of its own.

Why: Rise of Baa's MonList rows 910-912 draw with MM8's own Dire Wolf A sprite (`m513`, no tint) at Dire Wolf A's
height (160) and radius (100); Maestro made no art for them.

- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 dire_wolf` (MM8's "Dire Wolf A" binding with the
  three monster ids; written by `rise_of_baa/scripts/bindings_l8.py dire_wolf`).
- The composite viewer's page (`rise_of_baa/viewer/index.html#dire_wolf`) shows the installed wolf with skin
  `wolf_a`; its viewer here (`review/viewer/`) is built from the MM8 source by `rob_review_viewer.py dire_wolf`.
