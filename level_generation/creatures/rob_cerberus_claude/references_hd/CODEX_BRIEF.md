# Codex brief: HD retexture masters for the Cerberus (`rob_cerberus`, Maestro `xm1078`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md`, user's decision of 2026-12-10: kind R (a NEW PAINT
on Hesper's existing three-headed hound, its exact geometry). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_cerberus_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model `assets_source/worlds/hesper/models/hh_cerberus.glb`, sha256 `aa6a60d454f7…` =
  `level_generation/creatures/hh_cerberus_reduce_mr/work/kc_final/hh_cerberus.glb` (sha256 match, 2026-12-10), the
  reduced body of `hh_hound_claude`'s Cerberus. Its texture comes from the masters of
  `level_generation/creatures/hh_hound_claude/references_hd/` (sha256 00 `c93a5d7e`, 01 `7d0e4e3f`, 02 `839913c9`,
  03 `f3ff6e67`, 04 `917d953d`), 1536 x 1024 LANDSCAPE. They show the one-headed hound: the Cerberus' two extra heads
  are copies of that head and share its texture, so the masters stay ONE-HEADED (do not draw extra heads).
- The base: a lean, long-legged hairless hell hound with purple scaled hide over red muscle, glowing orange cracks,
  a spined back, a long thin tail, pale claws, three horns per head (two long curved and one small), an orange-glowing
  open maw.
- **The base masters are the exact body, pose and silhouette: keep; repaint only** (user's choice: the lean body and the
  three horns per head stay). Each new master is an EDIT of the base master of the same view: same 1536 x 1024 canvas,
  same scale, position and pose, every outline pixel kept (head, horns, ears, jaws, legs, claws, spines, tail).

## Maestro's Cerberus (`rise_of_baa/native/xm1078/standing_views.png`, views 0 front, 1 front 3/4, 2 side, 3 rear 3/4,
4 back; transparent PNG, palette index 0 is background): colours and materials authority, NOT shape (his is a heavy
maned three-headed hound).

Mapping:
- Hide and muscles: SHAGGY NEAR-BLACK FUR painted on the existing body (dark charcoal to black, fine dark-brown
  sheen on the highlights, fur strands following the body; longer, rougher fur along the neck, shoulders and back
  where the spines are), no scales, no purple, no red muscle, no glowing cracks.
- Spines on the back: dark fur tufts / dark horn spikes in black-brown (same outline).
- Horns: dark grey-brown horn, darker at the base (same three horns per head).
- Eyes: small glowing RED eyes.
- Mouth: Maestro's DARK RED mouth: dark red gums, pinkish-red tongue, off-white teeth, NO orange glow, no flames.
- Claws: dark grey-black claws; paw pads black.
- Tail: thin, black fur (same outline).

## Runs

- **RUN 1**: ONLY `00_three_quarter.png`, an edit of the base `00_three_quarter.png` (input 1: **the image to edit:
  keep every outline pixel; repaint only**), input 2 Maestro's sheet. Stop with the records.
- **RUN 2 (after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an edit of the
  same-named base master (inputs 1-4) with the selected 00 (input 5) as the paint authority, Maestro's sheet input 6.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha with the base master of
  that view: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of at least 0.95 for 01-04 (after
  at most one uniform scale and offset); pick the closer draft.
- Keep each image generation return's own alpha unchanged (no threshold, key, copy or rebuild of alpha).
- Deliverables: transparent 1536 x 1024 landscape `00_three_quarter.png` … `04_right.png` (the same views and facing
  as the base masters of the same names), raw returns in `raw/`, `generation_runs.json` (id, prompt, inputs with
  sha256, output, selected flag, reason, alpha IoU), and after RUN 2 `selected_views_review.png`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game creature's reference image so that its
surface takes the colours and materials of an existing game monster (the supplied original low-resolution sprites),
as a texture reference for that SAME 3D model. Keep every outline of the base image exactly: same body, legs, head,
horns, jaws, spines, tail and pose. Only the surfaces change. Transparent background, no floor, no shadow, no text,
even soft neutral studio light, no coloured glow, semi-realistic game materials with sharp fine detail.

Do NOT: change any outline; add a mane, extra heads, fluffy volume outside the outline, a collar or chains; keep purple,
scales, red muscle, orange cracks or the orange maw glow; crop the tail or legs.
