# Codex brief: HD masters for the Succubus (`rob_succubus`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind V, a variant of N4, the Baa witch: the
witch's body and pose with new horns; a NEW PAINT for the body and the horns). Procedure:
`level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_succubus_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- The witch's 3D model is not built yet: it will be built from the witch's tier A masters, and the Succubus is that
  mesh plus horns. So the base here is those masters: `level_generation/creatures/rob_witch_claude/references_hd/`
  `00_three_quarter.png` … `04_right.png` (sha256 00 `34a11f6e`, 01 `09e84886`, 02 `dfc3331e`, 03 `e321c629`,
  04 `d4dd50dc`; lane L1 gate, 2026-12-10).
- The base: a slim woman with long wavy blonde hair to mid-back, a fitted red leather armoured bodice with gold
  filigree and small pointed pauldrons, long red sleeves with gold filigree, red leggings, high red boots, and a long
  two-panel red skirt open at the front, falling to the floor.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every
  outline pixel kept (head, hair, pauldrons, sleeves, hands, bodice, skirt panels, legs, boots). Only the surfaces
  change, except for the new part below. The masters are projected as paint onto that mesh, so paint outside the
  outline or an outline moved by 20 px paints the wrong place.

## New parts (kind V)

- **Horns** (drawn in place, on top of the head): a pair of large glossy BLACK horns with fine ridges, rising from the
  temples just above the hairline, sweeping up and slightly outward and then curving INWARD toward each other at the
  tips like a lyre, each about 1.3 times the height of the head, thick at the root (about a third of the head's width)
  and tapering to sharp points; a clear gap between the tips. They sit on the head without moving it: the hair
  outline stays exactly as in the base around them. In the side views both horns overlap, curving up and slightly
  back.
- Everything else keeps the base outline exactly.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Succubus (777) | `xm1222` | `references_hd/` |

One monster, one sprite set `xm1222`: one master set. Maestro's figure wears a feathered collar, a cape and a black
lace top with a bare midriff; on this mesh the collar is painted onto the pauldrons, the cape colours go on the skirt
panels, and the bodice stays a full bodice (black lace). The staff is a prop.

## Runs

- **RUN 1**: ONLY `00_three_quarter.png`, an edit of the base `00_three_quarter.png` with the horns added. Stop after
  it, with the records.
- **RUN 2 (after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an edit of the
  base master of the same name with the horns added, with the selected 00 as the paint and horn authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate measures the alpha IoU below the horns (at least 0.95 for
  01-04); pick the closer draft.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1: 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel, add the horns; repaint
only**); 2. `level_generation/creatures/rise_of_baa/native/xm1222/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background. **Outfit, colours, face, horns and materials authority** (not shape: the
figure has another pose and cut and holds a staff). In view 0 the figure faces the camera, so HER right hand is on the
IMAGE LEFT.

RUN 2: 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to edit for
the same-named output); 5. the selected `00_three_quarter.png` (paint and horn authority); 6. Maestro's sheet.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png`, `01_front.png` (her RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (her LEFT
side, facing IMAGE LEFT), `04_right.png` (her RIGHT side, facing IMAGE RIGHT): the same views as the base masters.
Also `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, alpha IoU against the
base, superseded runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Raw drafts in `raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model, and add a pair of horns on the head. Keep every outline of
the base image exactly: same body, same pose, same proportions, same head, hair, sleeves, skirt, legs and boots shapes.
Transparent background, no floor, no shadow, no text, even soft neutral studio light (no dark vignette, no coloured
glow), semi-realistic game materials with sharp fine detail. A non-sexual game character.

Mapping of the base's parts to the new outfit:

- Hair: the same long wavy outline, JET BLACK with a faint blue-black sheen.
- Face: fair skin, dark smoky eye makeup, dark red lips, dark eyebrows.
- Horns: as in "New parts", glossy black with fine ridges.
- Pauldrons: covered in short BLACK FEATHERS fanning out over the shoulders (a feathered collar, inside the pauldron
  outline).
- Bodice: BLACK LACE over black leather, with fine dark-red trim along the edges and a small dark-red jewel at the
  neckline.
- Sleeves: BLACK fitted sleeves with a thin dark-red band at the upper arm and black lace cuffs at the wrists; bare
  fair hands.
- Belt: a narrow black leather belt with small dark silver studs.
- Leggings and boots: black leather leggings with thin dark-red vine patterns down the outer side; high black boots
  with dark silver buckles.
- Skirt panels: BLACK satin at the top fading to deep BLOOD-RED at the hem, with dark-red lace-pattern borders along
  the lower edge and dark-red flame motifs on the panels (Maestro's cape and skirt).

Do NOT: change any outline of the base image except to add the horns; draw a weapon, staff or held object; open or
close the hands differently from the base; add a cape, wings, tail or collar outside the base outline; keep any of the
base's red-and-gold colours or filigree; crop the head, horns or feet.
