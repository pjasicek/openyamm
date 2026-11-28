# Codex brief: HD reference views for the Hesper Cinderling (hh_cinderling)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_cinderling_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

Use your built-in image generation. Attached inputs, in order:
1. `source/concept_crop.png` — the approved concept painting of the Cinderling (enlarged crop of a creature line-up).
   Design, anatomy, palette and material authority. The dark background, floor glow and the partial creature at the
   right edge are NOT part of the creature.
2. `source/concept_lineup.png` — the whole line-up for scale and the shared materials (purple-black chitin, red
   flesh, bone-coloured horns and claws, ember glow). The Cinderling is the small winged imp at the left, next to
   the grey human silhouette (it is about two-thirds of a human's height). Ignore the other creatures.
3. (Phase 2 only) `references_hd/00_three_quarter.png`, the frozen primary.

## Phases
- **Phase 1 (this run unless told otherwise): generate ONLY `00_three_quarter.png`.** At most one corrective
  regeneration. Then stop.
- **Phase 2 (separate run):** with 00 as input 1 (plus the concept crop), generate `01_front.png`, `02_back.png`,
  `03_left.png`, `04_right.png`, so all five show the SAME creature, SAME pose, SAME proportions. At most one
  corrective regeneration per view.

## Deliverables
Transparent background, **1536 x 1024 landscape** (the wings are wide), unresized returns, one creature per image:
- `00_three_quarter.png` — front three-quarter (body turned about 35 degrees from the camera, front and one side visible),
  camera at chest height, slightly above.
- `01_front.png` front; `02_back.png` back; `03_left.png` pure side view with the creature's LEFT side nearest the camera (its left arm and left wing in front); `04_right.png` pure side view with its RIGHT side nearest the camera.
- `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded runs) and,
  after phase 2, a `selected_views_review.png` contact sheet.

## Prompt content (adapt per view)
TASK CONTEXT — FANTASY GAME CREATURE 3D MODELLING REFERENCE: a faithful high-definition rendering of the SUPPLIED
CONCEPT creature (the Cinderling) as a clean turnaround reference for 3D modelling. Not a new design. ONE complete
creature, full body from horn tips to talons plus the complete wingspan and the whole tail, centred, generous margins,
near-orthographic camera, transparent background, no floor, no shadow, no scenery, no text, no glow halo or sparks
outside the body. Even soft neutral studio light (no dramatic lighting, no rim light) that still shows form.
Beautifully detailed, credible fully three-dimensional sculpt with semi-realistic game materials, sharp fine detail.

Identity (from the concept): a small, lean, fast imp. Wiry humanoid body with a slightly hunched chest, long thin
arms, thin digitigrade legs. Skin: dark red-purple flesh with a fine pebbled hide, crossed by a network of
EMBER CRACKS — thin bright orange-yellow fissures like cooling lava, densest on the chest, belly, forearms and thighs
(painted into the skin, not glowing light spilling onto the surroundings). Darker purple-black chitin plates on the
crown of the head, shoulders, spine ridge, forearm tops and shins. Head: wide, reptilian-demonic, a big grinning
mouth with rows of small sharp bone-white teeth, bright orange-yellow eyes, TWO curved bone-coloured horns rising
from the brow and sweeping back and up, short spiky chitin crest behind them. Hands: three long clawed fingers and
one thumb, bone-coloured hooked claws, digits clearly separated. Feet: three forward toes with large bone-coloured
talons and a small rear dewclaw. A long thin whip TAIL with a small barbed tip. BAT WINGS from the upper back
(shoulder blades): purple-black bony arm and finger struts with a small hooked thumb claw at the wrist, membranes
deep red with fine darker veins, a scalloped trailing edge ending in points at each strut.

Pose (identical in all five views): standing, body upright enough that the torso is clearly visible (only a slight
hunch), head level looking forward. ARMS in an A-pose, held about 35 degrees away from the body, elbows softly bent,
hands open with fingers spread apart and claws visible, palms facing down/back. Legs apart with a clear gap between
the thighs, both feet flat on an imaginary ground. WINGS spread wide to the sides and raised in a shallow V,
membranes fully open, NOT overlapping the body, arms or head. TAIL hanging behind and curving out to one side so it
is clear of the legs (behind the creature in the front view, visible beside the legs).

Do NOT: add armour, weapons, clothing, jewellery, extra limbs, extra horns, extra wings; do not make it fat or
muscular; do not change the colours (dark red-purple flesh, ember-orange cracks, purple-black chitin, bone-coloured
horns, teeth and claws, red membranes); do not crop the wing tips, horns, tail or talons; no light halos, smoke or
particles.

## Checks per image (re-run before selecting)
Whole wingspan, horns, tail tip and talons inside the frame; wings attached at the shoulder blades and not
overlapping the body; two horns; three fingers + thumb per hand, separated; three toes + dewclaw per foot; ember
cracks visible on chest and limbs; transparent background; 1536 x 1024; same pose/proportions as the primary;
in 03/04 the correct side nearest the camera.
