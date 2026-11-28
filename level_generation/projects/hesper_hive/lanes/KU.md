# Lane KU: Implants UI art (button and overlay panel)

Owner: a Claude agent of the map-1 program (MAP1_PLAN.md). Scope: the user's 2026-11-25 note on the implants overlay
("HUGE potential to look really good and badass ... the implant icon is too big compared to the jewelry view one").
Three Codex-made panel variants built into the game, captured, viewer page for a decider; variant A left installed.
H-67 holds: Implants shows only with Hesper mounted.

## State

2026-11-25 22:30: done. H-87 (deciders: A with three changes) built and installed: `variants/final/` (A's body and
filled rim; C's iris inside A's locked rim; A's open rim with a faint thin ember line), installed by `ku_art.py install
final` (desktop + Android cooked, linked into the Hesper engine package). Renderer: light only under fitted sockets;
the sealed socket's rank in ivory just below its rim (72-unit line kept inside the frame, scale 0.3-0.6, never
clipped). B and C exist only in `concept/implants_ui/variants/`. Captures `concept/implants_ui/captures/final/<en|qps>/`
(c1 buttons, c2 jewelry, c3 empty, c4 mix, c6 all open fitted, c7 Grandmaster with two empty, c5 inspect) and
`captures/final/side_by_side_<lang>.png`; viewer's first tab is the final.

## Done

- Script `concept/implants_ui/tools/ku_art.py` (guide, Codex gen, button, body, rims, glow, install, preview); prompts
  and versions in `concept/implants_ui/state.json`, raw returns in `raw/`, built sets in `variants/<a|b|c|button|glow>/`.
- Guide `concept/implants_ui/guide/panel_guide.png`: the panel as a column of a 1024x1536 canvas (body, six sockets,
  button corner); Codex paints over it, `body` crops the column to 352x690 and clears the outer 6 logical px for the frame.
- Picks: body A v1, B v1, C v2; rims v1 of each (locked keeps the art's shutter); button v4 (brass ring, ember slit
  core, three chitin claws, two cables; v1/v2 were red-lens magnifiers, rejected).
- Renderer (`renderImplantsOverlay`): round rims by state (`obsidian_implant_socket_locked/open/filled`, 1.5x the
  slot), a light under them (`obsidian_implant_socket_glow`, 1.7x, ember for an open socket, the implant's colour for
  a fitted one), icon 0.85x the slot, mastery label on a closed socket; drawn in passes (one batch of lights and rims).
  `GameplayUiRuntime::itemIconAccentAbgr` gives an icon's colour (saturation-weighted mean, once per icon).
- `character.yml`: `CharacterImplantsButton` offset_x -40 -> -42 (the magnifier's twin rect, 4-unit gap), notes.

- Captures (binary `output/hesper_hive/KU/bin/openyamm` = build-hesper with this change; `output/hesper_hive/KU/
  capture.sh <v> <en|qps>`, tour `KU/tour.yml`, KI's `hesper.oysav`, Implants Expert, three implants fitted):
  `concept/implants_ui/captures/<a|b|c>/<en|qps>/c1..c5`, `captures/<v>/side_by_side_<lang>.png` (jewelry | implants
  empty | fitted), `captures/button_before_after.png`, befores in `captures/before/`.

## Next

- Nothing open.

## Requests

- **KI (renderImplantsOverlay ownership, 2026-11-25, H-87)**: KI's stage tint is in (`SocketView::stage`, rim pass
  `StageRimAbgr`); KU keeps it. KU's H-87 edits touched only: the light pass (fitted sockets only; `OpenGlowAbgr`
  removed), the closed-socket label block (ivory, below the rim) and the function's header comment. From now on: KI
  owns the stage logic (`stage`, `StageRimAbgr`, inspect state), KU owns the art, the light/rim geometry and labels.
  Edit with targeted hunks only and re-read the function first; note any change to the other's part here or in KI.md.
