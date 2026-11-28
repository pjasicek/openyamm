# Codex brief: HD reference views for the Hesper boss "the Gullet Maw" (hh_gullet_maw)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_gullet_maw_claude/references_hd/maw/`.
Do not edit any other file, do not run builds, do not call Meshy.

Use your built-in image generation. Attached inputs, in order:
1. `source/gullet_iris_crop.png` — the dungeon's concept painting (the inside of a living burrower): MATERIAL
   authority for the flesh (glossy dark red-maroon muscle with purple veins), the radial iris/sphincter folds and the
   pale bone teeth/spikes. It is a room, not the creature: ignore the floor, the tunnel and the walls' layout.
2. `source/ring_crop.png` — the toothed ring in the boss room's wall that FRAMES the creature: the radial ring of
   bone-coloured conical teeth and the spiral flesh iris. The creature's mouth repeats this motif. Ignore the walls,
   arches and background.
3. `source/concept_lineup.png` — the Kreegan creature line-up: the shared palette and materials (purple-black
   faceted chitin plates made of triangle facets, dark red flesh, bone-coloured spikes and teeth). Ignore every
   creature's anatomy; take only materials and colours.
4. (Phase 2 only) `references_hd/maw/00_three_quarter.png`, the frozen primary.

## Phases
- **Phase 1 (this run unless told otherwise): generate ONLY `00_three_quarter.png`.** At most one corrective
  regeneration. Then stop.
- **Phase 2 (separate run):** with 00 as input 1, generate `01_front.png`, `02_back.png`, `03_left.png`,
  `04_right.png`, so all five show the SAME creature, SAME pose, SAME proportions. At most one corrective
  regeneration per view.

## Deliverables
Transparent background, **1536 x 1024 landscape**, unresized returns, one creature per image:
- `00_three_quarter.png` — front three-quarter (the creature turned about 35 degrees from the camera, its front and
  its right side visible), camera at the height of the mouth, slightly above.
- `01_front.png` front (looking straight into the mouth); `02_back.png` back; `03_left.png` pure side view with the
  creature's LEFT side nearest the camera, so the mouth faces the image's LEFT edge; `04_right.png` pure side view
  with its RIGHT side nearest the camera, so the mouth faces the image's RIGHT edge.
- `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded runs) and,
  after phase 2, a `selected_views_review.png` contact sheet.

## Prompt content (adapt per view)
TASK CONTEXT — FANTASY GAME BOSS CREATURE, 3D MODELLING REFERENCE: a clean turnaround reference of ONE complete
creature, centred, generous margins, near-orthographic camera, transparent background, no floor, no shadow, no
scenery, no wall, no text, no glow halo, mist or particles outside the body. Even soft neutral studio light (no
dramatic lighting, no rim light) that still shows form. Credible fully three-dimensional sculpt with semi-realistic
game materials and sharp fine detail.

Identity: **the Gullet Maw**, a colossal immobile living heart-mouth that grows out of the inside of a giant
burrowing organism. It never walks.
- BODY: a huge bulbous pulsing HEART-MASS of glossy dark red-maroon muscle, roughly as wide as it is tall (a squat
  rounded heart / onion shape, slightly wider at the bottom), its surface in thick muscular lobes and folds, wrapped in
  a network of raised purple and dark violet VEINS and a few thick arteries. Over the top and shoulders of the mass:
  overlapping PURPLE-BLACK CHITIN PLATES with faceted triangle-tiled surfaces (as the Kreegan armour in input 3),
  like armour scales set into the flesh, with a few short bone-coloured spikes along the plate ridges. Two or three
  stubby aorta-like tubes rise from the top of the mass, capped with chitin. At the base the flesh spreads into thick
  root-like folds that flow onto the ground on all sides (it is grown into the floor; the base is flat).
- MOUTH: on the FRONT face, centred a little above mid-height, a huge round LAMPREY / IRIS MOUTH taking about half
  the body's width: a thick muscular lip ring, then concentric rings of pale bone-white conical TEETH pointing inward
  (3 rings, the outer teeth largest), and in the centre a deep throat lined with radial flesh folds that GLOWS
  deep red-orange from within (the glow stays inside the throat: no light spilling onto the outside surface).
  The mouth echoes the toothed ring and spiral iris of input 2.
- TENTACLES: SIX thick muscular TENTACLES grow from the flesh around the mouth's outer lip (at roughly the 1, 3, 5, 7,
  9 and 11 o'clock positions). Each is long (about as long as the body is tall), thick at the root and tapering to a
  pointed tip with a hooked bone claw, dark red flesh with purple-black chitin bands/plates along its upper side and
  a paler ridged underside. POSE OF THE TENTACLES (important): they splay OUTWARD and FORWARD from the mouth like a
  star, each curving gently and slightly downward, the lower ones reaching down toward the ground in front of the
  body but NOT touching it, every tentacle clearly separated from the others and from the body by visible air gaps,
  none crossing in front of the mouth, none tucked behind the body.
- BACK: rounded and plainer: muscle lobes, veins and chitin plates; no mouth, no tentacles on the back.
- Scale feel: a boss about 8 metres tall; the teeth are each the size of a man's forearm.

Do NOT: add eyes, a face, arms, legs, wings, armour other than the chitin plates, weapons; do not add a second mouth;
do not make the tentacles touch each other, the ground or the body; do not change the colours (dark red-maroon
flesh, purple veins, purple-black faceted chitin, bone-white teeth and spikes, red-orange glow only deep in the
throat); do not crop the tentacle tips, the base or the top tubes; no slime strings, no dripping, no smoke.

## Checks per image (re-run before selecting)
One creature, whole body and all six tentacle tips inside the frame with margins; exactly one mouth with
concentric bone teeth on the front; six tentacles, separated by air gaps; flat spreading base; chitin plates on the
upper body; transparent background; 1536 x 1024; in phase 2 the same pose and proportions as the primary; in
03/04 the correct side nearest the camera (03: mouth facing image-left; 04: mouth facing image-right); 02 shows
the plain back with the tentacles just visible round the edges.
