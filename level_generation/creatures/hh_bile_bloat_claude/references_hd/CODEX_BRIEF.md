# Codex brief: HD reference views for the Hesper "Bile Bloat" (hh_bile_bloat)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_bile_bloat_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

Use your built-in image generation. Attached inputs, in order:
1. `source/bloat_concept_crop.png` — the approved concept painting of this very creature (crop of the Kreegan line-up):
   DESIGN and COLOUR authority (shape, the chitin cap, the glowing core, the hanging clawed tentacles). Its dark
   background and the neighbouring creature's spikes at the lower right are NOT part of the creature.
2. `source/concept_lineup.png` — the whole line-up: shared materials only (purple-black faceted chitin made of triangle
   facets, dark red-maroon flesh, pale bone spikes and claws). Take only materials and colours from it.
3. (Phase 2 only) `references_hd/00_three_quarter.png`, the frozen primary.

## Phases
- **Phase 1 (this run unless told otherwise): generate ONLY `00_three_quarter.png`.** At most one corrective
  regeneration. Then stop.
- **Phase 2 (separate run):** with 00 as input 1, generate `01_front.png`, `02_back.png`, `03_left.png`,
  `04_right.png`: the SAME creature, SAME shape, SAME proportions, SAME tentacle count and placement. At most one
  corrective regeneration per view.

## Deliverables
Transparent background, **1024 x 1536 portrait**, unresized returns:
- `00_three_quarter.png` — front three-quarter (turned about 35 degrees to its left, so the front glowing patch and
  one side are both visible), camera slightly above the sac's equator.
- `01_front.png` front (the glowing core patch faces the camera); `02_back.png` back; `03_left.png` side view with
  its LEFT side nearest the camera (its front facing the image's LEFT edge); `04_right.png` side view with its RIGHT
  side nearest the camera (its front facing the image's RIGHT edge).
- `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded runs) and,
  after phase 2, a `selected_views_review.png` contact sheet.

## Prompt content (adapt per view)
TASK CONTEXT — FANTASY GAME CREATURE, 3D MODELLING REFERENCE: a clean turnaround reference of ONE complete creature,
centred, the whole creature inside the frame with margins, near-orthographic camera, transparent background, no
floor, no shadow, no scenery, no text, no glow halo, mist, gas or particles outside the body. Even soft neutral studio
light (no dramatic or rim light). Credible fully three-dimensional sculpt, semi-realistic game materials, sharp fine
detail. A faithful high-definition version of the concept painting (input 1), not a new design.

Identity: **a Bile Bloat**, a floating swollen flesh sac of the Kreegan hive that drifts in the air and bursts into a
poison cloud. From top to bottom:
1. CHITIN CAP (top third): a cap of overlapping large PURPLE-BLACK FACETED CHITIN PLATES (triangle-tiled facets, thin
   ember-orange cracks in a few seams as in input 1) covering the top of the sac like a crown of shingles, with about
   eight short curved pale BONE SPIKES pointing up and outward round the cap's rim. Plates are thick armour, clearly
   separate from the flesh below.
2. THE SAC (the body, nearly spherical, slightly taller than wide): swollen glossy DARK RED-MAROON FLESH, lumpy and
   bulging, with darker purple-red veins over it. On its FRONT, a large irregular patch where the flesh is thin and a
   YELLOW-GREEN glowing core shows through from inside (bile-yellow at the centre fading to green-yellow; the glow
   stays inside the flesh). A few small ember-orange seams. Smaller faint yellow patches may show on the sides; the
   back is plain flesh and veins.
3. TENTACLES (hanging below, about 40 % of the sac's height long): SIX short muscular flesh tentacles in an even ring
   under the sac's lower half, hanging down and slightly outward, each segmented by a few chitin-ringed joints and
   ending in ONE large curved pale BONE CLAW. Clear air gaps between the tentacles; none overlaps another or the sac.
Proportions: sac about 1.4 units wide; total height (cap spikes to claw tips) about 1.9 units; the tentacles hang
from the sac's lower half.

Do NOT: add eyes, a mouth, teeth, a face, wings, legs, arms, weapons or armour beyond the chitin cap; do not add a
floor, stand or ground; do not make it a plant or a jellyfish (it is Kreegan flesh and chitin); do not change the
colours (dark red-maroon flesh, purple-black chitin, pale bone spikes and claws, yellow-green core glow); do not crop
spikes or claws; no slime, drips, smoke or gas.

## Checks per image (re-run before selecting)
Whole creature inside the frame; chitin cap with about eight bone spikes on top; near-spherical red sac; the
yellow-green core patch on the front (01 shows it centred, 02 does not show it); exactly six separate tentacles each
with one claw; transparent background; 1024 x 1536; in phase 2 the same shape and proportions as the primary; correct
facing in 03/04.
